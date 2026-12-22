"""Render a banner loop from the same GLSL that runs in the viewer."""
from pathlib import Path
from math import tau
from PIL import Image,ImageDraw,ImageFont
import moderngl as gl
import sys,time,os

ctx=gl.create_standalone_context()
width,height=1680,588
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
    program['warpStrength']=.66-.12*cos(p)
    program['phase']=p+.45
    vao.render(vertices=3)
    pic=Image.frombytes('RGB',dim,frame.read(), 'raw','RGB',0,-1)
    draw=ImageDraw.Draw(pic)
    overlay(draw,105,339,'MYLES','segoeuil',122,21,'#f7faff')
    return pic.resize((width,height),Image.Resampling.LANCZOS)
if len(sys.argv)<2:
    render(0).save('assets/preview.png')
else:
    frames=int(sys.argv[1])
    start=time.time()
    imgs=[]
    for i in range(frames):
        pic=render(tau*i/frames)
        if i==0:
            pic.save('assets/white-hole-still.webp',quality=94,method=5)
            program['origin']=(.5,.5)
            program['warpStrength']=.62
            program['resolution']=(dim[0],dim[1])
            vao.render(vertices=3)
            bg=Image.frombytes('RGB',dim,frame.read(),'raw','RGB',0,-1)
            bg.resize((width,height),Image.Resampling.LANCZOS).save('docs/cover.webp',quality=90)
            program['origin']=(.679,.5)
        imgs.append(pic)
        if i%20==0:print(i,round(time.time()-start,2),flush=True)
    imgs[0].save('assets/white-hole-loop.webp',format='WEBP',save_all=True,append_images=imgs[1:],loop=0,duration=round(6400/frames),quality=81,method=3)
    print('bytes',Path('assets/white-hole-loop.webp').stat().st_size)
