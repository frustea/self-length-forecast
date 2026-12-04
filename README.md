# Does a model know how long its answer will be?

**Read the post (interactive):** https://frustea.github.io/self-length-forecast/

![Gemini 3 Flash vs GPT-6.2 Astra: predicted vs actual answer length](social/card.png)

Before answering, 17 models from Google, Anthropic, OpenAI and xAI were asked how many words their answer would be, in a separate call. Then, in fresh chats, they answered (twice). 120 everyday questions, 6,120 calls.

| | |
|---|---|
| Best self-forecasters | GPT-6.2 Astra (79% of forecasts within ±25%), GPT-6.2 Sol (76%), Claude Fable 5.2 (72%) |
| Worst | Gemini 3 Flash (8%): writes 2.3× what it predicts |
| Gemini, by generation | median predicted ÷ actual ×0.44 → ×0.55 → ×0.66 → ×0.66 → ×0.83 → ×0.88 |
| Biggest over-predictor | Claude Opus 5.5: forecast too long on 72% of questions (next: GPT-6.1 Sol, 68%); ×2 on math |
| Self-knowledge test | Within a question type, the newest models (Fable 5.2, GPT-6.2 Sol/Astra, Gemini 4 Neon) predict their own answers better than any of the 16 other models do. Older Gemini models and Grok 4.7 rank 13th–16th on their own answers. |

## Files

| | |
|---|---|
| `index.html` | the blog post (GitHub Pages) |
| `questions.py` | the 120 questions, 8 types × 15 |
| `run.py`, `run_all.sh` | forecast and answer calls (Gemini API, `claude -p`, `devin -p`) |
| `data/<model>.jsonl` | every call, with the full answer text |
| `analyze.py`, `results.json`, `figures/` | statistics and static figures |
| `social/` | images and clip for sharing (`make_social.py`) |
| `build.py`, `src/` | builds `index.html` from the research folder |

Reproduce the analysis: `uv run --with numpy --with scipy --with matplotlib python analyze.py`.

## Caveats

Models were reached through three routes (Gemini API at low thinking, the Claude Code CLI, the Devin CLI for GPT and Grok), which may frame prompts differently; trends within one lab are cleaner than comparisons across labs. One forecast per question. Words are whitespace tokens. Gemini 2.5 (retired) and GPT-5.6 Sol (usage quota hit after 106 of 360 calls; partial data included) are not in the figures.

Related: [2305.13144](https://arxiv.org/abs/2305.13144), [2601.01768](https://arxiv.org/abs/2601.01768), [2505.11274](https://arxiv.org/abs/2505.11274), [2611.10536](https://arxiv.org/abs/2611.10536).
