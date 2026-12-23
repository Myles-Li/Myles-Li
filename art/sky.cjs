// Build the original star field once with Node and ffmpeg. Nothing here runs in a visitor's browser.
const {execFileSync} = require('node:child_process')
const {floor, exp, sin, hypot, pow, max, min} = Math
const scale = 2, w = 1000*scale, h = 354*scale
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
  const fade=smooth((x-180)/240)*smooth((300-y)/96)
  return fade*max(0,(cloud*.56+knots*.78)*(1-.93*vein))*(.84+.23*grain)
}
for(let j=0,p=0;j<h;j++)for(let i=0;i<w;i++){
  const x=i/scale,y=j/scale
  const violet=exp(-pow((x-665)/250,2)-pow((y-147)/170,2))
  const amber=smooth((x-580)/220+.17*noise(x/38,y/38))
  const gas=dust(x,y)*(31+random()*21+random()**12*78)
  const base=smooth((300-y)/100)*smooth(x/440)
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
// Dawn seen from orbit. The layered falloffs approximate the light scattered
// near the limb. Stretch the cloud detail in the direction of the horizon.
const square=x=>x*x
for(let i=0;i<w;i++){
  const x=i/scale
  const limb=288+square(x-695)/3550
  const dx=x-882
  const east=exp(-square(dx/78)), scatter=exp(-square(dx/273))
  const transmission=smooth((x-122)/460)
  for(let j=0;j<h;j++){
    const p=3*(j*w+i),y=j/scale
    const d=limb-y
    const g=exp(-max(d,0)/9)*transmission
    const blue=exp(-max(0,d)/21)*transmission*(.25+.75*scatter)
    const orange=exp(-max(0,d)/25)*east
    const edge=(.33+scatter*.67)*transmission
    const radius=hypot(dx,d+1.4)
    const halo=exp(-radius/18)+1.35*exp(-radius/3.8)
    const glint=exp(-Math.abs(dx)/43-square((d+.55)/.72))
    const shine=exp(-square(d/.68))*edge
    let r=3*g+19*blue+92*orange+149*shine+164*halo+120*glint
    let a=29*g+33*blue+45*orange+163*shine+113*halo+72*glint
    let b=54*g+91*blue+7*orange+120*shine+65*halo+22*glint
    if(d<0){
      // Project cloud bands into the foreshortened surface and graze their tops.
      const u=x/71,v=Math.sqrt(-d)*1.09
      const curl=wisps(u*.8,v*.43,5)
      const local=wisps(u+.49*curl,v+.78*curl,7)
      const clouds=pow(max(0,.85+local+.34*curl),2)*edge
      const depth=exp(d/4),reflection=exp(-square(dx/(24-.79*d)) + d/32)
      const cool=exp(d/38)*transmission,high=clouds*exp(d/29)
      const lit=clouds*exp(d/15)*east
      r=r*depth+high*39+lit*130+reflection*45+6*cool
      a=a*depth+high*60+lit*61+reflection*28+17*cool
      b=b*depth+high*91+lit*7+reflection*8+48*cool
      const shore=exp(-square((wisps(u,v*.31,5)-.22)/.12))
      const lamps=shore*pow(random(),8)*180*smooth((-d-9)/20)*edge
      r+=lamps;a+=lamps*.72;b+=lamps*.34
    }
    const sky=smooth(d+1)
    const fade=smooth((354-y)/31)
    const light=fade*(.98+random()*.04)
    pixels[p]=2+(pixels[p]-2)*sky+r*light
    pixels[p+1]=4+(pixels[p+1]-4)*sky+a*light
    pixels[p+2]=10+(pixels[p+2]-10)*sky+b*light
  }
}
const rgb=Buffer.from(pixels.map(v=>min(255,v+.5)))
execFileSync('ffmpeg',['-hide_banner','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',w+'x'+h,
  '-i','pipe:0','-frames:v','1','-c:v','libwebp','-quality','90','-y','docs/sky.webp'],{input:rgb})
