const films = await (await fetch('films/films.json')).json();
const $ = (s, r = document) => r.querySelector(s);
const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
const clock = s => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;

function paint(canvas, colours) {
  canvas.width = colours.length; canvas.height = 1;
  const c = canvas.getContext('2d');
  colours.forEach((k, i) => { c.fillStyle = '#' + k; c.fillRect(i, 0, 1, 1); });
}
const at = (bar, e) => { const r = bar.getBoundingClientRect(); return Math.min(1, Math.max(0, (e.clientX - r.left) / r.width)); };

// ---- gallery
const wall = $('#films');
const seen = new IntersectionObserver(es => es.forEach(({ target: v, isIntersecting }) => {
  if (isIntersecting && !theatre.open) { v.src ||= v.dataset.src; v.play().catch(() => {}); } else v.pause();
}), { threshold: .35 });

films.forEach((f, i) => {
  const el = document.createElement('article');
  el.className = 'film';
  el.innerHTML = `
    <button class="screen" type="button" aria-label="Watch ${f.title}, ${clock(f.seconds)}">
      <img src="films/${f.id}.jpg" alt="" ${i ? 'loading="lazy"' : 'fetchpriority="high"'} width="1920" height="804">
      <video muted loop playsinline preload="none" data-src="films/${f.id}-loop.mp4"></video>
      <span class="watch">Watch with sound</span>
    </button>
    <div class="bar" title="Jump into the film here"><canvas></canvas><i></i></div>
    <div class="meta"><h2 style="${f.type}">${f.title}</h2><p>${f.line}</p><span>${clock(f.seconds)}</span></div>`;
  paint($('canvas', el), f.bars);
  const v = $('video', el), bar = $('.bar', el);
  v.addEventListener('playing', () => v.classList.add('on'));
  if (!still) seen.observe(v);
  $('.screen', el).onclick = () => open(i, 0);
  bar.onpointermove = e => { $('i', bar).style.left = at(bar, e) * 100 + '%'; };
  bar.onclick = e => open(i, at(bar, e));
  wall.append(el);
});
$('#sources').innerHTML = [...new Map(films.flatMap(f => f.sources).map(s => [s[1], s])).values()]
  .map(([t, id]) => `<li><a href="https://images.nasa.gov/details/${encodeURIComponent(id)}">${t}</a></li>`).join('');

// ---- theatre
const theatre = $('.theatre'), tv = $('video', theatre), tbar = $('.bar', theatre), head = $('i', tbar);
let now = 0, idle, drag = false;
function open(i, p) {
  now = (i + films.length) % films.length; const f = films[now];
  document.querySelectorAll('.screen video').forEach(v => v.pause());
  tv.poster = `films/${f.id}.jpg`; tv.src = `films/${f.id}.mp4`; paint($('canvas', tbar), f.bars);
  theatre.setAttribute('aria-label', f.title); tbar.setAttribute('aria-valuemax', Math.round(f.seconds));
  if (p) tv.addEventListener('loadedmetadata', () => { tv.currentTime = p * tv.duration; }, { once: true });
  if (!theatre.open) theatre.showModal();
  tv.play().catch(() => {}); wake(); tick();
}
function wake() { theatre.classList.remove('idle'); clearTimeout(idle); idle = setTimeout(() => !tv.paused && !drag && theatre.classList.add('idle'), 2200); }
function tick() {
  const d = tv.duration || films[now].seconds;
  head.style.left = tv.currentTime / d * 100 + '%';
  $('.time').textContent = `${clock(tv.currentTime)} / ${clock(d)}`;
  tbar.setAttribute('aria-valuenow', Math.round(tv.currentTime)); tbar.setAttribute('aria-valuetext', clock(tv.currentTime));
  if (theatre.open) requestAnimationFrame(tick);
}
const toggle = () => tv.paused ? tv.play() : tv.pause();
const seek = e => { if (tv.duration) tv.currentTime = at(tbar, e) * tv.duration; };
const mute = () => { tv.muted = !tv.muted; };
const full = () => document.fullscreenElement ? document.exitFullscreen() : theatre.requestFullscreen?.();
tv.onclick = toggle; $('.play').onclick = toggle; $('.mute').onclick = mute; $('.full').onclick = full;
$('.next').onclick = () => open(now + 1, 0); $('.close').onclick = () => theatre.close();
tv.onplay = tv.onpause = () => { $('.play').textContent = tv.paused ? 'Play' : 'Pause'; wake(); };
tv.onvolumechange = () => { $('.mute').textContent = tv.muted ? 'Unmute' : 'Mute'; };
tv.onended = () => open(now + 1, 0);
tbar.onpointerdown = e => { drag = true; tbar.setPointerCapture(e.pointerId); seek(e); };
tbar.onpointermove = e => drag && seek(e);
tbar.onpointerup = tbar.onpointercancel = () => { drag = false; wake(); };
theatre.onpointermove = wake;
theatre.onclose = () => {
  tv.pause(); tv.removeAttribute('src'); tv.load(); if (document.fullscreenElement) document.exitFullscreen();
  document.querySelectorAll('.screen video').forEach(v => { seen.unobserve(v); if (!still) seen.observe(v); });
};
theatre.onkeydown = e => {
  wake();
  const jump = { ArrowLeft: -3, ArrowRight: 3 }[e.key];
  if (jump) { tv.currentTime += jump; e.preventDefault(); }
  else if (e.key === ' ' && e.target.tagName !== 'BUTTON') { toggle(); e.preventDefault(); }
  else if (e.key === 'm') mute(); else if (e.key === 'f') full(); else if (e.key === 'n') open(now + 1, 0);
};

const g = $('.grade'); $('input', g).oninput = e => g.style.setProperty('--x', e.target.value + '%');
