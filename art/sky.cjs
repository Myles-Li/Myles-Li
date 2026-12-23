// Build the original star field once with Node and ffmpeg. Nothing here runs in a visitor's browser.
const {execFileSync} = require('node:child_process')
const {floor, exp, sin, hypot, pow, max, min} = Math
const scale = 2, w = 1000*scale, h = 480*scale
const pixels = new Float32Array(w*h*3)
let seed = 0x4d796c65
function random(){
  seed = (Math.imul(seed,1664525)+1013904223)>>>0
  return seed/4294967296
}
const lut = Float32Array.from({length:65536},()=>random()-.5)
function grid(i,j){return lut[(i&255)+((j&255)<<8)]}
function noise(x,y){
  const i=floor(x),j=floor(y)
  let u=x-i,v=y-j
  u*=u*(3-2*u); v*=v*(3-2*v)
  return (1-v)*(grid(i,j)*(1-u)+grid(i+1,j)*u)+v*(grid(i,j+1)*(1-u)+grid(i+1,j+1)*u)
}
function wisps(x,y,octaves){
  let a=1,f=0
  for(let k=0;k<octaves;k++){
    f+=a*noise(x,y)
    const t=x
    x=1.72*x+1.04*y+61; y=1.72*y-1.04*t+94
    a*=.64
  }
  return f
}
const smooth=x=>{x=min(max(0,x),1);return x*x*(3-2*x)}
function dust(x,y){
  const u=x/104,v=y/84,bend=wisps(u,v,5)
  const d=y-140+.42*(x-630)+bend*68+13*sin(x/68)
  const f=wisps(.85*u+2*bend,2*v+4+bend,8)
  const grain=wisps(4*u+.1*bend,6*v+.6*f,5)
  const cloud=exp(-d*d/8800)*(.55+smooth(.5+f))
  const knots=exp(-d*d/2000)*pow(max(0,.87+f+.6*grain),2.3)
  const vein=exp(-.033*max(0,Math.abs(d+38*f-16*grain)-5))
  const fade=smooth((x-44)/364)*smooth((348-y)/92)
  return fade*max(0,(cloud*.56+knots*.78)*(1-.93*vein))*(.84+.23*grain)
}
for(let j=0,p=0;j<h;j++)for(let i=0;i<w;i++){
  const x=i/scale,y=j/scale
  const violet=exp(-pow((x-665)/250,2)-pow((y-147)/170,2))
  const amber=smooth((x-580)/220+.17*noise(x/38,y/38))
  const gas=dust(x,y)*(31+random()*21+random()**12*78)
  const base=smooth((434-y)/136)*smooth(x/334)
  pixels[p++]=2+violet*base*10+gas*(.44+amber*.93)
  pixels[p++]=4+violet*base*12+gas*(.79+amber*.03)
  pixels[p++]=10+violet*base*23+gas*(1.32-amber*.68)
}
// Small points in the disk and a sparse foreground with a diffraction pattern.
for(let n=0;n<31500;n++){
  const x=random()*w,y=random()*h,g=dust(x/scale,y/scale)
  const level=pow(random(),7)
  const power=(.12+level)*(.28+g)*142*smooth((h-y)/110)*(.1+.9*smooth(x/355/scale))
  const r=level>.97?6:2
  const warm=random()>.66
  for(let j=max(0,floor(y)-r);j<min(h,y+r+1);j++)for(let i=max(0,floor(x)-r);i<min(w,x+r+1);i++){
    const p=3*(j*w+i),a=(i-x)**2,b=(j-y)**2
    const flux=power*(exp(-(a+b)/(.41+level*.81))+.13*level*exp(-(a+b)/8))
    pixels[p]+=flux*(warm?1.18:.73)
    pixels[p+1]+=flux*.98
    pixels[p+2]+=flux*(warm?.84:1.4)
  }
}
// A low sunrise seen along a great circle. Work in kilometres on a fictitious
// globe, then project the surface, airglow and cloud tops into the same frame.
const square=x=>x*x
const cx=871,cy=2020,R=1748
const sun=Math.asin((790-cx)/R)
for(let i=0;i<w;i++){
  // Reflect the globe only, keeping the Milky Way and stars in place.
  const x=1000-i/scale
  for(let j=0;j<h;j++){
    const p=3*(j*w+i),y=j/scale
    const d=hypot(x-cx,cy-y)-R
    const longitude=Math.atan2(x-cx,cy-y)*R
    const dx=longitude-sun*R
    const east=exp(-square(dx/140)), scatter=exp(-square(dx/495))
    const edge=.33+scatter*.67
    const blue=exp(-max(0,d)/27)*(.14+.86*scatter)
    const air=exp(-max(d,0)/5)*edge
    const orange=exp(-max(d,0)/28)*east
    const radius=hypot(dx,d-1)
    const halo=exp(-radius/17)+1.72*exp(-radius/3.3)
    const glint=exp(-Math.abs(dx)/38-square((d-.66)/.65))
    const shine=exp(-square(d/.8))*edge
    let r=7*air+15*blue+98*orange+149*shine+203*halo+120*glint
    let a=62*air+32*blue+47*orange+175*shine+149*halo+72*glint
    let b=132*air+92*blue+8*orange+123*shine+105*halo+22*glint
    if(d<0){
      const u=longitude/87, v=Math.sqrt(-d)*.79
      const warp=wisps(u*.72,v*.46,5)
      const curl=wisps(u+.43*warp,v+.69*warp,7)
      const local=wisps(u*2+1.6*curl,v*2.7+1.2*warp,6)
      const clouds=pow(max(0,.59+curl+.28*local+.22*warp),1.85)
      const depth=exp(d/4),reflection=exp(-square(dx/(46-.93*d)) + d/60)
      const cool=exp(d/127)*edge,high=clouds*exp(d/96)*edge
      const lit=clouds*exp(d/36)*east
      r=r*depth+high*43+lit*122+reflection*(42+54*clouds)+8*cool
      a=a*depth+high*66+lit*65+reflection*(27+31*clouds)+26*cool
      b=b*depth+high*102+lit*13+reflection*(13+13*clouds)+67*cool
      const land=wisps(u*1.75+17,v*.56,8)
      const shore=exp(-square((land-.05)/.075))
      const city=pow(max(0,.75+wisps(u*5,v*2.7,5)),2)
      const lamps=smooth((416-y)/70)*shore*city*(7+pow(random(),7)*350)*smooth((-d-13)/44)
      r+=lamps;a+=lamps*.68;b+=lamps*.34
    }
    const sky=smooth(d+1)
    const fade=.095+.905*smooth((440-y)/68)
    const shade=1-.62*exp(-square((x-845)/350)-square((y-350)/27))
    const light=fade*shade*(.96+random()*.08)
    pixels[p]=2+(pixels[p]-2)*sky+r*light
    pixels[p+1]=4+(pixels[p+1]-4)*sky+a*light
    pixels[p+2]=10+(pixels[p+2]-10)*sky+b*light
  }
}
const rgb=Buffer.from(pixels.map(v=>min(255,v+.5)))
execFileSync('ffmpeg',['-hide_banner','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',w+'x'+h,
  '-i','pipe:0','-frames:v','1','-c:v','libwebp','-quality','90','-y','docs/sky.webp'],{input:rgb})
