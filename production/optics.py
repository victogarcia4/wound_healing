from math import cos, sin

import moderngl as gl
import numpy as np

ctx = gl.create_standalone_context(require=330)
print(ctx.info["GL_RENDERER"], flush=True)


def rot(y=0, x=0, z=0):
    a, b, c, d, e, f = cos(y), sin(y), cos(x), sin(x), cos(z), sin(z)
    return (
        np.array([[e, -f, 0], [f, e, 0], [0, 0, 1]])
        @ np.array([[a, 0, b], [0, 1, 0], [-b, 0, a]])
        @ np.array([[1, 0, 0], [0, c, -d], [0, d, c]])
    )


head = """#version 330
uniform mat3 R;
uniform vec3 T;
uniform float scale;
vec4 project(vec3 p){
 float w=1.-p.z/20.;
 return vec4(p.x/8.-.326*w,p.y/4.5-.018*w,-p.z*.04,w);
}
out vec3 color, norm, pos;
out float glow;
"""
balls = (
    head
    + """
in vec4 pr,al;
in vec2 corner;
out vec2 uv;
out float r;
void main(){
 vec3 p=R*pr.xyz*scale+T;
 r=pr.w*scale;
 pos=p;norm=vec3(0,0,1);color=al.rgb;glow=al.a;
 uv=corner;
 gl_Position=project(p+vec3(corner*r,0));
}
"""
)
from pathlib import Path
from PIL import Image
shared=Path('skin.glsl').read_text()
surface=head+shared+"""
uniform vec3 stretch;
in vec3 xyz,normIn,col;
out vec3 base,world;
void main(){
 vec3 q=xyz*stretch;
 vec3 N=normIn/stretch;
 if((mat==25.||mat==26.)&&stage.w>=17.&&stage.w<=20.) {
  float j=mat-25.;
  float curve=-1.25-.245*j+.16*sin(q.x*1.4+.34*j)+.054*sin(q.x*3.3-j)+.035*cos(5.1*q.x);
  float d=rise(stage.x*.92);
  if(stage.w==18.)d=1.-d;
  if(stage.w==19.)d=rise(stage.x-1.74);
  float rate=.57+.87*d;
  q.y=curve+(q.y-curve)*rate;
  q.z=.074+(q.z-.074)*rate;
 }
 base=xyz;
 if(mat==1.){
   vec3 x=vec3(.025,0,0),z=vec3(0,0,.025);
   q.y=ridge(q)+.068*skinTex(q);
   N=vec3(ridge(q-x)-ridge(q+x),.05,ridge(q-z)-ridge(q+z));
 }else if(mat==2.){
   q.y+=ridge(vec3(q.x,0,0))-1.04+.068*skinTex(vec3(q.x,0,0));
   q.z+=(.025*n(q*.86)+.013*n(q*3.))*rise((1.04-xyz.y)*6.);
   N=vec3(0,0,1);
 }else if(mat==3.||mat==7.||mat==10.){
   q+=normalize(N)*(.017*n(q*.61)+.014*n(q*1.93));
 }else if(mat==8. && stage.w==16.){
   float x=q.x-.54+3.65*rise((stage.x-.37)/3.1);
   q.y-=.064*bell(x/.068);
   N=normalize(N)+vec3(-.64*x/.068*bell(x/.068),0,0);
 }
 world=q;
 pos=R*q*scale+T; norm=R*N; color=col;glow=0.;
 gl_Position=project(pos);
}
"""
lighting=shared+Path('material.glsl').read_text()
quad = """#version 330
out vec2 uv;
void main(){uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(uv*2.-1.,0.,1.);}
"""
post = """#version 330
in vec2 uv;
out vec4 pixel;
uniform sampler2D rgb,depth;
float zAt(vec2 p){float a=.5-texture(depth,p).r;return a<-.35 ? -100. : a/(.02+.05*a);}
vec3 haze(vec2 p){
 float shadow=exp(-pow((p.x-.35)*4.5,2.)-pow((p.y-.205)*24.,2.));
 return mix(vec3(.872,.896,.896),vec3(1.,.99,.947),smoothstep(0.,.69,p.y)) - vec3(.126,.14,.15)*shadow;
}
void main(){
 float z=zAt(uv);
 vec4 c=texture(rgb,uv);
 vec3 fog=haze(uv);
 if(z< -15. || texture(depth,uv).r>.9999){pixel=vec4(fog,0.);return;}
 float ao=0.;
 vec2 d=vec2(.5625,1.);
 vec2 a=vec2(.78,.62);
 for(int i=0;i<18;i++){
  float rad=(.003+.0017*float(i)) / (1.-z*.05);
  float s=zAt(uv+rad*d*a)-z;
  ao+=smoothstep(0.,rad*10.,s)*(1.-smoothstep(.23,1.3,s));
  a=mat2(-.737,.676,-.676,-.737)*a;
 }
 c.rgb*=mix(clamp(1.018-ao*.056,.47,1.),1.,c.a);
 float m=smoothstep(1.2,12.,-z);
 c.rgb=mix(c.rgb,fog,m*.24);
 pixel=c;
}
"""
finish = """#version 330
in vec2 uv;
out vec4 pixel;
uniform sampler2D rgb,depth,overlay;
uniform float focus,aperture,fade;
void main(){
 float a=.5-texture(depth,uv).r;
 float z=a/(.02+.05*a);
 if (a<-.35) z=0.;
 float b=clamp((abs(z-focus)-1.05)*aperture,0.,5.2);
 vec4 s=textureLod(rgb,uv,b);
 vec3 c=s.rgb;
 vec4 label=texture(overlay,vec2(uv.x,1.-uv.y));
 pixel=vec4(mix(vec3(.988,.993,1.), mix(c,label.rgb,label.a),fade),1.);
}
"""


def init(w, h):
    global photo
    global W, H, A, B, C, ball, mesh, fs, ps, overlay, depth, layer, quadv, noise
    W, H = w, h

    def texture(n=4):
        t = ctx.texture((w, h), n)
        t.repeat_x = t.repeat_y = False
        return t

    depth = ctx.depth_texture((w, h))
    depth.compare_func = ""
    depth.repeat_x = depth.repeat_y = False
    depth.filter = (gl.NEAREST, gl.NEAREST)
    layer = texture()
    A = ctx.framebuffer([texture()], depth)
    B = ctx.framebuffer([layer])
    C = ctx.framebuffer([texture()])
    overlay = texture()
    noise = ctx.texture3d(
        (64, 64, 64),
        3,
        np.random.default_rng(0).integers(0, 256, (64**3, 3), dtype="u1").tobytes(),
    )
    quadv = ctx.buffer(np.array([[-1, -1], [1, -1], [-1, 1], [1, 1]], "f4"))
    ball = ctx.program(
        vertex_shader=balls,
        fragment_shader="#version 330\n#define BALLS\nin vec2 uv;in float r;\n"
        + lighting,
    )
    mesh = ctx.program(
        vertex_shader=surface,
        fragment_shader="#version 330\nuniform mat3 R;uniform vec3 T;uniform float scale;\n"
        + lighting,
    )
    mesh["noiseTex"] = 3
    mesh["pores"]=4
    img=Image.open("skin-photo.jpg").convert("RGB")
    photo=ctx.texture(img.size,3,img.tobytes())
    photo.build_mipmaps()
    photo.use(4)
    mesh["mat"]=0.


    def full(f):
        p = ctx.program(vertex_shader=quad, fragment_shader=f)
        p["rgb"] = 0
        p["depth"] = 1
        return ctx.vertex_array(p, [])

    ps = full(post)
    fs = full(finish)
    fs.program["overlay"] = 2


def begin():
    A.use()
    ctx.enable(gl.DEPTH_TEST)
    A.clear()
    noise.use(3)
    photo.use(4)


def end(focus=0, aperture=0.65, fade=1):
    ctx.disable(gl.DEPTH_TEST)
    B.use()
    A.color_attachments[0].use(0)
    depth.use(1)
    ps.render(vertices=3)
    C.use()
    layer.build_mipmaps(max_level=6)
    layer.use(0)
    overlay.use(2)
    for k, v in locals().copy().items():
        fs.program[k] = float(v)
    fs.render(vertices=3)
    return C.read(components=4)


class Object:
    def __init__(self, data, index=None):
        self.v = ctx.buffer(np.array(data, "f4").tobytes())
        if index is None:
            self.m = gl.TRIANGLE_STRIP
            self.va = ctx.vertex_array(
                ball, [(quadv, "2f", "corner"), (self.v, "4f 4f /i", "pr", "al")]
            )
            self.n = len(data)
        else:
            self.m = gl.TRIANGLES
            self.n = 1
            self.idx = ctx.buffer(index.astype("u4").tobytes())
            self.va = ctx.vertex_array(
                mesh, [(self.v, "3f 3f 3f", "xyz", "normIn", "col")], self.idx
            )

    def draw(self, T=(0, 0, 0), s=1, R=None, stretch=(1, 1, 1),mat=0):
        if R is None:
            R = np.eye(3)
        p = self.va.program
        if hasattr(self, "idx"):
            p["mat"]=float(mat)
            p["stretch"] = tuple(stretch)
        p["R"].write(R.T.astype("f4").tobytes())
        p["T"] = tuple(T)
        p["scale"] = s
        self.va.render(self.m, instances=self.n)

    def release(self):
        self.va.release()
        self.v.release()
        if hasattr(self, "idx"):
            self.idx.release()


def show(items):
    if len(items):
        ob = Object(items)
        ob.draw()
        ob.release()
