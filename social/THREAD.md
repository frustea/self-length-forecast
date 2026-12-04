# X thread

Post 1 alone first; reply to it with 2–6. Put the link only in post 6 (X shows posts with outside links to fewer people).

---

**1/** · image `x1_hero.png`

Ever felt Claude Opus expects a job to be bigger than it turns out?

I asked 17 AI models how long their answer would be. Then, in a fresh chat, I let them answer.

Opus 5.5 predicted too long on 72% of questions, more than any other model. On math: 2× too long.

🧵

*Alt text:* Two scatter plots of predicted vs actual answer length. Claude Opus 5.5's dots sit above the diagonal, its math questions furthest above; GPT-6.2 Astra's sit on it. Below, all 17 models ranked by the share of questions where they predicted more words than they wrote; Opus 5.5 is first at 72%.

---

**2/** · video `gemini_generations.mp4`

Every Gemini model writes more than it says it will, on every kind of question.

But watch the generations:
×0.44 → ×0.55 → ×0.66 → ×0.66 → ×0.83 → ×0.88

Gemini is slowly learning how long it talks.

---

**3/** · image `x2_bias.png`

The full ranking.

Left of the line: writes more than it promises.
Right: promises more than it writes.

Opus 5.5 sits furthest right. On math it plans to show its working, then just gives the answer.

---

**4/** · image `x3_self.png`

The twist: knowing essays are longer than facts is easy.

So I scored every model's forecast against every other model's answers.

Claude Fable 5.2, GPT-6.2 and Gemini 4 Neon predict themselves better than any other model can.

---

**5/**

Older Gemini models rank 13th–16th at predicting… themselves.

Their forecasts fit other models' answers better than their own. They predict "an AI assistant", not the model that writes the reply.

And newer isn't always better: Grok 4.6 was on target, Grok 4.7 is 37% short.

---

**6/**

Why it matters: agents budget tokens, time and context from exactly this kind of self-forecast.

6,120 calls, all data and code open. Interactive version, pick any question and see every model:
https://frustea.github.io/self-length-forecast/

Which model would you have bet on?
