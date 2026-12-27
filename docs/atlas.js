'use strict'
const el=id=>document.getElementById(id)
const params=new URLSearchParams(location.search)
const zh=params.get('lang')==='zh'
const t=(en,cn)=>zh?cn:en
const url=p=>'https://github.com/Myles-Li/'+p.name
if(zh){
  document.documentElement.lang='zh-CN'
  document.title='天秤座 · Myles'
  for(const n of document.querySelectorAll('[data-cn]')) n.textContent=n.dataset.cn
  el('index').href='https://github.com/Myles-Li/Myles-Li/blob/orbits/README.zh.md'
  el('whitehole').href='./?lang=zh'
  el('notes').href='https://github.com/Myles-Li/Myles-Li/blob/main/whitehole/README.zh.md'
  el('lang').textContent='English'
  el('q').placeholder='搜索项目'
  for(const [key,text] of Object.entries({q:'搜索项目',language:'主要语言',sort:'排序',map:'天秤座星图'}))
    el(key).setAttribute('aria-label',text)
}
let all=[],shown=[],current,deck=[]
const points=new Map()
const create=tag=>document.createElement(tag)
function choose(p){
  if(!p)return
  current=p
  el('selection').hidden=false
  el('name').textContent=p.name
  el('repo').href=el('name').href=url(p)
  el('kind').textContent=[p.pin?p.star+t(' Librae',' 星')+' · '+t('Pin ','置顶 ')+p.pin:t('Project','项目'),p.language,'☆ '+p.stars,p.pushed.slice(0,10)].join('    ·    ')
  el('desc').textContent=p.description
  for(const [entry,point] of points)point.setAttribute('aria-pressed',String(entry===p))
  for(const row of el('list').children)row.classList.toggle('active',row.dataset.name===p.name)
  const pins=el('pins').getAttribute('aria-pressed')==='true'
  function address(cn){
    const query=new URLSearchParams()
    if(cn)query.set('lang','zh')
    if(pins)query.set('pins','1')
    return (query.size?'?'+query:'')+'#'+p.name
  }
  history.replaceState(null,'',location.pathname+address(zh))
  el('lang').href='atlas.html'+address(!zh)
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
    node.onclick=()=>choose(p)
    points.set(p,node)
    el('map').append(node)
  }
  const pins=all.filter(p=>p.pin).sort((a,b)=>a.pin-b.pin)
  const xy=p=>p.x+' '+p.y
  el('lines').setAttribute('d',[[0,1],[1,2],[2,3],[3,0],[2,4],[4,5]]
    .filter(([a,b])=>pins[a]&&pins[b]).map(([a,b])=>'M'+xy(pins[a])+'L'+xy(pins[b])).join(''))
}
function update(){
  const q=el('q').value.toLowerCase().trim()
  const lang=el('language').value
  const onlyPins=el('pins').getAttribute('aria-pressed')==='true'
  shown=all.filter(p=>(!onlyPins||p.pin)&&(!lang||p.language===lang)&&
    (p.name+' '+p.description).toLowerCase().includes(q))
  if(el('sort').value==='stars')shown.sort((a,b)=>b.stars-a.stars)
  else if(onlyPins)shown.sort((a,b)=>a.pin-b.pin)
  deck=[]
  for(const [p,node] of points){
    node.disabled=!shown.includes(p)
    node.classList.toggle('dim',node.disabled)
  }
  el('list').replaceChildren()
  for(const p of shown){
    const row=create('div'),pick=create('button'),mark=create('span'),meta=create('small'),go=create('a'),time=create('time')
    row.className='row'
    row.dataset.name=p.name
    mark.textContent=p.star||'·'
    pick.append(mark,p.name)
    pick.onclick=()=>{choose(p);el('name').focus({preventScroll:true});el('hero').scrollIntoView({block:'start'})}
    time.textContent=' · '+p.pushed.slice(0,10)
    meta.append(p.language+'  ☆ '+p.stars,time)
    go.href=url(p)
    go.setAttribute('aria-label',p.name+' GitHub')
    go.textContent='↗'
    row.append(pick,meta,go)
    el('list').append(row)
  }
  el('selection').hidden=!shown.length
  el('random').hidden=shown.length<2
  if(!shown.length)el('list').textContent=onlyPins && !all.some(p=>p.pin)
    ? t('No pinned projects','暂无置顶项目') : t('No matching projects','没有匹配项目')
  const stars=shown.reduce((s,p)=>s+p.stars,0)
  const section=onlyPins?t(' pinned project',' 个置顶项目'):t(' public project',' 个公开项目')
  const projects=document.createElement('span')
  projects.textContent=shown.length+section+(shown.length===1?'':t('s',''))
  const received=document.createElement('span')
  received.textContent=t(stars+(stars===1?' star':' stars'),'收到 '+stars+' 个星标')
  el('count').replaceChildren(projects,received)
  choose(shown.includes(current)?current:shown[0])
}
el('random').onclick=()=>{
  if(!deck.length)deck=shown.filter(p=>p!==current)
  choose(deck.splice(Math.floor(Math.random()*deck.length),1)[0])
}
el('pins').onclick=()=>{
  el('pins').setAttribute('aria-pressed',String(el('pins').getAttribute('aria-pressed')!=='true'))
  update()
}
el('sort').onchange=el('language').onchange=el('q').oninput=update
async function load(){
  const res=await fetch('https://raw.githubusercontent.com/Myles-Li/Myles-Li/orbits/catalog.json',{signal:AbortSignal.timeout(9000)})
  if(!res.ok)throw Error()
  all=(await res.json()).filter(p=>/^[\w.-]+$/.test(p.name)&&!['.','..'].includes(p.name)&&Number.isFinite(p.x)&&Number.isFinite(p.y))
  if(!all.length)throw Error()
  el('language').add(new Option(t('All languages','全部语言'),''))
  for(const lang of [...new Set(all.map(p=>p.language))].sort())el('language').add(new Option(lang+' · '+all.filter(p=>p.language===lang).length,lang))
  if(params.get('pins')==='1')el('pins').setAttribute('aria-pressed','true')
  current=all.find(p=>p.name===location.hash.slice(1))
  plot()
  update()
  el('tools').hidden=false
}
load().catch(()=>{
  el('count').textContent=t('Could not load the sky.','星图暂时无法加载。')
  const a=create('a')
  a.href=el('index').href
  a.textContent=t('Open the project index on GitHub ↗','在 GitHub 查看项目表 ↗')
  el('guide').replaceChildren(a)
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
