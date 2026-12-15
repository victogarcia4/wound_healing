"""Animated cutaneous anatomy. Unit surfaces, a common section plane and microstructure."""
from geometry import *
from math import exp,sqrt
def smooth(v):
 v=min(1,max(0,v));return v*v*(3-2*v)
def wave(v):return .5-.5*cos(v*2*pi)
def mix(a,b,t):return rgb(a)*(1-t)+rgb(b)*t
def ramp(a,b,n=50):return np.linspace(a,b,n)
def oval(g,p,r,c,e=1,n=20,M=None):g.oval(p,r,c,e,M,n)
def path(g,pts,width,c,n=10):
 # Cardinal spline with controlled radii
 pts=np.array(pts);ps=np.vstack([pts[0],pts,pts[-1]])
 t=np.linspace(0,1,9,endpoint=False)[:,None];segments=[]
 for a,b,u,d in zip(ps,ps[1:],ps[2:],ps[3:]):
  segments.append(.5*(2*b+(u-a)*t+(2*a-5*b+4*u-d)*t**2+(-a+3*b-3*u+d)*t**3))
 curve=np.vstack([*segments,pts[-1]])
 if isinstance(width,tuple):width=np.interp(ramp(0,1,len(curve)),ramp(0,1,len(width)),width)
 g.tube(curve,width,c,n)
def surface(g,p,c):
 n,m=p.shape[:2];norm=unit(np.cross(np.gradient(p,axis=1),np.gradient(p,axis=0)))
 i=np.arange(n*m).reshape(n,m)[:-1,:-1];j=i+1
 g.f.append((np.stack([i,j,i+m,j,j+m,i+m],axis=-1)+g.n).ravel())
 g.v.append(np.concatenate([p,norm,np.broadcast_to(rgb(c),p.shape)],axis=2).reshape(-1,9));g.n+=m*n
def vessel(x,j):
 return -1.25-.245*j+.16*np.sin(x*1.4+.34*j)+.054*np.sin(x*3.3-j)+.035*np.cos(5.1*x)
def branch(x,i):
 y=vessel(x,0)
 return [(x,y,.08),(x+.18*sin(i),y*.75,.10),(x+.26*sin(i*3),-.26,.05),(x-.12,.09,.095),(x+.22*sin(i),.43,.095)]
def hairline(y):return -.83+.337*(1.04-y)+.072*np.sin(1.97*(1.04-y))
@lru_cache(None)
def model(name,c='ffffff',e=1):
 g=Shape();rng=np.random.default_rng(4601);r=rng.uniform
 if name=='top':
  x,z=np.meshgrid(ramp(-8,8,382),ramp(-14,0,192));surface(g,grid(x,0,z),c)
 if name=='face':
  x,y=np.meshgrid(ramp(-8,8,346),ramp(-5,1.04,121));surface(g,grid(x,y,0),c)
 if name=='ov':oval(g,(0,0,0),1,c,e,40)
 if name=='fat':
  for i in range(54):
   x=r(-6.,6.);y=r(-3.38,-1.94)+.15*sin(x*3.1)
   for j in range(10):
    xx=x+r(-.42,.42);yy=y+r(-.32,.32);z=r(.02,.19)
    if yy>-1.77+.16*sin(xx*3.1):continue
    size=r(.092,.226)
    oval(g,(xx,yy,z),(size,size*r(.64,1.25),size*r(.79,1.13)),mix('e8a031','ffda75',r(.13,1)),r(.71,1.23),14,rot(z=r(0,3)))
  for i in range(17):
   x=r(-5,5);path(g,[(x,-1.57,.12),(x+.16,-1.93,.26),(x-.06,-2.31,.34),(x+.48,-3.1,.30)],(.008,.016,.008),'d98848',6)
 if name=='stroma':
  for i in range(1010):
   x=r(-6.2,6.2);y=r(-1.97,.55);z=r(-.012,.038)
   w=r(.13,.91);ph=r(0,6.28);a=r(-.55,.55)+.29*sin(x*4+y*6)
   d=ramp(-w,w,16)
   g.tube(grid(x+d,y+d*a+.035*np.sin(6*d+ph)+.023*np.sin(d*14+x),z+.018*np.cos(9*d)),r(.003,.011),mix('b36359','f7b792',r(.26,.87)),5)
  for i in range(311):
   x=r(-5.9,5.9);y=r(-1.67,.55)
   oval(g,(x,y,.044),(r(.024,.078),r(.008,.019),.013),mix('a75249','f6b69e',r(0,1)),1,8,rot(z=r(-.66,.66)))
 if name in ('artery','vein'):
  j=int(name=='vein');x=ramp(-7,7,250)
  g.tube(grid(x,vessel(x,j),.074+.046*np.cos(x*2+j)),(.079+.024*j)*(.95+.079*np.cos(x*3.14)+.037*np.sin(x*11.)),['ae2e2e','6c475b'][j],18)
 if name=='network':
  for i in range(14):
   x=(i-6.5)*.82+r(-.156,.156)
   if c=='reserve' and abs(x)<1.88:continue
   points=branch(x,i)
   path(g,points,(.042,.031,.019,.009),'b03c39')
   for j in [-1,1]:
    y=r(-.57,-.12);end=r(.34,.54)
    path(g,[(x+.26*sin(i*3),-.26,.05),(x+.29*j,y+.2,.068),(x+.44*j,.14,.07),(x+.37*j,end,.072),(x+.29*j,end-.24,.081)],(.018,.016,.009,.009),['b84037','844759'][int(j==1)],7)
    path(g,[(x-.12,.09,.095),(x-.13+.23*j,.29,.09),(x-.1+.29*j,.42,.09),(x+.23*j,.58,.054)],(.017,.005),'bd6452',6)
   path(g,[(x+.17,vessel(x+.17,1),.1),(x-.04,-1.04,.075),(x+.13,-.65,.062),(x+.11,-.17,.061),(x+.08,.32,.042)],(.04,.025,.01),'735264')
 if name=='nerve':
  path(g,[(0,-1.38,.136),(.17,-.88,.135),(-.02,-.61,.12),(.11,-.21,.19),(.09,.19,.11)],(.048,.028,.019),'f5b058')
  for j in range(16):
   x=r(-.51,.47)
   path(g,[(.11,-.21,.19),(.09,.06,.11),(x*.68,.26,.133),(x+.082,.41,.12),(x,r(.49,.70),.10)],(.016,.009,.004),'edb362',6)
 if name=='peach':
  for i in range(144):
   x=r(-6,6);z=r(-7,-.09);y=1.026+.058*sin(1.34*x+.32*z)+.05*sin(x*2.17+z*.8)
   h=r(.08,.45);a=r(-.35,.09)
   path(g,[(x,y-.07,z),(x+a*.35,y+h*.49,z-.03),(x+a,y+h,z-.105)],(.009,.006,.0012),mix('654438','a9795e',r(0,1)),5)
 if name=='coil':
  a=ramp(0,19*pi,405)
  g.tube(grid(.45*np.cos(a)*(.86+.27*np.sin(2.17*a)),.32*np.sin(a*1.78)+.09*np.cos(a*.41),.18*np.sin(a)+.1*np.cos(2.7*a)),.082+.011*np.sin(7*a),c,14)
  for i in range(61):
   t=r(0,6.28);z=r(.03,.26)
   oval(g,(r(-.42,.42),r(-.28,.28),z),(.039,.025,.035),c,1,8)
 if name=='duct':
  y=ramp(-.84,1.034,154);g.tube(grid(.034*np.sin(10*y)+.016*np.sin(y*33),y,.046*np.sin(14*y)),.062-.015*y,c,16)
 if name=='apoduct':
  path(g,[(1.23,-.87,.21),(1.21,-.54,.16),(.85,-.26,.15),(.38,-.32,.152),(-.13,-.06,.145),(-.48,.25,.18)],(.079,.071,.051),c,14)
 if name=='sheath':
  y=ramp(-1.58,1.07,96);a=ramp(0,pi*2,36)
  w=.162+.17*np.exp(-((y+1.32)/.29)**2)+.05*np.exp(-((y-.68)/.41)**2)
  w*=np.minimum(1,np.sqrt((y+1.58)*6))
  surface(g,grid(hairline(y[:,None])+w[:,None]*np.cos(a),y[:,None],.094+w[:,None]*.5*np.sin(a)),c)
  for i in range(74):
   y=r(-1.53,.88);x=hairline(y)+r(-.13,.13)
   oval(g,(x,y,.164),(.019,.044,.02),mix('773634','eda18b',r(.12,.76)),1,10,rot(z=.36))
 if name=='shaft':
  y=ramp(-1.39,3.35,92)
  g.tube(grid(hairline(y)-.144*np.maximum(y-1.04,0)**2,y,.232-.113*np.maximum(y-.96,0)),(.064+.017*np.exp(-((y+1.25)/.36)**2))*(1.-np.maximum(y-1.03,0)*.247),c,18)
 if name=='oil':
  for j in range(7):
   x=.28*cos(j*2.38);y=.255*sin(j*2.38)
   for i in range(14):
    a=r(0,pi*2);f=r(.03,.178);w=r(.049,.134)
    oval(g,(x+f*cos(a),y+f*sin(a),r(-.09,.11)),(w,w*r(.84,1.2),w),mix('ca793d','f4c872',r(.31,1)),.93,12)
  path(g,[(.12,-.12,0),(-.12,.08,.03),(-.36,.11,0),(-.68,.27,.02)],(.09,.083,.05),'e3a757')
 if name=='arrector':
  for i in range(14):
   z=r(.081,.14);w=r(-.057,.06)
   path(g,[(-2.08,.58+w,z),(-1.72,.32+w,z),(-1.1,-.14+w,z+.03),(-.33,-.54+w,z+.02)],(.008,.025,.015),'ad4842',7)
 if name=='rbc':g.oval((0,0,0),1,c,n=32,disc=True)
 if name=='white':
  a=ramp(-pi/2,pi/2,65)[:,None];b=ramp(0,2*pi,128)
  q=grid(np.cos(a)*np.cos(b),np.sin(a),np.cos(a)*np.sin(b))
  rr=1+.09*np.sin(q[:,:,0]*5)*np.cos(q[:,:,2]*7)+.042*np.sin(q[:,:,1]*24)*np.sin(q[:,:,0]*26)
  g.surface(q*rr[:,:,None],c)
  for i in range(430):
   a=r(0,6.28);y=r(-1,1);unit=V([cos(a)*sqrt(1-y*y),y,sin(a)*sqrt(1-y*y)])
   oval(g,unit*.99,r(.037,.101),mix('bb9996','f6e6d4',r(.35,1)),1,8)
 if name=='lum':
  x=ramp(-8,8,147);a=ramp(.0,pi,96)[:,None]
  w=1.36+.087*np.sin(1.34*x+.21*np.sin(7*a))+.052*np.cos(4.*x+3*a)+.02*np.sin(18*a+x*11)
  surface(g,grid(x,w*np.cos(a),-w*np.sin(a)),c)
  for j in [-1,1]:
   x,y=np.meshgrid(ramp(-8,8,123),ramp(1.37,4.6,64))
   surface(g,grid(x,j*(y+.19*np.sin(x*1.69)+.02*np.cos(x*12)),.03*np.sin(8*x+y*6)-.17),'d89781')
   for i in range(88):
    x=r(-6,6);w=r(.22,.77);y=j*(1.57+r(-.15,.65))
    if j>0 and abs(x)<.52:continue
    oval(g,(x,y,.12+r(-.32,.22)),(w,.162,.22),mix('bd6251','f6aca1',r(0,1)),1,14,rot(z=r(-.33,.33)))
 if name=='fibrin':
  for i in range(91):
   a,b=r(-1.15,1.15,2);x=ramp(a,b,21)
   path(g,[(a,r(.62,1.55),r(.3,.8)),((a+b)*.5,r(.58,1.61),r(.36,.91)),(b,r(.73,1.61),r(.4,.88))],r(.004,.016),mix('b68650','ffe8a9',r(.27,1)),5)
 if name=='collagen':
  for i in range(29):
   x=ramp(-1,1,59);ph=r(0,6.28);y=r(-.031,.031)
   g.tube(grid(x,y+.019*np.sin(x*14+ph)+.036*np.sin(x*7.),.026*np.cos(x*16+ph)),r(.004,.014),mix('d68569','ffe1bb',r(.32,1)),5)
 if name=='sprout':
  a=ramp(0,1,38)
  g.tube(grid(.129*np.cos(pi*a)+.03*np.sin(19*a),np.sin(pi*a)**.75,.03*np.sin(18*a)),.021+.007*np.cos(a*4),c)
 if name=='graft':
  x,z=np.meshgrid(ramp(-1.7,1.7,150),ramp(-2.05,.12,52))
  for i in [0,1]:
   surface(g,grid(x,.075*np.sin(3*x+z*2)+.052*np.cos(5*z)+i*.225,z),c if i else 'b96151')
  x,y=np.meshgrid(ramp(-1.7,1.7,150),ramp(0,.225,10))
  surface(g,grid(x,.075*np.sin(3*x+.24)+.052*cos(.6)+y,.121),'e59c81')
 if not g.v:raise KeyError(name)
 return g.build()
def figurine():
 g=Shape()
 # One continuous profile per region of an opaque fitted suit.
 def profile(rows,c):
  data=V(rows);ys=ramp(data[0,0],data[-1,0],122)[:,None]
  x,z,w,d=[np.interp(ys,data[:,0],col) for col in data.T[1:]]
  a=ramp(0,2*pi,60)
  surface(g,grid(x+w*np.cos(a),ys,z+d*np.sin(a)),c)
 profile([(-.38,0,0,.14,.16),(-.28,0,0,.385,.241),(-.05,0,0,.403,.252),(.30,0,0,.333,.196),(.57,0,0,.377,.225),(.93,0,0,.49,.267),(1.16,0,0,.51,.23),(1.23,0,0,.494,.207),(1.3,0,0,.28,.174),(1.4,0,0,.151,.141),(1.69,0,0,.145,.125)],'497983')
 profile([(1.46,0,.074,.043,.067),(1.54,0,.04,.152,.164),(1.68,0,0,.19,.235),(1.87,0,-.01,.213,.255),(2.,0,-.02,.19,.22),(2.09,0,-.026,.124,.16),(2.132,0,-.028,.002,.008)],'557f84')
 for i in [-1,1]:
  oval(g,(i*.194,1.757,-.016),(.034,.067,.047),'557f84')
  profile([(-2.35,.29*i,.055,.074,.09),(-2.24,.29*i,0,.086,.099),(-2.0,.28*i,-.029,.103,.117),(-1.68,.274*i,-.035,.142,.16),(-1.56,.27*i,-.03,.145,.169),(-1.35,.25*i,.0,.127,.135),(-1.23,.251*i,.021,.135,.146),(-1.02,.243*i,.004,.153,.175),(-.62,.236*i,0,.194,.22),(-.31,.212*i,0,.20,.245),(-.11,.203*i,0,.19,.205)],'4e7980')
  oval(g,(i*.29,-2.357,.077),(.113,.078,.224),'4e7980',.87)
 return g.build()
@lru_cache(None)
def arm(c):
 g=Shape()
 for x,y,w,h,ang in [(.487,1.09,.146,.184,.21),(.59,.785,.129,.306,.265),(.682,.49,.09,.107,.22),(.771,.235,.098,.278,.35),(.864,-.057,.066,.104,.26),(.93,-.216,.087,.155,.35)]:
  oval(g,(x,y,0),(w,h,w*1.16),c,.91,26,rot(z=ang))
 for i in range(4):
  x=.921+i*.034
  path(g,[(x,-.291,0),(x+.041,-.39,.011),(x+.066,-.47+.023*abs(i-1),.03)],(.021,.016,.011),c)
 path(g,[(.862,-.19,0),(.826,-.29,.043),(.814,-.34,.09)],(.032,.024,.014),c)
 return g.build()
figurine=lru_cache(None)(figurine)
def render(key,t,u,p):
 kind={'sun':1,'blister':2,'deep':3,'full':4,'cut':5,'matrix':6,'sprout':7,'close':8,'scar':9,'keloid':10,'graft':11,'goose':12,'acne':13,'groove':16,'dilate':17,'narrow':18,'balance':19,'sense':20}.get(key,0)
 gl.mesh['stage']=(float(p),float(t),float(u),float(kind))
 m=smooth(u);s=1.04+.19*sin(pi*u);yaw=-.12+.22*m;tilt=.27+.14*sin(u*pi)
 center=V([.22-.44*m,-.05,0])
 if key in ('sun','blister','deep','full','cut','close','scar','keloid','graft'):
  tilt=.86-.66*smooth((p-.17)/1.63)+.175*smooth(p-2.87)
  s=1.59-.47*smooth(p-1.28);center[1]=.69-.77*smooth(p-.6)
 if key in ('follicle','cycle','goose','oil','acne','apocrine','sweat'):
  tilt=.42-.25*sin(pi*u);center[1]=.31-.43*sin(pi*u)
  if key in ('oil','acne'):s=1.425+.31*sin(pi*u);center[1]=.42
  if key=='follicle':center[1]=.75-1.4*smooth(p*.52)
  if key=='cycle':center[0]=.46
  if key=='goose':center[0]=-.66
 if key in ('sense','narrow','dilate','balance'):tilt=.26+.17*cos(u*5);center[1]=-.33
 if key in ('vapor','exchange'):
  s=1.245;tilt=.99-.31*sin(u*pi);center=V([.34-.67*m,1.,-1.8])
 if key in ('clot','leak','immune'):tilt=.08+.09*sin(pi*u);center[1]=.23+.37*sin(pi*u);s=.96+.19*sin(pi*u)
 if key=='area':tilt=0;s=.974;yaw=.079*sin(u*6);center=V([0,-.26,0])
 if key in ('nail','grow','groove'):tilt=.26+.53*sin(pi*u);s=1.04+.145*sin(pi*u);center=V([.13,-.17,-.32])
 R=rot(yaw,tilt,-.054+.065*u if key!='area' else 0)
 def draw(asset,pos=(0,0,0),sizes=(1,1,1),mat=0,M=None):
  if min(abs(V(sizes)))<.0004:return
  asset.draw(s*(R@(V(pos)-center)),s,R if M is None else R@M,sizes,mat)
 def put(name,pos=(0,0,0),sizes=(1,1,1),c='ffffff',mat=0,M=None):draw(model(name,c),pos,sizes,mat,M)
 def o(pos,r,c,mat=0,M=None):put('ov',pos,r,c,mat,M)
 def dot(pos,size,c,mat=0):o(pos,(size,)*3,c,mat)
 if key=='area':
  # Accent the subject's left arm in both projections and the anterior torso.
  armTint=bytes((mix('497983','bf3e30',smooth((p-2)*3))*255).astype('uint8')).hex()
  for side in [-1,1]:
   mat=21 if side==-1 else 22;loc=(side*1.77,0,0);facing=rot(0 if side==-1 else pi)
   draw(figurine(),loc,mat=mat,M=facing)
   draw(arm(armTint),loc,M=facing)
   draw(arm('497983'),loc,(-1,1,1),M=facing)
  return
 if key in ('leak','clot','immune'):
  constrict=1-.27*sin(pi*min(1,p/1.55)) if key=='clot' else 1
  put('lum',sizes=(1,constrict,1),c='ad5048',mat=10)
  for i in range(36):
   x=((i*.1913+t*.142)%1-.5)*11.4
   a=i*41.1
   put('rbc',(x,constrict*.83*sin(a)+.1*sin(t+i),.71*cos(i*15.2)),(.385,.141,.385),'b41924',4,rot(i+.44*t,i+.31*t,1.71*i))
  if key=='clot':
   for i in range(47):
    q=smooth(p*1.36-.7-i*.022)
    o((.76*sin(i*4)+2.43*(1-q),1.19+.32*sin(i*13)-.56*(1-q),.63+.115*cos(i)),(.116*q,.086*q,.11*q),'d19783',10,rot(i,t*.28,i*.54))
   for i in range(6):
    put('rbc',(.71*sin(i*4),1.07+.29*cos(i*18),.59),(.258*smooth(p-1.27),.086,.26),'a62320',4,rot(i,i*.83,1))
   put('fibrin',sizes=(smooth(p-1.55),1,1))
  else:
   for i in range(57):
    a=(t*.21+i*.13)%1
    dot((3.81*sin(i*8)+.22*sin(3*a+i),.48+2.64*a,.45),(.043+.026*wave(i*.35))*sin(pi*a)**.4,'ffcf7b' if i%3==0 else 'a1c9d6',5 if i%3 else 0)
   if key=='immune':
    q=smooth((p-.58)/1.59);squish=sin(pi*q)
    put('white',(-.71+.85*q,.29+1.62*q,.98),(.56-.25*squish,.53+.18*squish,.51),'e7d8cb',10,rot(t*.24,t*.31))
    for i in range(12):dot((.36+.51*sin(i),1.91+.24*cos(i*3),.74),.092*(1-smooth(p-1.98)),'77453d')
   else:
    for i in range(38):dot((3.55*sin(i*4.32),2.19+.32*sin(i*25.7),.37),(.10+.06*sin(i))*smooth(p*.64),'bdcdde',5)
  return
 if key in ('nail','grow','groove','shiver'):return special(key,t,u,p,put,o,draw)
 put('face',mat=2);put('top',mat=1)
 if key not in ('vapor','exchange'):
  put('fat',mat=3)
  put('stroma',mat=11)
  reserve=key in ('deep','full','cut','graft','matrix','sprout','scar','close','keloid')
  put('network',c='reserve' if reserve else 'normal',mat=4)
  width=1.
  if key in ('dilate','narrow','balance','sense'):
   a=smooth(p*.92)
   if key=='narrow':a=1-a
   if key=='balance':a=smooth(p-1.74)
   width=.61+.78*a
  for j,nm in enumerate(['artery','vein']):
   put(nm,mat=25+j)
   for i in range(29):
    x=((i*.116+(1-j*2)*(.12*t+.103*(width-1.)))%1-.5)*10.7
    put('rbc',(x,vessel(x,j),.08+.067*width+.046*cos(x*2+j)),(.052*width,.033*width,.034*width),'cf4034' if not j else '86505b',4,rot(i+t*3,i,sin(x)*.32))
 if key not in ('cut','matrix','close','scar','keloid','graft'):put('peach',mat=6)
 if key in ('layers','sun','blister','deep','full','graft','cut','matrix','sprout','close','scar','keloid'):
  for x in [-2.2,2.37]:put('nerve',(x,0,0))
  put('sheath',(-2.33,0,0),c='b05c4e',mat=3)
  put('shaft',(-2.33,0,0),c='482516',mat=6)
  put('coil',(3.09,-.99,.04),(.78,.78,.78),'d6937b',3)
  put('duct',(3.09,0,.061),c='e2a179')
  if key=='layers':
   for i in range(28):
    a=(i*.293+t*.196)%1
    dot((1.79*sin(i*3.57),.37+a*.47,.11),.024*sin(a*pi),'ffe09e')
  if key=='deep':
   for i in range(3):
    x=-.71+i*.63
    o((x,-1.029+.074*sin(i*3.8),.07),(.090,.138,.067),'e69378',3,rot(z=.12*i))
  if key=='cut':
   for i in range(12):
    a=(t*.38+i*.31)%1;dot((.49*sin(i*2.17),.25-.64*a,.12),.096*smooth(p-1.46)*sin(pi*a)**.36,'aa2426',4)
  if key=='graft':
   f=smooth((p-1.58)*.85)
   put('graft',(0,1.47-.96*f,.04),(1,1,1),'f2b798',7,rot(.14*(1-f),.15*(1-f),.18*(1-f)))
   for i in range(9):put('sprout',((i-4)*.31,-1.17,.126),(.92,(1.80+.15*sin(i*4))*smooth(p-2.91),1),'bb3937',4,rot(z=.19*cos(i*2.32)))
  if key in ('matrix','sprout','close','scar','keloid'):
   remodel=smooth((p-.6)*.64) if key=='scar' else int(key=='keloid')
   for i in range(21):
    v=smooth(p*.59-i*.055) if key=='matrix' else 1
    put('collagen',(.21*sin(i*21),-.86+.066*i+.058*sin(i*6.8),.076+.048*cos(i)),(v*(1.19+.23*sin(i*7.1))*(1-.48*remodel),.42,.55),M=rot(0,0,.42*sin(i*2.84)*(1-.68*remodel)))
   if key=='matrix':
    for i in range(10):
     x=(1-.78*smooth(p*.68+i*.04))*(-1)**i*1.52
     o((x,-.76+.14*i,.16),(.37,.055,.06),'975c72',10,rot(z=.47*cos(i*1.4)))
     o((x,-.76+.14*i,.21),(.119,.037,.023),'543450')
   for i in range(10):
    v=(.15+.85*smooth(p*.54-i*.046)) if key=='sprout' else .51 if key=='matrix' else 1-.84*remodel
    put('sprout',((i-4.5)*.264,-1.05,.142),(.87,(1.39+.23*sin(i*3.44))*v,.93),'b83231',4,rot(z=.14*cos(i*4)))
   if key=='close':
    f=smooth(.12+p*.42)
    for side in [-1,1]:
     for i in range(46):
      x=side*1.32*(1-(i+.5)/46*f)
      o((x,.87-.49*(1-smooth(p*.46))*smooth(1.65-abs(x))+.043*sin(x*8)+.023*sin(i*7),.052),(.063*f,.069,.048),'c27362',3)
   if key=='keloid':
    for side in [-1,1]:o((side*.64,.83,.093),(.014,.44,.018),'562f3d')
  return
 return accessories(key,t,u,p,put,o,draw,dot)

def accessories(key,t,u,p,put,o,draw,dot):
 def sweat(x,open=True,apo=False):
  col='95647b' if apo else 'da9573'
  put('coil',(x,-1.08,.154),(1.09,1,1),col,3)
  if apo:put('apoduct',c='ab7181',mat=3)
  else:
   put('duct',(x,0,.101),c='cc8971',mat=3)
   o((x,1.052,.002),(.078,.036,.121),'873e34')
  if not open:return
  for i in range(8):
   a=(t*.34+i/8)%1
   if apo:
    q=(1.23-1.71*a,-.62+.88*a+.14*sin(6.28*a),.211)
   else:
    y=-.84+1.91*a
    q=(x+.034*sin(10*y)+.016*sin(y*33),y,.152+.044*sin(14*y))
   dot(q,.041,'f1d6b2' if apo else 'a6dfe9',4)
  if not apo:
   f=.046+.226*wave(t*.124)
   o((x,1.085+f*.21,-.12),(f*1.4,f,.98*f),'b5e0f6',5)
 if key in ('sweat','balance'):sweat(0 if key=='sweat' else .73,key=='sweat' or p>2)
 if key in ('dilate','narrow','sense','balance'):
  q=smooth(p-.24)
  if key=='narrow':q=1-q
  if key=='balance':q=smooth(p-1.67)
  for j in range(11):
   x=(j-5)*.82
   for i in range(4):
    a=(t*(.12+.26*q)+i*.25)%1
    y=vessel(x,0)*(1-a)+.53*a
    dot((x+.095*sin(7*a+j),y,.132),.014+.023*q,'ea6d56',4)
  if key=='sense':
   put('nerve',(-.6,0,.16))
   for i in range(4):
    f=(t*.39+i*.25)%1
    dot((-.53+.063*sin(13*f),.51-1.87*f,.34),.047*sin(pi*f)**.41,'ffdc74')
 if key in ('follicle','cycle','goose','oil','acne','apocrine'):
  growth=1-.49*smooth((p-.81)*1.36)+.49*smooth(p-1.94) if key=='cycle' else 1
  narrow=1-.50*smooth(p-2.84) if key=='cycle' else 1
  angle=-.344*smooth(p-1.1) if key=='goose' else 0.
  def hair(offset,h,tilt,slim):
   M=rot(z=tilt)
   root=V([-.83+offset,1.04,0])
   trans=root-M@V([-.83,h*1.04,0])
   put('sheath',trans,(1,h,1),'bd6757',3,M)
   put('shaft',trans+M@V([-.83*(1-slim),0,.052]),(slim,h,1),'472516',6,M)
   base=trans+M@V([hairline(-1.346),-1.346*h,.271])
   o(base,(.156,.20,.069),'d68776',3,M)
   for i in range(21):
    a=3.32*i/20-.12
    o(base+M@V([.235*cos(a),.269*sin(a),.017]),(.04,.055,.035),'924137',3,rot(z=a))
   if key in ('follicle','cycle'):
    for i in range(13):
     a=(i/13+t*.158)%1
     y=-1.04+2.24*a
     dot(trans+M@V([hairline(y),h*y,.334]),.032*sin(pi*a)**.39,'ffce76')
   if key=='cycle' and 1.68<p<3.14 and not offset:
    f=smooth((p-1.68)*.79)
    o((-1.28-1.6*f,1.74+.67*f,.012),(.031*(1-f),.68,.032),'553022',6,rot(z=.33+f*.91))
  hair(0,growth,angle,narrow)
  if key=='cycle':hair(2.31,.936,0,1)
  if key in ('goose','follicle','oil','acne'):
   f=smooth(p-1.1) if key=='goose' else 0
   put('arrector',(-.53*f,.19*f,.078),(1-.255*f,1-.228*f,1),'9f3632',4)
  if key in ('oil','acne','follicle'):
   put('oil',(.11,.032,.232),(.96,1.04,1),mat=3)
   for i in range(9):
    a=(i/9+t*.224)%1;y=.118+.859*a
    dot((hairline(y)+.52*max(0,1-3.6*a),y,.332),.052*sin(pi*a)**.4,'ffd157',4)
   if key=='acne':
    f=smooth((p-.28)*1.28)
    o((-.781,.828,.21),(.23*f,.40*f,.151*f),'e6ac55',3,rot(z=.26))
    o((-.844,1.216,.196),(.176*f,.11*f,.148*f),'51261d',10)
  if key=='apocrine':sweat(1.23,True,True)
 if key=='vapor':
  humidity=smooth(p-1.57)
  for i in range(83):
   x=4.71*sin(i*14.29);z=-.31-4.42*wave(.752*i)
   q=(t*.148+i*.37)%1
   size=(.035+.226*wave(i*.35)**2)*min(1,q*6)*(1.-q*(1-.93*humidity))
   y=1.037+.065*sin(1.34*x+.32*z)+.057*sin(x*2.17+z*.8)
   o((x,y+size*.21,z),(size*1.16,size*.76,size),'b2cadd',5)
   if i%3==0:
    a=(t*.36+i*.25)%1
    dot((x+.13*sin(11*a+i),y+size+1.34*a,z),.022*sin(pi*a)*(1.-humidity*.86),'acdfef')
 if key=='exchange':
  if 1.96<p<3.04:
   amount=smooth((p-1.96)*7)*smooth((3.04-p)*7)
   draw(model('ov','6195b0',.38),(0,1.61+2.69*(1-amount),-1.88),(1.99,.55,.55),4,rot(z=.04))
  for i in range(72):
   a=(t*.439+.131*i)%1
   x=3.84*sin(i*12.89);z=-2.12+.88*cos(i*1.75)
   if p>=3:dot((a*8.64-4.32,1.28+.17*sin(a*6+i)+.46*wave(i*.314),z),.04*sin(a*pi),'8ad1ea')
   else:dot((x*(.37 if p>=2 else 1)+.068*sin(a*16),1.09+a*(.47 if p>=2 else 1.89),z+.61*a),.04*sin(a*pi),'ffb356')

@lru_cache(None)
def anatomy(name):
 g=Shape();rng=np.random.default_rng(7);r=rng.uniform
 if name=='finger':
  a=ramp(0,pi,84)[:,None];x=ramp(-3.04,6,275)
  radius=np.sqrt(1.-np.minimum(np.maximum(0.,-(x+1.64)/1.403),1.)**2)
  h=1.27+.067*np.sin(x*1.52)+.124*np.exp(-((x-2.45)/.66)**2)
  surface(g,grid(x,-.63+radius*h*np.cos(a),-radius*1.71*np.sin(a)), 'e1a37a')
  a=ramp(-1,1,58)[:,None]
  surface(g,grid(x,-.63+a*radius*h,.005),'de8872')
  for i in range(770):
   x=r(-2.87,4.3);y=r(-1.8,.54)
   if x< -1.64 and (x+1.64)**2/1.62+((y+.63)/1.12)**2>1:continue
   oval(g,(x,y,.006),(.056,.019,.012),mix('c9655a','f5c58e',r(0,1)),1,8,rot(z=r(-.8,.8)))
  for i in range(144):
   x=r(-2.01,4.3);y=r(-1.68,-1.22)
   if x< -1.6 and (x+1.6)**2+((y+.55)/1.08)**2>1:continue
   oval(g,(x,y,.042),(r(.049,.13),r(.052,.13),.07),mix('e69c5c','f3c982',r(0,1)),1,12)
 if name=='bone':
  x=ramp(-2.235,2.496,128)
  radius=.245+.19*np.exp(-((x+1.86)/.49)**2)+.25*np.exp(-((x-1.997)/.54)**2)
  radius*=np.minimum(1.,np.sqrt(np.minimum(x+2.235,2.496-x)*4))
  g.tube(grid(x,-.51+.044*x,.092),radius,'f4d7aa',38)
  for i in range(190):
   x=r(-2,2.33);z=.245+.19*exp(-((x+1.86)/.49)**2)+.25*exp(-((x-1.997)/.54)**2)
   a=r(-1.08,1.08)
   oval(g,(x,-.51+.044*x+z*sin(a),.092+z*cos(a)),(.039,.024,.012),'c68964',1,8)
 if name=='plate':
  a=ramp(0,pi,70)[:,None];x=ramp(-3.67,1.72,258)
  z=-1.45*np.sin(a)
  end=x+.79*np.maximum(-x-2.63,0)**2*(z/1.45)**2
  y=.71-.019*x*x+.063*np.cos(x*.84)-.49*(z/1.45)**2+.006*np.sin(124*z)
  for d in [0.,.133]:surface(g,grid(end,y+d,z),'eab19c')
  s=ramp(0,.133,15)[:,None]
  surface(g,grid(x,.71-.019*x*x+.063*np.cos(x*.84)+s,0),'eed3b6')
 if name=='fold':
  x=ramp(.86,5.21,171);a=ramp(0,pi,64)[:,None]
  f=np.sqrt(np.minimum(1.,(x-.86)*3.2))
  surface(g,grid(x,.775+(.276+.065*np.sin(2.5*x))*f*np.cos(a),-f*1.54*np.sin(a)),'df9b76')
  oval(g,(2.63,.776,.008),(1.769,.303,.056),'de9374',.68,62)
 if name=='myofiber':
  x=ramp(-4.33,4.33,154)
  for j in range(16):
   a=j*.39269
   g.tube(grid(x,.21*cos(a)+.054*np.sin(x*.87),.21*sin(a)+.029*np.cos(x*1.31)),.051+.003*np.sin(x*41),mix('b94339','e1846a',r(0,1)),9)
  for j in range(7):
   x=r(-3.9,3.9);a=r(-1.,1.)
   oval(g,(x,.254*sin(a),.26*cos(a)),(.16,.036,.056),'7e3243')
 return g.build()
def special(key,t,u,p,put,o,draw):
 if key=='shiver':
  for i in range(14):
   q=wave(t*2.36+i*.271)*(1-.92*smooth(p-1.83))
   draw(anatomy('myofiber'),((i%2-.5)*.38,(i-6.5)*.49,.21*sin(i*3.71)),(1-.19*q,1+.116*q,1+.131*q),9,rot(y=.06*sin(i),z=.146))
  return
 draw(anatomy('finger'),mat=7)
 draw(anatomy('bone'),mat=3)
 o((-.58,.562,.038),(2.02,.19,.075),'b25554',3)
 for j in range(36):
  put('sprout',(-2.25+j*.106,.132,.102),(.227,.32+.059*sin(j),.4),'ab423d',4,rot(z=.18))
 draw(anatomy('plate'),mat=8)
 draw(anatomy('fold'),mat=7)
 o((1.287,.556,.119),(.711,.136,.073),'924c5b',3,rot(z=.056))
 for i in range(31):
  x=.75+i*.034
  o((x,.52+.053*sin(i),.182),(.034,.049,.024),'bf796d',3)
 for i in range(11):
  a=(i/11+t*.094)%1;x=1.57-5.18*a
  o((x,.74-.019*x*x+.063*cos(x*.84),.071),(.034,.019,.028),'fff4b8',4)

