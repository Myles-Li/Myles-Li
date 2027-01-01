// Disk geometry and area bounds for Kerr black hole shadows, v1.0.0
// https://github.com/Myles-Physics-Research/kerr-shadow-geometry/tree/v1.0.0
// The radial criterion is given in stress/README.md. This viewer uses ordinary
// floating-point quadrature, not the paper's proof or a certified enclosure.
const PI = Math.PI;
const R0 = Math.sqrt(27);

// Vacuum impact plane at infinity, M = 1. On a ray from (-b, 0),
// rho = inf g(h)/(h - v) over h >= 0, h > v, with v = b cos(phi).
function radius(v, c, d2) {
  // At extremality g(h) is quadratic. Its h=0 branch is drawn separately.
  if (d2 === 0) return 2 * (1 + v + Math.sqrt(v * v + Math.max(0, 2 * v + c)));
  // Bisect (h-v)g'(h) - g(h), increasing on the admissible interval.
  let lo = Math.max(0, v), hi = 4;
  for (let j = 0; j < 46; j++) {
    const h = (lo + hi) / 2;
    const t = Math.sqrt(h * h + d2);
    const g = h * h + 2 * t + c;
    if ((h - v) * 2 * h * (1 + 1 / t) < g) lo = h;
    else hi = h;
  }
  return (hi * hi + 2 * Math.sqrt(hi * hi + d2) + c) / (hi - v);
}

function shadow(a, inclination) {
  const b = a * Math.sin(inclination * PI / 180);
  const c = 2 - b * b, d2 = (1 - a) * (1 + a);
  if (b === 0) {
    const r = a === 0 ? R0 : radius(0, c, d2);
    return { r, width: 2 * r, edge: 0, area: PI * r * r };
  }

  // At maximal spin the curved boundary may end above the horizontal axis.
  // Close it with an actual vertical segment at x = -2/b, never a spline.
  const flat = d2 === 0 && 2 * b > c;
  const end = flat ? Math.acos(-c / (2 * b)) : PI;
  const n = 1024;
  const arc = [];
  let sum = 0;
  for (let j = 0; j <= n; j++) {
    const phi = end * j / n;
    const cos = Math.cos(phi);
    const r = flat && j === n ? 2 : radius(b * cos, c, d2);
    arc.push([r * cos - b, r * Math.sin(phi)]);
    sum += (j === 0 || j === n ? 1 : j % 2 ? 4 : 2) * r * r;
  }
  // Symmetry cancels the polar area factor 1/2. Simpson's rule on the arc
  // plus the triangle from (-b, 0) to the two ends of the straight edge.
  const edge = flat ? 2 * arc[n][1] : 0;
  const area = sum * end / (3 * n) + (flat ? c / b * edge / 2 : 0);
  return { arc, edge, area, width: arc[0][0] - arc[n][0] };
}

// A fixed sky keeps the motion of the contour legible while dragging.
function sky(ctx, w, h) {
  let seed = 7417;
  function random() {
    seed = (Math.imul(1664525, seed) + 1013904223) >>> 0;
    return seed / 4294967296;
  }
  const haze = ctx.createLinearGradient(0, h, w * 0.48, 0);
  haze.addColorStop(0, '#050b15');
  haze.addColorStop(0.44, '#0d2036');
  haze.addColorStop(0.78, '#08121f');
  haze.addColorStop(1, '#050b15');
  ctx.fillStyle = haze;
  ctx.fillRect(0, 0, w, h);
  for (let j = 0; j < w * h / 440; j++) {
    const x = random() * w, y = random() * h;
    const light = random() ** 4;
    ctx.fillStyle = j % 9 ? '#cee5ff' : '#f7ce94';
    ctx.globalAlpha = 0.16 + light * 0.64;
    ctx.beginPath();
    ctx.arc(x, y, 0.38 + light * 0.64, 0, 2 * PI);
    ctx.fill();
    if (light > 0.96) {
      ctx.globalAlpha = 0.13;
      ctx.fillRect(x - 3.5, y - 0.4, 7, 0.8);
      ctx.fillRect(x - 0.4, y - 3.5, 0.8, 7);
    }
  }
  ctx.globalAlpha = 1;
}

function outline(model, x, y, scale) {
  const path = new Path2D();
  if (model.r) {
    path.arc(x, y, model.r * scale, 0, 2 * PI);
  } else {
    const points = model.arc;
    path.moveTo(x + points[0][0] * scale, y);
    for (let j = 1; j < points.length; j++) {
      path.lineTo(x + points[j][0] * scale, y - points[j][1] * scale);
    }
    for (let j = points.length - 1; j > 0; j--) {
      path.lineTo(x + points[j][0] * scale, y + points[j][1] * scale);
    }
  }
  path.closePath();
  return path;
}

function paint(ctx, w, h, model, a, zh) {
  sky(ctx, w, h);
  const pad = w < 420 ? 15 : 21;
  // Keep the coordinate origin and scale fixed through all slider positions.
  const scale = Math.min((w - 2 * pad) / (7 + R0), (h - 76) / (2 * R0));
  const x = Math.min(w / 2, w - pad - 7 * scale), y = h / 2;
  const path = outline(model, x, y, scale);
  const gold = '#efc78d';
  const blue = '#a9dfff';
  const halo = ctx.createLinearGradient(x - 4 * scale, y - 4 * scale, x + 6 * scale, y + 4 * scale);
  halo.addColorStop(0, '#8ddfff');
  halo.addColorStop(0.4, '#4a8bea');
  halo.addColorStop(0.77, '#82c5ff');
  halo.addColorStop(1, '#bfdcff');
  ctx.lineJoin = 'round';
  // The glow only marks a geometric boundary. It is not a brightness model.
  // Canvas shadowBlur, unlike lineWidth, is measured in backing-store pixels.
  ctx.save();
  const pixelScale = scale * ctx.getTransform().a;
  ctx.strokeStyle = halo;
  ctx.lineWidth = 2.7;
  for (const [size, color] of [[1.15, '#3485ffdf'], [.36, '#489aff'], [.12, '#77caff']]) {
    ctx.shadowBlur = size * pixelScale;
    ctx.shadowColor = color;
    ctx.stroke(path);
  }
  ctx.restore();
  ctx.fillStyle = '#01040a';
  ctx.fill(path);
  ctx.strokeStyle = '#dcf5ff';
  ctx.lineWidth = 1.35;
  ctx.stroke(path);

  if (a > 0) {
    ctx.strokeStyle = gold;
    ctx.lineWidth = 1.1;
    ctx.setLineDash([4, 5]);
    ctx.beginPath();
    ctx.arc(x, y, R0 * scale, 0, 2 * PI);
    ctx.stroke();
    ctx.setLineDash([]);
  }
  ctx.fillStyle = '#7890ab';
  ctx.fillRect(x - 4, y - 0.5, 8, 1);
  ctx.fillRect(x - 0.5, y - 4, 1, 8);

  ctx.font = (w < 420 ? '11px' : '12px') + ' "Segoe UI", "Microsoft YaHei", system-ui, sans-serif';
  ctx.textBaseline = 'middle';
  ctx.textAlign = 'left';
  ctx.fillStyle = blue;
  ctx.fillRect(pad, 21, 19, 1.6);
  const key = a === 0 ? (zh ? '无自旋阴影' : 'Zero-spin shadow') : (zh ? '阴影边界' : 'Shadow');
  ctx.fillText(key, pad + 26, 21);
  if (a > 0) {
    const start = pad + 44 + ctx.measureText(key).width;
    ctx.fillStyle = gold;
    for (let j = 0; j < 3; j++) ctx.fillRect(start + j * 7, 21, 4, 1.5);
    ctx.fillText(zh ? '无自旋参照' : 'Zero spin', start + 25, 21);
  }
  ctx.fillStyle = '#abc2dc';
  ctx.fillRect(pad, h - 21, scale * 2, 1);
  ctx.fillRect(pad, h - 24, 1, 7);
  ctx.fillRect(pad + scale * 2, h - 24, 1, 7);
  ctx.fillText('2 M', pad + scale * 2 + 8, h - 21);
  ctx.textAlign = 'right';
  const feature = model.edge ? (zh ? '直边长' : 'Straight edge') : (zh ? '水平宽度' : 'Width');
  ctx.fillText(feature + '  ' + (model.edge || model.width).toFixed(2) + ' M', w - pad, h - 21);
}

let nextId = 0;
export function mount({ controls, readout, zh, redraw, state = '' }) {
  const cleanups = [];
  function listen(node, type, callback) {
    node.addEventListener(type, callback);
    cleanups.push(() => node.removeEventListener(type, callback));
  }
  function slider(name, max, step, value) {
    const group = document.createElement('div');
    const pair = document.createElement('div');
    pair.className = 'pair';
    const label = document.createElement('label');
    label.textContent = name;
    const input = document.createElement('input');
    input.id = label.htmlFor = 'kerr-slider-' + ++nextId;
    input.type = 'range';
    input.min = 0;
    input.max = max;
    input.step = step;
    input.value = value;
    const output = document.createElement('output');
    output.setAttribute('for', input.id);
    pair.append(label, output);
    group.append(pair, input);
    controls.append(group);
    return { input, output };
  }
  controls.replaceChildren();
  const spin = slider(zh ? '自旋大小 |a|/M' : 'Spin |a|/M', 1, 0.01, 1);
  const angle = slider(zh ? '视线与自旋轴的夹角' : 'Inclination to spin axis', 90, 1, 90);
  if (/^(\d{1,2}|100)\.(\d|[1-8]\d|90)$/.test(state)) {
    const [s, i] = state.split('.').map(Number);
    spin.input.value = s / 100;
    angle.input.value = i;
  }
  const presets = [];
  const row = document.createElement('div');
  row.className = 'row';
  controls.append(row);
  const area = document.createElement('strong');
  const comparison = document.createElement('small');
  readout.replaceChildren(area, document.createElement('br'), comparison);
  let model, a;
  function update() {
    a = Number(spin.input.value);
    const i = Number(angle.input.value);
    spin.output.value = a.toFixed(2);
    angle.output.value = i + '°';
    angle.input.setAttribute('aria-valuetext', i + '°');
    model = shadow(a, i);
    for (const [button, spinValue, degrees] of presets)
      button.setAttribute('aria-pressed', String(a === spinValue && (degrees === null || i === degrees)));
    area.textContent = (zh ? '阴影面积 ≈ ' : 'Area ≈ ') + model.area.toFixed(2) + ' M²';
    const change = 100 * (1 - model.area / (27 * PI));
    if (a === 0) {
      comparison.textContent = zh ? '无自旋时，阴影是半径为 √27 M 的圆。' : 'At zero spin the radius is √27 M.';
    } else if (change < 0.01) {
      comparison.textContent = zh ? '与同质量无自旋时的面积相差不到 0.01%。' : 'Within 0.01% of the zero-spin area at the same mass.';
    } else {
      const amount = change.toFixed(2) + '%';
      comparison.textContent = zh ? '同质量下，比无自旋时小 ' + amount + '。'
        : amount + ' smaller than at zero spin for the same mass.';
    }
  }
  function change() {
    update();
    redraw();
  }
  listen(spin.input, 'input', change);
  listen(angle.input, 'input', change);
  for (const [name, spinValue, degrees] of [
    [zh ? '无自旋' : 'Zero spin', 0, null],
    [zh ? '极限 · 0°' : 'Max · 0°', 1, 0],
    [zh ? '极限 · 90°' : 'Max · 90°', 1, 90],
  ]) {
    const button = document.createElement('button');
    button.type = 'button';
    button.textContent = name;
    if (degrees !== null) {
      button.setAttribute('aria-label', (zh ? '极限自旋，倾角 ' : 'Maximal spin, inclination ') + degrees + '°');
    }
    listen(button, 'click', () => {
      spin.input.value = spinValue;
      if (degrees !== null) angle.input.value = degrees;
      change();
    });
    row.append(button);
    presets.push([button, spinValue, degrees]);
  }
  update();
  return {
    state: () => [Math.round(a * 100), angle.input.value].join('.'),
    draw(ctx, w, h) {
      if (w < 50 || h < 80) return;
      ctx.save();
      try {
        paint(ctx, w, h, model, a, zh);
      } finally {
        ctx.restore();
      }
    },
    destroy() {
      for (const cleanup of cleanups) cleanup();
    },
  };
}
