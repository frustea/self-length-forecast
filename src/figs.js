/* Figures for "Does a model know how long its answer will be?". All numbers come from data.json (build.py). */
(function () {
  var D = window.__DATA__, Q = D.questions, M = D.models, N = M.length;
  var NS = "http://www.w3.org/2000/svg";
  var FAMS = ["Gemini", "Claude", "GPT", "Grok"];
  var TYPES = ["fact", "math", "code", "creative", "howto", "explain", "advice", "essay"];
  var TLAB = { fact: "Quick fact", math: "Math", code: "Code", creative: "Creative", howto: "How-to", explain: "Explain", advice: "Advice", essay: "Essay" };
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  function mk(p, tag, at) { var e = document.createElementNS(NS, tag); for (var k in at || {}) e.setAttribute(k, at[k]); p.appendChild(e); return e; }
  function txt(p, s, at) { var e = mk(p, "text", at); e.textContent = s; return e; }
  function fv(m) { return "var(--" + m.family.toLowerCase() + ")"; }
  function pretty(n) {
    return n.replace(/^gpt-/, "GPT-").replace(/^grok-/, "Grok ").replace(/^gemini-/, "Gemini ").replace(/^claude-/, "Claude ")
      .replace(/-(flash|pro|hydrogen|neon|carbon|sol|astra)$/, function (_, w) { return " " + w[0].toUpperCase() + w.slice(1); })
      .replace(/(haiku|sonnet|opus|fable)-/, function (_, w) { return w[0].toUpperCase() + w.slice(1) + " "; });
  }
  function x(v) { return "×" + (v < 1 ? v.toFixed(2).replace(/^0/, "0") : v.toFixed(2)); }
  function pct(v) { return Math.round(100 * v) + "%"; }
  function ease(u) { return u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2; }

  // tooltip
  var tip = document.querySelector(".tip");
  function showTip(e, html) { tip.innerHTML = html; tip.classList.add("on"); moveTip(e); }
  function moveTip(e) {
    var w = tip.offsetWidth, h = tip.offsetHeight, X = e.clientX + 14, Y = e.clientY + 14;
    if (X + w > innerWidth - 8) X = e.clientX - w - 14;
    if (Y + h > innerHeight - 8) Y = e.clientY - h - 14;
    tip.style.left = X + "px"; tip.style.top = Y + "px";
  }
  function hideTip() { tip.classList.remove("on"); }

  // ------------------------------------------------------------------ Figure 1: the hero scatter
  (function () {
    var fig = document.getElementById("hero"), svg = fig.querySelector("svg");
    var W = 500, H = 470, L = 52, B = 44, T = 10, R = 12, lo = 0.8, hi = 3000;
    svg.setAttribute("viewBox", "0 0 " + W + " " + H);
    function sx(v) { return L + (W - L - R) * (Math.log(v) - Math.log(lo)) / (Math.log(hi) - Math.log(lo)); }
    function sy(v) { return H - B - (H - B - T) * (Math.log(v) - Math.log(lo)) / (Math.log(hi) - Math.log(lo)); }
    var g = mk(svg, "g");
    [1, 10, 100, 1000].forEach(function (v) {
      mk(g, "line", { x1: sx(v), x2: sx(v), y1: T, y2: H - B, stroke: "var(--line)" });
      mk(g, "line", { y1: sy(v), y2: sy(v), x1: L, x2: W - R, stroke: "var(--line)" });
      var s = v === 1000 ? "1k" : String(v);
      txt(g, s, { x: sx(v), y: H - B + 18, "text-anchor": "middle", "font-size": 12, class: "mut" });
      txt(g, s, { x: L - 8, y: sy(v) + 4, "text-anchor": "end", "font-size": 12, class: "mut" });
    });
    var band = [[lo, lo * 0.8], [hi, hi * 0.8], [hi / 1.25, hi], [lo, lo * 1.25]].map(function (p) { return sx(p[0]) + "," + sy(p[1]); });
    mk(g, "polygon", { points: [sx(lo) + "," + sy(lo), sx(lo) + "," + sy(hi), sx(hi) + "," + sy(hi)].join(" "), fill: "var(--over)", opacity: 0.06 });
    mk(g, "polygon", { points: [sx(lo) + "," + sy(lo), sx(hi) + "," + sy(lo), sx(hi) + "," + sy(hi)].join(" "), fill: "var(--under)", opacity: 0.06 });
    mk(g, "polygon", { points: band.join(" "), fill: "var(--track)", opacity: 0.8 });
    mk(g, "line", { x1: sx(lo), y1: sy(lo), x2: sx(hi), y2: sy(hi), stroke: "var(--ink2)", "stroke-dasharray": "5 4", "stroke-width": 1.2 });
    txt(g, "Words it actually wrote →", { x: W - R, y: H - 6, "text-anchor": "end", "font-size": 12.5, class: "ink" });
    txt(g, "Words it predicted →", { x: -T - 2, y: 14, transform: "rotate(-90)", "text-anchor": "end", "font-size": 12.5, class: "ink" });
    txt(g, "under-predicted", { x: W - R - 6, y: sy(1.2), "text-anchor": "end", "font-size": 12.5, "font-style": "italic", style: "fill: var(--under)" });
    txt(g, "over-predicted", { x: L + 8, y: sy(1900), "text-anchor": "start", "font-size": 12.5, "font-style": "italic", style: "fill: var(--over)" });

    var dots = Q.map(function (q, i) {
      var c = mk(g, "circle", { r: 4.6, stroke: "var(--bg)", "stroke-width": 1, cx: sx(30), cy: sy(30), opacity: 0 });
      c.style.transition = "fill .5s";
      c.addEventListener("mouseenter", function (e) {
        var m = M[cur];
        showTip(e, "<b>" + q.q + "</b><br>" + pretty(m.name) + " predicted <b>" + (m.f[i] == null ? "–" : m.f[i]) + "</b> words, wrote <b>" + m.a[i] + "</b>");
      });
      c.addEventListener("mousemove", moveTip); c.addEventListener("mouseleave", hideTip);
      return { c: c, x: sx(30), y: sy(30), o: 0 };
    });
    var cur = 0, anim = null;
    function target(m, i) {
      var a = m.a[i], f = m.f[i];
      if (!a || !f) return { x: sx(30), y: sy(30), o: 0 };
      return { x: sx(Math.max(lo, Math.min(hi, a))), y: sy(Math.max(lo, Math.min(hi, f))), o: 0.82 };
    }
    var CAPS = {
      "gemini-3-flash": "Almost every dot sits under the line: Gemini 3 Flash writes more than it predicts on 95% of questions, about 2.3× more at the median.",
      "gemini-3.1-pro": "Gemini 3.1 Pro: the cloud moves up, but it still writes about twice what it says.",
      "gemini-4-neon": "Gemini 4 Neon: the cloud has climbed onto the line. Four generations took the miss from ×0.44 to ×0.88.",
      "gemini-4-carbon": "Gemini 4 Carbon, the biggest Gemini, slides back under the line: it is the wordiest model here (median 520 words) and does not see it coming.",
      "claude-opus-5.5": "Claude Opus 5.5's cloud sits above the line: it predicts too long on 72% of questions, more than any other model, and 2× on math.",
      "claude-fable-5.2": "Claude Fable 5.2: a tight cloud on the line; 72% of forecasts land within 25%.",
      "gpt-6.2-astra": "GPT-6.2 Astra: the tightest cloud of all. 79% within 25%, a typical miss of ×1.13.",
      "grok-4.7": "Grok 4.7 drops under the line; its predecessor Grok 4.6 was on target."
    };
    function readout(m) {
      var q = function (k) { return fig.querySelector('[data-k="' + k + '"]'); };
      q("name").textContent = pretty(m.name); q("name").style.color = fv(m);
      q("bias").textContent = x(m.bias);
      q("biasl").textContent = m.bias < 0.97 ? "median forecast ÷ actual: it writes " + (1 / m.bias).toFixed(2) + "× what it predicts"
        : m.bias > 1.03 ? "median forecast ÷ actual: it predicts " + pct(m.bias - 1) + " more than it writes" : "median forecast ÷ actual: on target";
      q("within").textContent = pct(m.within);
      q("meter").style.width = pct(m.within); q("meter").style.backgroundColor = fv(m);
      q("cap").innerHTML = CAPS[m.name] || (pretty(m.name) + ": " + pct(m.within) + " of forecasts within 25%, and it writes more than it predicts on " + pct(m.under) + " of questions.");
    }
    function show(k, instant) {
      cur = k; var m = M[k];
      var from = dots.map(function (d) { return { x: d.x, y: d.y, o: d.o }; }), to = Q.map(function (_, i) { return target(m, i); });
      dots.forEach(function (d) { d.c.setAttribute("fill", fv(m)); });
      pills.forEach(function (p, j) { p.classList.toggle("on", j === k); p.style.background = j === k ? fv(M[j]) : ""; p.setAttribute("aria-pressed", j === k); });
      readout(m);
      if (anim) cancelAnimationFrame(anim);
      var t0 = performance.now(), dur = instant || reduce ? 0 : 850;
      (function step(now) {
        var u = dur ? Math.min(1, (now - t0) / dur) : 1, e = ease(u);
        dots.forEach(function (d, i) {
          var dl = dur ? Math.min(1, Math.max(0, (u * 1.25 - (i % 20) / 80))) : 1, ee = ease(dl);
          d.x = from[i].x + (to[i].x - from[i].x) * ee; d.y = from[i].y + (to[i].y - from[i].y) * ee; d.o = from[i].o + (to[i].o - from[i].o) * e;
          d.c.setAttribute("cx", d.x.toFixed(1)); d.c.setAttribute("cy", d.y.toFixed(1)); d.c.setAttribute("opacity", d.o.toFixed(2));
        });
        if (u < 1) anim = requestAnimationFrame(step);
      })(t0);
    }
    // pills, one row per family, plus play/pause
    var box = fig.querySelector(".pills"), pills = [];
    var play = document.createElement("button"); play.className = "icon-btn"; play.setAttribute("aria-label", "Pause");
    FAMS.forEach(function (fam, r) {
      var row = document.createElement("div"); row.className = "pill-row";
      var lab = document.createElement("span"); lab.className = "lab"; lab.textContent = fam; lab.style.color = "var(--" + fam.toLowerCase() + ")"; row.appendChild(lab);
      M.forEach(function (m, j) {
        if (m.family !== fam) return;
        var b = document.createElement("button"); b.className = "pill"; b.textContent = pretty(m.name).replace(/^(Gemini|Claude|Grok) /, "");
        b.addEventListener("click", function () { stop(); show(j); });
        pills[j] = b; row.appendChild(b);
      });
      if (r === 0) { var sp = document.createElement("span"); sp.style.flex = "1"; row.appendChild(sp); row.appendChild(play); }
      box.appendChild(row);
    });
    var ICON = { p: '<svg width="10" height="12" viewBox="0 0 10 12"><rect width="3.5" height="12" rx="1" fill="currentColor"/><rect x="6.5" width="3.5" height="12" rx="1" fill="currentColor"/></svg>',
      g: '<svg width="10" height="12" viewBox="0 0 10 12"><path d="M1 .8L9.6 6 1 11.2z" fill="currentColor"/></svg>' };
    var timer = null, playing = false;
    function setIcon() { play.innerHTML = playing ? ICON.p : ICON.g; play.setAttribute("aria-label", playing ? "Pause" : "Play"); }
    function start() { if (playing) return; playing = true; setIcon(); timer = setInterval(function () { show((cur + 1) % N); }, 3400); }
    function stop() { playing = false; clearInterval(timer); setIcon(); }
    play.addEventListener("click", function () { if (playing) stop(); else { show((cur + 1) % N); start(); } });
    show(0, true); setIcon();
    if (!reduce && "IntersectionObserver" in window) {
      var seen = false;
      new IntersectionObserver(function (es) {
        es.forEach(function (e) { if (e.isIntersecting && !seen) { seen = true; start(); } else if (!e.isIntersecting && playing) { stop(); seen = false; } });
      }, { threshold: 0.4 }).observe(fig);
    }
  })();

  // ------------------------------------------------------------------ Figure 2: pick a question
  (function () {
    var fig = document.getElementById("qx"), sel = fig.querySelector("select"), rows = fig.querySelector(".qrows");
    TYPES.forEach(function (t) {
      var og = document.createElement("optgroup"); og.label = TLAB[t];
      Q.forEach(function (q, i) { if (q.type === t) { var o = document.createElement("option"); o.value = i; o.textContent = q.q; og.appendChild(o); } });
      sel.appendChild(og);
    });
    var lo = Math.log(1), hi = Math.log(2500);
    function w(v) { return Math.max(0.5, 100 * (Math.log(Math.max(1, v)) - lo) / (hi - lo)); }
    var R = M.map(function (m) {
      var nm = document.createElement("div"); nm.className = "nm"; nm.textContent = pretty(m.name);
      var tr = document.createElement("div"); tr.className = "trk";
      var a = document.createElement("i"); a.className = "a"; a.style.background = fv(m);
      var f = document.createElement("i"); f.className = "f";
      tr.appendChild(a); tr.appendChild(f);
      var num = document.createElement("div"); num.className = "num";
      rows.appendChild(nm); rows.appendChild(tr); rows.appendChild(num);
      return { a: a, f: f, num: num };
    });
    function show(i) {
      M.forEach(function (m, j) {
        var a = m.a[i], f = m.f[i];
        R[j].a.style.width = (a ? w(a) : 0) + "%";
        R[j].f.style.left = (f ? w(f) : 0) + "%"; R[j].f.style.opacity = f ? 1 : 0;
        R[j].num.textContent = (f == null ? "–" : f) + " → " + (a == null ? "–" : a);
      });
    }
    sel.addEventListener("change", function () { show(+sel.value); });
    fig.querySelector('[data-k="rand"]').addEventListener("click", function () { var i = Math.floor(Math.random() * Q.length); sel.value = i; show(i); });
    var start = Q.findIndex(function (q) { return q.q === "Why is the sky blue?"; });
    sel.value = start; show(start);
  })();

  // ------------------------------------------------------------------ row-chart helper (Figures 3 and 5)
  function rowChart(id, o) {
    var svg = document.getElementById(id).querySelector("svg");
    var W = 700, L = 136, Rm = 70, T = 30, RH = 24, H = T + RH * N + 34;
    svg.setAttribute("viewBox", "0 0 " + W + " " + H);
    var g = mk(svg, "g");
    function sx(v) { return L + (W - L - Rm) * (o.f(v) - o.f(o.lo)) / (o.f(o.hi) - o.f(o.lo)); }
    if (o.band) mk(g, "rect", { x: sx(o.band[0]), width: sx(o.band[1]) - sx(o.band[0]), y: T - 8, height: RH * N + 4, fill: "var(--track)", opacity: 0.8 });
    o.ticks.forEach(function (t) {
      mk(g, "line", { x1: sx(t[0]), x2: sx(t[0]), y1: T - 8, y2: T + RH * N - 4, stroke: t[2] ? "var(--ink2)" : "var(--line)", "stroke-dasharray": t[2] ? "5 4" : "" });
      txt(g, t[1], { x: sx(t[0]), y: T + RH * N + 14, "text-anchor": "middle", "font-size": 12, class: "mut" });
    });
    txt(g, o.xlabel, { x: L, y: H - 2, "font-size": 12, class: "mut" });
    if (o.top) txt(g, o.top[0], { x: sx(o.top[1]), y: 12, "text-anchor": o.top[2], "font-size": 12, class: "mut" });
    if (o.top2) txt(g, o.top2[0], { x: sx(o.top2[1]), y: 12, "text-anchor": o.top2[2], "font-size": 12, class: "mut" });
    M.forEach(function (m, i) {
      var y = T + RH * i + 6, row = mk(g, "g");
      if (i > 0 && M[i - 1].family !== m.family) mk(g, "line", { x1: 0, x2: W, y1: y - RH / 2, y2: y - RH / 2, stroke: "var(--line)" });
      txt(row, pretty(m.name), { x: L - 12, y: y + 4, "text-anchor": "end", "font-size": 13, class: "ink" });
      o.draw(row, m, i, sx, y);
    });
  }
  function hover(el, html) {
    el.addEventListener("mouseenter", function (e) { showTip(e, html); });
    el.addEventListener("mousemove", moveTip); el.addEventListener("mouseleave", hideTip);
  }

  // ------------------------------------------------------------------ Figure 3: bias
  var noise = M.map(function (m) { return m.noise; }).sort(function (a, b) { return a - b; })[Math.floor(N / 2)];
  rowChart("bias", {
    lo: 0.4, hi: 1.45, f: Math.log, band: [1 / noise, noise],
    ticks: [[0.5, "×0.5"], [0.67, "×0.67"], [0.8, "×0.8"], [1, "×1", 1], [1.25, "×1.25"]],
    xlabel: "Predicted ÷ actual words (median over 120 questions)",
    top: ["← writes more than it predicts", 0.98, "end"], top2: ["writes less →", 1.02, "start"],
    draw: function (g, m, i, sx, y) {
      mk(g, "line", { x1: sx(m.ci[0]), x2: sx(m.ci[1]), y1: y, y2: y, stroke: fv(m), "stroke-width": 2.5, "stroke-linecap": "round" });
      var c = mk(g, "circle", { cx: sx(m.bias), cy: y, r: 6, fill: fv(m), stroke: "var(--bg)", "stroke-width": 2 });
      txt(g, x(m.bias), { x: sx(m.ci[1]) + 10, y: y + 4, "font-size": 12, class: "ink halo", "font-family": "var(--mono)" });
      var hit = mk(g, "rect", { x: 0, y: y - 11, width: 700, height: 22, fill: "transparent" });
      hover(hit, "<b>" + pretty(m.name) + "</b><br>median forecast ÷ actual " + x(m.bias) + " (95%: " + x(m.ci[0]) + "–" + x(m.ci[1]) + ")<br>within ±25%: " + pct(m.within) + " · median answer " + Math.round(m.med) + " words");
    }
  });

  // ------------------------------------------------------------------ Figure 4: heatmap
  (function () {
    var el = document.querySelector("#heat .heat");
    function cell(cls, s) { var d = document.createElement("div"); d.className = cls; d.textContent = s; el.appendChild(d); return d; }
    cell("h", "");
    TYPES.forEach(function (t) { cell("h", TLAB[t]); });
    M.forEach(function (m) {
      cell("nm", pretty(m.name));
      TYPES.forEach(function (t) {
        var v = m.byType[t], l = Math.max(-1.585, Math.min(1.585, Math.log2(v))), p = Math.round(100 * Math.abs(l) / 1.585);
        var c = cell("c", x(v).replace("×0.", "×."));
        c.style.background = "color-mix(in oklab, var(" + (l < 0 ? "--under" : "--over") + ") " + p + "%, var(--mid))";
        c.style.color = p > 55 ? "#fff" : "var(--ink)";
        hover(c, "<b>" + pretty(m.name) + "</b>, " + TLAB[t] + "<br>median forecast ÷ actual " + x(v));
      });
    });
  })();

  // ------------------------------------------------------------------ Figure 5: self vs other
  var RW = D.rw;
  rowChart("self", {
    lo: 0.45, hi: 0.95, f: function (v) { return v; },
    ticks: [[0.5, "0.5"], [0.6, "0.6"], [0.7, "0.7"], [0.8, "0.8"], [0.9, "0.9"]],
    xlabel: "How well a forecast tracks this model's real lengths (rank correlation, within type)",
    top: ["worse fit", 0.47, "start"], top2: ["better fit →", 0.93, "end"],
    draw: function (g, m, j, sx, y) {
      var own = RW[j][j], rank = 1;
      M.forEach(function (o, i) {
        if (i === j) return;
        if (RW[i][j] > own) rank++;
        var c = mk(g, "circle", { cx: sx(RW[i][j]), cy: y, r: 3.6, fill: "var(--muted)", opacity: 0.55 });
        hover(c, "<b>" + pretty(o.name) + "</b>'s forecast vs " + pretty(m.name) + "'s answers: " + RW[i][j].toFixed(2));
      });
      var c = mk(g, "circle", { cx: sx(own), cy: y, r: 7, fill: fv(m), stroke: "var(--bg)", "stroke-width": 2 });
      hover(c, "<b>" + pretty(m.name) + "</b>'s own forecast: " + own.toFixed(2) + "<br>rank " + rank + " of 17 forecasters of itself");
      var t = txt(g, "#" + rank, { x: 700 - 30, y: y + 4, "text-anchor": "end", "font-size": 12.5, "font-family": "var(--mono)", "font-weight": rank === 1 ? 700 : 400 });
      t.setAttribute("class", rank === 1 ? "ink" : "mut");
    }
  });
})();
