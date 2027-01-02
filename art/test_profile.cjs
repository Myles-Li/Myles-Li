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
const editions = {en:'https://github.com/Myles-Li', zh:'./README.zh.md', ja:'./README.ja.md'}
for (const lang of Object.keys(editions)) {
  const md = readFileSync(join(root, lang === 'en' ? 'README.md' : editions[lang]), 'utf8')
  const name = lang === 'en' ? 'AI-Research.md' : 'AI-Research.zh.md'
  const index = lang === 'ja' ? '' : readFileSync(join(root, name), 'utf8')
  const organization = 'https://github.com/Myles-AI-Research'
  const destination = lang === 'zh' ? organization + '/.github/blob/main/profile/README.zh.md' : organization
  const top = md.split('\n').find(line => line.includes('hole-link-'))
  const switches = [...top.matchAll(/<a href="([^"]+)"><picture>[^<]*<source [^>]+switch-link-(en|ja|zh)\.svg/g)]
  assert.deepEqual(switches.map(m=>[m[2],m[1]]), Object.entries(editions).filter(([l])=>l!==lang))
  const suffix = lang === 'en' ? '' : '-'+lang
  for (const which of ['libra','libra-horizon']) assert(md.includes('/orbits/'+which+suffix+'.svg'))
  const lab = 'https://myles-li.github.io/Myles-Li/lab.html' + (lang === 'zh' ? '?lang=zh' : '')
  const intro = md.split('<a href="' + lab + '">')[1]?.split('</a>')[0]
  assert(intro && intro.includes('gallery-60-'+lang+'.svg'))
  assert(!md.includes('AI for Math ↔ Math for AI'))
  const story = md.match(/<img width="100%" src="\.\/assets\/profile\/note-\d+-(?:en|zh|ja)\.svg" alt="([^"]+)"/)
  assert(story && !/[“”「」]/.test(story[1]), 'Do not invent first-person quotations')
  assert(!/\b\d+ AI projects|\d+ 个 AI 项目/.test(md))
  assert(md.includes('I need someone to Lean on.') && md.includes('100/100'))
  assert(md.includes('<a href="https://github.com/Myles-Math-Research/matmul-4x4-rank-41">'))
  assert(md.includes('atlas.html' + (lang === 'zh' ? '?lang=zh' : '') + '#projects'))
  const demo = readFileSync(join(root, 'assets', 'profile', 'demo-' + lang + '.svg'), 'utf8')
  const demoLabel = {en:'Watch demo', zh:'观看演示', ja:'デモを見る'}[lang]
  const link = md.split('<a href="https://myles-li.github.io/Cijian/">')[1]?.split('</a>')[0]
  assert(link && link.includes('demo-' + lang + '.svg') && link.includes('alt="' + demoLabel + '"'))
  assert(demo.includes('<title>' + demoLabel + '</title>'))
  // The same page can replace its recording without a profile release.
  for (const [, label] of demo.matchAll(/<span[^>]*>([^<]+)<\/span>/g)) {
    assert.doesNotMatch(label, /\d[\d.]*[\s-]*(?:s\b|seconds?\b|秒)/i)
  }
  if (lang !== 'ja') {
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
  } else {
    assert(story[1].includes('先行研究') && md.includes('難易度 100/100') && md.includes('解決には至りませんでした'))
    assert(!md.includes('?lang=ja'), 'Interactive site has no Japanese locale yet')
  }
  for (const page of [md,index]) {
    assert(!page.includes('\\n') && !page.includes('../index.html') && !page.includes('file:///'))
    for (const [,file] of page.matchAll(/(?:src|srcset)="\.\/(assets\/[\w./-]+)/g)) {
      assert(readFileSync(join(root, file)).length, file)
    }
  }
  const fields = ['AI','CS','Math','Physics']
  const nav = md.split('\n').find(line => line.includes('orbit-ai-'))
  assert(nav.includes('atlas.html'+(lang==='zh'?'?lang=zh':'')+'#fields'))
  assert(nav.includes('fields-'+lang+'.svg'))
  assert.deepEqual([...nav.matchAll(/href="https:\/\/github\.com\/Myles-(\w+)-Research/g)].map(m => m[1]), fields)
  for (const name of fields) {
    const dst = destination.replace('Myles-AI-', 'Myles-' + name + '-')
    const file = 'orbit-' + name.toLowerCase() + '-' + lang + '.svg'
    const svg = readFileSync(join(root, 'assets', 'profile', file), 'utf8')
    assert(nav.includes('<a href="' + dst + '"><img width="25%" align="absmiddle" src="./assets/profile/'+file+'"'))
    assert(!svg.includes('data:') && !svg.includes('<script'))
    for (const width of [55,75,95,145,255]) assets.push({file,svg,width})
  }
  const tags = [...(md+'\n'+index).matchAll(/<img[^>]*width="(\d+)" src="\.\/assets\/profile\/([a-z]+-link-(?:en|zh|ja)\.svg)" alt="([^"]+)"/g)]
  assert.equal(tags.length, lang === 'ja' ? 6 : 9)
  const sizes = [...top.matchAll(/<img width="(\d+)"/g)].map(m=>+m[1])
  if (lang === 'en') {
    const [,width,file] = top.match(/<source media="\(max-width: 383px\)" width="(\d+)" srcset="\.\/assets\/profile\/(compact-link-en\.svg)"/)
    assert(sizes.reduce((a,b)=>a+b)<=384-96)
    sizes[0] = +width
    assets.push({file,svg:readFileSync(join(root,'assets','profile',file),'utf8'),width:+width})
  }
  assert(sizes.reduce((a,b)=>a+b)<=320-96, 'Language links must fit on small screens')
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
        for (const font of ['', 'Segoe UI', 'Arial', 'Noto Sans SC', 'Microsoft YaHei UI', 'Verdana', 'Noto Sans JP', 'Meiryo']) {
          const raw = svg.replace('width="100%" height="94" role="img"', 'width="'+width+'" height="94" role="img"')
          const src = font ? raw.replace('</style>', 'text {font-family:"'+font+'",sans-serif}</style>') : raw
          const image = new Image()
          image.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(src)
          await image.decode()
          for (const scale of [1, 1.5, 2, 3]) {
            const w = canvas.width = Math.round(width * scale)
            const h = canvas.height = height * scale
            ctx.drawImage(image, 0, 0, w, h)
            const pixels = ctx.getImageData(0, 0, w, h).data
            if (file.startsWith('orbit-')) {
              let icon = 0, glyphs = 0, left = w, right = -1
              for(let y=0;y<h;y++) for(let x=0;x<w;x++) {
                const i=4*(y*w+x)
                if(pixels[i+3]<100 || pixels[i]+pixels[i+1]+pixels[i+2]<350)continue
                if(y<62*scale) icon++
                else {glyphs++;left=Math.min(left,x);right=Math.max(right,x)}
              }
              ++tested
              if(icon<92*scale*scale || glyphs<12*scale*scale || left<scale || right>w-scale)
                failures.push({file,width,font,scale,icon,glyphs,left,right})
              continue
            }
            let first = w, last = -1, arrow = -1, end = -1
            // Skip the divider on language switches and the rule under inline links.
            for (let y=0; y<h-2*scale; ++y) {
              for (let x=/^(lang|switch)-/.test(file) ? Math.ceil(2*scale) : 0; x<w; ++x) {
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
            const rightClipped = file.startsWith('switch-') ? w-last < 3*scale :
              arrow-last < 2*scale || w-end <= 2*scale || end-arrow < 6*scale
            if (last <= first || first < 3*scale || rightClipped) {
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
