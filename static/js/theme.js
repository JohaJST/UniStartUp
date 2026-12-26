/* ==========================================================================
   Тема платформы: цвета color1..color4 (светлая и тёмная отдельно) и шрифт shrift.
   Настройки лежат в templates/base.html (блок window.UG_THEME).

   Как это работает:
   - все цвета интерфейса — токены --k1-* (синий), --k3-* (жёлтый), --k4-* (бирюзовый),
     --kn-* (нейтральные) из static/css/palette.css;
   - если color в UG_THEME равен значению по умолчанию, скрипт его НЕ трогает,
     сайт выглядит как раньше;
   - если изменён, токены этого семейства пересчитываются от нового цвета с теми же
     «смещениями» (светлее/темнее/насыщеннее), что были у цветов по умолчанию;
   - нейтральные токены (фон, карточки, границы, текст) считаются как смесь color2
     (фон) и тонированного color1 (текст);
   - итог — один <style id="ug-theme">, собранный только из чисел (#rrggbb), поэтому
     произвольный текст из настроек в CSS не попадает.
   Скрипт подключается в <head> после всех CSS, поэтому мигания нет.
   ========================================================================== */
(function () {
  'use strict';

  /* Цвета по умолчанию = те, что сейчас на сайте. Должны совпадать со значениями
     UG_THEME в base.html: пока они равны, скрипт ничего не меняет. */
  var DEF = {
    light: { color1: '#0F2A5C', color2: '#FFFFFF', color3: '#F59E0B', color4: '#14B8A6' },
    dark:  { color1: '#2F5FC4', color2: '#0B1120', color3: '#F59E0B', color4: '#14B8A6' }
  };
  var FONT_ALIAS = { comic: 'Comic Neue', 'comic neue': 'Comic Neue' };

  var cfg = window.UG_THEME || {};
  var out = [];                       // CSS-блоки
  var ctx = null;

  function warn(msg) { if (window.console) console.warn('[UG_THEME] ' + msg); }
  function info(msg) { if (window.console) console.info('[UG_THEME] ' + msg); }

  /* ---------- разбор цвета (имена, #hex, rgb(), hsl() разбирает сам браузер) ---------- */
  function parse(value) {
    if (typeof value !== 'string' || value.length > 40) return null;
    if (!window.CSS || !CSS.supports('color', value)) return null;
    if (!ctx) ctx = document.createElement('canvas').getContext('2d');
    ctx.fillStyle = '#010203'; ctx.fillStyle = value; var a = ctx.fillStyle;
    ctx.fillStyle = '#030201'; ctx.fillStyle = value; var b = ctx.fillStyle;
    if (a !== b) return null;
    var m = /^#([0-9a-f]{2})([0-9a-f]{2})([0-9a-f]{2})$/i.exec(a);
    if (m) return [parseInt(m[1], 16), parseInt(m[2], 16), parseInt(m[3], 16)];
    m = /^rgba?\((\d+),\s*(\d+),\s*(\d+)/.exec(a);
    return m ? [+m[1], +m[2], +m[3]] : null;
  }

  /* ---------- OKLab / OKLCH ---------- */
  function lin(c) { c /= 255; return c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4); }
  function gam(c) { c = c <= 0.0031308 ? c * 12.92 : 1.055 * Math.pow(c, 1 / 2.4) - 0.055; return c * 255; }
  function toLab(rgb) {
    var r = lin(rgb[0]), g = lin(rgb[1]), b = lin(rgb[2]);
    var l = Math.cbrt(0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b);
    var m = Math.cbrt(0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b);
    var s = Math.cbrt(0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b);
    return [0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
            1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
            0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s];
  }
  function fromLabRaw(L, a, b) {
    var l = Math.pow(L + 0.3963377774 * a + 0.2158037573 * b, 3);
    var m = Math.pow(L - 0.1055613458 * a - 0.0638541728 * b, 3);
    var s = Math.pow(L - 0.0894841775 * a - 1.2914855480 * b, 3);
    return [4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
            -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
            -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s];
  }
  function inGamut(v) { return v[0] >= -0.0005 && v[0] <= 1.0005 && v[1] >= -0.0005 && v[1] <= 1.0005 && v[2] >= -0.0005 && v[2] <= 1.0005; }
  function fromLab(L, a, b) {          // с уменьшением насыщенности, пока цвет не влезет в sRGB
    L = Math.max(0, Math.min(1, L));
    var k = 1, v = fromLabRaw(L, a, b);
    for (var i = 0; i < 18 && !inGamut(v); i++) { k *= 0.85; v = fromLabRaw(L, a * k, b * k); }
    return [Math.round(Math.max(0, Math.min(255, gam(Math.max(0, Math.min(1, v[0])))))),
            Math.round(Math.max(0, Math.min(255, gam(Math.max(0, Math.min(1, v[1])))))),
            Math.round(Math.max(0, Math.min(255, gam(Math.max(0, Math.min(1, v[2]))))))];
  }
  function lch(rgb) { var l = toLab(rgb); return [l[0], Math.hypot(l[1], l[2]), Math.atan2(l[2], l[1])]; }
  function fromLch(L, C, h) { return fromLab(L, C * Math.cos(h), C * Math.sin(h)); }
  function hex(rgb) { return '#' + rgb.map(function (v) { return ('0' + v.toString(16)).slice(-2); }).join(''); }
  function lum(rgb) { return 0.2126 * lin(rgb[0]) + 0.7152 * lin(rgb[1]) + 0.0722 * lin(rgb[2]); }
  function ratio(a, b) { var x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); }
  function same(a, b) { return a[0] === b[0] && a[1] === b[1] && a[2] === b[2]; }
  function angdiff(a, b) { var d = a - b; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI; return d; }
  function clamp(v, lo, hi) { return Math.max(lo, Math.min(hi, v)); }

  /* сдвигает яркость цвета, пока контраст с фоном не станет >= min */
  function ensureContrast(rgb, bg, min) {
    if (ratio(rgb, bg) >= min) return rgb;
    var l = lch(rgb), up = lum(bg) < 0.4;
    for (var i = 0; i < 40; i++) {
      l[0] = clamp(l[0] + (up ? 0.02 : -0.02), 0, 1);
      var c = fromLch(l[0], l[1], l[2]);
      if (ratio(c, bg) >= min) return c;
    }
    return up ? [255, 255, 255] : [0, 0, 0];
  }

  /* ---------- токены палитры из palette.css ---------- */
  function readPalette() {
    var tokens = {};
    for (var i = 0; i < document.styleSheets.length; i++) {
      var sh = document.styleSheets[i], rules;
      if (!sh.href || sh.href.indexOf('palette.css') < 0) continue;
      try { rules = sh.cssRules; } catch (e) { return tokens; }
      for (var j = 0; j < rules.length; j++) {
        var st = rules[j].style;
        if (!st) continue;
        for (var k = 0; k < st.length; k++) {
          var name = st[k];
          if (/^--k[134n]-[0-9a-f]{6}$/.test(name)) {
            var v = parse(st.getPropertyValue(name).trim());
            if (v) tokens[name] = v;
          }
        }
      }
    }
    return tokens;
  }

  /* ---------- пересчёт одного режима (light / dark) ---------- */
  function buildMode(mode, tokens) {
    var d = {}, c = {}, changed = {}, any = false, n;
    for (n = 1; n <= 4; n++) {
      var key = 'color' + n;
      d[n] = parse(DEF[mode][key]);
      var given = (cfg[mode] || {})[key];
      c[n] = given == null ? d[n] : parse(String(given));
      if (!c[n]) { warn(mode + '.' + key + ': не удалось разобрать «' + given + '», использован цвет по умолчанию'); c[n] = d[n]; }
      changed[n] = !same(c[n], d[n]);
      any = any || changed[n];
    }
    if (!any) return;

    // color1 должен читаться на фоне color2 (используется и как текст, и как заливка)
    if (ratio(c[1], c[2]) < 3) {
      var fixed = ensureContrast(c[1], c[2], 3);
      info(mode + '.color1 скорректирован ради контраста: ' + hex(c[1]) + ' → ' + hex(fixed));
      c[1] = fixed;
    }
    var bgDark = lum(c[2]) < 0.4;
    var css = {};

    // текст на заливке color1
    var rw = ratio([255, 255, 255], c[1]), rb = ratio([0, 0, 0], c[1]);
    css['--on1'] = (rw >= 3.5 || rw >= rb) ? '#ffffff' : '#000000';   // белый, пока читается; иначе чёрный

    // цветные семейства: те же смещения L/C/h, что были у цветов по умолчанию
    var fam = { '1': 1, '3': 3, '4': 4 };
    var L = {}, i2;
    for (var f in fam) { L[f] = { d: lch(d[fam[f]]), c: lch(c[fam[f]]) }; }

    // якоря нейтральных токенов: фон (color2) и «чернила» (тонированный color1)
    function ink(c1, c2) {
      var l1 = lch(c1), dark = lum(c2) < 0.4;
      return fromLch(dark ? 0.95 : 0.2, Math.min(l1[1], 0.035), l1[2]);
    }
    var bgD = d[2], bgC = c[2];
    var fgD = ink(d[1], d[2]);
    var fgC = ensureContrast(ink(c[1], c[2]), c[2], 10);
    var lbD = toLab(bgD), lfD = toLab(fgD), lbC = toLab(bgC), lfC = toLab(fgC);
    var span = lfD[0] - lbD[0];

    for (var name in tokens) {
      var fm = name.charAt(3), D = tokens[name], res;
      if (fm === 'n') {
        if (!changed[1] && !changed[2]) continue;
        var t = clamp((toLab(D)[0] - lbD[0]) / span, -0.3, 1.3);
        res = fromLab(lbC[0] + (lfC[0] - lbC[0]) * t,
                      lbC[1] + (lfC[1] - lbC[1]) * t,
                      lbC[2] + (lfC[2] - lbC[2]) * t);
      } else {
        if (!changed[fam[fm]]) continue;
        var q = L[fm], x = lch(D);
        var Cr = q.d[1] > 0.001 ? q.c[1] / q.d[1] : 1;
        res = fromLch(clamp(q.c[0] + (x[0] - q.d[0]), 0.02, 0.99),
                      x[1] * Cr,
                      q.c[2] + angdiff(x[2], q.d[2]));
      }
      css[name] = hex(res);
    }

    var body = '';
    for (var p in css) body += p + ':' + css[p] + ';';
    out.push('html[data-theme="' + mode + '"]{' + body + '}');
    window.UG_THEME_BG = window.UG_THEME_BG || {};
    if (changed[2]) window.UG_THEME_BG[mode] = hex(bgC);
    return css;
  }

  /* ---------- шрифт ---------- */
  function buildFont() {
    var raw = cfg.shrift;
    if (raw == null) return;
    var key = String(raw).trim();
    if (!key || key.toLowerCase() === 'default') return;
    var name = FONT_ALIAS[key.toLowerCase()] || key;
    if (!/^[A-Za-z0-9][A-Za-z0-9 \-]{0,38}$/.test(name)) { warn('shrift: недопустимое имя «' + key + '», оставлен шрифт по умолчанию'); return; }
    var stack = '"' + name + '", "DM Sans", -apple-system, BlinkMacSystemFont, sans-serif';
    out.push(':root{--font-head:' + stack + ';--font-body:' + stack + ';--font-sans:' + stack + ';}');
    var link = document.createElement('link');
    link.rel = 'stylesheet';
    link.href = 'https://fonts.googleapis.com/css?family=' + encodeURIComponent(name).replace(/%20/g, '+') +
                ':400,500,600,700,800&display=swap';
    document.head.appendChild(link);
    info('шрифт: ' + name + ' (Google Fonts)');
  }

  try {
    var tokens = readPalette();
    if (Object.keys(tokens).length) { buildMode('light', tokens); buildMode('dark', tokens); }
    else warn('palette.css не найден, цвета не изменены');
    buildFont();
    if (out.length) {
      var st = document.createElement('style');
      st.id = 'ug-theme';
      st.textContent = out.join('\n');
      document.head.appendChild(st);
    }
  } catch (e) {
    warn('ошибка, тема не применена: ' + e);
  }
})();
