// Offline, original procedural landscape for the narrow profile. Run with Node and FFmpeg.
const {execFileSync} = require('node:child_process')
const {abs, exp, min, max, sin, cos, floor, sqrt, hypot} = Math
const scale=1.6, w=1000*scale, h=500*scale
const rgb=new Float32Array(w*h*3)
let state=0x4c494252
function rand(){
  state=(Math.imul(state,1664525)+1013904223)>>>0
  return state/4294967296
}
const table=Float32Array.from({length:256*256},()=>rand()-.5)
function sample(i,j){return table[(i&255)+((j&255)<<8)]}
function noise(x,y){
  const i=floor(x), j=floor(y)
  let u=x-i, v=y-j
  u*=u*(3-2*u)
  v*=v*(3-2*v)
  return (1-v)*((1-u)*sample(i,j)+u*sample(i+1,j))+v*((1-u)*sample(i,j+1)+u*sample(i+1,j+1))
}
function mist(x,y,n=7){
  let weight=1, sum=0
  for(let k=0;k<n;k++){
    sum+=weight*noise(x,y)
    const t=1.53*x+1.35*y
    y=1.53*y-1.35*x+26
    x=t+11
    weight*=.62
  }
  return sum
}
const sq=x=>x*x
const bell=x=>exp(-x*x)
const smooth=x=>{x=max(0,min(x,1));return x*x*(3-2*x)}

// A broken dust lane and two concentrations of stars behind the constellation.
function sky(x,y,p){
  const u=x/119,v=y/99
  const warp=mist(u*.97,v,5)
  const z=y-165+.61*(x-672)+warp*71+9*sin(x/40)
  const knots=mist(u+.85*warp,2.18*v+1.1*warp,8)
  const grain=mist(4*u+.2*knots,5*v+knots,4)
  const shadow=.10+.9*smooth(abs(z+62*knots-8*grain+4)/41)
  const band=bell(z/95)*(.68+smooth(.4+knots))
  const wisps=bell(z/53)*max(0,1+knots+.58*grain)**2.3
  const fade=smooth((x-232)/302)
  const dust=fade*shadow*(.48*band+.95*wisps)*(.90+.33*grain)
  const blue=bell((x-649)/221)*bell((y-162)/199)
  const warm=smooth((x-635)/237+.09*grain)
  const light=dust*(43+31*rand()+rand()**11*69)
  rgb[p]=1+blue*10+light*(.53+.78*warm)
  rgb[p+1]=2+blue*17+light*(.84+.04*warm)
  rgb[p+2]=5+blue*31+light*(1.33-.62*warm)
}
for(let j=0,p=0;j<h;j++)for(let i=0;i<w;i++,p+=3)sky(i/scale,j/scale,p)
function fleck(x,y,energy,spread,red,green,blue){
  const r=Math.ceil(spread*2)
  for(let j=max(0,floor(y)-r);j<min(h,y+r+1);j++)
    for(let i=max(0,floor(x)-r);i<min(w,x+r+1);i++){
      const p=3*(j*w+i), g=energy*exp(-(sq(i-x)+sq(j-y))/sq(spread))
      rgb[p]+=g*red
      rgb[p+1]+=g*green
      rgb[p+2]+=g*blue
    }
}
for(let n=0;n<40500;n++){
  const x=rand()*w,y=rand()*h,a=rand()**9
  const density=.25+min(2,rgb[3*(floor(x)+w*floor(y))+1]/66)
  const power=(.11+a)*density*134*(.43+.57*smooth(x/w*2.4))
  const warm=rand()<.28
  fleck(x,y,power,.48+.53*a,warm?1.2:.81,1,warm?.83:1.35)
  if(a>.81)fleck(x,y,power*.12,2.8,.78,.94,1.26)
}

// Grazing light over the limb. The slope of the projected surface compresses
// the clouds near the horizon. Soft skylight still reaches the night side.
const limb=x=>1720-sqrt(1380**2-sq(x-940))
for(let i=0;i<w;i++){
  const x=1000-i/scale, dx=x-820, horizon=limb(x)
  const zone=bell(dx/260), sun=bell(dx/83)
  const trans=smooth((x-88)/469)
  for(let j=0;j<h;j++){
    const y=j/scale, p=3*(j*w+i)
    const d=horizon-y
    const rim=exp(-max(0,d)/8)*trans
    const air=exp(-max(0,d)/34)*trans*(.21+.79*zone)
    const fire=exp(-max(0,d)/45)*sun
    const dist=hypot(dx,d+2)
    const halo=exp(-dist/27)+1.5*exp(-dist/6)
    const edge=(.3+.7*zone)*trans
    const gleam=bell(d/1.15)*edge
    const flare=exp(-abs(dx)/63)*bell((d+1)/1.55)
    let r=10*rim+28*air+120*fire+98*gleam+200*halo+129*flare
    let g=54*rim+48*air+74*fire+115*gleam+132*halo+92*flare
    let b=119*rim+96*air+25*fire+104*gleam+73*halo+57*flare
    if(d<0){
      const u=x/88,v=sqrt(-d)*.81
      const swirl=mist(u,v*.44,5)
      const local=mist(u+swirl*.65,v+.77*swirl,7)
      const clouds=max(0,.83+1.7*local+.54*swirl)**2.4
      const scatter=clouds*(.41+.59*zone)*trans
      const depth=exp(d/4.5),reflection=bell(dx/(36-.65*d))*exp(d/92)
      const dusk=exp(d/86), blue=trans*(.25+.75*dusk)
      const high=scatter*exp(d/76),lit=scatter*exp(d/37)*sun
      r=r*depth+high*40+lit*109+reflection*(22+39*clouds)+5*blue
      g=g*depth+high*62+lit*55+reflection*(14+18*clouds)+18*blue
      b=b*depth+high*91+lit*8+reflection*7+45*blue
      // Light clusters follow contours on the dark side, away from the glint.
      const land=mist(u*.91-6,v*.32,6)
      const shore=bell((land-.14)/.16)
      const cities=shore*smooth(.46+2.1*mist(u*3,v*1.5,6))
      const lamps=cities*(16+210*rand()**6)*trans*smooth((-d-28)/40)
      r+=lamps;g+=lamps*.70;b+=lamps*.36
    }
    const bg=smooth(d+1)
    const grain=.98+.04*rand()
    rgb[p]=1+(rgb[p]-1)*bg+r*grain
    rgb[p+1]=2+(rgb[p+1]-2)*bg+g*grain
    rgb[p+2]=5+(rgb[p+2]-5)*bg+b*grain
  }
}
const pixels=Buffer.from(rgb.map(v=>min(255,v+.5)))
execFileSync('ffmpeg',['-hide_banner','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',w+'x'+h,
  '-i','pipe:0','-frames:v','1','-c:v','libwebp','-quality','90','-y','art/horizon.webp'],{input:pixels})
