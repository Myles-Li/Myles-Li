/*
 * Browser exhibit adapted from Attention Visibility, v1.0.0, visibility.py
 * https://github.com/Myles-AI-Research/attention-visibility/blob/v1.0.0/visibility.py
 * MIT License
 *
 * Copyright (c) 2026 Attention Visibility contributors
 *
 * Permission is hereby granted, free of charge, to any person obtaining a copy
 * of this software and associated documentation files (the "Software"), to deal
 * in the Software without restriction, including without limitation the rights
 * to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
 * copies of the Software, and to permit persons to whom the Software is
 * furnished to do so, subject to the following conditions:
 *
 * The above copyright notice and this permission notice shall be included in all
 * copies or substantial portions of the Software.
 *
 * THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
 * IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
 * FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
 * AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
 * LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
 * OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
 * SOFTWARE.
 */

// Fixed exhibit: Probe(64, detect_two=True), intended keys [0, 64).
const N = 64, D = 5;
const steps = [[0, 1], [1, -1], [-1, 0], [1, 1], [0, -1], [-1, 1], [1, 0], [-1, -1], [0, 0]];
const difference = (a, b) => a.map((v, i) => v - b[i]);
const capacity = d => (3 ** d - 1) / 2;

// The first two coordinates trace a nine-step loop. The remaining three
// follow the folded ternary walk. Adjacent prefix differences are the values.
function prefix(i) {
  const r = i % 9, p = [0, 0];
  for (let j = 0; j < r; j++) {
    p[0] += steps[j][0];
    p[1] += steps[j][1];
  }
  let t = Math.floor(i / 9) + r % 2;
  for (let d = D - 2; d > 0; d--) {
    t = Math.min(t, capacity(d));
    const k = t % 3;
    p.push(Number(k !== 0));
    t = Math.floor(t / 3) + Number(k === 1);
  }
  return p;
}

const value = i => difference(prefix(i + 1), prefix(i));
const table = Array.from({ length: N }, (_, i) => value(i));

// Only this simulated zero-score attention operator sees the hidden set.
function observe(hidden) {
  const total = Array(D).fill(0);
  let count = 0;
  table.forEach((row, i) => {
    if (hidden.has(i)) return;
    count++;
    row.forEach((v, j) => { total[j] += v; });
  });
  return total.map(x => x / count);
}

// Invert a *positive* value signature. Terminal steps with a zero tail
// would occur at key 117 or later, beyond this exhibit's universe.
function invert(signature) {
  if (signature.some(x => Math.abs(x) > 1)) return null;
  let k = D - 1;
  while (k >= 2 && signature[k] === 0) k--;
  if (k < 2) return null;
  let sign = signature[k], t = 3 * capacity(D - k - 1);
  for (let j = k - 1; j >= 2; j--) {
    const x = signature[j];
    t = 3 * t + (x === 0 ? 1 : x === sign ? 0 : 2);
    if (!x) sign *= -1;
  }
  const r = steps.findIndex(([x, y], j) =>
    (-1) ** j === sign && x === signature[0] && y === signature[1]);
  return r < 0 || 9 * t + r >= N ? null : 9 * t + r;
}

// No actual row length, mask, or selected key crosses this boundary.
// Only clean and missing are possible single-edit explanations of [0, N).
// Binary64 arithmetic here is specialized to noiseless simulated means.
function decode(y) {
  const sum = difference(prefix(N), prefix(0));
  const fits = (count, total) =>
    y.every((v, j) => Math.abs(v - total[j] / count) < 1 / (4 * N));
  const clean = fits(N, sum);
  const signature = sum.map((x, j) => x - Math.round((N - 1) * y[j]));
  const key = invert(signature);
  const missing = key !== null && fits(N - 1, difference(sum, value(key)));
  if (clean === missing) return { status: 'reject' };
  return clean ? { status: 'clean' } : { status: 'missing', key };
}

const tau = Math.PI * 2;
const mono = 'ui-monospace, SFMono-Regular, Consolas, monospace';
const sans = 'system-ui, "Microsoft YaHei", sans-serif';
const gold = '#ffda93', ice = '#b7dfff';
const keyLabel = i => '#' + String(i).padStart(2, '0');

function layout(w, h) {
  const small = w < 420 || h < 345;
  const top = small ? 25 : 30, bottom = small ? 51 : 60;
  const cx = w / 2, cy = (h - bottom + top) / 2;
  const b = (h - top - bottom) * 0.422;
  const a = Math.min(w * 0.424, b * 1.72);
  const tilt = -0.21, c = Math.cos(tilt), s = Math.sin(tilt);
  const unit = Math.min(1.18, Math.max(0.8, Math.min(a / 190, b / 128)));
  function point(radius, angle) {
    const x = a * radius * Math.cos(angle), y = b * radius * Math.sin(angle);
    return [cx + x * c - y * s, cy + x * s + y * c];
  }
  const rings = [[12, 0.44, -0.5], [22, 0.72, -1.04], [30, 1, -1.38]];
  const stars = [];
  for (const [count, radius, offset] of rings) {
    for (let i = 0; i < count; i++) stars.push(point(radius, offset + tau * i / count));
  }
  return { w, h, small, cx, cy, a, b, tilt, unit, point, rings, stars };
}

export function mount({ canvas, controls, readout, zh, redraw, state = '' }) {
  const t = (en, cn) => zh ? cn : en;
  const hidden = new Set();
  let selected = 17, hover = -1, geom, means, result;
  if (/^\d{1,2}(\.\d{1,2}){0,2}$/.test(state)) {
    const [index, ...missing] = state.split('.').map(Number);
    if (index < N && missing.every(n => n < N)) {
      selected = index;
      for (const i of missing) hidden.add(i);
    }
  }
  function element(tag, text, className) {
    const el = document.createElement(tag);
    if (text) el.textContent = text;
    if (className) el.className = className;
    return el;
  }

  const label = element('div');
  const pair = element('span', '', 'pair');
  const index = element('output');
  pair.append(element('span', t('Key position', '位置编号')), index);
  const slider = element('input');
  slider.type = 'range';
  slider.min = '0';
  slider.max = String(N - 1);
  slider.step = '1';
  slider.setAttribute('aria-label', t('Key position', '位置编号'));
  label.append(pair, slider);
  const row = element('div', '', 'row');
  const toggle = element('button'), reset = element('button', t('Reset', '重置'));
  toggle.type = reset.type = 'button';
  row.append(toggle, reset);
  const note = element('small', t(
    'This simulation sets all attention scores to zero, so visible keys have equal weight. The decoder gets five means, with no mask or count.',
    '这里模拟的是零分注意力，每个可见位置权重相同。解码器只收到五个均值，看不到遮罩和实际数量。'));
  controls.replaceChildren(label, row, note);

  function syncSelection() {
    index.value = keyLabel(selected);
    slider.value = String(selected);
    toggle.textContent = (hidden.has(selected) ? t('Restore ', '还原 ') :
      hidden.size === 2 ? t('New trial ', '新一轮 ') : t('Hide ', '隐藏 ')) + keyLabel(selected);
  }
  function measure() {
    means = observe(hidden);
    result = decode(means);
    const [headline, detail] = result.status === 'clean' ? [
      t('All 64 stars visible', '64 颗星全部可见'),
      t('Each star carries five numbers. The five averages below the orbits describe the entire sky.', '每颗星都带着五个数。沿着每一列求平均，就得到星轨下方的五个数。')
    ] : result.status === 'missing' ? [
      t('Missing key ', '漏看了位置 ') + keyLabel(result.key),
      t('Subtract 63 × each mean from its original sum to recover this key’s five numbers. Try hiding one more star.', '从原来的五个总和中分别减去对应均值的 63 倍，正好得到这颗星的五个数。再藏一颗试试。')
    ] : [
      t('No single match', '无法用单个缺口解释'),
      t('This probe detects two gaps but cannot locate both. Tap an empty circle to restore a star, or a lit star to start over.', '这组探针能检出两处缺失，但不能确定各自的位置。点空圈还原，或点任意亮星重新开始。')
    ];
    readout.replaceChildren(element('strong', headline), element('small', detail));
    syncSelection();
  }
  function change(key) {
    selected = key;
    if (hidden.has(key)) hidden.delete(key);
    else {
      if (hidden.size === 2) hidden.clear();
      hidden.add(key);
    }
    measure();
    redraw();
  }
  function hit(event) {
    if (!geom) return -1;
    const box = canvas.getBoundingClientRect();
    const x = (event.clientX - box.left) * geom.w / box.width;
    const y = (event.clientY - box.top) * geom.h / box.height;
    let nearest = -1, distance = Math.max(15, 18 * geom.unit);
    geom.stars.forEach(([sx, sy], i) => {
      const d = Math.hypot(sx - x, sy - y);
      if (d < distance) { nearest = i; distance = d; }
    });
    return nearest;
  }
  function click(event) {
    const key = hit(event);
    if (key >= 0) change(key);
  }
  function pointAt(event) {
    const key = event.type === 'pointerleave' || event.pointerType === 'touch' ? -1 : hit(event);
    if (hover !== key) { hover = key; redraw(); }
  }
  function select() { selected = Number(slider.value); hover = -1; syncSelection(); redraw(); }
  function apply() { change(selected); }
  function clear() { selected = 17; hover = -1; hidden.clear(); measure(); redraw(); }
  canvas.addEventListener('click', click);
  canvas.addEventListener('pointermove', pointAt);
  canvas.addEventListener('pointerleave', pointAt);
  slider.addEventListener('input', select);
  toggle.addEventListener('click', apply);
  reset.addEventListener('click', clear);
  measure();

  function draw(ctx, w, h) {
    if (w <= 0 || h <= 0) return;
    geom = layout(w, h);
    const { small, cx, cy, a, b, tilt, unit: u, point, rings, stars } = geom;
    const focus = hover >= 0 ? hover : selected;
    ctx.save();
    ctx.textBaseline = 'middle';
    function text(str, x, y, color, size, face = mono, align = 'center') {
      ctx.font = '500 ' + size + 'px ' + face;
      ctx.fillStyle = color;
      ctx.textAlign = align;
      ctx.fillText(str, x, y);
    }
    function dot(x, y, r, color) {
      ctx.beginPath(); ctx.arc(x, y, r, 0, tau);
      ctx.fillStyle = color; ctx.fill();
    }
    function glow(x, y, r, color) {
      const g = ctx.createRadialGradient(x, y, 0, x, y, r);
      g.addColorStop(0, color); g.addColorStop(1, 'transparent');
      dot(x, y, r, g);
    }
    function line([x1, y1], [x2, y2], color, width = 1) {
      ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2, y2);
      ctx.strokeStyle = color; ctx.lineWidth = width; ctx.stroke();
    }
    function orbit(r, color, width = 1, start = 0, end = tau) {
      ctx.beginPath(); ctx.ellipse(cx, cy, a * r, b * r, tilt, start, end);
      ctx.strokeStyle = color; ctx.lineWidth = width; ctx.stroke();
    }
    function circle(x, y, r, color, width = 1, start = 0, end = tau) {
      ctx.beginPath(); ctx.arc(x, y, r, start, end);
      ctx.strokeStyle = color; ctx.lineWidth = width; ctx.stroke();
    }

    // Fixed background positions keep the sky still across interactions.
    glow(cx, cy, a * 1.2, '#103e7299');
    for (let i = 1; i <= 155; i++) {
      const x = (i * 0.618034 % 1) * w, y = ((i * i * 0.414214) % 1) * h;
      dot(x, y, i % 4 ? 0.52 : 0.93, i % 3 ? '#a6d2ff47' : '#ffdc933d');
    }
    orbit(1.07, '#669dd62d');
    for (let i = 0; i < 120; i++) {
      line(point(1.07, tau * i / 120), point(i % 5 ? 1.086 : 1.115, tau * i / 120),
        i % 5 ? '#78b6f94f' : '#ecce8d9c');
    }
    rings.forEach(([, r, phase]) => {
      orbit(r, '#6eb6ff50');
      orbit(r, '#3d93ff1c', 5 * u);
      orbit(r, '#a3daff7a', 1.2, phase, phase + 1.35);
      orbit(r, '#e9cc8f73', 1, phase + Math.PI, phase + Math.PI + 0.8);
    });
    if (result.status === 'missing') {
      const [x, y] = stars[result.key];
      const beam = ctx.createLinearGradient(cx, cy, x, y);
      beam.addColorStop(0, '#fbc87533'); beam.addColorStop(1, gold);
      line([cx, cy], [x, y], beam, 1.4);
    }

    // The central instrument displays only the decoder's conclusion.
    const r = Math.min(a, b) * 0.297;
    glow(cx, cy, 1.75 * r, '#408adebb');
    glow(cx - r * 0.64, cy + r * 0.64, 0.85 * r, '#ffbd69ac');
    dot(cx, cy, r, '#071426');
    glow(cx, cy - r * 0.36, r * 0.94, '#21507c73');
    circle(cx, cy, r, '#9bdcffaa', 1.15);
    circle(cx, cy, r, gold, 1.8, 1.48, 2.94);
    circle(cx, cy, r * 1.12, '#acd2ff4f', 0.9, 3.29, 5.92);
    dot(cx + r * Math.cos(2.4), cy + r * Math.sin(2.4), 1.8 * u, '#fff6d0');
    const found = result.status === 'missing', clean = result.status === 'clean';
    text(found ? keyLabel(result.key) : clean ? '64' : '?', cx, cy - 0.16 * r,
      clean ? '#eef7ff' : gold, Math.round(r * (found ? 0.62 : 0.81)));
    text(found ? t('missing', '漏看') : clean ? t('visible', '可见') : t('reject', '拒判'),
      cx, cy + 0.42 * r, ice, Math.max(9, Math.round(r * 0.29)), sans);

    stars.forEach(([x, y], i) => {
      const chosen = focus === i, absent = hidden.has(i);
      const warm = chosen || i % 7 === 3;
      if (absent) {
        dot(x, y, 6.5 * u, '#050b15');
        circle(x, y, 6.5 * u, gold, 1.5);
      } else {
        const size = (chosen ? 4.5 : 2.6 + (i * 7 % 5) * 0.24) * u;
        glow(x, y, size * 4.4, warm ? '#ffc860ba' : '#419effbd');
        if (warm || i % 5 === 1) {
          const flare = warm ? '#ffdd9cbf' : '#b7deffab';
          line([x - size * 2.5, y], [x + size * 2.5, y], flare);
          line([x, y - size * 2.5], [x, y + size * 2.5], flare);
        }
        dot(x, y, size, warm ? gold : '#92cbff');
        dot(x, y, size * 0.65, '#f3fbff');
      }
      if (chosen) for (let j = 0; j < 4; j++) {
        circle(x, y, 11 * u, gold, 1.4, j * tau / 4 + 0.27, (j + 1) * tau / 4 - 0.27);
      }
    });
    const inset = small ? 12 : 18, font = small ? 10 : 12;
    text(t('KEYS 00–63', '位置 00–63'), inset, inset, ice, font, zh ? sans : mono, 'left');
    text(keyLabel(focus), w - inset, inset, gold, font + 1, mono, 'right');
    const baseline = h - (small ? 35 : 43);
    const margin = Math.max(5, w * 0.035), span = (w - 2 * margin) / D;
    line([margin, baseline], [cx - 66, baseline], '#7fb9ed55');
    line([cx + 66, baseline], [w - margin, baseline], '#7fb9ed55');
    text(t('5 MEANS ≈', '五个均值 ≈'), cx, baseline, ice, font, zh ? sans : mono);
    means.forEach((v, i) => {
      const x = margin + (i + 0.5) * span, y = h - (small ? 15 : 19);
      if (i) line([x - span / 2, y - 5], [x - span / 2, y + 5], '#619cd06e');
      text(v === 0 ? '0' : v.toFixed(w < 360 ? 4 : 5), x, y, v ? gold : ice,
        Math.min(small ? 12 : 14, Math.floor((span - 3) / (w < 360 ? 4.4 : 5))));
    });
    ctx.restore();
  }
  function destroy() {
    canvas.removeEventListener('click', click);
    canvas.removeEventListener('pointermove', pointAt);
    canvas.removeEventListener('pointerleave', pointAt);
    slider.removeEventListener('input', select);
    toggle.removeEventListener('click', apply);
    reset.removeEventListener('click', clear);
  }
  return { draw, destroy, state: () => [selected, ...hidden].join('.') };
}
