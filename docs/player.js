/* One player for the whole site: openPlayer(list, index, element it grows out of). */
const FILM = { id: 'framebreak', name: 'One ball, eight rooms', text: 'The long one: a red ball falls through eight rooms in sixty-four seconds.', bg: '#e3221a', ink: '#fff4e6', x: 50, poster: 'media/fuzz.jpg' };
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
document.body.insertAdjacentHTML('beforeend', `<dialog id="player" aria-labelledby="p-name">
  <div id="screen"><video playsinline loop preload="none"></video></div>
  <div id="track" role="slider" tabindex="0" aria-label="Position in the clip" aria-valuemin="0" aria-valuemax="8" aria-valuenow="0"><i></i></div>
  <div id="bar"><div id="what"><h2 id="p-name"></h2><p></p></div>
    <div id="keys"><button id="prev">Previous</button><button id="pp">Pause</button><button id="next">Next</button><button id="mute">Mute</button><button id="full">Full screen</button><button id="close">Close</button></div></div>
</dialog>`);
const dlg = document.querySelector('#player'), P = s => dlg.querySelector(s), film = P('video'), track = P('#track');
let list = [], cur = 0, back = null;
function show(i) {
  cur = (i + list.length) % list.length; const c = list[cur];
  dlg.style.setProperty('--c', c.bg); dlg.style.setProperty('--t', c.ink);
  P('#p-name').textContent = c.name; P('#what p').textContent = c.text;
  film.poster = c.poster || `media/${c.id}.jpg`; film.src = `media/${c.id}.mp4`; film.play().catch(() => {});
  P('#prev').hidden = P('#next').hidden = list.length < 2;
}
function openPlayer(clips, i, from) {
  list = clips; back = document.activeElement; dlg.showModal(); document.body.classList.add('locked'); show(i); P('#pp').focus({ preventScroll: true }); follow();
  if (from && !calm) {
    const a = from.getBoundingClientRect(), b = P('#screen').getBoundingClientRect(), k = Math.max(a.width / b.width, a.height / b.height);
    P('#screen').animate([{ transform: `translate(${a.x + a.width / 2 - b.x - b.width / 2}px,${a.y + a.height / 2 - b.y - b.height / 2}px) scale(${k})` }, { transform: 'none' }], { duration: 520, easing: 'cubic-bezier(.2,.9,.2,1)' });
  }
  dispatchEvent(new Event('player'));
}
function follow() {
  if (!dlg.open) return;
  const d = film.duration || 8, t = film.currentTime; track.style.setProperty('--p', t / d);
  track.setAttribute('aria-valuemax', Math.round(d)); track.setAttribute('aria-valuenow', Math.round(t)); track.setAttribute('aria-valuetext', `${Math.round(t)} of ${Math.round(d)} seconds`);
  requestAnimationFrame(follow);
}
const toggle = () => film.paused ? film.play() : film.pause(), seek = t => { const d = film.duration; if (d) film.currentTime = (t + d) % d; };
film.onplay = film.onpause = () => P('#pp').textContent = film.paused ? 'Play' : 'Pause';
film.onclick = P('#pp').onclick = toggle;
P('#prev').onclick = () => show(cur - 1); P('#next').onclick = () => show(cur + 1);
P('#mute').onclick = () => { film.muted = !film.muted; P('#mute').textContent = film.muted ? 'Unmute' : 'Mute'; };
P('#full').onclick = () => { if (document.fullscreenElement) document.exitFullscreen(); else if (film.requestFullscreen) film.requestFullscreen(); else film.webkitEnterFullscreen?.(); };
P('#close').onclick = () => dlg.close();
dlg.onclose = () => { film.pause(); document.body.classList.remove('locked'); back?.focus({ preventScroll: true }); dispatchEvent(new Event('player')); };
const at = e => { const r = track.getBoundingClientRect(); seek(Math.min(.995, Math.max(0, (e.clientX - r.left) / r.width)) * film.duration); };
track.onpointerdown = e => { track.setPointerCapture(e.pointerId); at(e); };
track.onpointermove = e => { if (track.hasPointerCapture(e.pointerId)) at(e); };
dlg.addEventListener('keydown', e => {
  const s = e.target === track ? 1 : 0;
  if (e.key === 'ArrowRight') s ? seek(film.currentTime + 1) : show(cur + 1); else if (e.key === 'ArrowLeft') s ? seek(film.currentTime - 1) : show(cur - 1);
  else if (e.key === ' ' && e.target.tagName !== 'BUTTON') toggle(); else return;
  e.preventDefault();
});
