import {exhibits} from './exhibits.js'

const el = id => document.getElementById(id)
const zh = new URLSearchParams(location.search).get('lang') === 'zh'
const t = (en, cn) => zh ? cn : en
const local = values => values[Number(zh)]
const choose = (id, en, cn) => { el(id).textContent = t(en, cn) }
const root = 'atlas.html' + t('', '?lang=zh')
const rooms = el('rooms')
const controls = el('controls')
const readout = el('readout')
const plate = el('plate')
document.documentElement.lang = t('en', 'zh-CN')
choose('gallery', 'Research gallery', '研究展厅')
choose('map', 'Libra', '星图')
choose('hole', 'White hole', '白洞')
choose('language', '中文', 'English')
el('language').lang = t('zh-CN', 'en')
el('map').href = root
el('hole').href = t('./', './?lang=zh')
el('return').href = root + '#projects'
choose('return', '← All projects', '← 全部项目')
choose('share-label', 'Copy link', '复制链接')
choose('limits', 'What the proof covers', '证明核验了什么')
choose('cite', 'Source & citation', '来源与引用')
rooms.setAttribute('aria-label', t('Exhibits', '展项'))

function link(text, href) {
  const a = document.createElement('a')
  a.textContent = text
  a.href = href
  return a
}
for (const item of exhibits) {
  const tab = link(local(item.name), '#' + item.id)
  tab.insertAdjacentHTML('afterbegin', '<svg width="22" height="22" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.35" stroke-linecap="round" fill="none" aria-hidden="true">' + item.icon + '</svg>')
  rooms.append(tab)
}

function reference(item) {
  const url = 'https://github.com/' + item.repo
  const blob = url + '/blob/' + item.rev + '/'
  const repo = url + (zh && item.translated ? '/blob/main/README.zh.md' : '')
  el('files').replaceChildren(
    link(t('Project', '项目'), repo),
    link(t('Paper · PDF', '论文 PDF'), blob + (item.pdf || 'manuscript/paper.pdf')),
    link(t('Lean proof', 'Lean 证明'), blob + item.lean)
  )
  el('citation').open = false
  el('ref').replaceChildren(
    item.credit + ' ', link(item.repo, url + '/tree/' + item.rev),
    t(' · Adapted as an interactive figure from the paper and project examples. Paper licensed under ',
      ' · 根据论文和项目示例改编为互动图。论文许可为 '),
    link('CC BY 4.0', 'https://creativecommons.org/licenses/by/4.0/'), t('.', '。')
  )
}

let generation = 0, active, frame = 0, canvas, context, section
// Only numeric display settings, along with puzzle moves, travel in links.
// No storage, tracking, or server state. Unknown values fall back to defaults.
const states = new Map()
const start = new URLSearchParams(location.search).get('v')
if (start && /^[0-9.LRDU]{1,1034}$/.test(start)) states.set(location.hash.slice(1), start)
function address(cn) {
  const url = new URL('lab.html', location.href)
  if (cn) url.searchParams.set('lang', 'zh')
  const state = active?.state()
  if (state) url.searchParams.set('v', state)
  url.hash = section
  return url.href
}
let clearStatus
el('share').onclick = async () => {
  const status = el('share-status')
  const here = section
  try {
    await navigator.clipboard.writeText(address(zh))
    if (section !== here) return
    status.textContent = t('Link copied', '已复制')
  } catch {
    if (section !== here) return
    status.textContent = t('Copy the page URL', '请复制地址栏网址')
  }
  clearTimeout(clearStatus)
  clearStatus = setTimeout(() => { status.textContent = '' }, 3200)
}

function redraw() {
  if (frame || !active || document.hidden) return
  frame = requestAnimationFrame(() => {
    frame = 0
    if (!active) return
    const w = plate.clientWidth, h = plate.clientHeight
    if (!w || !h) return
    const ratio = Math.min(window.devicePixelRatio || 1, 2)
    const width = Math.round(w * ratio), height = Math.round(h * ratio)
    if (canvas.width !== width || canvas.height !== height) {
      canvas.width = width
      canvas.height = height
    }
    context.save()
    try {
      context.setTransform(width / w, 0, 0, height / h, 0, 0)
      context.clearRect(0, 0, w, h)
      active.draw(context, w, h)
      el('language').href = address(!zh)
    } finally {
      context.restore()
    }
  })
}
new ResizeObserver(redraw).observe(plate)
window.addEventListener('resize', redraw)
document.addEventListener('visibilitychange', redraw)
document.fonts.ready.then(redraw)

async function show() {
  const pos = Math.max(0, exhibits.findIndex(e => e.id === location.hash.slice(1)))
  const item = exhibits[pos]
  if (section === item.id) return
  const first = !section
  if (active) states.set(section, active.state())
  if (!first && location.search.includes('v=')) history.replaceState(null, '', 'lab.html' + t('', '?lang=zh') + '#' + item.id)
  section = item.id
  const token = ++generation
  cancelAnimationFrame(frame)
  frame = 0
  active?.destroy()
  active = null
  controls.replaceChildren()
  readout.textContent = t('Loading…', '正在加载…')
  plate.replaceChildren()
  el('share-status').textContent = ''
  el('language').href = 'lab.html' + t('?lang=zh', '') + '#' + section
  document.title = local(item.title) + ' · Myles'
  for (const [i, tab] of [...rooms.children].entries()) {
    if (i === pos) tab.setAttribute('aria-current', 'page')
    else tab.removeAttribute('aria-current')
  }
  el('fallback').hidden = true
  el('exhibit').hidden = false
  el('exhibit').dataset.room = section
  el('subject').textContent = String(pos + 1).padStart(2, '0') + '   /   ' + local(item.field)
  el('question').textContent = local(item.title)
  el('instruction').textContent = local(item.hint)
  el('scope').textContent = local(item.scope)
  const next = exhibits[(pos + 1) % exhibits.length]
  el('next').href = '#' + next.id
  el('next').textContent = t('Next · ', '下一项 · ') + local(next.name) + '  →'
  reference(item)
  if (!first && rooms.getBoundingClientRect().top < 0) {
    rooms.scrollIntoView({block: 'start'})
    rooms.children[pos].focus({preventScroll:true})
  }
  try {
    const module = await item.load()
    if (generation !== token) return
    canvas = document.createElement('canvas')
    canvas.setAttribute('role', 'img')
    canvas.setAttribute('aria-label', local(item.hint))
    context = canvas.getContext('2d')
    if (!context) throw new Error('Canvas unavailable')
    plate.append(canvas)
    readout.replaceChildren()
    active = module.mount({canvas, controls, readout, zh, redraw, state: states.get(item.id) || ''})
    redraw()
    document.fonts.ready.then(redraw)
  } catch (error) {
    if (generation !== token) return
    console.error(error)
    readout.textContent = t('Could not load this figure. Project links are below.',
                            '互动图暂时无法加载，可通过下方链接查看项目。')
    const retry = document.createElement('button')
    retry.textContent = t('Reload', '重新加载')
    retry.onclick = () => location.reload()
    controls.replaceChildren(retry)
  }
}
window.addEventListener('hashchange', show)
show()
