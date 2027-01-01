// Offline integration test. Run with the same playwright-core setup as test_profile.cjs.
const assert = require('node:assert/strict')
const {readFileSync} = require('node:fs')
const {join} = require('node:path')
const {chromium} = require('playwright-core')
const docs = join(__dirname, '..', 'docs')
const site = 'https://gallery.test/Myles-Li/'
const ext = {html:'text/html', css:'text/css', js:'text/javascript', woff2:'font/woff2', webp:'image/webp'}
const cases = {
  attention: ['21.21', /#21/],
  memory: ['8.95.10110010', /shift|移位/],
  scan: ['17.3', /14 /],
  loops: ['30.0.1.RR', /2 (moves|步)/],
  kerr: ['0.90', /84.82/]
}
async function test(){
  const browser = await chromium.launch({channel:'chrome'})
  try {
    const page = await browser.newPage({reducedMotion:'reduce'})
    const errors = [], modules = new Set()
    page.on('pageerror', error=>errors.push(error.message))
    await page.route('**/*', route=>{
      const url = route.request().url()
      const path = url.slice(site.length).split('?')[0]
      if(!url.startsWith(site)||!/^([\w-]+\/)*[\w-]+\.\w+$/.test(path))return route.abort()
      if(path.endsWith('.js'))modules.add(path)
      return route.fulfill({body:readFileSync(join(docs,path)),contentType:ext[path.split('.').pop()]})
    })
    let total=0
    const rendered=async()=>{
      await page.locator('#plate canvas').waitFor({state:'visible',timeout:4000})
      const result=await page.evaluate(async()=>{
        await document.fonts.ready
        await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))
        const canvas=document.querySelector('canvas')
        const pixels=canvas.getContext('2d').getImageData(0,0,canvas.width,canvas.height).data
        let lit=0
        for(let i=0;i<pixels.length;i+=4)if(pixels[i+2]>130 && pixels[i+3]>90)lit++
        return {lit,wide:document.documentElement.scrollWidth>innerWidth,
          small:[...document.querySelectorAll('#rooms a, #controls button')].filter(el=>el.getBoundingClientRect().height<43).length}
      })
      assert.ok(result.lit>80 && !result.wide && !result.small, page.url()+' '+JSON.stringify(result))
      total++
    }
    for(const [id,[state,match]] of Object.entries(cases)){
      modules.clear()
      await page.goto(site+'lab.html?v='+state+'#'+id)
      await rendered()
      assert.equal(modules.size,3)
      assert.ok(modules.has('lab/'+id+'.js'))
      const repo = await page.locator('#files a').first().getAttribute('href')
      assert.match(repo, /^https:\/\/github\.com\/Myles-\w+-Research\/[\w-]+$/)
      assert.match(await page.locator('#readout strong').innerText(),match)
      assert.equal(await page.locator('#language').getAttribute('href'),site+'lab.html?lang=zh&v='+state+'#'+id)
      await page.locator('#language').click()
      await rendered()
      assert.equal(await page.locator('#files a').first().getAttribute('href'),repo+'/blob/main/README.zh.md')
      assert.match(await page.locator('#readout strong').innerText(),match)
    }
    for(const lang of ['en','zh']){
      await page.goto(site+'lab.html?lang='+lang+'#attention')
      await rendered()
      for(const width of [320,360,390,540,770,800,1024,1366]){
        await page.setViewportSize({width,height:840})
        for(const id of Object.keys(cases)){
          await page.locator('#rooms a[href="#'+id+'"]').click()
          await page.locator('#exhibit[data-room="'+id+'"] canvas').waitFor({timeout:3000})
          await rendered()
        }
      }
    }
    assert.deepEqual(errors,[])
    console.log(total+' gallery renders. Verified fit, state links, language, canvas and lazy loading.')
  }finally{await browser.close()}
}
test().catch(e=>{console.error(e);process.exitCode=1})
