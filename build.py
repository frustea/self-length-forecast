"""Build the public repo: copy code, data and figures from output/research/self_length, export the numbers
the blog needs, and assemble index.html from src/.

    python3 build.py
"""
import json, shutil
from pathlib import Path

H = Path(__file__).resolve().parent
R = H.parent / "research" / "self_length"
S = H / "src"

# ---- copy the experiment into the repo
for f in ["run.py", "questions.py", "analyze.py", "run_all.sh", "results.json"]:
    shutil.copy(R / f, H / f)
for d in ["data", "figures"]:
    shutil.rmtree(H / d, ignore_errors=True); shutil.copytree(R / d, H / d)

# ---- export what the page draws
import importlib.util, sys
sys.path.insert(0, str(R))
from questions import QUESTIONS
from run import MODELS
res = json.loads((R / "results.json").read_text())
names = res["names"]
qids = [q["qid"] for q in QUESTIONS]
models = []
for n in names:
    F, A, T = {}, {}, {}
    for l in open(R / "data" / f"{n}.jsonl"):
        r = json.loads(l)
        if r["kind"] == "forecast": F[r["qid"]] = r["value"]
        elif r["rep"] == 0: A[r["qid"]] = r["value"]; T[r["qid"]] = r["text"]
    m = res["models"][n]
    models.append({
        "name": n, "family": MODELS[n][2],
        "f": [F.get(q) for q in qids], "a": [A.get(q) for q in qids],
        "bias": round(m["bias_ratio"], 3), "ci": [round(x, 3) for x in m["bias_ci"]],
        "within": round(m["within_25pct"], 3), "under": round(m["share_under"], 3),
        "typ": round(m["typical_factor"], 3), "noise": round(m["noise_factor"], 3),
        "med": m["median_words"], "rho": round(m["rho"], 3),
        "byType": {k: round(v, 3) for k, v in m["bias_by_type"].items()},
    })
data = {"questions": [{"id": q["qid"], "type": q["type"], "q": q["q"]} for q in QUESTIONS],
        "models": models, "rw": [[round(x, 3) for x in row] for row in res["rho_within_type_matrix"]]}
(H / "data.json").write_text(json.dumps(data, separators=(",", ":")))

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?'
         'family=DM+Sans:opsz,wght@9..40,400;9..40,500;9..40,700&family=JetBrains+Mono:wght@400;700'
         '&family=Newsreader:ital,opsz,wght@0,6..72,500;0,6..72,600;1,6..72,400&display=swap">')
URL = "https://frustea.github.io/self-length-forecast/"
TITLE = "Does a model know how long its answer will be?"
DESC = "17 models predicted the length of their own answers, before writing them. The newest ones know themselves; older Gemini models write twice what they promise."
head = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{TITLE}</title>
<meta name="description" content="{DESC}">
<meta property="og:title" content="{TITLE}">
<meta property="og:description" content="{DESC}">
<meta property="og:type" content="article">
<meta property="og:url" content="{URL}">
<meta property="og:image" content="{URL}social/card.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{TITLE}">
<meta name="twitter:description" content="{DESC}">
<meta name="twitter:image" content="{URL}social/card.png">
{FONTS}
<style>
{(S / "style.css").read_text()}</style>
</head>
<body>
"""
page = (head + (S / "body.html").read_text()
        + "\n<script>window.__DATA__ = " + json.dumps(data, separators=(",", ":")) + ";</script>\n<script>\n"
        + (S / "figs.js").read_text() + "</script>\n</body>\n</html>\n")
(H / "index.html").write_text(page)
print("wrote index.html", len(page) // 1024, "KB")
