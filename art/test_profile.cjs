// Run after python art/profile.py. Needs playwright-core and an installed browser.
// Usage: node art/test_profile.cjs chrome   (or firefox, webkit, chromium)
const {readFileSync} = require('node:fs')
const {join} = require('node:path')
const assert = require('node:assert/strict')
const pw = require('playwright-core')
const root = join(__dirname, '..')
const assets = []
const projects = JSON.parse(readFileSync(join(root, 'docs/projects.json'), 'utf8'))
const topics = ['memory', 'training', 'inference', 'verification', 'decisions']
const research = Object.entries(projects).filter(([,item]) => topics.includes(item.topic))
assert(research.length > 0)
for (const lang of ['en', 'zh']) {
  const md = readFileSync(join(root, lang === 'en' ? 'README.md' : 'README.zh.md'), 'utf8')
  const name = lang === 'en' ? 'AI-Research.md' : 'AI-Research.zh.md'
  const index = readFileSync(join(root, name), 'utf8')
  const organization = 'https://github.com/Myles-AI-Research'
  const destination = lang === 'en' ? organization : organization + '/.github/blob/main/profile/README.zh.md'
  // The organization changes independently of the profile's local project list.
  const researchLabel = lang === 'en' ? 'AI Research' : 'AI 研究'
  const researchTitle = 'AI for Math ↔ Math for AI · ' + researchLabel
  const banner = md.split('<a href="' + destination + '">').slice(1)
    .map(part => part.split('</a>')[0]).find(part => part.includes('research-62-'))
  assert(banner && banner.includes('alt="' + researchTitle + '"'))
  for (const height of [62, 82]) {
    const file = 'research-' + height + '-' + lang + '.svg'
    const svg = readFileSync(join(root, 'assets', 'profile', file), 'utf8')
    assert(banner.includes(file + '"') && banner.includes(file + '#night"'), file)
    assert(svg.includes('<title>' + researchTitle + '</title>'), file)
    assert(svg.includes('<div class="entry">' + researchLabel + '<svg'), file)
  }
  assert(md.includes('<a href="https://github.com/Myles-Math-Research/matmul-4x4-rank-41">'))
  assert(md.includes('atlas.html' + (lang === 'en' ? '' : '?lang=zh') + '#projects'))
  const demo = readFileSync(join(root, 'assets', 'profile', 'demo-' + lang + '.svg'), 'utf8')
  const demoLabel = lang === 'en' ? 'Watch demo' : '观看演示'
  const link = md.split('<a href="https://myles-li.github.io/Cijian/">')[1]?.split('</a>')[0]
  assert(link && link.includes('demo-' + lang + '.svg') && link.includes('alt="' + demoLabel + '"'))
  assert(demo.includes('<title>' + demoLabel + '</title>'))
  // The same page can replace its recording without a profile release.
  for (const [, label] of demo.matchAll(/<span[^>]*>([^<]+)<\/span>/g)) {
    assert.doesNotMatch(label, /\d[\d.]*[\s-]*(?:s\b|seconds?\b|秒)/i)
  }
  assert.equal((index.match(/<details>/g) || []).length, topics.length)
  assert.equal((index.match(/^- /gm) || []).length, research.length)
  for (const [repo,item] of research) {
    const url = organization + '/' + repo
    assert(index.includes(item[lang]), repo)
    assert(index.includes('](' + url + ')'), repo)
    for (const file of [item.pdf,item.lean]) {
      assert(file && index.includes('](' + url + '/blob/main/' + file + ')'), repo)
    }
  }
  for (const page of [md,index]) {
    assert(!page.includes('\\n') && !page.includes('../index.html') && !page.includes('file:///'))
    for (const [,file] of page.matchAll(/(?:src|srcset)="\.\/(assets\/[\w./-]+)/g)) {
      assert(readFileSync(join(root, file)).length, file)
    }
  }
  let fieldWidth = 0, wideWidth = 0, stackWidth = 0
  const fields = ['AI','CS','Math','Physics']
  const nav = md.split('\n').find(line => line.includes('field-ai-wide-'))
  assert.deepEqual([...nav.matchAll(/href="https:\/\/github\.com\/Myles-(\w+)-Research/g)].map(m => m[1]), fields)
  for (const name of fields) {
    const dst = destination.replace('Myles-AI-', 'Myles-' + name + '-')
    const src = 'field-' + name.toLowerCase() + '-' + lang + '.svg'
    const icon = readFileSync(join(root, 'art', 'field-icons', name + '.png')).toString('base64')
    const svg = readFileSync(join(root, 'assets','profile', src), 'utf8')
    assert(svg.includes('data:image/png;base64,' + icon))
    const width = Number(svg.match(/width="([0-9]+)"/)[1])
    assets.push({file:src, svg, width})
    fieldWidth += width
    const link = md.split('<a href="' + dst + '">').map(x=>x.split('</a>')[0]).find(x=>x.includes(src))
    assert(link && link.includes(src+'#night') && link.includes('width="'+width+'" srcset="./assets/profile/'+src+'"'))
    const stack = src.replace('-'+lang+'.svg', '-stack-'+lang+'.svg')
    const phone = readFileSync(join(root, 'assets','profile',stack),'utf8')
    const narrow = Number(phone.match(/width="([0-9]+)"/)[1])
    assert(phone.includes('data:image/png;base64,'+icon) && phone.includes('font-size="15"'))
    assert(link.includes(stack+'#night') && link.includes('width="'+narrow+'" src="./assets/profile/'+stack+'"'))
    assets.push({file:stack, svg:phone, width:narrow})
    stackWidth += narrow
    const wide = src.replace('-'+lang+'.svg', '-wide-'+lang+'.svg')
    const desktop = readFileSync(join(root, 'assets','profile',wide),'utf8')
    const longer = Number(desktop.match(/width="([0-9]+)"/)[1])
    assert(desktop.includes('data:image/png;base64,'+icon))
    assert(link.includes(wide+'#night') && link.includes('width="'+longer+'" srcset="./assets/profile/'+wide+'"'))
    assets.push({file:wide, svg:desktop, width:longer})
    wideWidth += longer
  }
  assert(stackWidth <= 220 && fieldWidth <= 268 && wideWidth > fieldWidth && wideWidth <= 340)
  const tags = [...(md+'\n'+index).matchAll(/<img[^>]*width="(\d+)" src="\.\/assets\/profile\/([a-z]+-link-(?:en|zh)\.svg)" alt="([^"]+)"/g)]
  assert.equal(tags.length, 8)
  for (const [, width, file, label] of tags) {
    const svg = readFileSync(join(root, 'assets', 'profile', file), 'utf8')
    assert(svg.includes('width="' + width + '"') && svg.includes('>' + label + '</text>'), file)
    if (!assets.some(a=>a.file===file)) assets.push({file, svg, width: +width})
  }
}

async function test(engine) {
  const browser = engine === 'chrome' ? await pw.chromium.launch({channel:'chrome'}) : await pw[engine].launch()
  try {
    const page = await browser.newPage()
    const results = await page.evaluate(async assets => {
      const failures = []
      let tested = 0
      const canvas = document.createElement('canvas')
      const ctx = canvas.getContext('2d', {willReadFrequently:true})
      for (const {file, svg, width} of assets) {
        const height = +svg.match(/height="(\d+)"/)[1]
        for (const font of ['', 'Segoe UI', 'Arial', 'Noto Sans SC', 'Microsoft YaHei UI', 'Verdana']) {
          const src = font ? svg.replace('</style>', 'text {font-family:"'+font+'",sans-serif}</style>') : svg
          const image = new Image()
          image.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(src)
          await image.decode()
          for (const scale of [1, 1.5, 2, 3]) {
            const w = canvas.width = Math.round(width * scale)
            const h = canvas.height = height * scale
            ctx.drawImage(image, 0, 0, w, h)
            const pixels = ctx.getImageData(0, 0, w, h).data
            if (file.startsWith('field-')) {
              // A decoded SVG can still lose its nested icon or clip the first letter.
              const stacked = file.includes('-stack-')
              const labelStart = stacked ? 5 : file.includes('-wide-') ? 38 : 30
              let iconPixels = 0, glyphs = 0, left = w, right = -1
              for (let y=0; y<h; y++) {
                for (let x=0; x<w; x++) {
                  const k = 4*(y*w+x)
                  if (pixels[k+3] < 64) continue
                  if (stacked ? y < 29*scale : x < (labelStart-3)*scale) iconPixels++
                  else {
                    glyphs++
                    left = Math.min(left, x)
                    right = Math.max(right, x)
                  }
                }
              }
              ++tested
              if (iconPixels < 360*scale*scale || glyphs < 15*scale*scale || left < (labelStart-2)*scale || w-right < 3*scale) {
                failures.push({file, font, scale, iconPixels, glyphs, left, right, w})
              }
              continue
            }
            let first = w, last = -1, arrow = -1, end = -1
            // Skip the divider on language switches and the rule under inline links.
            for (let y=0; y<h-2*scale; ++y) {
              for (let x=file.startsWith('lang-') ? Math.ceil(2*scale) : 0; x<w; ++x) {
                const i = 4*(y*w+x)
                if (pixels[i+3] < 64) continue
                if (pixels[i] > pixels[i+2] + 25) {
                  end = Math.max(x,end)
                  arrow = arrow < 0 ? x : Math.min(x,arrow)
                } else {
                  first = Math.min(first,x)
                  last = Math.max(last,x)
                }
              }
            }
            ++tested
            if (last <= first || first < 3*scale || arrow-last < 2*scale || w-end <= 2*scale || end-arrow < 6*scale) {
              failures.push({file,font,scale,first,last,arrow,end,w})
            }
          }
        }
      }
      return {tested, failures}
    }, assets)
    console.log(engine, results.tested, 'renders,', results.failures.length, 'failures')
    assert.equal(results.failures.length, 0, JSON.stringify(results.failures.slice(0, 6)))
  } finally {
    await browser.close()
  }
}
test(process.argv[2] || 'chrome').catch(e => {console.error(e);process.exitCode=1})
