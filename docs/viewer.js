'use strict'
const el = id => document.getElementById(id)
const field = el('field')
const zh = new URLSearchParams(location.search).get('lang') === 'zh'
const t = (en,cn) => zh ? cn : en
if(zh) {
  document.documentElement.lang='zh-CN'
  document.title='白洞 · Myles'
  for(const node of document.querySelectorAll('[data-cn]')) node.textContent=node.dataset.cn
  el('language').href='./'
  el('atlas').href='atlas.html?lang=zh'
  el('process').href=el('notes').href='https://github.com/Myles-Li/Myles-Li/blob/main/whitehole/README.zh.md'
  el('cover').alt='层层白色光环，外缘环绕蓝色和琥珀色的光盘。'
  field.setAttribute('aria-label','白洞。拖动或按方向键改变视角，也可以使用下方的控制栏。')
  el('dismiss').setAttribute('aria-label','关闭项目')
}
const echo = el('echo'), zoom = el('zoom')
const quality = el('quality'), qualityNote = el('quality-note')
const clamp = (x,a,b) => Math.min(b,Math.max(a,x))
let gl, program, scheduled = 0, running = false, last = 0
let phase = .45, tilt = 0, angle = .177, drag = null
let budget = matchMedia('(max-width: 840px)').matches ? 132000 : 270000
let slow = 0, ready = false
let liveHD = false, still = false, stillTimer = 0, fence = null, lastDraw = 0
const uniforms = {}
function showQuality(){
  quality.setAttribute('aria-pressed',String(liveHD))
  const note=liveHD ? t('Full detail · May lower frame rate','持续高清 · 帧率可能降低')
    : t(running?'Auto · Pause for full detail':'Auto · Full detail when paused','自动画质 · 暂停时显示高清')
  if(qualityNote.textContent!==note) qualityNote.textContent=note
}
function compile(kind, source) {
  const shader = gl.createShader(kind)
  gl.shaderSource(shader, '#version 300 es\nprecision highp float;\n'+source)
  gl.compileShader(shader)
  gl.attachShader(program,shader)
  gl.deleteShader(shader)
}
function fit(detail) {
  const pixels = detail ? (innerWidth < 840 ? 720000 : 1960000) : budget
  const scale = Math.min(2,devicePixelRatio,Math.sqrt(pixels/(innerWidth*innerHeight)))
  const width = Math.max(1,Math.floor(innerWidth*scale))
  const height = Math.max(1,Math.floor(innerHeight*scale))
  if(field.width===width && field.height===height)return
  field.width = width
  field.height = height
  gl.viewport(0,0,width,height)
}
function paint() {
  const aspect = field.width/field.height
  gl.uniform2f(uniforms.resolution,field.width,field.height)
  gl.uniform2f(uniforms.origin,.5,aspect < .9 ? .59 : .5)
  const params = {phase,tilt,angle,spin:1,zoom:zoom.value/100*Math.min(1.07,aspect*1.06),warpStrength:echo.value/100}
  for (const key in params) gl.uniform1f(uniforms[key],params[key])
  gl.drawArrays(gl.TRIANGLES,0,3)
}
// Only Auto needs a delayed full-detail frame after interaction stops.
function sharpen(){
  clearTimeout(stillTimer)
  if(liveHD || running || drag)return
  stillTimer=setTimeout(()=>{
    if(!ready || liveHD || running || drag)return
    still=true
    schedule()
  },260)
}
function schedule(){
  if(!scheduled && ready && !document.hidden && document.hasFocus()) scheduled=requestAnimationFrame(tick)
}
function kick(){
  clearTimeout(stillTimer)
  still=false
  schedule()
}
// Poll without blocking. Coalesce input while the previous HD draw is in flight.
function gpuReady(){
  if(!fence)return true
  const status=gl.clientWaitSync(fence,0,0)
  if(status===gl.TIMEOUT_EXPIRED)return false
  gl.deleteSync(fence)
  fence=null
  return !gl.isContextLost()
}
function tick(now){
  scheduled = 0
  if(document.hidden || !document.hasFocus() || !program || !ready) return
  const detail=liveHD || still
  const dt = now - last
  if(detail ? lastDraw && now-lastDraw < 64 : running && last && dt < 48) return schedule()
  if(!gpuReady())return schedule()
  if(running && last){
    phase = (phase+Math.min(dt,100)*.00062)%(2*Math.PI)
    if(!liveHD){
      slow = dt>88 ? slow+1 : 0
      if(slow>6 && budget>88000) {budget=Math.floor(budget*.68);slow=0}
    }
  }
  last=lastDraw=now
  fit(detail)
  paint()
  if(detail){
    fence=gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE,0)
    gl.flush()
  }
  if(running) schedule()
  else if(!detail) sharpen()
}
function play(on) {
  running=on
  showQuality()
  el('pause').textContent=on?t('Pause','暂停'):t('Play','继续')
  el('status').textContent=on?t('Live','实时'):t('Paused','已暂停')
  last=0
  kick()
}
function fallback(){
  cancelAnimationFrame(scheduled)
  clearTimeout(stillTimer)
  scheduled=0
  fence=null
  running=false
  ready=false
  program=null
  field.hidden=true
  el('cover').hidden=false
  el('controls').hidden=el('hint').hidden=true
  el('start').hidden=true
  el('intro').hidden=el('credit').hidden=false
  el('message').textContent=t('Live rendering is unavailable here. The still view and project explorer still work.',
    '当前设备无法实时渲染。你仍然可以看静态画面或浏览项目。')
  el('status').textContent=t('Preview','预览')
}
el('start').onclick=async()=>{
  el('start').disabled=true
  el('start').textContent=t('Preparing…','准备中…')
  try{
    const result=await fetch('./field.glsl?v=3')
    if(!result.ok) throw Error('Shader unavailable')
    const source=await result.text()
    gl=field.getContext('webgl2',{alpha:false,antialias:false,depth:false,stencil:false,powerPreference:'low-power',failIfMajorPerformanceCaveat:true})
    if(!gl) throw Error('No hardware WebGL2')
    const parallel = gl.getExtension('KHR_parallel_shader_compile')
    program=gl.createProgram()
    compile(gl.VERTEX_SHADER,'void main(){vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(p*2.-1.,0.,1.);}')
    compile(gl.FRAGMENT_SHADER,source)
    gl.linkProgram(program)
    if(parallel){
      while(program && !gl.getProgramParameter(program,parallel.COMPLETION_STATUS_KHR))
        await new Promise(resolve=>setTimeout(resolve,45))
    }
    if(!program)return
    if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program))
    gl.useProgram(program)
    for(const key of ['phase','resolution','origin','tilt','angle','spin','zoom','warpStrength'])
      uniforms[key]=gl.getUniformLocation(program,key)
    ready=true
    field.hidden=false
    el('intro').hidden=el('cover').hidden=el('credit').hidden=true
    el('controls').hidden=el('hint').hidden=false
    if(matchMedia('(pointer:coarse)').matches) el('hint').textContent=t('Drag to tilt · Slide to zoom','拖动改变视角 · 滑动缩放')
    play(!document.hidden && document.hasFocus())
  }catch(err){ console.warn(err.message); fallback() }
}
field.addEventListener('webglcontextlost',fallback)
addEventListener('resize',kick)
function syncVisibility(){
  if(!ready)return
  if(document.hidden || !document.hasFocus()){
    if(running && !document.hasFocus())play(false)
    cancelAnimationFrame(scheduled)
    scheduled=0
    clearTimeout(stillTimer)
  }else{
    last=0
    kick()
  }
}
document.addEventListener('visibilitychange',syncVisibility)
addEventListener('blur',syncVisibility)
addEventListener('focus',syncVisibility)
quality.onclick=()=>{
  liveHD=!liveHD
  slow=0
  showQuality()
  clearTimeout(stillTimer)
  still=!running && !drag && !liveHD
  schedule()
}
el('pause').onclick=()=>play(!running)
el('reset').onclick=()=>{angle=.177;tilt=0;phase=.45;zoom.value=100;echo.value=67;kick()}
echo.oninput=zoom.oninput=kick
field.onpointerdown=e=>{
  if(drag) return
  field.setPointerCapture(e.pointerId)
  drag={x:e.clientX,y:e.clientY,tilt,angle,id:e.pointerId}
  el('hint').hidden=true
}
field.onpointermove=e=>{
  if(drag?.id!==e.pointerId) return
  tilt=drag.tilt-4*(e.clientX-drag.x)/innerWidth
  angle=clamp(drag.angle+(e.clientY-drag.y)/innerHeight,.065,.72)
  kick()
}
field.onlostpointercapture=()=>{drag=null;if(!running)sharpen()}
field.addEventListener('wheel',e=>{
  if(e.ctrlKey)return
  e.preventDefault()
  zoom.value=Number(zoom.value)-e.deltaY*.09
  kick()
},{passive:false})
addEventListener('keydown',e=>{
  if(e.key==='Escape' && !el('project').hidden){closeProject();return}
  if(!ready || !program || e.target.closest('button,a,input'))return
  if(e.key===' ') play(!running)
  else if(e.key==='ArrowLeft')tilt-=.09
  else if(e.key==='ArrowRight')tilt+=.09
  else if(e.key==='ArrowDown')angle=clamp(angle+.04,.065,.72)
  else if(e.key==='ArrowUp')angle=clamp(angle-.04,.065,.72)
  else return
  e.preventDefault()
  kick()
})
const owners=['Myles-Li','Myles-AI-Research','Myles-Math-Research','Myles-Physics-Research','Myles-CS-Research']
function url(p){
  const name=p?.name
  if(typeof name!=='string'||!/^[\w.-]+$/.test(name)||name==='.'||name==='..')return null
  // Before the organization was added, every catalog entry was personal.
  const path=p.full_name===undefined?'Myles-Li/'+name:p.full_name
  if(!owners.some(owner=>path===owner+'/'+name))return null
  return 'https://github.com/'+path
}
let catalog=[], remaining=[]
function closeProject(){
  el('project').hidden=true
  el('intro').inert=false
  el('shuffle').setAttribute('aria-expanded','false')
  el('shuffle').focus({preventScroll:true})
}
el('dismiss').onclick=closeProject
el('shuffle').onclick=async()=>{
  const button=el('shuffle')
  button.disabled=true
  if(!catalog.length){
    try{
      const res=await fetch('https://raw.githubusercontent.com/Myles-Li/Myles-Li/orbits/catalog.json',{signal:AbortSignal.timeout(4800)})
      if(!res.ok)throw Error()
      catalog=(await res.json()).filter(url)
      if(!catalog.length)throw Error()
    }catch{
      catalog=[{name:'Cijian',full_name:'Myles-Li/Cijian',language:'Java',description:'Floating flashcards for Android.'},
        {name:'first-symbol-memory',full_name:'Myles-AI-Research/first-symbol-memory',language:'Lean',description:'How long can a model remember its first input?'}]
    }
  }
  if(!remaining.length)remaining=catalog.slice()
  const p=remaining.splice(Math.floor(Math.random()*remaining.length),1)[0]
  el('kind').textContent=t('Project · ','项目 · ')+p.language
  el('repo').textContent=p.name
  el('repo').href=url(p)
  el('about').textContent=t(p.en,p.zh)||p.description
  el('intro').inert=true
  el('project').hidden=false
  el('project').scrollTop=0
  button.setAttribute('aria-expanded','true')
  button.textContent=t('Another project ↻','换一个项目 ↻')
  button.disabled=false
  el('dismiss').focus({preventScroll:true})
}
if(location.hash==='#discover')el('shuffle').click()
