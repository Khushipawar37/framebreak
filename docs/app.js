const ROOMS = CLIPS.slice(0, 8), REST = CLIPS.slice(8);
const FACTS = [[CLIPS.reduce((n, c) => n + (c.sec || 8) * 30, 0).toLocaleString('en'), 'frames, all made at 1920 × 1080'], ['34,000', 'strands of fur, combed again on every frame'], [String(CLIPS.length), 'soundtracks, every note and knock synthesised'], ['0', 'stock clips, sampled sounds or 3D models from elsewhere. The only borrowed pictures are the maps of the Earth']];
const $ = s => document.querySelector(s), N = ROOMS.length;
const tour = $('#tour'), ball = $('#ball'), intro = $('#intro'), dots = $('#dots');
tour.style.setProperty('--n', N);

$('#rooms').innerHTML = ROOMS.map(({ id, name, text, bg, ink, x, sec }, i) => `<article class="room${sec ? ' whole' : ''}" id="room-${id}" style="--c:${bg};--t:${ink};--x:${x}%"><div class="pic" data-still="media/${id}.jpg"><video muted loop playsinline preload="none" data-src="media/tour/${id}.mp4" aria-hidden="true"></video></div><div class="cap"><h2>${name}</h2><p>${text}</p><button class="btn" data-play="${i}" aria-label="Watch ${name} with sound">Watch<span> with sound</span></button></div></article>`).join('');
dots.innerHTML = ROOMS.map(({ name: n }) => `<button aria-label="Go to ${n}" title="${n}"></button>`).join('');
$('#facts').innerHTML = FACTS.map(([a, b]) => `<li><b>${a}</b><span>${b}</span></li>`).join('');
const rooms = [...document.querySelectorAll('.room')], vids = rooms.map(r => r.querySelector('video')), btns = [...dots.children];

// five cards from the gallery, held like a hand
$('#fan').innerHTML = REST.slice(0, 5).map((c, i, a) => `<span style="--c:${c.bg};--t:${c.ink};--x:${c.x}%;--k:${i - (a.length - 1) / 2}"><img src="media/small/${c.id}.jpg" alt="" loading="lazy"><b>${c.name}</b></span>`).join('');
$('#more p').textContent = `${REST.length} more, eight seconds each, some just for the joy of it. Turn one over and it plays.`;
if (!REST.length) $('#more').remove();

/* Scroll. The page opens inside the ball; between films a ball in the next one's colour swallows the screen and lets go again. */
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
  ball.style.background = y < .55 ? '' : ROOMS[u > .5 ? Math.min(N - 1, i + 1) : i].bg;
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
function load(i) {
  const v = vids[i]; if (!v || v.src) return;
  v.parentNode.style.backgroundImage = `url(${v.parentNode.dataset.still})`;
  v.ontimeupdate = () => { if (v.currentTime > .25) { v.classList.add('moving'); v.ontimeupdate = null; } };   // the still stays up until there is something moving to show
  v.src = v.dataset.src; v.preload = 'auto';
}
let near = true;
function play() { vids.forEach((v, j) => { if (j === shown && near && !calm && !dlg.open) { v.play().catch(() => {}); } else v.pause(); }); }
addEventListener('scroll', () => { tick ||= requestAnimationFrame(draw); }, { passive: true });
addEventListener('resize', draw);
new IntersectionObserver(([e]) => { near = e.isIntersecting; play(); }).observe(tour);
btns.forEach((b, i) => b.onclick = () => scrollTo({ top: (i + .75) * step(), behavior: 'instant' }));

addEventListener('player', () => play());
document.addEventListener('click', e => {
  const b = e.target.closest('[data-play]'), f = e.target.closest('[data-film]');
  if (b) openPlayer(ROOMS, +b.dataset.play, b.closest('.room').querySelector('.pic')); else if (f) openPlayer([FILM], 0);
});

const cmp = $('#compare'); cmp.querySelector('input').oninput = e => cmp.style.setProperty('--x', e.target.value + '%');
draw();
