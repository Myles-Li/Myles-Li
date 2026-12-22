// Line 41. Run "node art/tokyo.mjs" from the repository root.
// Pixel art drawn in SVG coordinates. No remote data, web fonts or runtime JS.
import { writeFileSync } from 'node:fs'

function tokyo(night) {
  let seed = 41
  const rand = () => (seed = seed * 16807 % 2147483647) / 2147483647
  const int = (a,b) => a + Math.floor(rand()*(b-a+1))
  const pick = a => a[int(0,a.length-1)]
  const c = (day,dark) => '#' + (night ? dark : day)
  const W = 600, H = 204
  const ink = c('211c47','0b102d'), shadow = c('39285a','161c43')
  const violet = c('60447c','253267'), pale = c('fff7dc','f1ffff')
  const lamp = c('ffdf86','ffce78'), mint = c('52ebcc','57ffd4')
  const sky = night
    ? ['090f32','1d2361','3e4698','8d62b0','fb8c9a']
    : ['35347e','7664bd','d683be','ff9c89','ffda91']
  const river = night ? ['704e97','17285b','0e183c'] : ['ff968b','85528d','392e69']
  let out = []
  const put = s => out.push(s)
  function gradient(id,colors) {
    put('<linearGradient id="'+id+'" x2="0" y2="1">'+colors.map((v,i)=>
      '<stop offset="'+i/(colors.length-1)+'" stop-color="#'+v+'"/>').join('')+'</linearGradient>')
  }
  // Combine small marks by colour within a single layer.
  const paths = new Map()
  function mark(fill,d) { paths.set(fill,(paths.get(fill)||'')+d) }
  function rect(x,y,w,h,fill) {
    if(w>0 && h>0) mark(fill,'M'+x+' '+y+'h'+w+'v'+h+'h-'+w+'z')
  }
  function line(x,y,u,v,color,thick=1) {
    const n=Math.max(Math.abs(u-x),Math.abs(v-y),1)
    for(let i=0;i<=n;i++)
      rect(Math.round(x+(u-x)*i/n),Math.round(y+(v-y)*i/n),thick,thick,color)
  }
  function flush() {
    for(const [color,d] of paths) put('<path fill="'+color+'" d="'+d+'"/>')
    paths.clear()
  }
  function group(attrs='',fn) {flush();put('<g '+attrs+'>');fn();flush();put('</g>')}
  function disc(x,y,r,color) {
    for (let j=-r;j<=r;j++) {
      let w=Math.round(Math.sqrt((r+.25)**2-j*j))
      rect(x-w,y+j,w*2+1,1,color)
    }
  }
  function shine(x,y,s,col) {
    rect(x-s,y,2*s+1,1,col);rect(x,y-s,1,s*2+1,col)
    if(s>=3) rect(x-1,y-1,3,3,col)
  }
  put('<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="408" viewBox="0 0 600 204" role="img" aria-labelledby="title desc" shape-rendering="crispEdges">')
  put('<title id="title">Myles · Tokyo · Line 41</title><desc id="desc">A mint-striped train with 41 lit windows crosses a river beneath Tokyo Tower. A cat watches from the railing.</desc>')
  put(`<style>
  .train{animation:ride 26s linear infinite}
  .glint{animation:blink 4s ease-in-out infinite alternate}
  .beacon{animation:blink 1.8s ease-in-out infinite alternate}
  .ripples{animation:flow 5s ease-in-out infinite alternate}
  .meteor{animation:fall 16s linear infinite;opacity:0}
  @keyframes blink{0%,15%{opacity:.19}85%,100%{opacity:1}}
  @keyframes flow{to{transform:translateX(5px);opacity:.38}}
  @keyframes ride{0%,9%{transform:translateX(0);animation-timing-function:cubic-bezier(.6,0,.85,.58)}
    48%{transform:translateX(540px)}48.01%,52%{transform:translateX(-540px);animation-timing-function:cubic-bezier(.15,.42,.4,1)}
    91%,100%{transform:translateX(0)}}
  @keyframes fall{0%,23%{opacity:0;transform:translate(0,0)}24%{opacity:1}30%,100%{opacity:0;transform:translate(-96px,48px)}}
  @media (prefers-reduced-motion:reduce){.train,.glint,.beacon,.ripples,.meteor{animation:none}}
</style><defs>`)
  gradient('sky',sky);gradient('water',river)
  put('</defs>')
  rect(0,0,W,119,'url(#sky)');rect(0,119,W,85,'url(#water)')
  for(let k=0;k<3;k++) group('class="glint" style="animation-delay:-'+k*1.6+'s"',()=>{
    for(let i=0;i<43;i++){
      const x=int(1,599),y=int(0,night?86:56)
      if(x>36 && x<215 && y>14)continue
      rect(x,y,1,1,pick([pale,'#ffb8bd','#b2cdfc']))
    }
    for(const [x,y] of [[[33,30],[264,38],[519,18]],[[199,18],[365,25],[556,59]],[[243,62],[435,16],[103,11]]][k])shine(x,y,2,pale)
  })
  group('class="meteor"',()=>{line(353,14,389,-4,'#ffd9cf');shine(353,14,2,pale)})
  const sun = c('fff5b5','fff5e6')
  for(let i=3;i>0;i--)group('opacity=".07"',()=>disc(391,64,26+i*8,sun))
  disc(391,64,26,sun)
  // Wind-swept clouds with illuminated undersides.
  function cloud(x,y,w,h) {
    const shade=c('ac73b1','343978'), pink=c('ff9c9c','654895'), edge=c('ffbd98','9971b8')
    rect(x,y,w,1,edge)
    for(let i=0;i<21;i++) {
      let u=int(3,w-6),v=Math.ceil(h*Math.sin(u/w*Math.PI)*rand())
      rect(x+u-5,y-v,int(6,20),v,pink)
    }
    flush()
    for(let i=0;i<14;i++) {
      let u=int(4,w-5),v=Math.ceil(h*.65*Math.sin(u/w*Math.PI)*rand())
      rect(x+u-4,y-v-1,int(4,17),v,shade)
    }
    for(let i=0;i<6;i++)rect(x+int(-15,w),y+int(1,5),int(3,17),1,edge)
    flush()
  }
  cloud(-35,59,68,13);cloud(215,83,100,13);cloud(275,64,62,6)
  cloud(410,59,66,6);cloud(509,52,111,22);cloud(348,79,50,3)
  // Fuji. The light on its eastern slope breaks into ribbons lower down.
  const slope=c('946b9a','474788'),ridge=c('b7789e','67589b'),snow=c('fff0dc','ccdeff')
  for(let x=231;x<522;x++){
    const dx=x-372,t=Math.max(0,Math.abs(dx)-6)
    const y=Math.round(69+.64*t-.0024*t*t +rand()*1.1)
    rect(x,y,1,119-y,dx>0?ridge:slope)
  }
  flush()
  for(let i=0;i<47;i++) {
    const side=pick([-1,1]), x=372+int(-4,4), len=int(11,34)
    line(x,72,x+side*int(7,len*2),72+len,pick([ridge,slope]),int(1,3))
  }
  flush()
  for(let x=-34;x<=34;x++){
    const a=Math.max(0,Math.abs(x)-6)
    const y=69+Math.round(.62*a-.002*a*a)
    const bottom=81+Math.round(2*Math.sin(x*.51)+2*Math.cos(x*1.04)+rand()*3)
    rect(x+372,y,1,bottom-y,x>0?snow:c('e9bace','9f9dd3'))
  }
  flush()
  for(const [x,y,len] of [[368,70,17],[377,70,19],[381,76,12],[363,77,9],[374,70,11]]) {
    line(x,y,x+(x<372?-len:len),y+len,snow)
  }
  flush()
  for(let l=0;l<2;l++)for(let x=0;x<W;x++){
    const y=Math.round(96+6*l+3*Math.sin(x/17+l)+4*Math.sin(x/39)+rand()*2)
    rect(x,y,1,119-y,l?c('916390','37366a'):c('bd7b9d','655092'))
  }
  flush()
  // Apartment blocks, rooftops and the riverfront.
  function skyline(x,end,lo,hi,colors,windows) {
    while(x<end) {
      let w=int(6,19), h=int(lo,hi), y=Math.max(119-h,(x>=33 && x<124) ? 88 : 0), color=pick(colors)
      rect(x,y,w,119-y,color);rect(x+2,y-int(1,3),w-5,4,color)
      if(rand()<.48)rect(x+3,y-int(4,x>=33 && x<124?6:11),1,12,color)
      flush()
      if(windows) {
        for(let j=y+3;j<117;j+=4)for(let i=x+2;i<x+w-2;i+=3) {
          if(rand()<.53)rect(i,j,2,int(1,2),pick(windows))
        }
        if(rand()>.45)rect(x+1,y,1,1,'#ff6767')
        flush()
      }
      x+=w+int(-1,2)
    }
  }
  skyline(-2,600,9,22,[c('865887','464379'),c('a46794','50467c')],[lamp,'#'+sky[3],violet])
  // Tokyo Tower, lattice and observation decks.
  const red=c('d84452','ff524b'),gold=c('fff19a','ffbe55')
  const tower=482
  for(const s of [-1,1]) {
    let last=1,y=45
    for(const [u,v] of [[2,56],[3,65],[4,73],[5,81],[8,91],[13,101],[21,114]]) {
      line(tower+s*last,y,tower+s*u,v,red,2)
      line(tower+s*last,y,tower-s*u,v,red)
      rect(tower-u,v,2*u+1,1,red)
      last=u;y=v
    }
  }
  flush()
  for(const side of [1,-1]){
    line(tower,40,tower+side*5,82,gold)
    line(tower+side*5,82,tower+side*9,93,gold)
    line(tower+side*9,93,tower+side*19,110,gold)
  }
  rect(tower,20,1,28,red);rect(tower-1,34,3,12,red)
  flush()
  for(let j=24;j<47;j+=6)rect(tower,j,1,3,pale)
  for(const [w,y] of [[4,48],[8,79]]) {
    rect(tower-w,y,2*w+1,5,red);flush()
    rect(tower-w-1,y+1,2*w+3,2,gold);rect(tower-w,y+3,2*w+1,1,shadow)
  }
  group('class="beacon"',()=>shine(tower,19,2,'#ff7257'))
  const glow=[lamp,'#'+sky[3],violet,c('c4a2e3','6398d9'),c('ff9589','d678ae')]
  skyline(-6,101,23,53,[shadow,violet],glow)
  skyline(99,218,14,32,[shadow,violet],glow)
  skyline(209,518,5,16,[shadow,violet],glow)
  skyline(519,605,22,54,[shadow,violet],glow)
  skyline(0,600,3,10,[shadow,ink],glow)
  rect(0,117,600,3,ink);flush()
  for(let x=1;x<600;x+=int(2,8))rect(x,118,int(1,4),1,pick(glow))
  flush()
  for(let x=0;x<W;x+=int(6,16)){
    let color=pick(['#'+sky[2],'#'+sky[3],violet,shadow]),w=int(3,14)
    for(let y=120;y<202;y+=int(3,7))rect(x+int(-4,4),y,w,1,color)
  }
  for(let i=0;i<3;i++)group('class="ripples" style="animation-delay:-'+i*2+'s"',()=>{
    for(let x=4;x<600;x+=int(9,26)) {
      let col=pick([lamp,'#'+sky[2],'#'+sky[3],'#f29eaf',mint])
      for(let j=0;j<5;j++)rect(x+int(-4,5),int(120,200),int(1,7),1,col)
    }
    for(let j=0;j<25;j++){
      const y=int(120,201),x=pick([tower,391])
      rect(x+int(-9,8),y,int(2,14),1,pick([gold,'#'+sky[4],red]))
    }
  })
  // Viaduct.
  for(let x=17;x<600;x+=100) {
    rect(x,158,15,46,ink);rect(x-3,162,21,12,ink)
    rect(x-6,166,27,5,ink);flush()
    rect(x+1,175,2,29,shadow);rect(x+11,175,3,29,shadow)
    rect(x+1,175,1,29,violet)
  }
  rect(0,153,600,13,ink);flush()
  rect(0,155,600,1,c('ffb685','b996c2'));rect(0,157,600,5,shadow);flush()
  for(let x=-5;x<600;x+=10){
    rect(x,157,1,6,ink);line(x+1,157,x+5,161,ink);line(x+5,161,x+9,157,ink)
  }
  // Five cars of eight windows each, plus the driver's cab.
  group('class="train"',()=>{
    const body=c('ffe2bc','ccd4ed'), steel=c('9783a4','63668c')
    const stripe=c('009897','059b9f'),hot='#ffe99c'
    const base=88
    for(let i=0;i<5;i++) {
      const x=base+84*i, w=i===4?90:82
      rect(x-1,133,w+2,17,ink);rect(x+1,131,w-2,20,ink)
      rect(x+3,130,w-6,1,steel);rect(x+1,150,w-2,2,shadow)
      rect(x+8,151,12,3,ink);rect(x+w-20,151,12,3,ink)
      for(let u of [x+12,x+51]) {rect(u,128,18,3,ink);rect(u+1,128,17,1,steel)}
      if(i===1||i===3) {
        line(x+32,130,x+25,125,ink);line(x+25,125,x+34,121,ink)
        rect(x+29,121,11,1,ink)
      }
      flush()
      rect(x+1,133,w-2,16,body);rect(x,135,w,10,body)
      flush()
      rect(x,135,w,9,ink);rect(x,145,w,3,stripe);rect(x,145,w,1,mint)
      rect(x+1,149,w-2,1,steel); rect(x+1,132,w-2,1,steel);flush()
      for(let j=0;j<8;j++) {
        let u=x+3+10*j,door=j%4===1
        if(door){ rect(u-1,134,10,15,steel);flush();rect(u,135,8,13,body);flush() }
        rect(u,136,8,7,hot);flush()
        rect(u,136,8,1,'#ffc067');rect(u,142,8,1,'#ffb363')
        if(rand()<.73) {
          let v=u+int(1,5)
          rect(v,139,2,2,shadow);rect(v-1,141,4,2,shadow)
        }
        if(door) {rect(u+3,143,1,6,steel);rect(u,145,8,2,stripe)}
        flush()
      }
      if(i===4){
        rect(x+80,135,10,9,ink);flush()
        rect(x+82,136,6,7,hot);flush()
        rect(x+83,140,2,3,shadow);rect(x+88,146,3,2,pale)
        group('opacity=".19"',()=>{for(let j=0;j<6;j++)rect(x+91,145+j,22-j*3,1,hot)})
      }
      if(i===0)rect(x-1,146,2,2,'#ff414a')
    }
  })
  // Suspension wires, a pair of line poles and the trackside signal.
  function cable(x,y,u,v,sag,col) {
    for(let i=x;i<u;i++){
      let f=(i-x)/(u-x)
      rect(i,Math.round(y+(v-y)*f+sag*4*f*(1-f)),1,1,col)
    }
  }
  rect(0,121,600,1,ink)
  for(let x=48;x<600;x+=250) {
    rect(x,101,3,54,ink);rect(x-6,106,19,2,ink);rect(x-2,103,7,2,ink)
    rect(x+1,116,11,1,ink);line(x+1,110,x+10,116,ink)
    cable(x-250,106,x,106,11,ink)
    for(let i=1;i<=4;i++)rect(x-i*50,i===1||i===4?113:117,1,i===1||i===4?8:4,ink)
  }
  cable(548,106,798,106,11,ink)
  flush()
  // Foreground. A cat on the riverside railing.
  for(let j=0;j<17;j++)rect(int(51,88),int(167,185),int(3,19),1,pick([violet,'#'+sky[3]]))
  flush()
  rect(0,186,157,3,ink);rect(0,185,157,1,shadow)
  for(let x=5;x<157;x+=21)rect(x,189,2,15,ink)
  group('transform="translate(66 162)"',()=>{
    const sprite=[
      '  #        #    ',
      '  ##      ##    ',
      '  ###    ###    ',
      '  ##########    ',
      ' ############   ',
      ' ############   ',
      ' ############   ',
      ' ############   ',
      '  ##########    ',
      '   ########     ',
      '    #######     ',
      '    ########    ',
      '   ##########   ',
      '   ###########  ',
      '   ############ ',
      '   ############ ',
      '  ##############',
      '  ##############',
      '  ##############',
      '  ##############',
      '  ##############',
      '   ############ ',
      '   ############ ']
    sprite.forEach((s,y)=>rect(s.indexOf('#'),y,s.trim().length,1,ink))
    rect(14,21,8,3,ink);line(20,22,24,26,ink,3);rect(24,27,3,7,ink)
    rect(25,32,5,2,ink);rect(28,30,2,3,ink)
    flush()
    rect(4,10,7,1,'#ff6a5d');rect(3,12,1,4,'#ce84a2');rect(2,16,1,5,'#ce84a2');rect(10,1,1,2,lamp);rect(2,1,1,2,lamp);rect(11,3,1,5,lamp)
  })
  for(let i=0;i<245;i++) {
    const x=int(0,599),h=Math.round(Math.max(0,40-x*.77,54-(600-x)*.41,8-Math.abs(x-156)*.17))
    if(h<1)continue
    const y=203-int(0,h)
    rect(x,y,3,204-y,ink)
    for(let j=0;j<3;j++) {
      const dx=int(-8,8)
      line(x,y,x+dx,y-int(1,8),ink,2)
    }
  }
  flush()
  for(let i=0;i<180;i++){
    const x=int(468,599),y=205-Math.round((x-468)*.33*rand())
    line(x,y,x+int(-4,4),y-int(1,4),pick([shadow,violet,ink]),2)
  }
  rect(568,72,6,126,ink);rect(558,77,26,3,ink);rect(558,84,26,2,ink)
  for(let x of [560,565,576,581])rect(x,73,2,7,ink)
  rect(564,107,15,28,ink);rect(566,105,11,32,ink)
  cable(493,0,570,78,11,ink);cable(480,-9,570,84,10,ink)
  cable(570,78,600,32,5,ink);cable(570,85,600,65,4,ink)
  flush()
  disc(571,112,4,mint);disc(571,121,3,shadow);disc(571,130,3,shadow)
  group('opacity=".13"',()=>disc(571,112,8,mint))
  // A little lit platform sign on the right.
  rect(519,161,4,35,ink);rect(507,158,28,19,ink);flush()
  rect(508,159,26,17,mint);flush();rect(509,160,24,15,ink);flush()
  rect(519,163,2,9,pale);rect(514,163,2,5,pale);rect(514,167,7,2,pale)
  rect(525,163,2,9,pale);rect(524,164,1,2,pale);rect(523,171,6,1,pale)
  // A custom pixel wordmark and a bilingual station label.
  const font={
    M:['110000011','111000111','111101111','111111111','110111011','110010011','110000011','110000011','110000011'],
    y:['0000000','0000000','1100011','1100011','1100011','1100011','1100011','0111111','0000011','1100011','0111110'],
    l:['1110','0110','0110','0110','0110','0110','0110','0110','0011'],
    e:['0000000','0000000','0111110','1100011','1100011','1111111','1100000','1100011','0111110'],
    s:['0000000','0000000','0111111','1100000','1100000','0111110','0000011','0000011','1111110'],
    T:['11111','00100','00100','00100','00100','00100','00100'],
    O:['01110','10001','10001','10001','10001','10001','01110'],
    K:['10001','10010','10100','11000','10100','10010','10001'],
    Y:['10001','10001','01010','00100','00100','00100','00100'],
    東:['00000100000','11111111111','00000100000','01111111110','01000100010','01111111110','01000100010','01111111110','00011111000','01100100110','10000100001'],
    京:['00000100000','11111111111','00000000000','01111111110','01000000010','01000000010','01111111110','00000100000','00100100100','01000100010','10001100001']
  }
  function word(str,x,y,scale,tracking,color) {
    for(let ch of str) {
      font[ch].forEach((row,j)=>{
        for(const m of row.matchAll(/1+/g))rect(x+m.index*scale,y+j*scale,m[0].length*scale,scale,color)
      })
      x+=scale*font[ch][0].length+tracking
    }
  }
  word('Myles',56,36,4,4,shadow);flush()
  word('Myles',54,33,4,4,pale)
  word('東京',56,15,1,3,pale);word('TOKYO',93,17,1,3,pale)
  rect(85,16,1,9,mint)
  shine(218,40,4,mint);shine(228,32,2,pale)
  flush()
  put('</svg>')
  return out.join('\n')+'\n'
}
for (const dark of [false,true])
  writeFileSync('assets/tokyo-'+(dark?'night':'dusk')+'.svg',tokyo(dark))
