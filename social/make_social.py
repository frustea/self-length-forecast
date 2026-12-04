"""Images for the X thread and the link card.
usage (from the repo root): uv run --with numpy --with matplotlib --with imageio-ffmpeg --with imageio python social/make_social.py
Reads data.json, writes social/*.png and social/gemini_generations.mp4."""
import json, os
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(os.path.join(H, "..", "data.json")))
M = {m["name"]: m for m in D["models"]}; NAMES = [m["name"] for m in D["models"]]
FAM = {"Gemini": "#2a78d6", "Claude": "#eb6834", "GPT": "#1baf7a", "Grok": "#6250d6"}
INK, INK2, MUT, GRID, BG, BAND = "#16201b", "#47524c", "#868f8a", "#e4e7e5", "#ffffff", "#eef1ef"
plt.rcParams.update({"font.family": "Helvetica Neue", "text.color": INK, "axes.edgecolor": GRID, "xtick.color": INK2, "ytick.color": INK2,
                     "figure.facecolor": BG, "axes.facecolor": BG, "savefig.facecolor": BG, "axes.spines.top": False, "axes.spines.right": False})
URL = "frustea.github.io/self-length-forecast"

def pretty(n):
    s = n.replace("gpt-", "GPT-").replace("grok-", "Grok ").replace("gemini-", "Gemini ").replace("claude-", "Claude ")
    for w in ["flash", "pro", "hydrogen", "neon", "carbon", "sol", "astra"]: s = s.replace("-" + w, " " + w.title())
    for w in ["haiku", "sonnet", "opus", "fable"]: s = s.replace(w + "-", w.title() + " ")
    return s

LO, HI = 0.8, 3000
OVER_T, UNDER_T, OVER_C, UNDER_C = "#fcf4ef", "#f0f5fc", "#b0532a", "#3a6fb0"
def scatter(ax, m, pts=None, color=None, fs=1.0):
    # the two halves of the plane, faintly tinted and named in their empty corners
    ax.fill([LO, LO, HI], [LO, HI, HI], color=OVER_T, zorder=0, lw=0)
    ax.fill([LO, HI, HI], [LO, LO, HI], color=UNDER_T, zorder=0, lw=0)
    ax.text(1.12, 1900, "over-predicted", fontsize=12.5 * fs, color=OVER_C, style="italic", va="center")
    ax.text(1900, 1.15, "under-predicted", fontsize=12.5 * fs, color=UNDER_C, style="italic", ha="right", va="center")
    ax.fill_between([LO, HI], [LO * .8, HI * .8], [LO * 1.25, HI * 1.25], color=BAND, zorder=0, lw=0)
    ax.plot([LO, HI], [LO, HI], color=INK2, lw=1.4, ls=(0, (5, 4)), zorder=1)
    if pts is None:
        a, f = np.array(m["a"], float), np.array([v or np.nan for v in m["f"]], float); pts = np.c_[a, f]
    ax.scatter(np.clip(pts[:, 0], LO, HI), np.clip(pts[:, 1], LO, HI), s=60 * fs, color=color or FAM[m["family"]], alpha=.85, edgecolor=BG, linewidth=.8, zorder=2)
    ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlim(LO, HI); ax.set_ylim(LO, HI); ax.set_aspect("equal")
    t = [1, 10, 100, 1000]; ax.set_xticks(t); ax.set_yticks(t); ax.set_xticklabels(["1", "10", "100", "1k"]); ax.set_yticklabels(["1", "10", "100", "1k"])
    ax.minorticks_off(); ax.tick_params(length=0, labelsize=13 * fs); ax.grid(True, color=GRID, lw=.8); ax.set_axisbelow(True)

TYPE = np.array([q["type"] for q in D["questions"]])
def over(n):
    m = M[n]; a, f = np.array(m["a"], float), np.array([v or np.nan for v in m["f"]], float); ok = np.isfinite(a) & np.isfinite(f)
    return float(np.mean(f[ok] > a[ok]))
OPUS_DARK = "#9c3510"

def two_panel(path, size, title_fs, layout):
    w, h = size; fig = plt.figure(figsize=(w / 100, h / 100), dpi=100)
    pair = [("claude-opus-5.5", f"predicts too long on {over('claude-opus-5.5'):.0%} of questions", "2× on math"),
            ("gpt-6.2-astra", "79% of forecasts within 25%", "on target")]
    if layout == "portrait":
        fig.text(.07, .955, "Claude Opus 5.5 expects to\nsay more than it does.", fontsize=title_fs, fontweight="bold", va="top", linespacing=1.1)
        fig.text(.07, .835, "I asked 17 AI models how long their answer would be.\nThen, in a fresh chat, I let them answer.", fontsize=title_fs * .45, color=INK2, va="top", linespacing=1.3)
        boxes = [(.1, .41, .38, .28), (.57, .41, .38, .28)]
    else:
        fig.text(.05, .94, "Claude Opus 5.5 expects to say more than it does.", fontsize=title_fs, fontweight="bold", va="top")
        fig.text(.05, .865, "17 AI models predicted the length of their own answer, then answered in a fresh chat.", fontsize=title_fs * .62, color=INK2, va="top")
        boxes = [(.08, .12, .34, .54), (.56, .12, .34, .54)]
    for (n, l1, l2), b in zip(pair, boxes):
        ax = fig.add_axes(b); m = M[n]; fs = 1.0 if layout == "portrait" else .8
        scatter(ax, m, fs=fs)
        if n.startswith("claude-opus"):   # math questions in a darker shade
            k = TYPE == "math"; a, f = np.array(m["a"], float)[k], np.array(m["f"], float)[k]
            ax.scatter(a, f, s=70 * fs, color=OPUS_DARK, edgecolor=BG, linewidth=.8, zorder=3)
            ax.text(1.15, 220, "darker: math questions", color=OPUS_DARK, fontsize=13 * fs, fontweight="bold")
        top = b[1] + b[3]; gap = (.012, .045, .022) if layout == "portrait" else (.025, .075, .045)
        fig.text(b[0], top + gap[1], pretty(n), fontsize=title_fs * (.55 if layout == "portrait" else .62), fontweight="bold", color=FAM[m["family"]], va="bottom")
        fig.text(b[0], top + gap[0], f"{l1}  ·  {l2}", fontsize=title_fs * (.32 if layout == "portrait" else .46), color=INK2, va="bottom")
    if layout == "portrait":
        fig.text(.1, .375, "Each dot is one of 120 questions. Across: words it actually wrote. Up: words it predicted beforehand.", fontsize=15, color=INK2)
        fig.text(.1, .345, "Dashed line = perfect forecast. Above it: over-predicted (said more than it wrote). Below it: under-predicted.", fontsize=15, color=INK2)
        ax = fig.add_axes((.19, .07, .76, .22))
        order = sorted(NAMES, key=over); y = np.arange(len(order))
        ax.barh(y, [over(n) * 100 for n in order], color=[FAM[M[n]["family"]] for n in order], height=.7,
                alpha=[1 if n == "claude-opus-5.5" else .45 for n in order] if False else None)
        for bar, n in zip(ax.patches, order): bar.set_alpha(1 if n == "claude-opus-5.5" else .5)
        ax.set_yticks(y); ax.set_yticklabels([pretty(n) for n in order], fontsize=10.5); ax.tick_params(length=0)
        for t, n in zip(ax.get_yticklabels(), order):
            if n == "claude-opus-5.5": t.set_fontweight("bold"); t.set_color(INK)
        for yy, n in zip(y, order): ax.text(over(n) * 100 + 1, yy, f"{over(n):.0%}", va="center", fontsize=10, color=INK if n == "claude-opus-5.5" else INK2,
                                            fontweight="bold" if n == "claude-opus-5.5" else "normal")
        ax.set_xlim(0, 100); ax.set_xticks([]); ax.spines["bottom"].set_visible(False); ax.spines["left"].set_visible(False)
        ax.set_title("All 17 models: share of questions where it predicted more words than it wrote", fontsize=15, loc="left", color=INK, fontweight="bold", pad=8)
        fig.text(.07, .025, URL, fontsize=13, color=MUT)
    else:
        fig.text(.05, .03, f"Darker dots: math questions, where Opus predicts 2× what it writes      {URL}", fontsize=13, color=MUT)
    fig.savefig(path, dpi=100); plt.close(fig)

two_panel(f"{H}/x1_hero.png", (1200, 1500), 46, "portrait")
two_panel(f"{H}/card.png", (1200, 630), 25, "landscape")

# ---- ranking: who writes more than they promise
fig, ax = plt.subplots(figsize=(12, 10.5), dpi=100)
order = sorted(NAMES, key=lambda n: M[n]["bias"]); y = np.arange(len(order))[::-1]
ax.axvspan(1 / 1.1, 1.1, color=BAND, zorder=0)
ax.axvline(1, color=INK2, lw=1.4, ls=(0, (5, 4)))
for yy, n in zip(y, order):
    m = M[n]; c = FAM[m["family"]]
    ax.plot([1, m["bias"]], [yy, yy], color=c, lw=3, solid_capstyle="round", alpha=.35)
    ax.scatter([m["bias"]], [yy], s=230, color=c, edgecolor=BG, linewidth=2.5, zorder=3)
    b = m["bias"]; lab = f"writes {1 / b:.1f}× what it predicts" if b < .9 else (f"predicts {b - 1:.0%} too much" if b > 1.1 else "about right")
    ax.text(b * (.955 if b < 1 else 1.045), yy, lab, fontsize=12, color=INK2, ha="right" if b < 1 else "left", va="center",
            bbox=dict(facecolor=BG, edgecolor="none", pad=1.5))
ax.set_xscale("log"); ax.set_xlim(.25, 1.75); ax.minorticks_off()
ax.set_xticks([.5, .67, 1, 1.5]); ax.set_xticklabels(["½×", "⅔×", "on target", "1.5×"], fontsize=13)
ax.set_yticks(y); ax.set_yticklabels([pretty(n) for n in order], fontsize=14); ax.tick_params(length=0)
for t, n in zip(ax.get_yticklabels(), order): t.set_color(FAM[M[n]["family"]])
ax.spines["left"].set_visible(False); ax.set_ylim(-.7, len(order) - .2)
fig.text(.03, .965, "Who writes more than they promise?", fontsize=32, fontweight="bold", va="top")
fig.text(.03, .905, "Median of predicted ÷ actual words over 120 questions. Grey band: the model's own run-to-run noise.", fontsize=15, color=INK2, va="top")
fig.text(.03, .015, URL, fontsize=12, color=MUT)
fig.subplots_adjust(left=.2, right=.97, top=.86, bottom=.07); fig.savefig(f"{H}/x2_bias.png"); plt.close(fig)

# ---- self-knowledge: rank of own forecast among 17 forecasters of itself
RW = np.array(D["rw"]); N = len(NAMES)
rank = {n: 1 + int(np.sum(RW[:, j] > RW[j, j])) for j, n in enumerate(NAMES)}
fig, ax = plt.subplots(figsize=(12, 10.5), dpi=100)
order = sorted(NAMES, key=lambda n: (rank[n], -RW[NAMES.index(n), NAMES.index(n)])); y = np.arange(N)[::-1]
for yy, n in zip(y, order):
    j = NAMES.index(n); c = FAM[M[n]["family"]]
    oth = [RW[i, j] for i in range(N) if i != j]
    ax.scatter(oth, [yy] * len(oth), s=50, color="#c3c7c4", edgecolor=BG, linewidth=.6, zorder=2)
    ax.scatter([RW[j, j]], [yy], s=260, color=c, edgecolor=BG, linewidth=2.5, zorder=3)
    ax.text(.955, yy, f"#{rank[n]}", fontsize=15, fontweight="bold" if rank[n] == 1 else "normal", color=INK if rank[n] == 1 else MUT, va="center", ha="right")
ax.set_yticks(y); ax.set_yticklabels([pretty(n) for n in order], fontsize=14); ax.tick_params(length=0)
for t, n in zip(ax.get_yticklabels(), order): t.set_color(FAM[M[n]["family"]])
ax.set_xlim(.44, .96); ax.set_xticks([.5, .6, .7, .8, .9]); ax.tick_params(labelsize=12); ax.grid(axis="x", color=GRID); ax.set_axisbelow(True)
ax.spines["left"].set_visible(False)
ax.set_xlabel("How well a forecast tracks this model's real answer lengths (rank correlation, within question type)", fontsize=12.5, color=INK2)
fig.text(.03, .965, "Who knows themselves best?", fontsize=32, fontweight="bold", va="top")
fig.text(.03, .905, "Coloured: the model's forecast of its own answers. Grey: the 16 other models' forecasts, scored against\nthe same answers. #1 = nobody predicts this model better than it predicts itself.", fontsize=15, color=INK2, va="top", linespacing=1.35)
fig.text(.03, .015, URL, fontsize=12, color=MUT)
fig.subplots_adjust(left=.2, right=.97, top=.83, bottom=.1); fig.savefig(f"{H}/x3_self.png"); plt.close(fig)

# ---- clip: Gemini generations, dots morph from one model to the next
import imageio.v2 as imageio
gens = ["gemini-3-flash", "gemini-3.1-pro", "gemini-3.5-flash", "gemini-3.8-flash", "gemini-4-hydrogen", "gemini-4-neon"]
P = [np.c_[np.array(M[g]["a"], float), np.array([v or np.nan for v in M[g]["f"]], float)] for g in gens]
P = [np.where(np.isfinite(p), p, 30.0) for p in P]
fps, hold, move = 30, 1.6, .9
w = imageio.get_writer(f"{H}/gemini_generations.mp4", fps=fps, codec="libx264", quality=8, macro_block_size=8, ffmpeg_params=["-pix_fmt", "yuv420p"])
def frame(pts, k, u):
    fig = plt.figure(figsize=(10.8, 10.8), dpi=100)
    fig.text(.06, .955, "Gemini, generation by generation", fontsize=34, fontweight="bold", va="top")
    fig.text(.06, .895, "Predicted vs actual length of its own answer, 120 questions", fontsize=18, color=INK2, va="top")
    ax = fig.add_axes((.1, .1, .6, .7)); scatter(ax, None, pts=pts, color=FAM["Gemini"])
    ax.set_xlabel("words it actually wrote", fontsize=14, color=INK2); ax.set_ylabel("words it predicted beforehand", fontsize=14, color=INK2)
    # side readout: one row per generation, current one bold
    for i, g in enumerate(gens):
        yy = .76 - i * .1; on = i == k
        fig.text(.745, yy, pretty(g).replace("Gemini ", "Gemini "), fontsize=15, fontweight="bold" if on else "normal", color=INK if on else MUT)
        fig.text(.745, yy - .035, f"×{M[g]['bias']:.2f}   {M[g]['within']:.0%} within 25%", fontsize=11.5, color=FAM["Gemini"] if on else MUT, family="Menlo")
    fig.text(.06, .03, URL, fontsize=13, color=MUT)
    fig.canvas.draw(); img = np.asarray(fig.canvas.buffer_rgba())[..., :3].copy(); plt.close(fig); return img
def ease(u): return 4 * u ** 3 if u < .5 else 1 - (-2 * u + 2) ** 3 / 2
la = [np.log(p) for p in P]
for k in range(len(gens)):
    im = frame(P[k], k, 0)
    for _ in range(int(fps * (hold + (1.2 if k == len(gens) - 1 else 0)))): w.append_data(im)
    if k < len(gens) - 1:
        for t in range(int(fps * move)):
            e = ease((t + 1) / (fps * move)); w.append_data(frame(np.exp(la[k] + (la[k + 1] - la[k]) * e), k if e < .5 else k + 1, e))
w.close()
print("wrote", sorted(f for f in os.listdir(H) if f.endswith((".png", ".mp4"))))
