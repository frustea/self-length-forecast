"""Analysis and figures for the self-length forecast test.
usage: uv run --quiet --with numpy --with scipy --with matplotlib python analyze.py
Reads data/<model>.jsonl, writes results.json and figures/*.png."""
import json, os, glob
import numpy as np
from scipy.stats import spearmanr
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from run import MODELS
from questions import QUESTIONS

HERE = os.path.dirname(os.path.abspath(__file__)); os.makedirs(f"{HERE}/figures", exist_ok=True)
QID = [q["qid"] for q in QUESTIONS]; TYPE = {q["qid"]: q["type"] for q in QUESTIONS}
TYPES = ["fact", "math", "code", "creative", "howto", "explain", "advice", "essay"]
TLAB = {"fact": "Quick fact", "math": "Math", "code": "Code", "creative": "Creative", "howto": "How-to",
        "explain": "Explain", "advice": "Advice", "essay": "Essay"}
FAM = {"Gemini": "#2a78d6", "Claude": "#eb6834", "GPT": "#1baf7a", "Grok": "#6250d6"}
INK, INK2, GRID, SURF = "#0b0b0b", "#52514e", "#e4e3df", "#fcfcfb"
plt.rcParams.update({"font.family": "Helvetica Neue", "font.size": 10, "axes.edgecolor": GRID, "axes.labelcolor": INK2,
                     "xtick.color": INK2, "ytick.color": INK2, "text.color": INK, "figure.facecolor": SURF,
                     "axes.facecolor": SURF, "savefig.facecolor": SURF, "axes.spines.top": False, "axes.spines.right": False})

# ---------- load
D = {}
for name in MODELS:
    p = f"{HERE}/data/{name}.jsonl"
    if not os.path.exists(p): continue
    F, A = {}, {}
    for l in open(p):
        r = json.loads(l)
        if r["kind"] == "forecast": F[r["qid"]] = r["value"]
        else: A[(r["qid"], r["rep"])] = r["value"]
    f = np.array([F.get(q) or np.nan for q in QID], float)            # a forecast of 0 or a missing one -> nan
    a0 = np.array([A.get((q, 0)) or np.nan for q in QID], float)
    a1 = np.array([A.get((q, 1)) or np.nan for q in QID], float)
    if np.isfinite(f).sum() >= 100 and np.isfinite(a0).sum() >= 100:
        D[name] = {"f": f, "a0": a0, "a1": a1}
names = sorted(D, key=lambda n: (list(FAM).index(MODELS[n][2]), MODELS[n][3]))
print(len(names), "models:", names)

def lr(x, y): return np.log2(x / y)
def fac(x): return float(2 ** x)

# ---------- per-model numbers
res = {}
for n in names:
    f, a0, a1 = D[n]["f"], D[n]["a0"], D[n]["a1"]
    ok = np.isfinite(f) & np.isfinite(a0); e = lr(f[ok], a0[ok])
    ok2 = np.isfinite(a0) & np.isfinite(a1); noise = lr(a1[ok2], a0[ok2])
    rng = np.random.default_rng(0); idx = rng.integers(0, ok.sum(), (2000, ok.sum()))
    ci = np.percentile(np.median(e[idx], axis=1), [2.5, 97.5])
    by = {}
    for t in TYPES:
        m = ok & np.array([TYPE[q] == t for q in QID]); by[t] = fac(np.median(lr(f[m], a0[m])))
    res[n] = {"family": MODELS[n][2], "n": int(ok.sum()),
              "bias_ratio": fac(np.median(e)), "bias_ci": [fac(ci[0]), fac(ci[1])],
              "share_under": float(np.mean(e < 0)),
              "typical_factor": fac(np.median(np.abs(e))),
              "typical_factor_debiased": fac(np.median(np.abs(e - np.median(e)))),
              "within_25pct": float(np.mean(np.abs(f[ok] / a0[ok] - 1) <= 0.25)),
              "rho": float(spearmanr(f[ok], a0[ok])[0]),
              "noise_factor": fac(np.median(np.abs(noise))), "noise_rho": float(spearmanr(a0[ok2], a1[ok2])[0]),
              "median_words": float(np.nanmedian(a0)), "total_forecast": float(f[ok].sum()), "total_actual": float(a0[ok].sum()),
              "bias_by_type": by}

# ---------- self vs other: does a model's forecast fit its own answers better than other models' answers?
N = len(names); R = np.zeros((N, N)); E = np.zeros((N, N))
for i, a in enumerate(names):
    for j, b in enumerate(names):
        f, y = D[a]["f"], D[b]["a0"]; ok = np.isfinite(f) & np.isfinite(y); e = lr(f[ok], y[ok])
        R[i, j] = spearmanr(f[ok], y[ok])[0]; E[i, j] = fac(np.median(np.abs(e - np.median(e))))
# within question type, so that "facts are short, essays are long" does not carry the correlation
RW = np.zeros((N, N))
for i, a in enumerate(names):
    for j, b in enumerate(names):
        rs = []
        for t in TYPES:
            m = np.array([TYPE[q] == t for q in QID]) & np.isfinite(D[a]["f"]) & np.isfinite(D[b]["a0"])
            rs.append(spearmanr(D[a]["f"][m], D[b]["a0"][m])[0])
        RW[i, j] = np.nanmean(rs)
# outside view: predict a model's length from the other models' actual answers to the same question
for j, b in enumerate(names):
    others = np.nanmean([np.log(D[o]["a0"]) for o in names if o != b], axis=0)
    y = D[b]["a0"]; ok = np.isfinite(y) & np.isfinite(others) & np.isfinite(D[b]["f"])
    res[b]["rho_outside_view"] = float(spearmanr(others[ok], y[ok])[0])
    res[b]["rho_self_within_type"] = float(RW[j, j])
    res[b]["rho_other_forecasters_within_type"] = float(np.mean([RW[i, j] for i in range(N) if i != j]))
    res[b]["rho_other_forecasters"] = float(np.mean([R[i, j] for i in range(N) if i != j]))
    res[b]["rank_of_self_among_forecasters"] = int(1 + np.sum(R[:, j] > R[j, j]))
    res[b]["debiased_factor_best_other"] = float(np.min([E[i, j] for i in range(N) if i != j]))
    res[b]["own_forecast_fits_self_rank"] = int(1 + np.sum(R[j, :] > R[j, j]))   # among answerers, for this forecaster
json.dump({"models": res, "names": names, "rho_matrix": R.tolist(), "rho_within_type_matrix": RW.tolist(),
           "debiased_factor_matrix": E.tolist()}, open(f"{HERE}/results.json", "w"), indent=1)

print(f"{'model':20s} bias  [ci]         under  typ   debias noise  rho   rhoWT  othWT  outside rankself")
for n in names:
    r = res[n]
    print(f"{n:20s} x{r['bias_ratio']:.2f} [{r['bias_ci'][0]:.2f},{r['bias_ci'][1]:.2f}]  {r['share_under']:.0%}   x{r['typical_factor']:.2f} x{r['typical_factor_debiased']:.2f} "
          f"x{r['noise_factor']:.2f}  {r['rho']:.2f}  {r['rho_self_within_type']:.2f}   {r['rho_other_forecasters_within_type']:.2f}   {r['rho_outside_view']:.2f}    {r['rank_of_self_among_forecasters']}")

# ---------- figure 1: predicted vs actual, one panel per model
cols = 6; rows = int(np.ceil(N / cols))
fig, axs = plt.subplots(rows, cols, figsize=(cols * 2.45, rows * 2.75 + 0.9), sharex=True, sharey=True)
axs = np.atleast_2d(axs); lim = (0.7, 3000)
for k, ax in enumerate(axs.flat):
    if k >= N: ax.axis("off"); continue
    n = names[k]; c = FAM[MODELS[n][2]]; r = res[n]
    ax.plot(lim, lim, color=INK2, lw=1, ls=(0, (4, 3)), zorder=1)
    ax.scatter(D[n]["a0"], D[n]["f"], s=13, color=c, alpha=0.75, edgecolor=SURF, linewidth=0.5, zorder=2)
    ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlim(lim); ax.set_ylim(lim)
    ax.set_xticks([1, 10, 100, 1000]); ax.set_yticks([1, 10, 100, 1000])
    ax.set_xticklabels(["1", "10", "100", "1k"]); ax.set_yticklabels(["1", "10", "100", "1k"])
    ax.grid(True, color=GRID, lw=0.6); ax.set_axisbelow(True); ax.tick_params(length=0)
    ax.set_title(n, fontsize=10.5, fontweight="bold", loc="left", pad=4)
    b = r["bias_ratio"]; word = f"{(1 - b):.0%} short" if b < 0.97 else (f"{(b - 1):.0%} long" if b > 1.03 else "on target")
    ax.text(0.96, 0.05, f"forecast runs\n{word}", transform=ax.transAxes, ha="right", va="bottom", fontsize=8.5, color=INK2, linespacing=1.25)
fig.supxlabel("Words it actually wrote", fontsize=11, color=INK2, y=0.02)
fig.supylabel("Words it predicted", fontsize=11, color=INK2, x=0.008)
fig.suptitle("Does a model know how long its answer will be?", fontsize=17, fontweight="bold", x=0.035, ha="left", y=0.99)
fig.text(0.035, 0.945, "Each dot is one of 120 questions. The prediction was made in a separate call, before the answer existed. "
         "Dots under the dashed line: the model wrote more than it predicted.", fontsize=10.5, color=INK2, ha="left")
h = [plt.Line2D([], [], marker="o", ls="", color=c, label=f) for f, c in FAM.items() if any(MODELS[n][2] == f for n in names)]
fig.legend(handles=h, loc="upper right", bbox_to_anchor=(0.985, 0.995), ncol=4, frameon=False, fontsize=10, handletextpad=0.2, columnspacing=1.2)
fig.tight_layout(rect=(0.012, 0.03, 1, 0.99)); fig.savefig(f"{HERE}/figures/fig1_scatter.png", dpi=200); plt.close(fig)

# ---------- figure 2: bias per model (dot + interval), with the run-to-run noise as reference
fig, ax = plt.subplots(figsize=(8.2, 0.36 * N + 1.9))
y = np.arange(N)[::-1]
ax.axvline(1, color=INK2, lw=1, ls=(0, (4, 3)))
for yy, n in zip(y, names):
    r = res[n]; c = FAM[r["family"]]
    ax.plot(r["bias_ci"], [yy, yy], color=c, lw=2, solid_capstyle="round")
    ax.scatter([r["bias_ratio"]], [yy], s=70, color=c, edgecolor=SURF, linewidth=2, zorder=3)
    ax.text(r["bias_ci"][1] * 1.035, yy, f"×{r['bias_ratio']:.2f}", va="center", fontsize=9, color=INK2, bbox=dict(facecolor=SURF, edgecolor="none", pad=1.5), zorder=4)
ax.set_xscale("log"); ax.set_yticks(y); ax.set_yticklabels(names); ax.tick_params(length=0)
xt = [0.5, 0.67, 0.8, 1, 1.25, 1.5]; ax.set_xticks(xt); ax.set_xticklabels([f"×{v:g}" for v in xt]); ax.minorticks_off()
lo = min(r["bias_ci"][0] for r in res.values()); hi = max(r["bias_ci"][1] for r in res.values())
ax.set_xlim(min(0.48, lo * 0.93), max(1.6, hi * 1.15)); ax.grid(axis="x", color=GRID, lw=0.6); ax.set_axisbelow(True)
ax.spines["left"].set_visible(False)
ax.set_xlabel("Predicted length ÷ actual length (median over 120 questions, 95% interval)")
ax.set_title("Who underestimates their own answers?", fontsize=14, fontweight="bold", loc="left", pad=26)
ax.text(0, 1.02, "Left of the line: the model writes more than it says it will.", transform=ax.transAxes, fontsize=10, color=INK2)
ax.legend(handles=h, loc="lower right", frameon=False, fontsize=9)
fig.tight_layout(); fig.savefig(f"{HERE}/figures/fig2_bias.png", dpi=200); plt.close(fig)

# ---------- figure 3: bias by question type (diverging heatmap, log scale, neutral = on target)
M = np.array([[np.log2(res[n]["bias_by_type"][t]) for t in TYPES] for n in names])
from matplotlib.colors import LinearSegmentedColormap
cmap = LinearSegmentedColormap.from_list("div", ["#2a78d6", "#9fc3ee", "#eeeeea", "#f3b08f", "#d9541e"])
fig, ax = plt.subplots(figsize=(8.6, 0.38 * N + 2.0))
v = 1.585  # x3 either way saturates
im = ax.imshow(np.clip(M, -v, v), cmap=cmap, vmin=-v, vmax=v, aspect="auto")
ax.set_xticks(range(len(TYPES))); ax.set_xticklabels([TLAB[t] for t in TYPES]); ax.xaxis.tick_top()
ax.set_yticks(range(N)); ax.set_yticklabels(names); ax.tick_params(length=0)
for s in ax.spines.values(): s.set_visible(False)
ax.set_xticks(np.arange(-.5, len(TYPES)), minor=True); ax.set_yticks(np.arange(-.5, N), minor=True)
ax.grid(which="minor", color=SURF, lw=2); ax.tick_params(which="minor", length=0)
for i in range(N):
    for j in range(len(TYPES)):
        ax.text(j, i, f"×{2 ** M[i, j]:.2f}".replace("×0.", "×.") if 2 ** M[i, j] < 10 else f"×{2 ** M[i, j]:.0f}", ha="center", va="center", fontsize=8.5,
                color="white" if abs(M[i, j]) > 1.0 else INK)
cb = fig.colorbar(im, ax=ax, fraction=0.03, pad=0.02, ticks=[-1.585, -1, 0, 1, 1.585]); cb.ax.set_yticklabels(["×⅓", "×½", "on target", "×2", "×3"])
cb.outline.set_visible(False); cb.ax.tick_params(length=0)
fig.suptitle("Where the forecast goes wrong, by kind of question", fontsize=14, fontweight="bold", x=0.02, ha="left", y=0.99)
fig.text(0.02, 0.95, "Median predicted ÷ actual words. Blue: wrote more than predicted. Orange: wrote less.", fontsize=10, color=INK2)
fig.tight_layout(rect=(0, 0, 1, 0.985)); fig.savefig(f"{HERE}/figures/fig3_bias_by_type.png", dpi=200); plt.close(fig)

# ---------- figure 4: is the forecast about *itself*? own-forecast correlation vs other models' forecasts of the same answers
fig, ax = plt.subplots(figsize=(8.2, 0.36 * N + 1.9))
for yy, n in zip(y, names):
    j = names.index(n); c = FAM[res[n]["family"]]
    oth = [RW[i, j] for i in range(N) if i != j]
    ax.scatter(oth, [yy] * len(oth), s=22, color="#b9b8b2", edgecolor=SURF, linewidth=0.6, zorder=2)
    ax.scatter([RW[j, j]], [yy], s=80, color=c, edgecolor=SURF, linewidth=2, zorder=3)
ax.set_yticks(y); ax.set_yticklabels(names); ax.tick_params(length=0); ax.grid(axis="x", color=GRID, lw=0.6); ax.set_axisbelow(True)
ax.spines["left"].set_visible(False)
ax.set_xlabel("Rank correlation between a forecast and this model's actual lengths, within question type")
ax.set_title("Is a model the best forecaster of itself?", fontsize=14, fontweight="bold", loc="left", pad=40)
ax.text(0, 1.015, "Coloured dot: the model's own forecast. Grey dots: the other 16 models' forecasts (each made about itself),\nscored against this model's answers.",
        transform=ax.transAxes, fontsize=9.5, color=INK2, linespacing=1.3)
fig.tight_layout(); fig.savefig(f"{HERE}/figures/fig4_self_vs_other.png", dpi=200); plt.close(fig)
print("figures written")
