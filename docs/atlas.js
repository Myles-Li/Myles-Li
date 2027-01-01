'use strict'
const el=id=>document.getElementById(id)
const params=new URLSearchParams(location.search)
const zh=params.get('lang')==='zh'
const t=(en,cn)=>zh?cn:en
const researchTopics={
  'Myles-AI-Research':'ai',
  'Myles-CS-Research':'cs',
  'Myles-Math-Research':'math',
  'Myles-Physics-Research':'physics'
}
const owners=['Myles-Li',...Object.keys(researchTopics)]
function url(p){
  const name=p?.name
  if(typeof name!=='string'||!/^[\w.-]+$/.test(name)||name==='.'||name==='..')return null
  // Before the organization was added, every catalog entry was personal.
  const path=p.full_name===undefined?'Myles-Li/'+name:p.full_name
  if(!owners.some(owner=>path===owner+'/'+name))return null
  return 'https://github.com/'+path
}
if(zh){
  document.documentElement.lang='zh-CN'
  document.title='天秤座 · Myles'
  for(const n of document.querySelectorAll('[data-cn]')) n.textContent=n.dataset.cn
  el('index').href='https://github.com/Myles-Li/Myles-Li/blob/orbits/README.zh.md'
  el('whitehole').href='./?lang=zh'
  el('lab').href='lab.html?lang=zh'
  el('notes').href='https://github.com/Myles-Li/Myles-Li/blob/main/whitehole/README.zh.md'
  el('lang').textContent='English'
  for(const link of document.querySelectorAll('#projectHead .refs a')){
    if(Object.keys(researchTopics).some(owner=>link.href==='https://github.com/'+owner))
      link.href+='/.github/blob/main/profile/README.zh.md'
  }
  el('q').placeholder='搜索问题或仓库名'
  for(const [key,text] of Object.entries({topic:'研究方向',q:'搜索问题或仓库名',language:'主要语言',sort:'排序',map:'天秤座星图'}))
    el(key).setAttribute('aria-label',text)
}
let all=[],shown=[],current,deck=[]
const points=new Map()
const create=tag=>document.createElement(tag)
// The catalog defines membership and positions. Local notes refine the broad
// research topic with a specific subject, a question and reading links.
const topics={
  ai:t('AI research','AI 研究'),
  memory:t('Architecture & memory','模型架构与记忆'),
  training:t('Training & updates','训练与参数更新'),
  inference:t('Inference & deployment','推理与部署'),
  verification:t('Verification & distillation','核验与蒸馏'),
  decisions:t('Information & decisions','信息与决策'),
  cs:t('Computer science','计算机科学'),
  math:t('Mathematics','数学'), puzzles:t('Puzzles','组合谜题'),
  physics:t('Physics','理论物理'), apps:t('Apps','应用')
}
const aiTopics=new Set(['ai','memory','training','inference','verification','decisions'])
// Personal fields keep their GitHub topic as a stable filter and search key.
const fields=new Map()
const validField=id=>typeof id==='string'&&id.length<=50&&/^field-[a-z][a-z0-9]*(?:-[a-z0-9]+)*$/.test(id)
// Optional translations only. Any valid slug can become a new filter.
const fieldZh={
  economics:'经济学',linguistics:'语言学',chemistry:'化学','computer-science':'计算机科学',
  philosophy:'哲学',astronomy:'天文学',history:'历史学',biology:'生物学',
  psychology:'心理学',sociology:'社会学',geography:'地理学',geology:'地质学',
  statistics:'统计学',engineering:'工程学',medicine:'医学','political-science':'政治学',
  biology:'生物学',ecology:'生态学',neuroscience:'神经科学',geology:'地质学',
  'earth-science':'地球科学','materials-science':'材料科学','cognitive-science':'认知科学',
  'environmental-science':'环境科学',sociology:'社会学',education:'教育学',music:'音乐'
}
const question=p=>p[zh?'zh':'en']||p.description||p.name
const matches=(p,topic)=>!topic||p.topic===topic||
  (topic==='ai'&&aiTopics.has(p.topic))||(topic==='math'&&p.topic==='puzzles')
let browsing=['#projects','#fields'].includes(location.hash)
// The four organization links in the README are shortcuts. Personal projects
// can start a new field with a single explicit field-* topic, even at size 1.
function fieldMark(id) {
  if(Object.values(researchTopics).includes(id)){
    const icon=create('img')
    icon.src='fields/'+id+'.svg'
    icon.alt=''
    icon.loading='lazy'
    return icon
  }
  // A deterministic orbit for any new field. Its appearance never depends
  // on the project count, sort order or language. No topic text enters markup.
  const svg=document.createElementNS('http://www.w3.org/2000/svg','svg')
  svg.setAttribute('viewBox','-28 -28 56 56')
  svg.setAttribute('aria-hidden','true')
  const draw=(tag,attributes)=>{
    const node=document.createElementNS(svg.namespaceURI,tag)
    for(const [key,value] of Object.entries(attributes))node.setAttribute(key,value)
    svg.append(node)
  }
  if(!id){
    draw('path',{d:'M-18 -4L-5 -9L1 -18L16 -5L10 12L-5 -9M-18 -4L-11 18',stroke:'#a4d1ff',fill:'none','stroke-width':1.4})
    for(const [cx,cy] of [[-18,-4],[-5,-9],[1,-18],[16,-5],[10,12],[-11,18]])
      draw('circle',{cx,cy,r:3,fill:cx>5?'#ffc588':'#ddf4ff'})
    return svg
  }
  if(id==='apps'){
    for(const x of [-18,2])for(const y of [-18,2])draw('rect',{
      x,y,width:15,height:15,rx:4,stroke:x===y?'#ffc88b':'#abd9ff','stroke-width':2,fill:'none'
    })
    return svg
  }
  let seed=11
  for(const c of id)seed=(Math.imul(31,seed)+c.charCodeAt(0))>>>0
  const n=3+seed%4, phase=(seed>>>8)%180
  for(let i=0;i<n;i++){
    const transform='rotate('+(phase+i*180/n)+')',color=i%2?'#ffc789':'#9bd2ff'
    draw('ellipse',{rx:22,ry:6+((seed>>>12)%7),transform,fill:'none',stroke:color,'stroke-width':1.5,opacity:.86})
    draw('circle',{cx:i%2?22:-22,cy:0,r:2.3,transform,fill:color})
  }
  draw('circle',{r:2.7,fill:'#fff'})
  return svg
}
function showFields(){
  const ids=[...Object.values(researchTopics),...Array.from(fields.keys()).sort(),'apps','']
  const labels={ai:'AI',cs:t('CS','计算机'),math:t('Math','数学'),physics:t('Physics','物理'),'':t('All','全部')}
  for(const id of ids){
    if(!all.some(p=>matches(p,id)))continue
    const button=create('button'),count=create('small')
    button.value=id
    const name=labels[id]||topics[id]
    button.dataset.label=name
    button.setAttribute('aria-controls','list')
    button.append(fieldMark(id),name,count)
    button.onclick=()=>{
      browsing=true
      el('topic').value=id
      update()
    }
    el('groups').append(button)
  }
  const menu=el('fieldMenu')
  menu.hidden=!el('groups').childElementCount
  // Never steal focus or close the controls on selection. Only an explicit
  // collapse travels in the URL. Initial layout must not change a star link.
  let open=menu.open=location.hash==='#fields'||params.get('fields')!=='0'
  menu.ontoggle=()=>{
    if(open===menu.open)return
    open=menu.open
    browsing=true
    reflect()
  }
}
function updateFields(pool,topic){
  const top=id=>aiTopics.has(id)?'ai':id==='puzzles'?'math':id
  const counts=new Map([['',pool.length]])
  for(const p of pool){
    const id=top(p.topic)
    if(id)counts.set(id,(counts.get(id)||0)+1)
  }
  for(const item of el('groups').children){
    const total=counts.get(item.value)||0, name=item.dataset.label
    item.setAttribute('aria-pressed',String(item.value===top(topic)))
    item.setAttribute('aria-label',t(name+', '+total+(total===1?' project':' projects'),name+'，'+total+' 个项目'))
    item.lastElementChild.textContent=total
  }
}
const exhibits=new Map([
  ['Myles-AI-Research/attention-visibility','attention'],
  ['Myles-AI-Research/first-symbol-memory','memory'],
  ['Myles-CS-Research/output-sensitive-transducers','scan'],
  ['Myles-Math-Research/loopover-nrg-4x4','loops'],
  ['Myles-Physics-Research/kerr-shadow-geometry','kerr']
])
function addFiles(container,p){
  const exhibit=exhibits.get(p.full_name)
  if(exhibit){
    const lab=create('a')
    lab.href=el('lab').href+'#'+exhibit
    lab.textContent=t('Try it','互动演示')
    lab.className='lab-link'
    lab.setAttribute('aria-label',p.name+' · '+lab.textContent)
    container.append(lab)
  }
  for(const [key,label] of [['pdf','PDF'],['lean','Lean']]){
    if(typeof p[key]!=='string')continue
    const parts=p[key].split('/')
    if(parts.some(part=>!part||part==='.'||part==='..'))continue
    const file=create('a')
    file.href=url(p)+'/blob/main/'+parts.map(encodeURIComponent).join('/')
    file.textContent=label
    file.setAttribute('aria-label',p.name+' · '+label)
    container.append(file)
  }
}

function addRow(p){
  const row=create('article'),tags=create('div'),subject=create('span'),facts=create('span')
  row.className='row'
  row.dataset.name=p.name
  tags.className='tags'
  if(p.star){
    const pin=create('b')
    pin.textContent=p.star
    subject.append(pin)
  }
  subject.append(topics[p.topic]||t('Project','项目'))
  facts.textContent=[p.language,p.stars?'☆ '+p.stars:null,p.pushed.slice(0,10)].filter(Boolean).join('  ·  ')
  tags.append(subject,facts)
  const pick=create('button')
  pick.textContent=question(p)
  pick.onclick=()=>{
    browsing=false
    choose(p)
    el('name').focus({preventScroll:true})
    el('hero').scrollIntoView({block:'start'})
  }
  const bar=create('div'),repo=create('a')
  bar.className='refs'
  repo.href=url(p)
  repo.textContent=p.name
  bar.append(repo)
  addFiles(bar,p)
  row.append(tags,pick,bar)
  el('list').append(row)
}

function reflect(){
  function address(cn){
    const query=new URLSearchParams()
    if(cn)query.set('lang','zh')
    if(!el('fieldMenu').open)query.set('fields','0')
    if(el('pins').getAttribute('aria-pressed')==='true')query.set('pins','1')
    if(el('topic').value)query.set('topic',el('topic').value)
    if(el('language').value)query.set('language',el('language').value)
    if(el('sort').value==='stars')query.set('sort','stars')
    // A visitor's search text stays in the page.
    const hash=browsing?(el('fieldMenu').open?'#fields':'#projects'):current?'#'+current.name:''
    return (query.size?'?'+query:'')+hash
  }
  history.replaceState(null,'',location.pathname+address(zh))
  el('lang').href='atlas.html'+address(!zh)
}
function choose(p){
  current=p
  if(!p){reflect();return}
  el('selection').hidden=false
  el('name').textContent=p.name
  el('repo').href=el('name').href=url(p)
  el('kind').textContent=[p.pin?p.star+t(' Librae',' 星')+' · '+t('Pin ','置顶 ')+p.pin:topics[p.topic]||t('Project','项目'),p.language,'☆ '+p.stars,p.pushed.slice(0,10)].join('    ·    ')
  el('desc').textContent=question(p)
  el('material').replaceChildren()
  addFiles(el('material'),p)
  for(const [entry,point] of points)point.setAttribute('aria-pressed',String(entry===p))
  for(const row of el('list').children)row.classList.toggle('active',row.dataset.name===p.name)
  reflect()
}
function plot(){
  for(const p of all){
    const node=create('button')
    node.className='star'
    node.title=p.name
    node.setAttribute('aria-label',(p.star?p.star+' · ':'')+p.name)
    node.style.left=p.x/640*100+'%'
    node.style.top=p.y/300*100+'%'
    if(p.pin){
      node.classList.add('pin')
      node.dataset.star=p.star
      node.style.setProperty('--glow',[1,4].includes(p.pin)?'#ffbc8291':'#87c6ff96')
      const label=create('span')
      label.textContent=p.star
      if([3,5,6].includes(p.pin))label.className='west'
      node.append(create('i'),label)
    }
    node.onclick=()=>{browsing=false;choose(p)}
    points.set(p,node)
    el('map').append(node)
  }
  const pins=all.filter(p=>p.pin).sort((a,b)=>a.pin-b.pin)
  const xy=p=>p.x+' '+p.y
  el('lines').setAttribute('d',[[0,1],[1,2],[2,3],[3,0],[2,4],[4,5]]
    .filter(([a,b])=>pins[a]&&pins[b]).map(([a,b])=>'M'+xy(pins[a])+'L'+xy(pins[b])).join(''))
}
function update(){
  // A longer project name or an empty result can resize the sky above the
  // directory. Keep the controls under the pointer when filtering below it.
  const anchor=browsing&&!el('projects').hidden?el('projects'):null
  const before=anchor?.getBoundingClientRect().top
  if(anchor)anchor.style.setProperty('--overshoot',Math.min(260,Math.max(0,-before))+'px')
  const q=el('q').value.toLowerCase().trim()
  const lang=el('language').value
  const onlyPins=el('pins').getAttribute('aria-pressed')==='true'
  const topic=el('topic').value
  const pool=all.filter(p=>(!onlyPins||p.pin)&&(!lang||p.language===lang)&&
    [p.name,p.description,p.zh,p.en,topics[p.topic],fields.get(p.topic)?.search]
      .join(' ').toLowerCase().includes(q))
  updateFields(pool,topic)
  shown=pool.filter(p=>matches(p,topic))
  el('matches').textContent=shown.length
  el('reset').hidden=!(topic||onlyPins||lang||q||el('sort').value==='stars')
  if(el('sort').value==='stars')shown.sort((a,b)=>b.stars-a.stars)
  else if(onlyPins)shown.sort((a,b)=>a.pin-b.pin)
  deck=[]
  const visible=new Set(shown)
  for(const [p,node] of points){
    node.disabled=!visible.has(p)
    node.classList.toggle('dim',node.disabled)
  }
  el('list').replaceChildren()
  shown.forEach(addRow)
  el('selection').hidden=!shown.length
  el('random').hidden=shown.length<2
  if(!shown.length){
    const note=create('div')
    note.className='empty'
    note.textContent=onlyPins && !all.some(p=>p.pin)
      ? t('No pinned projects','暂无置顶项目') : t('No matching projects','没有匹配项目')
    el('list').append(note)
  }
  const stars=shown.reduce((s,p)=>s+p.stars,0)
  const section=onlyPins?t(' pinned project',' 个置顶项目'):t(' public project',' 个公开项目')
  const projects=document.createElement('span')
  projects.textContent=shown.length+section+(shown.length===1?'':t('s',''))
  const received=document.createElement('span')
  received.textContent=t(stars+(stars===1?' star':' stars'),'收到 '+stars+' 个星标')
  el('count').replaceChildren(projects,received)
  choose(shown.includes(current)?current:shown[0])
  if(anchor && before<innerHeight){
    const shift=anchor.getBoundingClientRect().top-before
    if(Math.abs(shift)>.5)scrollBy({top:shift,behavior:'instant'})
  }
}
el('random').onclick=()=>{
  browsing=false
  if(!deck.length)deck=shown.filter(p=>p!==current)
  choose(deck.splice(Math.floor(Math.random()*deck.length),1)[0])
}
function reset(){
  el('pins').setAttribute('aria-pressed','false')
  el('q').value=el('topic').value=el('language').value=''
  el('sort').value='time'
  update()
}
el('reset').onclick=reset
el('top').onclick=e=>{
  e.preventDefault()
  browsing=false
  reflect()
  el('hero').scrollIntoView({block:'start'})
}
el('pins').onclick=()=>{
  el('pins').setAttribute('aria-pressed',String(el('pins').getAttribute('aria-pressed')!=='true'))
  update()
}
el('tools').addEventListener('focusin',()=>{browsing=true})
el('sort').onchange=el('topic').onchange=el('language').onchange=el('q').oninput=update
async function readJSON(path,ms){
  const res=await fetch(path,{signal:AbortSignal.timeout(ms)})
  if(!res.ok)throw Error()
  return res.json()
}
async function load(){
  const [catalog,local]=await Promise.all([
    readJSON('https://raw.githubusercontent.com/Myles-Li/Myles-Li/orbits/catalog.json',9000),
    readJSON('./projects.json',3500).catch(()=>({}))
  ])
  all=catalog.filter(p=>url(p)&&Number.isFinite(p.x)&&Number.isFinite(p.y))
  if(!all.length)throw Error()
  for(const p of all){
    const note=Object.hasOwn(local,p.name)?local[p.name]:null
    if(note)for(const key of ['topic','en','zh','pdf','lean'])p[key]=note[key]
    else if(p.full_name==='Myles-Li/'+p.name&&validField(p.topic)){
      const slug=p.topic.slice(6)
      const en=slug.replaceAll('-',' ').replace(/\b[a-z]/g,c=>c.toUpperCase())
      const cn=Object.hasOwn(fieldZh,slug)?fieldZh[slug]:''
      fields.set(p.topic,{label:t(en,cn||en),search:[p.topic,en,cn].join(' ')})
    }else if(typeof p.topic!=='string'||!Object.hasOwn(topics,p.topic)){
      p.topic=researchTopics[p.full_name?.split('/')[0]]
    }
  }
  for(const id of [...fields.keys()].sort()){
    topics[id]=fields.get(id).label
  }
  el('language').add(new Option(t('All languages','全部语言'),''))
  for(const lang of [...new Set(all.map(p=>p.language))].sort())el('language').add(new Option(lang+' · '+all.filter(p=>p.language===lang).length,lang))
  el('topic').add(new Option(t('All topics','全部方向'),''))
  for(const [id,name] of Object.entries(topics)){
    const count=all.filter(p=>matches(p,id)).length
    const label=id==='math'?t('Math & puzzles','数学与谜题'):name
    if(count)el('topic').add(new Option(label+' · '+count,id))
  }
  el('topic').hidden=el('topic').length===1
  if(params.get('pins')==='1')el('pins').setAttribute('aria-pressed','true')
  for(const id of ['topic','language','sort']){
    const value=params.get(id)
    if(value && [...el(id).options].some(o=>o.value===value))el(id).value=value
  }
  current=browsing?null:all.find(p=>p.name===location.hash.slice(1))
  showFields()
  plot()
  update()
  el('projects').hidden=false
  const mobile=matchMedia('(max-width:550px)')
  const filters=()=>{
    el('extra').open=!mobile.matches||el('pins').getAttribute('aria-pressed')==='true'||
      el('sort').value==='stars'||el('language').value!==''
  }
  filters()
  mobile.addEventListener('change',filters)
  if(browsing)el('projects').scrollIntoView({block:'start'})
}
load().catch(()=>{
  el('count').textContent=t('Could not load the sky.','星图暂时无法加载。')
  const a=create('a')
  a.href=el('index').href
  a.textContent=t('Open the project index on GitHub ↗','在 GitHub 查看项目表 ↗')
  el('guide').replaceChildren(a)
  el('projects').hidden=false
  el('tools').hidden=true
  el('list').replaceChildren(a.cloneNode(true))
})

async function calendar(){
  const response=await fetch('https://raw.githubusercontent.com/Myles-Li/Myles-Li/orbits/calendar.json',{signal:AbortSignal.timeout(9000)})
  if(!response.ok)return
  const days=Object.entries(await response.json())
  if(days.length!==56||days.some(([,n])=>!Number.isSafeInteger(n)||n<0))return
  const max=Math.max(1,...days.map(d=>d[1]))
  const chart=el('chart')
  const total=days.reduce((s,d)=>s+d[1],0)
  el('total').textContent=t(total+' contributions in 8 weeks','近 8 周贡献 '+total+' 次')
  chart.setAttribute('aria-label',t('Daily contributions','每日贡献'))
  chart.setAttribute('aria-valuemax',days.length)
  let points,day=days.length-1
  function mark(tag,props){
    const item=document.createElementNS('http://www.w3.org/2000/svg',tag)
    for(const [k,v] of Object.entries(props))item.setAttribute(k,v)
    el('bars').append(item)
  }
  function layout(){
    const width=chart.clientWidth
    if(!width)return
    chart.querySelector('svg').setAttribute('viewBox','0 0 '+width+' 94')
    const spacing=(width-14)/(days.length-1)
    points=days.map(([,n],i)=>[7+spacing*i,84-(n?8+62*n/max:0)])
    el('bars').replaceChildren()
    for(const [i,[x,y]] of points.entries()){
      const n=days[i][1]
      if(n)mark('rect',{x:x-1,y,width:2,height:84-y,fill:'url(#beam)'})
      mark('circle',{cx:x,cy:y,r:Math.min(spacing*.32,n?2.6:1.5),fill:n===max?'#ffbc86':n?'#dff4ff':'#6481a1'})
    }
    for(const line of chart.querySelectorAll('polyline'))line.setAttribute('points',points.join(' '))
    select(day)
  }
  function select(i){
    day=Math.max(0,Math.min(days.length-1,i))
    const [date,n]=days[day]
    el('day').textContent=date+'  ·  '+n+t(n===1?' contribution':' contributions',' 次贡献')
    chart.setAttribute('aria-valuenow',day+1)
    chart.setAttribute('aria-valuetext',el('day').textContent)
    el('cursor').setAttribute('cx',points[day][0])
    el('cursor').setAttribute('cy',points[day][1])
  }
  chart.onpointerdown=chart.onpointermove=e=>{
    const box=chart.getBoundingClientRect()
    select(Math.round((e.clientX-box.left-7)/(box.width-14)*(days.length-1)))
  }
  chart.onkeydown=e=>{
    const next={ArrowLeft:day-1,ArrowRight:day+1,ArrowDown:day-1,ArrowUp:day+1,Home:0,End:days.length-1}
    if(Object.hasOwn(next,e.key)){select(next[e.key]);e.preventDefault()}
  }
  el('calendar').hidden=false
  layout()
  new ResizeObserver(layout).observe(chart)
  new IntersectionObserver(([entry])=>chart.classList.toggle('visible',entry.isIntersecting)).observe(chart)
}
calendar().catch(()=>{el('calendar').hidden=true})
