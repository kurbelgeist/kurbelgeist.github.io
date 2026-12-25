{
const $ = id => document.getElementById(id), still = matchMedia('(prefers-reduced-motion:reduce)').matches;

// the winding paths: arcs on a grid, shaded like tubes and dithered; the crank makes them flow
const cv = $('paths'), cx = cv.getContext('2d'), P = 4, T = 56, Wd = 7;
const B = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5].map(v => (v + .5) / 16);
let w, h, R, L, im, phase = 0;
const flip = (i, j) => { const s = Math.sin(i * 127.1 + j * 311.7) * 43758.5; return ((i + j) & 1) ^ (s - Math.floor(s) < .34 ? 1 : 0) };
function size() {
  w = Math.ceil(cv.clientWidth / P); h = Math.ceil(cv.clientHeight / P);
  if (!w || !h) return;
  cv.width = w; cv.height = h; im = cx.createImageData(w, h); R = new Float32Array(w * h); L = new Float32Array(w * h);
  for (let y = 0, k = 0; y < h; y++) for (let x = 0; x < w; x++, k++) {
    const i = Math.floor(x / T), j = Math.floor(y / T), f = flip(i, j), u = x % T + .5, v = y % T + .5, a = f ? T - u : u;
    const r1 = Math.hypot(a, v), r2 = Math.hypot(T - a, T - v), one = r1 <= r2, r = one ? r1 : r2, s = f ? -1 : 1;
    R[k] = r / Wd; L[k] = -(.5 * (one ? a : a - T) * s + .62 * (one ? v : v - T)) / Math.max(r, .01);
  }
  draw();
}
function draw() {
  const d = new Uint32Array(im.data.buffer);
  for (let y = 0, k = 0; y < h; y++) for (let x = 0; x < w; x++, k++) {
    const q = R[k] - phase, c = (q - 2 * Math.floor(q / 2) - 1) / .74;
    let on = false;
    if (c > -1 && c < 1) on = .42 + 1.05 * (c * L[k] + .62 * Math.sqrt(1 - c * c)) > B[(y & 3) * 4 + (x & 3)];
    d[k] = on ? 0xffffffff : 0xff000000;
  }
  cx.putImageData(im, 0, 0);
}
const ro = new ResizeObserver(size); ro.observe(cv);

// the crank: a quarter turn is one game
const crank = $('crank'), arm = $('arm'), video = $('screen'), STEP = 90;
let ang = -40, at = 0, last = null, queued = false;
function show(n) {
  at = (n + GAMES.length) % GAMES.length;
  const [slug, name, job] = GAMES[at];
  video.poster = `clip/${slug}.png`; video.src = `clip/${slug}.mp4`;
  if (!still) video.play().catch(() => {});
  $('name').textContent = name; $('name').href = `games/${slug}.html`; $('job').textContent = job;
  crank.setAttribute('aria-valuenow', at + 1); crank.setAttribute('aria-valuetext', name);
}
function turn(by) {
  const a = Math.floor((ang + 40) / STEP); ang += by; phase += by / 60;
  const b = Math.floor((ang + 40) / STEP);
  if (b !== a) { show(at + b - a); $('hint').style.visibility = 'hidden' }
  if (!queued) { queued = true; requestAnimationFrame(() => { queued = false; arm.style.transform = `rotate(${ang}deg)`; if (im) draw() }) }
}
const angle = e => { const r = crank.getBoundingClientRect(); return Math.atan2(e.clientY - r.top - r.height / 2, e.clientX - r.left - r.width / 2) * 180 / Math.PI };
// a press that does not travel is a tap: one game on. Past 6 px it is a drag and the arm follows
let from = null, dragged = false;
crank.onpointerdown = e => { crank.setPointerCapture(e.pointerId); last = angle(e); from = [e.clientX, e.clientY]; dragged = false };
crank.onpointermove = e => {
  if (last === null) return;
  const a = angle(e);
  if (!dragged) { if (Math.hypot(e.clientX - from[0], e.clientY - from[1]) < 6) return; dragged = true; last = a; return }
  let d = a - last; d -= 360 * Math.round(d / 360); last = a; turn(d);
};
crank.onpointerup = () => { if (last !== null && !dragged) spin(1); last = null };
crank.onpointercancel = () => { last = null };
function spin(dir) { if (still) return turn(STEP * dir); let n = 0; const go = () => { turn(STEP / 10 * dir); if (++n < 10) requestAnimationFrame(go) }; go() }
crank.onkeydown = e => { const d = { ArrowRight: 1, ArrowUp: 1, ArrowLeft: -1, ArrowDown: -1 }[e.key]; if (d) { e.preventDefault(); spin(d) } };
arm.style.transform = `rotate(${ang}deg)`; show(0);

}
