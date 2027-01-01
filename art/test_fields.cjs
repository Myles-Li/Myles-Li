// Exercise the same directory with four organizations and arbitrary personal fields.
// Only local fixtures are used. An optional snapshot file can replace the sample list.
const assert=require('node:assert/strict')
const {readFileSync}=require('node:fs')
const {join}=require('node:path')
const {chromium}=require('playwright-core')
const base='https://atlas.test/'
const docs=join(__dirname,'..','docs')
const mime={html:'text/html',js:'text/javascript',svg:'image/svg+xml',json:'application/json',webp:'image/webp',woff2:'font/woff2'}
function project(owner,name,topic){
  return {full_name:owner+'/'+name,name,topic,language:'Python',stars:0,pushed:'2027-01-01T01:02:03Z',x:180,y:144}
}
const seed=process.argv[2]?JSON.parse(readFileSync(process.argv[2],'utf8')):[
  ...['AI','CS','Math','Physics'].map(n=>project('Myles-'+n+'-Research','sample-'+n)),
  project('Myles-Li','Cijian')
]
async function exercise(){
  const browser=await chromium.launch({channel:'chrome'})
  try {
    const p=await browser.newPage({reducedMotion:'reduce'})
    p.setDefaultTimeout(4000)
    const errors=[]
    p.on('pageerror',e=>errors.push(e.message))
    let catalog=seed
    await p.route('**/*',route=>{
      const url=route.request().url()
      if(url.endsWith('/catalog.json'))return route.fulfill({json:catalog})
      if(!url.startsWith(base))return route.abort()
      const path=url.slice(base.length).split('?')[0]
      if(!/^([\w-]+\/)*[\w-]+\.\w+$/.test(path))return route.abort()
      return route.fulfill({body:readFileSync(join(docs,path)),contentType:mime[path.split('.').pop()]})
    })
    let n=0
    const check=async()=>{
      await p.waitForSelector('#groups button')
      await p.evaluate(()=>document.fonts.ready)
      const ok=await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth &&
        [...document.querySelectorAll('#groups button')].every(b=>b.scrollWidth<=b.clientWidth+1&&b.clientHeight>=44 &&
          getComputedStyle(b.firstElementChild).position==='static' && b.firstElementChild.getBoundingClientRect().width>30))
      assert(ok,p.url())
      n++
    }
    for(const lang of ['zh','en']){
      const url=base+'atlas.html'+(lang==='zh'?'?lang=zh':'')
      for(const width of [320,360,390,540,768,1100,1440]){
        await p.setViewportSize({width,height:900})
        // Force a new document instead of retaining the previous breakpoint's scroll.
        await p.goto('about:blank')
        await p.goto(url+'#fields')
        await check()
        assert.deepEqual((await p.locator('#groups button').evaluateAll(els=>els.map(e=>e.value))).slice(0,4),['ai','cs','math','physics'])
        assert.equal(await p.locator('#groups button[value="field-biology"]').count(),0)
        assert.equal(+await p.locator('#matches').innerText(),seed.length)
        if(process.env.FIELD_SHOTS&&[390,1100,1440].includes(width))
          await p.screenshot({path:join(process.env.FIELD_SHOTS,'fields-'+lang+width+'.png')})
        for(const key of ['ai','cs','math','physics','apps','']){
          const item=p.locator('#groups button[value="'+key+'"]')
          await item.scrollIntoViewIfNeeded()
          const earlier=await item.boundingBox()
          await item.click()
          const now=await item.boundingBox()
          assert.ok(now && Math.abs(now.y-earlier.y)<2,'Field navigation moved: '+key+' '+width+' '+earlier.y+' to '+now?.y)
          assert.equal(await item.getAttribute('aria-pressed'),'true')
          assert.equal(await p.locator('#groups button[aria-pressed="true"]').count(),1)
          assert.equal(await p.locator('#topic').inputValue(),key)
          assert.equal(await p.locator('#list .row').count(),+await item.locator('small').innerText())
          assert.equal(await p.locator('#topic').evaluate(e=>e===document.activeElement),false)
          assert.equal(await p.locator('#fieldMenu').evaluate(e=>e.open),true)
          assert.match(p.url(),/#fields$/)
        }
      }
    }
    await p.locator('#groups button[value="cs"]').click()
    assert.equal(await p.locator('#list .row').count(),seed.filter(p=>p.full_name.startsWith('Myles-CS-Research/')).length)
    await p.locator('#lang').click()
    await check()
    assert.equal(await p.locator('#topic').inputValue(),'cs')
    await p.locator('#fieldMenu summary').click()
    await p.waitForURL(/fields=0.*#projects$/)
    await p.reload()
    await p.waitForSelector('#list .row')
    assert.equal(await p.locator('#fieldMenu').evaluate(el=>el.open),false)
    await p.locator('#fieldMenu summary').click()
    await check()
    await p.goto(base+'atlas.html?topic=ai#projects')
    await check()
    assert.equal(await p.locator('#groups button[value="ai"]').getAttribute('aria-pressed'),'true')
    await p.locator('#q').fill('Cijian')
    assert.equal(await p.locator('#list .row').count(),0)
    await p.locator('#groups button[value="apps"]').click()
    assert.equal(await p.locator('#q').inputValue(),'Cijian')
    assert.equal(await p.locator('#list .row').count(),1)
    await p.locator('#reset').click()
    assert.equal(await p.locator('#list .row').count(),seed.length)
    await p.locator('#pins').click()
    await p.locator('#groups button[value="math"]').click()
    assert.equal(await p.locator('#pins').getAttribute('aria-pressed'),'true')
    assert.equal(await p.locator('#list .row').count(),seed.filter(p=>p.pin && p.full_name.startsWith('Myles-Math-Research/')).length)
    await p.locator('#reset').click()
    await p.goto(base+'atlas.html#'+seed[0].name)
    await p.reload()
    await p.waitForSelector('#list .row')
    assert.equal(await p.locator('#name').innerText(),seed[0].name)
    assert.equal(new URL(p.url()).hash,'#'+seed[0].name)
    const id='field-biology', second='field-some-new-study',long='field-'+'x'.repeat(44)
    catalog=[...seed,project('Myles-Li','one',id),project('Myles-Li','two',second),
      project('Myles-Li','third',second),project('Myles-Li','long-field-name',long)]
    await p.goto(base+'atlas.html?lang=zh#fields')
    await check()
    const card=p.locator('#groups button[value="'+id+'"]')
    assert.match(await card.innerText(),/生物学/)
    assert.equal(await card.locator('small').innerText(),'1')
    assert.equal(await p.locator('#groups button[value="'+second+'"] small').innerText(),'2')
    assert.match(await p.locator('#lang').getAttribute('href'),/#fields$/)
    await p.locator('#lang').click()
    await check()
    assert.match(await card.innerText(),/Biology/)
    await card.click()
    assert.equal(await p.locator('#topic').inputValue(),id)
    assert.deepEqual(await p.locator('#list .row').evaluateAll(rows=>rows.map(r=>r.dataset.name)),['one'])
    assert.equal(await p.locator('#fieldMenu').evaluate(el=>el.open),true)
    assert.match(p.url(),/topic=field-biology#fields$/)
    await p.reload()
    await p.waitForSelector('#list .row')
    assert.equal(await p.locator('#list .row').count(),1)
    await p.locator('#reset').click()
    assert.equal(await p.locator('#list .row').count(),catalog.length)
    await p.locator('#q').fill('生物学')
    assert.equal(await p.locator('#list .row').count(),1)
    for(let i=0;i<32;i++)catalog.push(project('Myles-Li','sample'+i,'field-trial-'+i))
    for(const width of [320,360,390,550,820,1366]){
      await p.setViewportSize({width,height:880})
      await p.goto(base+'atlas.html?lang=zh#fields')
      await check()
      assert.equal(await p.locator('#groups button[value^="field-trial-"]').count(),32)
    }
    assert.deepEqual(errors,[])
    console.log(n+' field views passed. Both languages, filters, direct links, first project, unknown field, and 32 more fields.')
  }finally{await browser.close()}
}
exercise().catch(e=>{console.error(e);process.exitCode=1})
