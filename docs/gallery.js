const deck = document.querySelector('#deck'), pile = document.querySelector('#shuffle'), touch = matchMedia('(hover: none)').matches;
let order = CLIPS.slice(8);
deck.innerHTML = order.map(c => `<li data-id="${c.id}" style="--c:${c.bg};--t:${c.ink};--x:${c.x}%"><button class="card" aria-label="Play ${c.name}"><span class="pic"><img src="media/small/${c.id}.jpg" alt="" width="800" height="450" loading="lazy"><video muted loop playsinline preload="none" data-src="media/small/${c.id}.mp4" aria-hidden="true" tabindex="-1"></video></span><b>${c.name}</b><span class="say">${c.text}</span></button></li>`).join('');
const cards = new Map([...deck.children].map(li => [li.dataset.id, li]));

/* Every fifth place on the wall is a wide one, which fills two, three and four columns without holes. */
function lay() {
  const n = order.length, spare = (4 - (n + Math.ceil(n / 5)) % 4) % 4;   // a few extra wide ones when the count would leave a gap
  order.forEach((c, i) => { const li = cards.get(c.id); li.classList.toggle('wide', i % 5 === 0 || (i % 5 === 3 && i < spare * 5)); li.style.setProperty('--r', ((i * 137) % 7 - 3) * .45 + 'deg'); deck.append(li); });
}
/* Cards fly from where they were (or from the pile) to their place. */
function deal(from, gap = 38) {
  if (calm) return;
  let n = 0;
  for (const c of order) {
    const li = cards.get(c.id), b = li.getBoundingClientRect(), a = from(c.id, b);
    if (b.top > innerHeight * 1.6 && a.y > innerHeight * 1.6) continue;
    li.animate([{ transform: `translate(${a.x - b.x}px,${a.y - b.y}px) rotate(${(n % 2 ? 1 : -1) * (14 + n * 3)}deg) scale(${a.s || 1})`, zIndex: 50 - n }, { transform: 'none', zIndex: 50 - n }], { duration: 720, delay: n++ * gap, easing: 'cubic-bezier(.16,1,.3,1)', fill: 'backwards' });
  }
}
const fromPile = (id, b) => { const p = pile.getBoundingClientRect(); return { x: p.x + p.width / 2 - b.width / 2, y: p.y + p.height / 2 - b.height / 2, s: .12 }; };
pile.onclick = () => {
  const old = new Map(order.map(c => [c.id, cards.get(c.id).getBoundingClientRect()]));
  for (let i = order.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [order[i], order[j]] = [order[j], order[i]]; }
  lay(); deal(id => old.get(id), 18);
};
lay(); deal(fromPile);

/* Under the pointer a card tilts, plays, and lends its colours to the whole wall. */
const roll = li => { const v = li.querySelector('video'); v.src ||= v.dataset.src; li.classList.add('on'); v.play().catch(() => {}); };
const halt = li => { li.classList.remove('on'); li.querySelector('video').pause(); };
let wait = 0;
for (const c of order) {
  const li = cards.get(c.id), card = li.firstElementChild;
  card.onclick = () => { halt(li); openPlayer(order, order.indexOf(c), li.querySelector('.pic')); };
  if (touch || calm) continue;
  const enter = () => { roll(li); clearTimeout(wait); wait = setTimeout(() => { document.body.style.setProperty('--wall', c.bg); document.body.style.setProperty('--on', c.ink); }, 140); };
  const leave = () => { halt(li); card.style.transform = ''; clearTimeout(wait); wait = setTimeout(() => { document.body.style.removeProperty('--wall'); document.body.style.removeProperty('--on'); }, 180); };
  li.onpointerenter = enter; li.onpointerleave = leave; card.onfocus = () => { if (card.matches(':focus-visible')) enter(); }; card.onblur = leave;
  li.onpointermove = e => { const r = li.getBoundingClientRect(), x = (e.clientX - r.x) / r.width - .5, y = (e.clientY - r.y) / r.height - .5; card.style.transform = `perspective(900px) rotateY(${x * 13}deg) rotateX(${-y * 13}deg) scale(1.045)`; };
}
if (touch && !calm) {
  const eye = new IntersectionObserver(es => es.forEach(e => e.isIntersecting && !dlg.open ? roll(e.target) : halt(e.target)), { threshold: .75 });
  cards.forEach(li => eye.observe(li));
}
const long = document.querySelector('#long'); long.onclick = () => openPlayer([FILM], 0, long.querySelector('img'));
