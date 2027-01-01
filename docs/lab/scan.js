// Interactive variation on Reporting Changed Outputs of Finite-State Scans,
// v1.0.0, example.cpp (MIT). https://github.com/Myles-CS-Research/output-sensitive-transducers
// Row 0 → mode 3 reproduces the example. Moving the edit changes only the
// selected row's transition, keeping its original output function.
const N = 32
const prints = [17, 18, 22]
const detailStart = 16
const detailEnd = 24

function replay(edit, mode) {
  let state = 1
  return Array.from({ length: N }, (_, i) => {
    const incoming = state
    const label = prints.includes(i) ? incoming : 0
    if (i === edit) state = mode
    else if (i === 0) state = 1
    return { incoming, label }
  })
}

const original = replay(-1, 1)

function compare(edit, mode) {
  const rows = replay(edit, mode)
  const states = [], outputs = []
  rows.forEach(({ incoming, label }, i) => {
    if (original[i].incoming !== incoming) states.push(i)
    if (original[i].label !== label) outputs.push(i)
  })

  // Visualize the aligned block *after* replay. No index or timing claims.
  let span = null
  if (outputs.length) {
    const first = outputs[0], last = outputs[outputs.length - 1]
    let size = 1
    while (Math.floor(first / size) !== Math.floor(last / size)) size *= 2
    const start = Math.floor(first / size) * size
    span = [start, start + size]
  }
  return { rows, states, outputs, span }
}

const ice = '#81cdff', gold = '#ffcf80', ink = '#ebf5ff', muted = '#93afca'
const sans = 'system-ui, "Microsoft YaHei", sans-serif'
const mono = 'ui-monospace, Consolas, "Liberation Mono", monospace'

export function mount({ canvas, controls, readout, zh, redraw, state = '' }) {
  const t = (en, cn) => zh ? cn : en
  const listeners = new AbortController()
  const listen = (el, event, fn) => el.addEventListener(event, fn, { signal: listeners.signal })
  const owned = []
  let edit = 0, mode = 3, data = compare(edit, mode)
  if (/^(?:[0-9]|[12][0-9]|3[01])\.[0-3]$/.test(state)) {
    [edit, mode] = state.split('.').map(Number)
  }
  let bounds

  function node(tag, text = '', cls = '') {
    const n = document.createElement(tag)
    n.textContent = text
    if (cls) n.className = cls
    return n
  }

  function slider(id, name, max, handler) {
    const title = node('div', '', 'pair')
    const label = node('label', name)
    const value = node('output')
    const input = node('input')
    input.type = 'range'
    input.min = '0'
    input.max = String(max)
    input.step = '1'
    input.id = label.htmlFor = 'scan-' + id
    value.setAttribute('for', input.id)
    title.append(label, value)
    controls.append(title, input)
    owned.push(title, input)
    listen(input, 'input', () => { handler(Number(input.value)); refresh() })
    return n => { input.value = value.textContent = String(n) }
  }

  const setRow = slider('row', t('Edit row (0–31)', '编辑行（0–31）'), 31, n => { edit = n })
  const setMode = slider('mode', t('Exit mode (was 1)', '离开该行的模式（原为 1）'), 3, n => { mode = n })
  const actions = node('div', '', 'row')
  const step = node('button')
  const reset = node('button', t('Reset', '还原示例'))
  step.type = reset.type = 'button'
  actions.append(step, reset)
  const note = node('small', t(
    'Only rows 17, 18 and 22 print the incoming mode. All others print 0. This demo replays every row to illustrate skipping. No timings are measured.',
    '只有第 17、18、22 行输出入口模式，其余行输出 0。演示逐行重算，标出可跳过的区间，不测耗时。'
  ))
  controls.append(actions, note)
  const summary = node('strong'), br = node('br'), detail = node('span')
  readout.replaceChildren(summary, br, detail)
  owned.push(actions, note, summary, br, detail)
  const next = () => prints.find(i => i > edit) ?? 0
  listen(step, 'click', () => { edit = next(); refresh() })
  listen(reset, 'click', () => { edit = 0; mode = 3; refresh() })
  listen(canvas, 'click', event => {
    if (!bounds) return
    const r = canvas.getBoundingClientRect()
    const x = (event.clientX - r.left) * bounds.w / r.width
    const y = (event.clientY - r.top) * bounds.h / r.height
    if (x < bounds.left || x >= bounds.right || y < bounds.top || y > bounds.bottom) return
    edit = Math.floor((x - bounds.left) * N / (bounds.right - bounds.left))
    refresh()
  })

  function refresh(paint = true) {
    data = compare(edit, mode)
    setRow(edit)
    setMode(mode)
    step.textContent = t(`Edit row ${next()}`, `改第 ${next()} 行`)
    const n = data.states.length, k = data.outputs.length
    summary.textContent = t(
      `${n} state ${n === 1 ? 'change' : 'changes'} · ${k} label ${k === 1 ? 'change' : 'changes'}`,
      `${n} 行入口状态改变 · ${k} 行输出改变`
    )
    const where = data.outputs.join(zh ? '、' : ', ')
    detail.textContent = k
      ? t(`${k === 1 ? 'Row' : 'Rows'} ${where}  ·  1 → ${mode}`, `第 ${where} 行  ·  1 → ${mode}`)
      : mode === 1 ? t('Mode 1 keeps the original scan.', '模式仍为 1，扫描结果不变。')
      : t('No later row prints the new mode.', '后面没有输出新模式的行。')
    if (paint) redraw()
  }
  refresh(false)

  function draw(ctx, w, h) {
    if (w <= 0 || h <= 0) return
    const { states, outputs, rows, span } = data
    const tight = w < 430
    const small = tight ? 11 : 12, normal = tight ? 13 : 15
    const left = Math.round(w * .055), right = w - left
    const tick = (right - left) / N
    const pos = i => left + (i + .5) * tick
    const a = h * .16, b = h * .40
    bounds = { w, h, left, right, top: a - .05 * h, bottom: b + .05 * h }
    ctx.save()
    ctx.textBaseline = 'middle'
    function text(str, x, y, color, size = normal, align = 'center', numeric = false, weight = 500) {
      ctx.font = `${weight} ${size}px ${numeric ? mono : sans}`
      ctx.textAlign = align
      ctx.fillStyle = color
      ctx.fillText(str, x, y)
    }
    function line(x, y, x2, y2, color, width = 1) {
      ctx.beginPath()
      ctx.moveTo(x, y)
      ctx.lineTo(x2, y2)
      ctx.strokeStyle = color
      ctx.lineWidth = width
      ctx.stroke()
    }
    function rect(x, y, width, height, color) {
      ctx.fillStyle = color
      ctx.fillRect(x, y, width, height)
    }
    function fade(y, bottom, start, end) {
      const g = ctx.createLinearGradient(0, y, 0, bottom)
      g.addColorStop(0, start)
      g.addColorStop(1, end)
      return g
    }
    function heading(y, name, count, color) {
      text(name, left, y, color, normal, 'left', false, 600)
      text(count + ' / 32', right, y, color, normal, 'right', true, 600)
    }
    const stateName = states.length ? t(`Incoming state  ·  1 → ${mode}`, `入口状态  ·  1 → ${mode}`)
      : t('Incoming state unchanged', '入口状态不变')
    heading(.065 * h, stateName, states.length, ice)
    heading(.31 * h, t('Output changed', '输出改变'), outputs.length, gold)

    // Two synchronized 32-row tracks. The cursor marks the transition, so
    // the first potentially affected incoming state is one tick to its right.
    const amp = .035 * h, cell = tick * .72
    const bar = fade(a - amp, a + amp, '#a4e4ff', '#2a72ba')
    const cursor = pos(edit)
    if (states.length) {
      const start = pos(states[0] - .5)
      rect(start, a - amp - 6, right - start, 6, fade(a - amp - 6, a - amp, '#61baff00', '#61baff22'))
    }
    line(left, b, right, b, '#2b4262')
    for (let i = 0; i < N; i++) {
      const x = pos(i), changed = states.includes(i)
      rect(x - cell / 2, a - amp, cell, amp * 2, changed ? bar : '#162b44')
      if (!changed) line(x - cell / 2, a, x + cell / 2, a, '#577391')
      if (h > 355) line(x, a + amp + 2, x, a + amp + (i % 4 ? 4 : 6), '#405a78')
      if (i % (tight ? 8 : 4) === 0 || i === N - 1) {
        text(i, x, h * .235, muted, small, 'center', true)
      }
      const high = outputs.includes(i)
      if (high) {
        const radius = tick * 1.55
        const glow = ctx.createRadialGradient(x, b, 0, x, b, radius)
        glow.addColorStop(0, '#ffc4617d')
        glow.addColorStop(1, '#ffae3800')
        rect(x - radius, b - radius, radius * 2, radius * 2, glow)
        line(x, b - amp, x, b + amp, gold, 1.4)
        ctx.beginPath()
        ctx.arc(x, b, Math.min(4, tick * .32), 0, Math.PI * 2)
        ctx.fillStyle = '#fff2c9'
        ctx.fill()
      } else {
        const len = prints.includes(i) ? amp * .6 : amp * .25
        line(x, b - len, x, b + len, prints.includes(i) ? '#987748' : '#456080', 1.3)
      }
    }
    ctx.strokeStyle = ink
    ctx.lineWidth = 1.4
    ctx.strokeRect(cursor - cell / 2, a - amp - 1, cell, amp * 2 + 2)
    line(cursor, a - amp - 2, cursor, a - amp - 6, ink, 2)

    // Keep the same eight rows under the lens when the block contracts.
    const top = .635 * h, bottom = .94 * h
    const gutter = tight ? 41 : 65
    const slot = (right - left - gutter) / (detailEnd - detailStart)
    const edge = i => left + gutter + slot * (i - detailStart)
    const brace = .464 * h
    if (span) {
      const [start, end] = span
      const x1 = pos(start - .5), x2 = pos(end - .5)
      const to1 = edge(start), to2 = edge(end)
      ctx.beginPath()
      ctx.moveTo(x1, brace)
      ctx.lineTo(x2, brace)
      ctx.lineTo(to2, top)
      ctx.lineTo(to1, top)
      ctx.closePath()
      ctx.fillStyle = fade(brace, top, '#ffbf582a', '#ffbf5805')
      ctx.fill()
      line(x1, brace - 5, x1, brace, gold)
      line(x1, brace, x2, brace, gold, 1.4)
      line(x2, brace, x2, brace - 5, gold)
      line(x1, brace, to1, top, '#e0b86a73')
      line(x2, brace, to2, top, '#e0b86a73')
      const skip = n => t(`Skip ${n}`, tight ? `跳过 ${n}` : `跳过 ${n} 行`)
      line(left, brace, x1 - 4, brace, '#3d5775')
      line(x2 + 4, brace, right, brace, '#3d5775')
      text(skip(start), left + (x1 - left) * .42, h * .51, muted, small)
      text(skip(N - end), right - (tight ? 0 : 8), h * .51, muted, small, 'right')
    } else {
      line(left, brace, right, brace, '#3d5775')
      text(t('All 32 outputs match', '全部 32 行输出一致'), w / 2, h * .51, muted, small)
    }
    const block = !span ? t('No changes to report', '无需报告变化')
      : span[1] - span[0] === 1 ? t(`Single row · ${span[0]}`, `仅第 ${span[0]} 行`)
      : t(`${w < 510 ? 'Aligned block' : 'Smallest aligned block'} · ${span[0]}–${span[1] - 1}`, `最小对齐块 · ${span[0]}–${span[1] - 1} 行`)
    const center = span && span[1] - span[0] > 1 ? (edge(span[0]) + edge(span[1])) / 2 : w / 2
    text(block, center, h * .586, span ? gold : ink, w < 340 ? 12 : normal, 'center', false, 600)
    rect(left, top, right - left, bottom - top, fade(top, bottom, '#10233e', '#081526'))
    line(left, top, right, top, '#385573')
    line(left, bottom, right, bottom, '#284566')
    if (span) line(edge(span[0]), top, edge(span[1]), top, gold, 1.5)
    const yRow = .68 * h, yOld = .778 * h, yNew = .884 * h
    line(left, .724 * h, right, .724 * h, '#28415e')
    const labelX = left + gutter / 2
    text(t('Row', '行号'), labelX, yRow, muted, small)
    text(t('Old', '原值'), labelX, yOld, muted, small)
    text(t('New', '新值'), labelX, yNew, ink, small)
    for (let i = detailStart; i < detailEnd; i++) {
      const x = edge(i) + slot / 2, high = outputs.includes(i)
      line(edge(i), top + 1, edge(i), bottom, '#203954')
      if (high) rect(edge(i), top + 1, slot, bottom - top - 1, fade(top, bottom, '#f7bf5713', '#ffbb473b'))
      text(i, x, yRow, high ? gold : muted, small, 'center', true, 600)
      text(original[i].label, x, yOld, high ? ink : muted, normal, 'center', true)
      text(rows[i].label, x, yNew, high ? gold : muted, high ? normal + 3 : normal, 'center', true, 600)
    }
    ctx.restore()
  }

  return {
    draw,
    state: () => [edit, mode].join('.'),
    destroy() {
      listeners.abort()
      for (const el of owned) el.remove()
    }
  }
}
