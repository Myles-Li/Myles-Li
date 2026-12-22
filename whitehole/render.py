"""Render a banner loop from the same GLSL that runs in the viewer."""
from pathlib import Path
from math import tau
from PIL import Image,ImageDraw,ImageFont
import moderngl as gl
import sys,time,os

ctx=gl.create_standalone_context()
width,height=1200,420
quality=2
dim=width*quality,height*quality
src=Path('docs/field.glsl').read_text(encoding='utf-8')
program=ctx.program(vertex_shader='''#version 330
void main(){
    vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
    gl_Position=vec4(p*2.-1.,0.,1.);
}''',fragment_shader='#version 330\n'+src)
vao=ctx.vertex_array(program,[])
frame=ctx.simple_framebuffer(dim,components=3)
frame.use()
program['origin']=(.679,.5)
program['resolution']=dim
program['tilt']=0
program['spin']=1
program['warpStrength']=0.
program['angle']=.177
program['zoom']=1.03
def overlay(draw,x,y,txt,font,size,spacing,col):
    face=ImageFont.truetype(os.path.join(os.getenv('WINDIR','C:/Windows'),'Fonts',font+'.ttf'),size*quality)
    for ch in txt:
        draw.text((x*quality,y*quality),ch,font=face,fill=col,anchor='ls')
        x+=draw.textlength(ch,font=face)/quality+spacing
def render(p):
    from math import cos
    program['warpStrength']=.69-.15*cos(p)
    program['phase']=p+.45
    vao.render(vertices=3)
    pic=Image.frombytes('RGB',dim,frame.read(), 'raw','RGB',0,-1)
    draw=ImageDraw.Draw(pic)
    overlay(draw,75,242,'MYLES','segoeuil',87,15,'#f7faff')
    return pic.resize((width,height),Image.Resampling.LANCZOS)
out=Path('assets')
if len(sys.argv)<2:
    for k in [0]:
        render(k*tau/3).save(out/f'cosmos{k}.png')
else:
    frames=int(sys.argv[1])
    start=time.time()
    imgs=[]
    for i in range(frames):
        pic=render(tau*i/frames)
        if i==0:
            pic.save('assets/cosmos-still.webp',quality=90)
            program['origin']=(.5,.5)
            program['warpStrength']=.62
            program['resolution']=(dim[0],dim[1])
            vao.render(vertices=3)
            bg=Image.frombytes('RGB',dim,frame.read(),'raw','RGB',0,-1)
            bg.resize((width,height),Image.Resampling.LANCZOS).save('docs/cover.webp',quality=86)
            program['origin']=(.679,.5)
        imgs.append(pic.resize((860,301),Image.Resampling.LANCZOS))
        if i%20==0:print(i,round(time.time()-start,2),flush=True)
    imgs[0].save('assets/cosmos.webp',format='WEBP',save_all=True,append_images=imgs[1:],loop=2,duration=80,quality=73,method=3)
    print('bytes',Path('assets/cosmos.webp').stat().st_size)
