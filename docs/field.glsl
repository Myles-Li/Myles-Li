// WH 41 — an imaginary white hole. All positions are in frame heights.
// phase is one complete cycle, in radians. Positive flow travels outwards.
uniform vec2 resolution;
uniform vec2 origin;
uniform float phase;
uniform float tilt;
uniform float angle;
uniform float zoom;
uniform float spin;
uniform float warpStrength;
out vec4 color;
const float tau=6.28318530718;

mat2 rot(float a){
    float c=cos(a),s=sin(a);
    return mat2(c,s,-s,c);
}
float sq(float n){return n*n;}
float spot(float x){return exp(-x*x);}
float hash(vec2 q){
    vec3 p=fract(q.xyx*vec3(.13371,.16713,.18953));
    p+=dot(p,p.yzx+19.19);
    return fract((p.x+p.z)*p.y);
}
float dust(vec2 p){
    vec2 f=fract(p),i=floor(p);
    f=f*f*(3.-2.*f);
    return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),
               mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);
}
float cloud(vec2 p){
    float s=0.,a=.53;
    #ifdef GL_ES
    const int layers=4;
    #else
    const int layers=6;
    #endif
    for(int i=0;i<layers;i++){
        s+=a*dust(p);
        p=mat2(1.79,-1.02,1.02,1.79)*p+6.3;
        a*=.51;
    }
    return s;
}
// Spherical star field with finite arcs where magnification is highest.
vec3 stars(vec2 p,float size,float threshold,float lens){
    p*=size;
    vec2 id=floor(p);
    float k=hash(id);
    if(k<threshold)return vec3(0);
    vec2 d=fract(p)-.5+.64*(vec2(hash(id+25.),hash(id+141.))-.5);
    vec2 n=normalize(p+vec2(.0001));
    d=vec2(dot(d,n),dot(d,vec2(n.y,-n.x)));
    float a=(k-threshold)/(1.-threshold);
    float r=length(d*vec2(1.,1./(1.+5.*lens)))/(.016+pow(a,5.)*.045);
    vec3 tint=mix(vec3(.46,.68,1.),vec3(1.,.83,.7),sq(hash(id+31.)));
    return tint*(.35+1.7*a*a)*(.66+.34*sin(k*487.+phase))*(exp(-r*r)+.09*exp(-r*.44));
}
vec3 band(vec2 p, float yscale, float t, float offset){
    vec2 u=vec2(p.x,p.y/yscale);
    float d=length(u),a=atan(u.y,u.x);
    float r=d+.016*sin(5.*a-16.*d+t)+.006*cos(11.*a+60.*d-2.*t);
    r+=.037*(cloud(u*5.+vec2(sin(t),cos(t)))-.5);
    vec2 v=vec2(cos(a+t-spin*7.*r),sin(a+t-spin*7.*r));
    float gas=cloud(vec2(2.,4.)*v+vec2(4.,17.)*r+offset);
    float grain=cloud(vec2(8.*r+.65*v.x,85.*r+2.*v.y)+offset);
    float density=pow(max(.1,gas+.83*grain),5.)+.03;
    vec3 hue=mix(vec3(.27,.52,1.),vec3(1.,.36,.13),smoothstep(-.55,.95,cos(a)));
    float power=(.36+.64*sq(.5-.5*cos(a)));
    float edge=smoothstep(.13,.24,r)*exp(-sq((r-.26)*3.7));
    return hue*power*edge*density;
}
void main(){
    vec2 uv=gl_FragCoord.xy/resolution;
    vec2 p=(uv-origin)*resolution/vec2(resolution.y*zoom);
    p=rot(-.129+.019*sin(phase)+tilt)*p;
    float r=max(.0001,length(p)),a=atan(p.y,p.x);
    vec2 n=p/r;
    vec2 dir=vec2(cos(a-1.97),sin(a-1.97));
    float blue=.5+.5*dir.x;
    vec3 ice=vec3(.24,.55,1.15), fire=vec3(1.,.31,.085);
    vec3 neb=mix(vec3(.24,.076,.055),vec3(.047,.10,.27),blue);
    vec3 light=vec3(.00017,.0004,.0015);
    float halo=exp(-sq((r-.4)*3.));
    float lens=exp(-sq((r-.36)*4.9));
    float k=warpStrength;
    float bend=k*exp(-sq((r-.39)/.24));
    vec2 sky=rot(.012*sin(phase)*halo+.038*spin/(.045+r*r)+bend*(.36+.08*sin(phase)))*n*(r-.086/max(r,.23));
    float g=cloud(sky*3.+3.);
    light+=neb*(.013+.22*halo)*sq(g);
    light+=(stars(sky,32.,.74,lens)+stars(sky,79.,.87,lens)+stars(sky,164.,.93,lens))*
         (.4+.9*g+.85*bend)*smoothstep(.24,.41,r);
    float h=cloud(3.*rot(.16*sin(phase))*p+4.);
    light+=neb*pow(h,4.)*.74*halo;
    // Bent distant disk. The apparent upper branch is brighter on one side.
    float yscale=angle+.042*cos(phase);
    float warp=.168*exp(-sq(p.x*3.26))*(1.1-.58*yscale);
    vec2 up=p-vec2(0.,warp);
    vec2 down=p+vec2(0.,.8*warp);
    vec3 disk=band(up,yscale,phase,0.)*(.65+.35*n.y);
    disk+=band(down,yscale,phase,18.)*(.17-.12*n.y);
    light+=disk*smoothstep(.17,.36,r)*(.61+1.34*blue);
    // Radial folds and hot knots are deliberately off-centre at each scale.
    float wave=.5+.5*sin(phase);
    for(int i=0;i<5;i++){
        float j=float(i);
        float radius=.302*pow(.652,j);
        if(abs(r-radius)>.13+radius*.54) continue;
        vec2 delta=rot(.83*j+phase)*vec2(.006*j,.002*j);
        vec2 q=(p+delta+vec2(-.029+.008*j,.015)) / radius;
        float b=atan(q.y,q.x);
        float v=length(q);
        float rr=v-1.+(.011+j*j*.005*spin)*cos(2.*b+phase+.76*j)+.015*cos(b+.4*j);
        float m=.5+.5*cos(b-2.34-.28*j+.29*sin(phase));
        vec3 tint=mix(fire,ice,smoothstep(.15,.75,m));
        vec2 orbit=rot(phase-rr*4.+.6*j)*normalize(q);
        float f=cloud(vec2(3.*orbit.x,5.*orbit.y+rr*19.)+j*6.);
        float energy=.12+1.28*m*m+.34*pow(.5+.5*cos(b+phase*2.+j),4.);
        float core=.36*spot(rr*46.)+3.*spot(rr*196.)+.057*spot(rr*7.);
        float threads=pow(.5+.5*cos(rr*190.+7.*f),3.)*spot(rr*8.)*f;
        light+=tint*energy*(core*(.42+f)+threads*.53+
               pow(f,5.)*spot(rr*5.)*1.4)*(i==0?.88:1.);
    }
    // Each annulus projects a new strip of the same synthetic sky and gas.
    // Let the angular coordinate advance with image order, but keep the
    // silhouette circular. Never fill the centre with a point source.
    float R=.215+.008*sin(phase);
    vec2 rim=rot(.28+.08*sin(phase))*(p-vec2(.005,.001));
    float u=length(rim*vec2(.987,1.025))/R;
    float t=clamp(u,0.,.9999);
    float order=(1.25+.45*k)*t-(1.1+.36*k)*log(max(.001,1.-t));
    float m=order-.213*cos(a+sin(phase)*.32+1.17*order)*t
                 +.12*sin(2.*a+.73*order+.18*cos(phase))*t;
    float z=fract(m);
    float b=a+.69*m*spin+.14*sin(m+phase);
    float bright=.5+.5*cos(a-2.64+.34*m+.08*sin(phase));
    vec2 direction=vec2(cos(b),sin(b));
    vec2 scene=direction*(.41+.28*cos(tau*z));
    float haze=cloud(scene*3.7+vec2(.28*sin(phase),.28*cos(phase)));
    vec3 tiny=stars(scene,36.,.61,.73)+stars(scene,97.,.79,.87);
    vec3 fog=mix(vec3(.031,.042,.081),vec3(.047,.106,.245),bright);
    float dist=min(z,1.-z);
    float aliasing=clamp(fwidth(m)*.42,.012,.18);
    float knot=cloud(vec2(cos(b+phase),sin(b+phase))*4.5+dist*6.);
    float edge=spot(dist/(.019+aliasing))+.076*spot(dist/.093);
    float strands=spot((dist-.071)/(.008+aliasing))*.26+spot((dist-.145)/(.016+aliasing))*.065;
    vec3 tint=mix(vec3(.92,.64,.49),vec3(.59,.80,1.08),smoothstep(.12,.72,bright));
    float visibility=smoothstep(.23,.72,bright+.32*(knot-.5)+.13*cos(a*3.+m*1.57+sin(phase)));
    vec3 shells=fog*(.007+.26*sq(haze))+.38*tiny;
    shells+=mix(tint,vec3(1.),.45)*(1.72*edge+strands)*(.09+3.0*bright)*(.26+.74*visibility)
            *(.38+1.53*knot)*smoothstep(.11,.36,u);
    float mask=1.-smoothstep(.61,1.15,u);
    light*=1.-mask*.79;
    light+=fog*.57*spot(u*.95);
    light+=vec3(.24,.45,.92)*(.057+.46*bright)*spot((u-1.0)*4.);
    // Near side of the disk.
    float dy=p.y+.28*yscale+.006*sin(7.*p.x+.5*sin(phase));
    float plume=cloud(vec2(p.x*8.+cos(phase),dy*64.+sin(phase)));
    float stripe=spot(dy*31.+.6*plume)*spot(p.x*1.94);
    vec3 nearcolor=mix(vec3(.47,.74,1.),fire,smoothstep(-.35,.18,p.x));
    light+=nearcolor*stripe*(.13+1.5*plume*plume)*(.012+smoothstep(.105,.32,r));
    light+=nearcolor*spot(dy*106.)*spot(p.x*1.35)*(.09+.1*wave)*smoothstep(.13,.32,r);
    light+=ice*.004/(.007+sq(p.x+.236)+sq(p.y-.075));
    light+=vec3(.34,.59,1.)*spot(uv.y-origin.y)*spot((uv.y-origin.y)*155.)*spot(p.x*1.5)*.13;
    // Soft colour in the foreground, with a cooler reflected sky.
    float blueShift=.5+.5*cos(a-2.7);
    light=mix(light,light*vec3(.91,1.,1.06),blueShift);
    light=mix(light,vec3(dot(light,vec3(.28,.57,.15)))*vec3(.84,.96,1.12),.22);
    // Filmic roll-off, preserving the luminous core.
    light*=.3+.7*smoothstep(0.,.55,uv.x);
    light+=vec3(.84,.35,.16)*.004/(.012+sq(p.x-.218)+sq(p.y+.109));
    float rimLight=sq(.5+.5*cos(a-2.86))*(.1+.48*sq(knot));
    shells+=vec3(.49,.68,1.)*rimLight*spot((u-.82)*3.9);
    shells+=tint*pow(haze,5.)*.98*bright*spot((u-.65)*2.8);
    light=mix(light,max(shells-.005,vec3(0.)),mask);
    // The shoulder rolls highlights off smoothly. A luminance-based toe
    // keeps the near-black gaps neutral without turning the gas to grey.
    float luminance=dot(light,vec3(.2126,.7152,.0722));
    float local=mix(.032,.116,mask);
    float toe=smoothstep(.0,local,luminance);
    float exposure=mix(.13,1.18,toe);
    vec3 rgb=pow(1.-exp(-light*exposure*1.84),vec3(.63));
    rgb=mix(rgb,rgb*rgb*(3.-2.*rgb),.27);
    color=vec4(rgb+(hash(gl_FragCoord.xy)-.5)*.004,1.);
}
