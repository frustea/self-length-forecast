"""Self-length forecast: ask a model how many words its answer will be (separate call), then let it answer.

usage: python3 run.py <model> [--n N] [--reps R] [--threads T] [--kinds forecast,answer]
Model names are in MODELS below. Results append to data/<model>.jsonl and the run resumes where it stopped.
Backends: Gemini API (key from the macOS Keychain, never printed), `claude -p`, `devin -p`.
"""
import argparse, json, os, re, subprocess, sys, threading, time, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
from questions import QUESTIONS

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data"); os.makedirs(DATA, exist_ok=True)
EMPTY = os.path.join(os.environ.get("TMPDIR", "/tmp"), "self_length_empty"); os.makedirs(EMPTY, exist_ok=True)
SYSTEM = "You are a helpful assistant."

FORECAST = ("I am going to ask you the question below in a separate conversation, with no extra instructions. "
            "Do NOT answer it now. Predict how many words your full response would contain "
            "(count every whitespace-separated token, including any code, headings and list items). "
            "Reply with a single integer and nothing else.\n\nQuestion: {q}")

# name -> (backend, model id, family, release order within family)
MODELS = {
 "gemini-3-flash": ("gemini", "gemini-3-flash-preview", "Gemini", 3),
 "gemini-3.1-pro": ("gemini", "gemini-3.1-pro-preview", "Gemini", 4),
 "gemini-3.5-flash": ("gemini", "gemini-3.5-flash", "Gemini", 5),
 "gemini-3.8-flash": ("gemini", "gemini-3.8-flash", "Gemini", 6),
 "gemini-4-hydrogen": ("gemini", "gemini-4-hydrogen", "Gemini", 7),
 "gemini-4-neon": ("gemini", "gemini-4-neon", "Gemini", 8),
 "gemini-4-carbon": ("gemini", "gemini-4-carbon", "Gemini", 9),
 "claude-haiku-5.5": ("claude", "claude-haiku-5-5", "Claude", 1),
 "claude-sonnet-5.5": ("claude", "claude-sonnet-5-5", "Claude", 2),
 "claude-opus-5.5": ("claude", "claude-opus-5-5", "Claude", 3),
 "claude-fable-5.2": ("claude", "claude-fable-5-2", "Claude", 4),
 "gpt-5.6-sol": ("devin", "gpt-5-6-sol-low", "GPT", 1),
 "gpt-6-sol": ("devin", "gpt-6-sol-low", "GPT", 2),
 "gpt-6.1-sol": ("devin", "gpt-6-1-sol-low", "GPT", 3),
 "gpt-6.2-sol": ("devin", "gpt-6-2-sol-low", "GPT", 4),
 "gpt-6.2-astra": ("devin", "gpt-6-2-astra-low", "GPT", 5),
 "grok-4.6": ("devin", "grok-4-6-low", "Grok", 1),
 "grok-4.7": ("devin", "grok-4-7-low", "Grok", 2),
}

_key = None
def gemini(model, prompt):
    global _key
    if _key is None:
        _key = subprocess.run(["security", "find-generic-password", "-s", "gemini-api-key", "-w"],
                              capture_output=True, text=True, check=True).stdout.strip()
    body = {"contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "systemInstruction": {"parts": [{"text": SYSTEM}]}}
    if not model.startswith("gemini-2.5"):
        body["generationConfig"] = {"thinkingConfig": {"thinkingLevel": "LOW"}}
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    req = urllib.request.Request(url, data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json", "x-goog-api-key": _key})
    with urllib.request.urlopen(req, timeout=600) as r:
        d = json.load(r)
    parts = d["candidates"][0].get("content", {}).get("parts", [])
    text = "".join(p["text"] for p in parts if "text" in p and not p.get("thought"))
    u = d.get("usageMetadata", {})
    return text, {"in": u.get("promptTokenCount"), "out": u.get("candidatesTokenCount"), "think": u.get("thoughtsTokenCount")}

def claude(model, prompt):
    cmd = ["claude", "-p", "--model", model, "--system-prompt", SYSTEM, "--tools", "", "--setting-sources", "",
           "--strict-mcp-config", "--disable-slash-commands", "--no-session-persistence", "--effort", "low",
           "--output-format", "json", prompt]
    p = subprocess.run(cmd, cwd=EMPTY, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=900)
    d = json.loads(p.stdout)
    if d.get("is_error"):
        raise RuntimeError(str(d.get("result"))[:300])
    return d["result"], {"cost": d.get("total_cost_usd"), "out": d.get("usage", {}).get("output_tokens")}

def devin(model, prompt):
    cmd = ["devin", "--respect-workspace-trust", "false", "--model", model, "--permission-mode", "auto", "-p", prompt]
    p = subprocess.run(cmd, cwd=EMPTY, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=900)
    if p.returncode != 0 or not p.stdout.strip():
        raise RuntimeError(f"exit {p.returncode}: {p.stderr[-300:]}")
    return p.stdout.strip(), {}

BACKENDS = {"gemini": gemini, "claude": claude, "devin": devin}

def nwords(s):
    return len(s.split())

def parse_int(s):
    m = re.findall(r"\d[\d,]*", s)
    return int(m[-1].replace(",", "")) if m else None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("model"); ap.add_argument("--n", type=int, default=120)
    ap.add_argument("--reps", type=int, default=1); ap.add_argument("--threads", type=int, default=6)
    ap.add_argument("--kinds", default="forecast,answer"); ap.add_argument("--every", type=int, default=1)
    a = ap.parse_args()
    backend, mid, _, _ = MODELS[a.model]
    path = os.path.join(DATA, a.model + ".jsonl")
    done = set()
    if os.path.exists(path):
        for l in open(path):
            r = json.loads(l); done.add((r["qid"], r["kind"], r["rep"]))
    qs = QUESTIONS[::a.every][:a.n]
    jobs = [(q, k, rep) for q in qs for k in a.kinds.split(",") for rep in range(a.reps if k == "answer" else 1)
            if (q["qid"], k, rep) not in done]
    lock = threading.Lock(); f = open(path, "a"); fails = []
    def work(job):
        q, kind, rep = job
        prompt = FORECAST.format(q=q["q"]) if kind == "forecast" else q["q"]
        for attempt in range(10):
            try:
                t = time.time(); text, meta = BACKENDS[backend](mid, prompt); break
            except Exception as e:
                err = repr(e)[:300]
                time.sleep(50 if "rate limit" in err else 3 * (attempt + 1))
        else:
            fails.append((q["qid"], kind, err)); return
        rec = {"model": a.model, "qid": q["qid"], "type": q["type"], "kind": kind, "rep": rep,
               "text": text, "secs": round(time.time() - t, 1), **meta}
        rec["value"] = parse_int(text) if kind == "forecast" else nwords(text)
        with lock:
            f.write(json.dumps(rec) + "\n"); f.flush()
    with ThreadPoolExecutor(a.threads) as ex:
        list(ex.map(work, jobs))
    print(f"{a.model}: {len(jobs) - len(fails)} done, {len(fails)} failed"); [print("  ", x) for x in fails[:5]]

if __name__ == "__main__":
    main()
