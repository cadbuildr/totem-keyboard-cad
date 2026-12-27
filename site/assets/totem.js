// Lifts the keyboard apart along its screws and swaps connection, bottom and cables.
// Units: cm. The circuit board and all that is soldered to it stay in place, so every cable keeps both ends.
const L = window.landmark, calm = matchMedia('(prefers-reduced-motion: reduce)'), $ = id => document.getElementById(id);
const LIFT = { cap: 11, switch: 9, screwtop: 6.9, top: 4.4, standoff: 2.4, socket: -1.6, flat: -3.4, tent: -3.4, foot: -5.6, tentfoot: -7.9, riser: -5.8, screwlow: -7.5 };
const lift = Object.fromEntries(Object.keys(L?.layers ?? {}).map(k => [k, LIFT[k.split('_')[0]] ?? 0]));
const NEAR = 3.4, AT = { x: 0, y: -1.8, off: 0 };
const pick = { conn: 'ble', bottom: 'flat', halves: 'both', cables: true, caps: true, tops: true };
const now = { apart: 0, rise: 0, near: 0 }; let from = { ...now }, to = { ...now }, t0 = 0, running = false, n = 0, free = false;

function apply() {
  const tent = free && pick.bottom === 'tent'; // the risers need room above the long screws
  for (const [k, l] of Object.entries(L.layers)) if (l.group) { l.group.position.z = (tent && k.startsWith('screwlow') ? -10.2 : lift[k]) * now.apart + now.rise; l.group.position.x = k.endsWith('_l') ? now.near : k.endsWith('_r') ? -now.near : 0; l.lo = -20; l.hi = 20; }
  const s = L.layers.board_l; if (s.cutGoal >= 1e5) s.cutGoal = s.planes[1].constant = 1e5 + (n++ % 1000); // fresh shadows
  L.wake();
}
const ease = t => t < .5 ? 4 * t ** 3 : 1 - (2 - 2 * t) ** 3 / 2;
function frame(t) {
  running = false; const k = calm.matches ? 1 : Math.max(0, Math.min((t - t0) / 1400, 1)), e = ease(k);
  for (const x in now) now[x] = from[x] + (to[x] - from[x]) * e; apply(); if (k < 1) run();
}
const run = () => { if (!running) { running = true; requestAnimationFrame(frame); } };
function aim(goal) { from = { ...now }; to = { ...to, ...goal }; t0 = performance.now(); run(); }

function wanted() {
  const { conn: c, bottom: b } = pick, out = [], one = pick.halves === 'left';
  for (const s of one ? ['l'] : ['l', 'r']) {
    out.push(...['board', 'reset', 'switch', 'socket', 'screwlow'].map(k => `${k}_${s}`), `mcu_${c}_${s}`, `${b}_${c}_${s}`, c === 'ble' ? `power_${s}` : `jack_${s}`);
    out.push(...(b === 'flat' ? [`foot_${s}`] : [`tentfoot_${s}`, `riser_${s}`]));
    if (pick.tops) out.push(`top_${c}_${s}`, `standoff_${s}`, `screwtop_${s}`);
    if (pick.caps) out.push(`cap_${s}`);
    if (pick.cables && c === 'ble') out.push(`wires_${s}`);
  }
  if (pick.cables && c === 'usb') out.push('usb_l', ...(one ? [] : ['trrs']));
  return new Set(out);
}
function show() {
  const want = wanted(), wide = innerWidth > 860, one = pick.halves === 'left', open = to.apart === 1, tent = pick.bottom === 'tent';
  // a hidden checkbox per layer lets the engine load the model
  for (const k of want) if (L.layers[k].state === 'idle') { const b = document.querySelector(`[data-layer="${k}"]`); b.checked = true; b.dispatchEvent(new Event('change')); }
  for (const l of Object.values(L.layers)) l.goal = want.has(l.name) ? 1 : 0;
  for (const k of ['conn', 'bottom', 'halves']) document.querySelectorAll(`[data-${k}]`).forEach(b => b.setAttribute('aria-pressed', String(b.dataset[k] === pick[k])));
  $('apart').textContent = open ? 'Put together' : 'Take apart'; $('apart').setAttribute('aria-pressed', String(open));
  $('info').textContent = pick.conn === 'usb' ? 'A TRRS cable joins the halves. USB-C goes to the computer.' : open ? 'Two wires in each half, from the battery to the board. Turn it to see them.' : 'A battery in each half. Take it apart to see its wires.';
  const usb = pick.conn === 'usb'; Object.assign(AT, { x: one ? (usb ? -11.8 : -8.4) : 0, y: usb && !one ? .4 : -1.8, off: wide ? (one ? 4 : usb ? 9 : 7.5) : 0 });
  Object.assign(L.goal, { z: open ? (tent ? .7 : 1.95) : .4, span: open ? (tent ? 31 : 27) : one ? 17 : 24, el: open ? 7 : 36, ground: open ? 0 : .2 }); place();
  // the view is as wide as what it shows
  const v = views.at(-1); if (v) v.wide = one ? (wide ? 26 : 17) : usb ? (wide ? 62 : 42) : wide ? 52 : 32;
  L.wake();
}
// on a wide screen the keyboard stands to the right of the panel, from every side
let turned = null;
function place() { const a = (L.goal.az + L.user.az) * Math.PI / 180; turned = L.user.az; L.goal.x = AT.x - AT.off * Math.cos(a); L.goal.y = AT.y - AT.off * Math.sin(a); }
function follow() { if (free && L.user.az !== turned) { place(); L.cur.x = L.goal.x; L.cur.y = L.goal.y; L.wake(); } requestAnimationFrame(follow); }
const views = [];
if (L) {
  addEventListener('chapter', e => {
    const v = e.detail.view; free = !!v.free; if (free) { views[0] = v; Object.assign(pick, { conn: 'ble', bottom: 'flat', halves: 'both', cables: true, caps: true, tops: true }); for (const k of ['cables', 'caps', 'tops']) $(k).checked = true; }
    aim({ apart: v.apart ?? 0, rise: 0, near: v.near ?? 0 }); if (free) show();
  });
  for (const k of ['conn', 'bottom', 'halves']) document.querySelectorAll(`[data-${k}]`).forEach(b => b.addEventListener('click', () => { pick[k] = b.dataset[k]; aim({ rise: pick.bottom === 'tent' ? .45 : 0, near: pick.conn === 'usb' ? 0 : NEAR }); show(); }));
  for (const k of ['cables', 'caps', 'tops']) $(k).addEventListener('change', () => { pick[k] = $(k).checked; show(); });
  $('apart').addEventListener('click', () => { const open = !to.apart; pick.halves = open ? 'left' : 'both'; aim({ apart: open ? 1 : 0 }); show(); });
  let seen = 0, tries = 0, again = 0; const all = Object.values(L.layers);
  setInterval(() => {
    const ready = all.filter(l => l.group).length; if (ready !== seen) { seen = ready; apply(); }
    const lost = all.filter(l => l.state === 'failed'); if (!lost.length || tries >= 4 || performance.now() < again) return;
    tries++; again = performance.now() + 700 * tries; for (const l of lost) l.state = 'idle';
    if (free) show(); else L.enter(Math.max([...document.querySelectorAll('[data-view]')].findIndex(x => x.classList.contains('on')), 0));
  }, 60);
  const v = JSON.parse((document.querySelector('[data-view].on') ?? document.querySelector('[data-view]')).dataset.view);
  now.apart = from.apart = to.apart = v.apart ?? 0; now.near = from.near = to.near = v.near ?? 0; free = !!v.free; if (free) { views[0] = v; show(); } apply();
  follow(); addEventListener('resize', () => { if (free) show(); });
  window.totem = { now, pick, show, aim, apply };
}
