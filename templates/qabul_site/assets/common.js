"use strict";
// Shared helpers: safe DOM building (no innerHTML with data), reveal animations, counters.
const Q = (() => {
  const el = (tag, attrs = {}, ...kids) => {
    const n = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs)) {
      if (k === "class") n.className = v;
      else if (k === "style") n.style.cssText = v; // CSSOM is CSP-safe
      else if (k === "text") n.textContent = v;
      else if (k.startsWith("on") && typeof v === "function") n.addEventListener(k.slice(2), v);
      else if (v !== false && v != null) n.setAttribute(k, String(v));
    }
    kids.flat().forEach(c => c != null && n.append(c instanceof Node ? c : document.createTextNode(String(c))));
    return n;
  };
  const safeUrl = (u, hosts) => {
    try { const x = new URL(u, location.href); return (x.protocol === "https:" && (!hosts || hosts.includes(x.hostname))) ? x.href : "#"; }
    catch { return "#"; }
  };
  const param = (k, re = /^[\w-]{1,40}$/) => { const v = new URLSearchParams(location.search).get(k); return v && re.test(v) ? v : null; };
  const store = {
    get(k) { try { return JSON.parse(sessionStorage.getItem(k)); } catch { return null; } },
    set(k, v) { try { sessionStorage.setItem(k, JSON.stringify(v)); } catch {} }
  };
  const reveal = () => {
    const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } }), { threshold: .12 });
    document.querySelectorAll(".reveal").forEach((n, i) => { n.style.transitionDelay = (n.dataset.d || (i % 6) * 60) + "ms"; io.observe(n); });
  };
  const count = (root = document) => {
    const io = new IntersectionObserver(es => es.forEach(e => {
      if (!e.isIntersecting) return; io.unobserve(e.target);
      const n = e.target, to = parseFloat(n.dataset.count), suf = n.dataset.suffix || "", t0 = performance.now(), dur = 1400;
      const step = t => { const p = Math.min(1, (t - t0) / dur), v = to * (1 - Math.pow(1 - p, 3)); n.textContent = (Number.isInteger(to) ? Math.round(v).toLocaleString("ru") : v.toFixed(1)) + suf; if (p < 1) requestAnimationFrame(step); };
      requestAnimationFrame(step);
    }));
    root.querySelectorAll("[data-count]").forEach(n => io.observe(n));
  };
  const toast = msg => { let t = document.querySelector(".toast"); if (!t) { t = el("div", { class: "toast", role: "status", "aria-live": "polite" }); document.body.append(t); } t.textContent = msg; t.classList.add("show"); clearTimeout(t._h); t._h = setTimeout(() => t.classList.remove("show"), 2600); };
  document.addEventListener("DOMContentLoaded", () => { reveal(); count(); });
  return { el, safeUrl, param, store, reveal, count, toast };
})();
