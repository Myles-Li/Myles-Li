/*
 * Interactive adaptation of Remembering the First Symbol with Nonexpansive
 * Linear Recurrences, rev. 2, §§5–8 (CC BY 4.0, https://creativecommons.org/licenses/by/4.0/).
 * https://github.com/Myles-AI-Research/first-symbol-memory
 * New visualization and numerical implementation. Compare the two examples
 * in check.py and the 40% reference scores in checks.txt. No trained model.
 */

// Invert the paper's scalar test from its terminal ratio of 1. At the
// critical radius the optimal margin is zero. Only use subcritical radii.
function optimum(T, epsilon) {
  let r = 1
  for (let k = 1; k < T; k++) {
    if (r <= epsilon) return 0
    r = (r * Math.sqrt(1 + r * r - epsilon * epsilon) - epsilon) / (1 + r * r)
  }
  return Math.max(0, r - epsilon)
}

function parameters(T, percent) {
  let low = 0, high = 1
  for (let i = 0; i < 54; i++) {
    const mid = (low + high) / 2
    if (optimum(T, mid) > 0) low = mid
    else high = mid
  }
  const epsilon = low * percent / 100
  const best = optimum(T, epsilon)
  const weights = []
  let budget = 1, a = best + epsilon
  for (let k = 0; k < T; k++) {
    weights.push(a)
    const next = a + epsilon * budget
    budget = Math.sqrt(Math.max(0, budget * budget - a * a))
    a = next
  }
  return { T, epsilon, best, weights }
}

// For each word, propagate readout sensitivities backwards, choose a
// worst-direction error at every step (including the last), then actually
// execute the recurrence forwards. The extra slot is coordinate 0 of the
// shift. A cycle instead reuses its last coordinate as the input slot.
function machine({ T, weights, epsilon }, shift) {
  const offset = Number(shift)
  const d = T + offset
  const input = shift ? 0 : T - 1
  const state = new Float64Array(d)
  const adjoint = new Float64Array(d)
  const errors = new Float64Array(T * d)
  function run(signs, length, initial) {
    const target = initial * signs[0]
    adjoint.fill(0)
    adjoint.set(weights, offset)
    for (let k = length - 1; k >= 0; k--) {
      let norm2 = 0
      for (let i = 0; i < d; i++) norm2 += adjoint[i] ** 2
      const scale = norm2 ? -target * epsilon / Math.sqrt(norm2) : 0
      for (let i = 0; i < d; i++) errors[k * d + i] = scale * adjoint[i]
      const signed = signs[k] * adjoint[offset]
      for (let i = offset; i < d - 1; i++) adjoint[i] = adjoint[i + 1]
      adjoint[d - 1] = 0
      adjoint[input] = signed
    }
    state.fill(0)
    state[input] = initial
    for (let k = 0; k < length; k++) {
      const signed = signs[k] * state[input]
      for (let i = d - 1; i > offset; i--) state[i] = state[i - 1]
      state[0] = 0
      state[offset] = signed
      for (let i = 0; i < d; i++) state[i] += errors[k * d + i]
    }
    let value = 0
    for (let i = 0; i < T; i++) value += state[i + offset] * weights[i]
    return value
  }

  // Test every nonempty word and both possible starting orders through T.
  // Only the cycle with these particular weights is measured here.
  const signs = new Int8Array(T)
  let margin = Infinity, count = 0
  for (let n = 1; n <= T; n++) {
    for (let bits = 0; bits < 2 ** n; bits++) {
      for (let i = 0; i < n; i++) signs[i] = bits & (1 << i) ? 1 : -1
      const a = run(signs, n, 1)
      const b = run(signs, n, -1)
      margin = Math.min(margin, signs[0] * a, -signs[0] * b)
      count += 2
    }
  }
  function sample(word) {
    const value = run(word, T, 1)
    const retained = word[0] * value / weights[T - 1]
    return { state, margin, value, retained, count }
  }
  return { sample }
}

const sign = x => Math.abs(x) < 1e-12 ? '0' : x > 0 ? '+' : '−'
const fixed = x => (Math.abs(x) < 0.0000005 ? 0 : x).toFixed(6).replace('-', '−')
let sliderId = 0

export function mount({ canvas, controls, readout, zh, redraw, state = '' }) {
  const tr = (en, cn) => zh ? cn : en
  const listeners = new AbortController()
  const originalLabel = canvas.getAttribute('aria-label')
  const element = (name, text = '') => {
    const el = document.createElement(name)
    el.textContent = text
    return el
  }
  const slider = (title, min, max, value) => {
    const group = element('div')
    const pair = element('div')
    pair.className = 'pair'
    const label = element('label', title)
    const output = element('output')
    const input = element('input')
    input.type = 'range'
    input.min = min
    input.max = max
    input.value = value
    input.id = 'memory-slider-' + (++sliderId)
    label.htmlFor = input.id
    pair.append(label, output)
    group.append(pair, input)
    input.addEventListener('input', () => update(true), { signal: listeners.signal })
    controls.append(group)
    return { input, output }
  }
  const steps = slider(tr('Copy steps T', '复制次数 T'), 2, 8, 3)
  const noise = slider(tr('Per-step noise', '每步噪声'), 0, 99, 40)
  const row = element('div')
  row.className = 'row'
  const word = [1, -1, 1, 1, -1, -1, 1, -1]
  if (/^[2-8]\.\d{1,2}\.[01]{8}$/.test(state)) {
    const [length, level, signs] = state.split('.')
    steps.input.value = length
    noise.input.value = level
    for (let i=0; i<8; i++) word[i] = signs[i] === '1' ? 1 : -1
  }
  const flip = (title, first) => {
    const button = element('button', title)
    button.type = 'button'
    button.addEventListener('click', () => {
      for (let i = 0; i < word.length; i++) if ((i === 0) === first) word[i] *= -1
      update(false)
    }, { signal: listeners.signal })
    row.append(button)
  }
  flip(tr('Flip first', '反转首位'), true)
  flip(tr('Flip the rest', '反转其余位'), false)
  controls.append(row, element('small', tr(
    'Left starts +, right −. Each sign copies that side to the other. Try 8 steps at 95% of the critical noise radius.',
    '左格初始为 +，右格为 −。每个符号把对应格复制到另一格。试试复制 8 次，把每步噪声调到临界半径的 95%。'
  )))
  const headline = element('strong')
  const explanation = element('small')
  readout.replaceChildren(headline, document.createTextNode(' '), explanation)

  let model, cycle, shift, view
  function update(recompute, initial = false) {
    const T = Number(steps.input.value)
    const pct = Number(noise.input.value)
    if (recompute) {
      model = parameters(T, pct)
      cycle = machine(model, false)
      shift = machine(model, true)
      steps.output.value = String(T)
      noise.output.value = pct + '% · ε ' + model.epsilon.toFixed(5)
      noise.input.setAttribute('aria-valuetext', tr(pct + '% of critical radius', '临界半径的 ' + pct + '%'))
    }
    const symbols = word.slice(0, T)
    const c = cycle.sample(symbols), s = shift.sample(symbols)
    const target = sign(symbols[0])
    const correct = target === sign(c.value)
    const width = pct && T >= 3 ? T + 1 : T
    const limit = fixed(model.best)
    view = { symbols, c, s, zh }
    headline.textContent = correct
      ? tr('Both retain ' + target + ' in the worst case.', '最坏情况下，两者都记住了 ' + target + '。')
      : tr('Only the shift retains ' + target + ' in the worst case.', '最坏情况下，只有移位仍记得 ' + target + '。')
    explanation.textContent = tr(
      'Both examples use the same weights. In this linear model, the optimal margin of ' + limit + ' requires at least ' + width + ' dimensions (§7).',
      '两例权重相同。在这个线性模型中，达到最优裕量 ' + limit + ' 至少需要 ' + width + ' 维（论文第 7 节）。'
    )
    canvas.setAttribute('aria-label', [
      symbols.map(n => n > 0 ? tr('left', '左') : tr('right', '右')).join(', '),
      headline.textContent,
      tr('Cycle margin ', '循环裕量 ') + fixed(c.margin),
      tr('Shift margin ', '移位裕量 ') + fixed(s.margin)
    ].join(' '))
    if (!initial) redraw()
  }
  update(true, true)
  return {
    state: () => [steps.input.value, noise.input.value, word.map(n => +(n > 0)).join('')].join('.'),
    draw(ctx, w, h) { render(ctx, w, h, view) },
    destroy() {
      listeners.abort()
      if (originalLabel === null) canvas.removeAttribute('aria-label')
      else canvas.setAttribute('aria-label', originalLabel)
      controls.replaceChildren()
      readout.replaceChildren()
    }
  }
}

const TAU = 2 * Math.PI
const north = -Math.PI / 2
const blue = ['#87cfff', '#368fef', '#153e70', '#d7f4ff']
const gold = ['#f4ca82', '#eb9f43', '#62391c', '#fff0c3']
const error = ['#ff9484', '#fe7054', '#712734', '#ffe4d4']

function circle(ctx, x, y, r, fill, edge, width = 1) {
  ctx.beginPath()
  ctx.arc(x, y, r, 0, TAU)
  if (fill) {
    ctx.fillStyle = fill
    ctx.fill()
  }
  if (edge) {
    ctx.lineWidth = width
    ctx.strokeStyle = edge
    ctx.stroke()
  }
}

function stroke(ctx, x, y, u, v, color, width = 1) {
  ctx.beginPath()
  ctx.moveTo(x, y)
  ctx.lineTo(u, v)
  ctx.strokeStyle = color
  ctx.lineWidth = width
  ctx.stroke()
}

function aura(ctx, x, y, r, color) {
  const gradient = ctx.createRadialGradient(x, y, 0, x, y, r)
  gradient.addColorStop(0, color)
  gradient.addColorStop(1, color.slice(0, 7) + '00')
  circle(ctx, x, y, r, gradient)
}

function glyph(ctx, x, y, r, value, color) {
  if (sign(value) === '0') {
    circle(ctx, x, y, r * .75, null, color, 2)
    return
  }
  const thickness = Math.max(1.65, r * .22)
  stroke(ctx, x - r, y, x + r, y, color, thickness)
  if (value > 0) stroke(ctx, x, y - r, x, y + r, color, thickness)
}

function label(ctx, text, x, y, size, color, weight = 500) {
  ctx.font = weight + ' ' + size + 'px system-ui, sans-serif'
  ctx.fillStyle = color
  ctx.fillText(text, x, y)
}

function sequence(ctx, symbols, w, y, compact) {
  const spacing = Math.min(compact ? 39 : 52, (w - 54) / (symbols.length - 1))
  const left = (w - spacing * (symbols.length - 1)) / 2
  const r = Math.min(compact ? 11 : 14, spacing * .35)
  const rail = ctx.createLinearGradient(0, 0, w, 0)
  rail.addColorStop(0, '#77c7ff00')
  rail.addColorStop(.5, '#77c7ffad')
  rail.addColorStop(1, '#77c7ff00')
  stroke(ctx, 0, y, w, y, rail)
  symbols.forEach((v, i) => {
    const x = left + i * spacing
    if (i === 0) {
      aura(ctx, x, y, r * 2.45, gold[1] + '61')
      circle(ctx, x, y, r + 3.3, null, gold[0] + '82')
    }
    circle(ctx, x, y, r, i ? '#0d223b' : gold[0], i ? '#4479a0' : gold[3])
    glyph(ctx, x, y, r * .43, v, i ? blue[3] : '#1c2231')
  })
}

// Each orbit is one coordinate. Its tip brightens with the magnitude of
// that coordinate in the selected final state. The outer arc is quantitative:
// one turn is the clean final score. A reversed arc indicates a sign error.
function dial(ctx, x, y, r, result, palette) {
  const { state, value, retained } = result
  const [light, hue, shade, white] = palette
  const accent = retained < 0 ? error : palette
  const small = r < 90
  const face = ctx.createRadialGradient(x, y, r * .15, x, y, r)
  face.addColorStop(0, shade + 'bb')
  face.addColorStop(.6, shade + '62')
  face.addColorStop(.92, '#091322')
  face.addColorStop(1, '#091322bd')
  aura(ctx, x, y, 1.28 * r, hue + '38')
  circle(ctx, x, y, r, face, light + '44')
  circle(ctx, x, y, .88 * r, null, light + '50', .8)
  circle(ctx, x, y, .59 * r, null, light + '26', .8)
  circle(ctx, x, y, .37 * r, null, light + '30', .8)
  const ticks = small ? 48 : 72
  for (let i = 0; i < ticks; i++) {
    const angle = north + TAU * i / ticks
    const X = r * Math.cos(angle), Y = r * Math.sin(angle)
    const major = i % (ticks / 12) === 0
    const end = major ? .965 : .936
    stroke(ctx, x + .904 * X, y + .904 * Y, x + end * X, y + end * Y,
      light + (major ? 'be' : '58'), major ? 1.15 : .8)
  }

  // Elliptic paths share a focal area, leaving the sign legible at center.
  for (let i = 0; i < state.length; i++) {
    const angle = north + TAU * i / state.length
    const X = r * Math.cos(angle), Y = r * Math.sin(angle)
    const px = x + .814 * X, py = y + .814 * Y
    const strength = Math.min(1, Math.abs(state[i]))
    const spread = r * Math.min(.295, 1.48 / state.length)
    const glass = ctx.createLinearGradient(x, y, px, py)
    glass.addColorStop(0, light + '02')
    glass.addColorStop(.64, hue + '1e')
    glass.addColorStop(1, light + (strength > .5 ? '9f' : '40'))
    for (let j = 0; j < 3; j++) {
      ctx.beginPath()
      ctx.ellipse(x + .36 * X, y + .36 * Y, .454 * r, spread * (1 - j * .29), angle, 0, TAU)
      if (!j) {
        ctx.fillStyle = glass
        ctx.fill()
      }
      ctx.strokeStyle = light + ['bf', '64', '35'][j]
      ctx.lineWidth = j ? .75 : 1.05
      ctx.stroke()
    }
    stroke(ctx, x + .27 * X, y + .27 * Y, px, py, light + '52', .75)
    const bead = r * (.019 + strength * .024)
    aura(ctx, px, py, r * (.10 + strength * .14), hue + 'aa')
    circle(ctx, px, py, bead + 2, '#0a1728', light + '7f', .8)
    circle(ctx, px, py, bead, strength > .45 ? white : light)
  }
  const angle = north + TAU * Math.max(-1, Math.min(1, retained))
  ctx.beginPath()
  ctx.arc(x, y, r, north, angle, retained < 0)
  ctx.strokeStyle = accent[0]
  ctx.lineWidth = small ? 2.1 : 2.8
  ctx.stroke()
  const ex = x + r * Math.cos(angle), ey = y + r * Math.sin(angle)
  aura(ctx, ex, ey, small ? 8 : 13, accent[1] + 'da')
  circle(ctx, ex, ey, small ? 2.4 : 3.2, accent[3])

  const core = ctx.createRadialGradient(x - .05 * r, y - .10 * r, 0, x, y, .25 * r)
  core.addColorStop(0, accent[2])
  core.addColorStop(1, '#060d19')
  circle(ctx, x, y, .266 * r, '#081223', light + '80', .8)
  circle(ctx, x, y, .229 * r, core, accent[0], 1.2)
  glyph(ctx, x, y, .103 * r, value, accent[3])
}

function render(ctx, w, h, { symbols, c, s, zh }) {
  if (!(w > 0 && h > 0)) return
  ctx.save()
  ctx.lineCap = 'round'
  ctx.textAlign = 'center'
  ctx.textBaseline = 'middle'
  const compact = w < 440 || h < 360
  const r = Math.min(w * .208, h * .276)
  const half = Math.min(w * .247, r * 1.23)
  const y = h * .444
  const font = Math.min(13, w * .039)
  const edge = y + r
  const space = h - edge
  for (let i = 0; i < 94; i++) {
    const x = w * ((i * .61803 + .12) % 1)
    const v = h * ((i * i * .41421 + .11) % 1)
    if (v > edge + 5) continue
    circle(ctx, x, v, i % 7 ? .58 : .97, i % 5 ? '#98c9ff50' : '#ffdb9290')
  }
  sequence(ctx, symbols, w, h * .084, compact)
  const captions = zh ? [' 维循环', ' 维移位'] : ['D cycle', 'D shift']
  for (const [i, data, colors] of [[0, c, blue], [1, s, gold]]) {
    const x = w / 2 + (i ? half : -half)
    dial(ctx, x, y, r, data, colors)
    label(ctx, data.state.length + captions[i], x, edge + space * .205, font + 1, colors[0], 600)
    label(ctx, fixed(data.margin), x, edge + space * .43, Math.min(23, w * .055, space * .20),
      data.margin < 0 ? error[0] : colors[3], 600)
  }
  const summary = zh ? '实测裕量 · ' + c.count + ' 组输入的最低带符号得分' : 'Worst signed score across ' + c.count + ' inputs'
  const legend = zh ? '外弧表示末步得分与无噪声得分之比' : 'Arc = final score ÷ noise-free score'
  label(ctx, summary, w / 2, edge + space * .70, font, '#c1d5ed')
  label(ctx, legend, w / 2, edge + space * .87, font, '#90accb', 400)
  ctx.restore()
}
