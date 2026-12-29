const ROOMS = [
  ['pins', 'Pins', 'A thousand soft pins. Every bounce sends a wave through all of them.', '#f7b51f', '#3a0d2e'],
  ['silk', 'Silk', 'It drops into a sheet of satin, and the cloth throws it back.', '#0a4a3d', '#d6fff0'],
  ['glass', 'Glass', 'Eight fluted panes turn around the ball and pull it to pieces.', '#1c3df0', '#ffe3f1'],
  ['fuzz', 'Fuzz', 'It grows a coat, opens its eyes, looks around, then shakes it all off.', '#f585a3', '#4a0716'],
  ['slice', 'Slice', 'Thirteen cuts, and the ball turns out to have layers.', '#f6cd9a', '#7a1410'],
  ['stairs', 'Stairs', 'One step per beat, down a staircase with no bottom.', '#a48be0', '#2a0f52'],
  ['puff', 'Puff', 'Flat foil letters fill with air, one for each landing.', '#4f8df7', '#fff0fa'],
  ['again', 'Again', 'It bursts, spells out what happens next, and pulls itself together.', '#2b0f96', '#ffd9e6'],
];
const FACTS = [['1,920', 'frames, each one path-traced at 1920 × 1080'], ['34,000', 'strands of fur, combed again on every frame'], ['120 BPM', 'every bounce, cut and puff lands on the beat'], ['0', 'stock clips, sampled sounds or 3D models from elsewhere']];
const $ = s => document.querySelector(s), N = ROOMS.length, calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const tour = $('#tour'), ball = $('#ball'), intro = $('#intro'), dots = $('#dots');
tour.style.setProperty('--n', N);

$('#rooms').innerHTML = ROOMS.map(([id, name, text, c, t], i) => `<article class="room" id="room-${id}" style="--c:${c};--t:${t}"><div class="pic"><video muted loop playsinline preload="none" poster="media/${id}.jpg" data-src="media/${id}.mp4" aria-hidden="true"></video></div><div class="cap"><h2>${name}</h2><p>${text}</p><button class="btn" data-play="${i * 8}" aria-label="Watch ${name} with sound">Watch<span> with sound</span></button></div></article>`).join('');
dots.innerHTML = ROOMS.map(([, n]) => `<button aria-label="Go to ${n}" title="${n}"></button>`).join('');
$('#facts').innerHTML = FACTS.map(([a, b]) => `<li><b>${a}</b><span>${b}</span></li>`).join('');
const rooms = [...document.querySelectorAll('.room')], vids = rooms.map(r => r.querySelector('video')), btns = [...dots.children];

/* Scroll. The page opens inside the ball; between rooms the ball swallows the screen and lets go again. */
const step = () => innerHeight * 1.5;
const ease = x => x * x * (3 - 2 * x);
let shown = -1, tick = 0;
function draw() {
  tick = 0;
  const y = Math.max(0, scrollY) / step(), full = Math.hypot(innerWidth, innerHeight) / 100 * 1.15;
  const i = Math.min(N - 1, Math.max(0, Math.floor(y - .25 + 1e-6))), u = y - .25 - i;   // u: how far through this room
  let k = 0;
  if (y < .55) k = 1 - ease(Math.max(0, (y - .12) / .43));
  else if (u < .22) k = 1 - ease(u / .22);
  else if (u > .78 && i < N - 1) k = ease(Math.min(1, (u - .78) / .22));
  ball.style.transform = `scale(${k ? full * k ** 2.2 : 0})`;
  const o = Math.max(0, 1 - y / .14); intro.style.opacity = o; intro.style.transform = `translateY(${-y * 120}px)`; intro.style.visibility = o ? 'visible' : 'hidden';
  dots.classList.toggle('on', y > .5);
  if (i !== shown) {
    shown = i;
    rooms.forEach((r, j) => { r.classList.toggle('on', j === i); r.inert = j !== i; });
    btns.forEach((b, j) => j === i ? b.setAttribute('aria-current', 'true') : b.removeAttribute('aria-current'));
    load(i); load(i + 1); play();
  }
}
function load(i) { const v = vids[i]; if (v && !v.src) { v.src = v.dataset.src; v.preload = 'auto'; } }
let near = true;
function play() { vids.forEach((v, j) => { if (j === shown && near && !calm && !dlg.open) { v.play().catch(() => {}); } else v.pause(); }); }
addEventListener('scroll', () => { tick ||= requestAnimationFrame(draw); }, { passive: true });
addEventListener('resize', draw);
new IntersectionObserver(([e]) => { near = e.isIntersecting; play(); }).observe(tour);
btns.forEach((b, i) => b.onclick = () => scrollTo({ top: (i + .75) * step(), behavior: 'instant' }));

/* Player: the whole film with sound, one coloured segment per room. */
const dlg = $('#player'), film = dlg.querySelector('video'), track = $('#track'), head = track.querySelector('i');
track.insertAdjacentHTML('beforeend', ROOMS.map(r => `<span style="--c:${r[3]}"></span>`).join(''));
let back = null;
function open(at) {
  back = document.activeElement;
  if (!film.src) film.src = 'media/framebreak.mp4';
  dlg.showModal(); document.body.classList.add('locked'); play();
  const go = () => { film.currentTime = at; film.play().catch(() => {}); };
  film.readyState ? go() : film.addEventListener('loadedmetadata', go, { once: true });
  film.play().catch(() => {}); $('#pp').focus(); follow();
}
function follow() {
  if (!dlg.open) return;
  const t = film.currentTime, i = Math.min(N - 1, Math.floor(t / 8));
  head.style.left = t / 64 * 100 + '%'; $('#now').textContent = ROOMS[i][1]; track.setAttribute('aria-valuenow', Math.round(t)); track.setAttribute('aria-valuetext', ROOMS[i][1]);
  requestAnimationFrame(follow);
}
document.addEventListener('click', e => { const b = e.target.closest('[data-play]'); if (b) open(+b.dataset.play); });
const toggle = () => film.paused ? film.play() : film.pause(), seek = t => film.currentTime = (t + 64) % 64;
film.onplay = film.onpause = () => $('#pp').textContent = film.paused ? 'Play' : 'Pause';
film.onclick = $('#pp').onclick = toggle;
$('#mute').onclick = () => { film.muted = !film.muted; $('#mute').textContent = film.muted ? 'Unmute' : 'Mute'; };
$('#full').onclick = () => { if (document.fullscreenElement) document.exitFullscreen(); else if (dlg.requestFullscreen) dlg.requestFullscreen(); else film.webkitEnterFullscreen?.(); };
$('#close').onclick = () => dlg.close();
dlg.onclose = () => { film.pause(); document.body.classList.remove('locked'); play(); back?.focus({ preventScroll: true }); };
const at = e => { const r = track.getBoundingClientRect(); seek(Math.min(63.95, Math.max(0, (e.clientX - r.left) / r.width * 64))); };
track.onpointerdown = e => { track.setPointerCapture(e.pointerId); at(e); };
track.onpointermove = e => { if (track.hasPointerCapture(e.pointerId)) at(e); };
dlg.addEventListener('keydown', e => {
  const onButton = e.target.tagName === 'BUTTON';
  if (e.key === 'ArrowRight') seek(film.currentTime + 2); else if (e.key === 'ArrowLeft') seek(film.currentTime - 2);
  else if (e.key === ' ' && !onButton) toggle(); else return;
  e.preventDefault();
});

const cmp = $('#compare'); cmp.querySelector('input').oninput = e => cmp.style.setProperty('--x', e.target.value + '%');
draw();
