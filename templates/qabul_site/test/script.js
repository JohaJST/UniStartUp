"use strict";
(() => {
  const { el } = Q;
  // ExamFormat + ExamSubject + SampleQuestion. ВАЖНО: в продакшене правильные ответы
  // НЕ должны приходить в браузер — проверяйте на сервере (POST /api/check/). Здесь демо.
  const EXAM = { title: "DTM: Программная инженерия", desc: "Письменный тест из 90 вопросов, 3 часа. Баллы умножаются на вес предмета; максимум — 189 баллов.",
    rules: { correct: 1, wrong: -0.25, empty: 0 },
    subjects: [["Математика", 30, 3.1], ["Физика", 30, 2.1], ["Английский язык", 30, 1.0]],
    questions: [
      { s: "Математика", t: "Чему равен корень уравнения 2x + 6 = 14?", o: ["2", "4", "6", "8"], a: 1 },
      { s: "Математика", t: "sin²α + cos²α = ?", o: ["0", "2", "1", "sin 2α"], a: 2 },
      { s: "Физика", t: "Единица измерения силы в СИ:", o: ["Джоуль", "Ватт", "Паскаль", "Ньютон"], a: 3 },
      { s: "Английский язык", t: "Choose the correct form: She ___ to school every day.", o: ["go", "goes", "going", "gone"], a: 1 } ] };
  const $ = id => document.getElementById(id);
  $("title").textContent = EXAM.title; $("desc").textContent = EXAM.desc;
  const R = EXAM.rules;
  $("rules").append(
    el("div", { class: "rule p" }, el("b", { text: "+" + R.correct }), "правильный ответ"),
    el("div", { class: "rule m", style: "animation-delay:.1s" }, el("b", { text: String(R.wrong) }), "неправильный ответ"),
    el("div", { class: "rule z", style: "animation-delay:.2s" }, el("b", { text: "0" }), "без ответа"));
  const maxW = Math.max(...EXAM.subjects.map(s => s[2]));
  $("struct").append(el("div", { class: "row h" }, ...["Предмет", "Вопросов", "Вес", "Доля в баллах"].map(t => el("span", { text: t }))),
    ...EXAM.subjects.map(([n, q, w]) => el("div", { class: "row" }, el("b", { text: n }), el("span", { text: q }), el("span", { text: "×" + w }), el("div", { class: "wbar" }, el("i", { "data-w": w / maxW * 100 })))));
  setTimeout(() => document.querySelectorAll(".wbar i").forEach(i => i.style.width = i.dataset.w + "%"), 600);

  const form = $("form");
  EXAM.questions.forEach((q, i) => {
    const fs = el("fieldset", { class: "card q reveal" },
      el("legend", {}, el("span", { class: "num", text: i + 1 }), el("span", {}, el("span", { class: "tag", text: q.s }), q.t)),
      el("div", { class: "opts" }, ...q.o.map((o, j) => el("label", { class: "opt" }, el("input", { type: "radio", name: "q" + i, value: j }), el("span", { class: "l", text: "ABCD"[j] }), el("span", { text: o })))),
      el("button", { type: "button", class: "skip", text: "Сбросить ответ", onclick: () => { form.querySelectorAll(`[name=q${i}]`).forEach(r => r.checked = false); upd(); } }));
    form.append(fs);
  });
  const btn = el("button", { type: "submit", class: "btn btn-cta", text: "Проверить результат ✨" });
  form.append(el("div", { class: "submit" }, btn));
  Q.reveal();
  function upd() {
    const n = EXAM.questions.filter((_, i) => form.querySelector(`[name=q${i}]:checked`)).length;
    $("bar").style.width = n / EXAM.questions.length * 100 + "%";
    $("answered").textContent = `Отвечено: ${n} из ${EXAM.questions.length}`;
  }
  form.addEventListener("change", upd); upd();

  let left = 300; const t0 = Date.now();
  const tick = setInterval(() => { left--; const m = String(Math.floor(left / 60)).padStart(2, "0"), s = String(left % 60).padStart(2, "0");
    $("timer").textContent = `⏱ ${m}:${s}`; $("timer").classList.toggle("warn", left <= 30); if (left <= 0) { clearInterval(tick); finish(); } }, 1000);

  let sent = false;
  function finish() {
    if (sent) return; sent = true; btn.disabled = true;
    const items = EXAM.questions.map((q, i) => { const c = form.querySelector(`[name=q${i}]:checked`), pick = c ? Number(c.value) : null;
      const st = pick === null ? "empty" : pick === q.a ? "correct" : "wrong";
      return { s: q.s, t: q.t, pick: pick === null ? null : q.o[pick], right: q.o[q.a], st, pts: R[st] }; });
    const score = items.reduce((a, x) => a + x.pts, 0);
    Q.store.set("result", { exam: EXAM.title, score, max: items.length * R.correct, items, sec: Math.round((Date.now() - t0) / 1000) });
    location.href = "../result/index.html";
  }
  form.addEventListener("submit", e => { e.preventDefault();
    const n = EXAM.questions.filter((_, i) => form.querySelector(`[name=q${i}]:checked`)).length;
    if (n < EXAM.questions.length && !confirm(`Без ответа: ${EXAM.questions.length - n}. Завершить тест?`)) return;
    clearInterval(tick); finish(); });
})();
