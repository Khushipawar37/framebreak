// Shared by every film page. A page defines SEC and draw(t); everything is a pure function of t.
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), ss = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); }, lerp = (a, b, t) => a + (b - a) * t;
const out = (a, b, x) => { x = clamp((x - a) / (b - a)); return 1 - (1 - x) ** 4; }, inn = (a, b, x) => clamp((x - a) / (b - a)) ** 3;
const spring = (t, f = 1.8, d = 7) => t > 0 ? 1 - Math.exp(-d * t) * Math.cos(2 * Math.PI * f * t) : 0;
const el = (tag, cls, html = '', parent = document.body) => { const e = document.createElement(tag); e.className = cls; e.innerHTML = html; parent.append(e); return e; };
// a line that rises into place behind a mask and leaves upwards
const line = (cls, text, parent) => { const o = el('div', 'mask ' + cls, '', parent); o.inner = el('div', '', text, o); return o; };
const show = (o, t, a, b, d = .7) => { const i = out(a, a + d, t), x = inn(b - .4, b, t); o.style.visibility = t < a || t > b ? 'hidden' : 'visible'; o.inner.style.transform = `translateY(${(1 - i) * 108 - x * 108}%)`; };
const km = n => Math.round(n).toLocaleString('en-US');
