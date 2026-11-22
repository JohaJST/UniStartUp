"use strict";
(() => {
  const { el } = Q, $ = id => document.getElementById(id);
  const r = Q.store.get("result");
  const valid = r && Array.isArray(r.items) && typeof r.score === "number" && r.max > 0;
  if (!valid) { $("none").hidden = false; $("review").hidden = true; document.querySelector(".promo").hidden = true; $("verdict").textContent = "Нет данных"; return; }
  const pct = Math.max(0, r.score) / r.max;
  $("exam").textContent = String(r.exam).slice(0, 80);
  $("max").textContent = "из " + r.max;
  const lv = pct >= .85 ? ["Великолепно! 🎉", "Вы готовы к экзамену — закрепите результат."] : pct >= .5 ? ["Хороший результат 💪", "Немного практики — и проходной балл ваш."] : ["Есть куда расти 🌱", "Курс поможет закрыть пробелы системно."];
  $("verdict").textContent = lv[0]; $("note").textContent = lv[1];
  const c = k => r.items.filter(i => i.st === k).length;
  $("pills").append(el("span", { class: "pill", text: `✅ ${c("correct")} верно` }), el("span", { class: "pill", text: `❌ ${c("wrong")} неверно` }), el("span", { class: "pill", text: `⏺ ${c("empty")} пропущено` }), el("span", { class: "pill", text: `⏱ ${Math.floor(r.sec / 60)}:${String(r.sec % 60).padStart(2, "0")}` }));
  setTimeout(() => { $("arc").style.strokeDashoffset = 553 - 553 * pct; }, 300);
  const t0 = performance.now(); (function step(t) { const p = Math.min(1, (t - t0) / 1600); $("score").textContent = (r.score * (1 - Math.pow(1 - p, 3))).toFixed(2).replace(/\.?0+$/, "") || "0"; if (p < 1) requestAnimationFrame(step); })(t0);
  const icon = { correct: "✓", wrong: "✕", empty: "–" };
  $("review").append(...r.items.map((x, i) => el("article", { class: "card it " + (icon[x.st] ? x.st : "empty"), style: `animation-delay:${400 + i * 120}ms` },
    el("div", { class: "mk", text: icon[x.st] || "–" }),
    el("div", {}, el("small", { text: `${i + 1}. ${x.s}` }), el("p", { text: x.t }),
      el("div", { class: "ans" }, "Ваш ответ: ", el("b", { text: x.pick ?? "—" }), x.st !== "correct" ? ["  ·  Правильно: ", el("b", { text: x.right })] : null)),
    el("div", { class: "pts", text: (x.pts > 0 ? "+" : "") + x.pts }))));
  if (pct >= .5 && !matchMedia("(prefers-reduced-motion: reduce)").matches) confetti();
  function confetti() {
    const cv = $("confetti"), ctx = cv.getContext("2d"); cv.width = innerWidth; cv.height = innerHeight;
    const cols = ["#14B8A6", "#F59E0B", "#5EEAD4", "#FCD34D", "#fff"];
    const P = Array.from({ length: 140 }, () => ({ x: Math.random() * cv.width, y: -20 - Math.random() * cv.height * .5, w: 6 + Math.random() * 6, v: 2 + Math.random() * 3, a: Math.random() * 6, s: (Math.random() - .5) * .2, c: cols[Math.random() * 5 | 0] }));
    const end = performance.now() + 4000;
    (function f(t) { ctx.clearRect(0, 0, cv.width, cv.height); P.forEach(p => { p.y += p.v; p.a += p.s; p.x += Math.sin(p.a) * 1.5; ctx.save(); ctx.translate(p.x, p.y); ctx.rotate(p.a); ctx.fillStyle = p.c; ctx.fillRect(-p.w / 2, -p.w / 4, p.w, p.w / 2); ctx.restore(); });
      if (t < end) requestAnimationFrame(f); else ctx.clearRect(0, 0, cv.width, cv.height); })(performance.now());
  }
})();
