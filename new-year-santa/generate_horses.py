"""Generate transparent, vector-only Lottie animations; deterministic output."""
import json, math, random
from pathlib import Path
D=Path(__file__).parent
FPS=60; END=150
COLORS={'violet':[.57,.34,1,1],'pink':[1,.26,.63,1],'gold':[1,.73,.22,1],'cyan':[.23,.88,1,1],'white':[1,.96,.90,1]}
def p(v):return {'a':0,'k':v}
def anim(frames,ease=(.16,1,.3,1)):
 out=[]
 for idx,frame in enumerate(frames):
  t,v,*custom=frame; e=custom[0] if custom else ease
  z={'t':t,'s':v if isinstance(v,list) else [v]}
  if idx<len(frames)-1:z.update({'o':{'x':[e[0]],'y':[e[1]]},'i':{'x':[e[2]],'y':[e[3]]}})
  out.append(z)
 return {'a':1,'k':out}
def tr():return {'ty':'tr','p':p([0,0]),'a':p([0,0]),'s':p([100,100]),'r':p(0),'o':p(100),'sk':p(0),'sa':p(0)}
def fill(c):return {'ty':'fl','c':p(c),'o':p(100),'r':1}
def group(name,shapes):return {'ty':'gr','nm':name,'it':shapes+[tr()]}
def poly(name,pts,c):return group(name,[{'ty':'sh','ks':p({'i':[[0,0]]*len(pts),'o':[[0,0]]*len(pts),'v':pts,'c':True})},fill(c)])
def ellipse(name,pos,size,c):return group(name,[{'ty':'el','p':p(pos),'s':p(size)},fill(c)])
def rect(name,pos,size,r,c):return group(name,[{'ty':'rc','p':p(pos),'s':p(size),'r':p(r)},fill(c)])
def layer(name,shapes,pos=None,scale=None,opacity=None,rotation=None,op=END):
 return {'ddd':0,'ty':4,'nm':name,'sr':1,'ks':{'o':opacity or p(100),'r':rotation or p(0),'p':pos or p([0,0,0]),'a':p([0,0,0]),'s':scale or p([100,100,100])},'ao':0,'shapes':shapes,'ip':0,'op':op,'st':0,'bm':0}
def enumerate_layers(ls):
 for i,l in enumerate(ls):l['ind']=i+1
 return ls
def doc(name,w,h,ls,assets=[]):return {'v':'5.7.4','fr':FPS,'ip':0,'op':END,'w':w,'h':h,'nm':name,'ddd':0,'assets':assets,'layers':enumerate_layers(ls),'markers':[{'tm':0,'cm':'release','dr':0},{'tm':26,'cm':'burst','dr':0}]}
def save(name,data):
 (D/name).write_text(json.dumps(data,separators=(',',':')))
import math
END=420
WHITE=[.96,.95,.9,1]; DARK=[.12,.09,.10,1]; GOLD=[.98,.76,.34,1]; RED=[.64,.09,.12,1]
def softpath(pts):
 ins=[];outs=[]
 for i,(x,y) in enumerate(pts):
  a=pts[(i-1)%len(pts)];b=pts[(i+1)%len(pts)];dx=(b[0]-a[0])/8;dy=(b[1]-a[1])/8;ins.append([-dx,-dy]);outs.append([dx,dy])
 return {'i':ins,'o':outs,'v':pts,'c':True}
def soft(n,pts,c):return group(n,[{'ty':'sh','ks':p(softpath(pts))},fill(c)])
def line(n,pts,c,w):return group(n,[{'ty':'sh','ks':p({'i':[[0,0]]*len(pts),'o':[[0,0]]*len(pts),'v':pts,'c':False})},{'ty':'st','c':p(c),'o':p(100),'w':p(w),'lc':2,'lj':2}])
def e(n,x,y,w,h,c):return ellipse(n,[x,y],[w,h],c)
def shaded(n,shape,light,mid,dark,start,end):
 vals=[0,*light[:3],.48,*mid[:3],1,*dark[:3]]
 return group(n,[shape,{'ty':'gf','o':p(100),'r':1,'t':2,'s':p(start),'e':p(end),'g':{'p':3,'k':p(vals)},'h':p(0),'a':p(0)}])
def shade_ellipse(n,x,y,w,h,light,mid,dark):
 return shaded(n,{'ty':'el','p':p([x,y]),'s':p([w,h])},light,mid,dark,[x-w*.19,y-h*.23],[x+w*.6,y+h*.65])
def shade_soft(n,pts,light,mid,dark,start,end):
 return shaded(n,{'ty':'sh','ks':p(softpath(pts))},light,mid,dark,start,end)
def horse_asset(name,coat,light,shadow,mane,offset):
 # Muscular silhouettes, a softly shaded neck and a recognizable muzzle.
 body=[line('Shoulder contour',[[143,93],[149,102],[148,113],[143,123]],shadow,1.1),line('Flank highlight',[[43,95],[62,87],[94,86],[116,92]],light,1.6),shade_ellipse('Shoulder',132,107,33,45,light,coat,shadow),shade_ellipse('Round haunch',52,109,43,48,light,coat,shadow),shade_ellipse('Chest',130,111,39,48,light,coat,shadow),shade_ellipse('Barrel',92,106,112,55,light,coat,shadow),shade_soft('Neck',[[124,119],[138,102],[157,60],[171,57],[174,84],[165,112],[148,130]],light,coat,shadow,[150,75],[173,126])]

 head=[e('Nostril',203,74,4,3,DARK),e('Eye glimmer',181,55,1.2,1.2,WHITE),e('Eye',180,56,4,4,DARK),e('Muzzle glint',202,70,8,3,light),shade_soft('Horse head',[[162,48],[172,38],[185,41],[188,52],[196,59],[210,66],[208,79],[197,82],[184,77],[174,79],[166,72]],light,coat,shadow,[178,49],[205,83]),soft('Near ear',[[177,43],[180,33],[185,31],[187,43]],coat),soft('Far ear',[[168,45],[167,35],[172,33],[177,44]],shadow)]

 tack=[e('Harness bell',143,102,8,8,GOLD),e('Bridle ring',191,71,5,5,GOLD),line('Bridle',[[175,45],[181,56],[186,68],[199,74],[208,69]],RED,3),line('Bridle cheek',[[183,52],[173,71],[178,78]],GOLD,1.6),line('Breast collar',[[161,72],[145,101],[131,127]],RED,4),line('Girth',[[103,84],[98,107],[100,129]],RED,4),line('Girth gold trim',[[106,85],[102,107],[103,128]],GOLD,1.2),line('Trace harness',[[142,104],[100,110],[48,105],[18,111]],RED,2.7)]
 mane_shape=soft('Windblown mane',[[161,54],[151,57],[143,66],[133,68],[139,74],[125,76],[132,82],[119,86],[126,93],[138,88],[150,76],[160,69]],mane)
 mane_highlight=line('Mane highlight',[[151,60],[142,67],[135,69],[140,74],[128,78]],light,1.3)
 mane_shapes=[mane_highlight,mane_shape]
 mane_layer=layer('Mane wind motion',mane_shapes,p([156,61,0]),rotation=anim([(t,(-3 if (t//12)%2==0 else 3)) for t in range(0,421,12)],ease=(.42,0,.58,1)),op=420);mane_layer['ks']['a']=p([156,61,0])
 tail_shape=soft('Flowing tail',[[36,96],[25,93],[15,89],[8,82],[12,92],[4,97],[16,102],[6,109],[20,109],[16,116],[30,111],[40,106]],mane)
 tail_layer=layer('Tail swish',[line('Tail highlight',[[26,97],[16,94],[11,91]],light,1),tail_shape],p([36,101,0]),rotation=anim([(t,(5 if (t//12)%2==0 else -6)) for t in range(0,421,12)],ease=(.42,0,.58,1)),op=420);tail_layer['ks']['a']=p([36,101,0])
 # Gallop cycle: trailing hind, leading hind, trailing fore, leading fore, suspension.
 # During the 12-frame ground contact the hoof travels backwards at ~4.5 units/frame,
 # cancelling the team's forward translation. Outside contact it rises and recovers.
 period=30; contact=12; hip_to_knee=30; knee_to_hoof=36
 def bounce(t):return -1.1*math.cos(2*math.pi*((t+offset)%period)/period)
 def leg(label,x,phase,back,is_hind):
  legcoat=shadow if back else coat;footcolor=[.21,.20,.20,1]
  upper=shade_soft('Muscular upper leg',[[-8,-2],[8,-2],[7,24],[3,31],[-5,29]],light,legcoat,shadow,[-5,1],[7,29])
  lower=shade_soft('Tapered shin',[[-3,-2],[5,-2],[5,26],[9,31],[7,36],[-2,36]],light,legcoat,shadow,[-3,0],[8,36])
  hoof=soft('Hoof',[[-3,30],[9,30],[13,35],[11,39],[-3,39]],footcolor)
  upper_frames=[];knee_frames=[];foot_frames=[]
  for t in range(0,421,2):
   cycle=(t+offset-phase)%period
   if cycle<=contact:
    fx=27-4.5*cycle;fy=58-bounce(t)
   else:
    u=(cycle-contact)/(period-contact);smooth=u*u*(3-2*u)
    fx=-27+54*smooth;fy=58-17*(math.sin(math.pi*u)**1.5)-bounce(t)
   dist=math.hypot(fx,fy);dist=min(dist,hip_to_knee+knee_to_hoof-.02)
   along=(hip_to_knee**2-knee_to_hoof**2+dist**2)/(2*dist)
   height=math.sqrt(max(0,hip_to_knee**2-along**2));direction=-1 if is_hind else 1
   ux,uy=fx/dist,fy/dist;kx=ux*along+direction*uy*height;ky=uy*along-direction*ux*height
   a1=math.degrees(math.atan2(-kx,ky));a2=math.degrees(math.atan2(-(fx-kx),fy-ky))-a1
   upper_frames.append((t,a1));knee_frames.append((t,a2));foot_frames.append((t,-a1-a2))
  ankle=tr();ankle['p']=p([0,30]);ankle['a']=p([0,30]);ankle['r']=anim(foot_frames,ease=(0,0,1,1))
  hoof_group={'ty':'gr','nm':'Level hoof','it':[hoof,ankle]}
  knee=tr();knee['p']=p([0,30]);knee['r']=anim(knee_frames,ease=(0,0,1,1))
  shin={'ty':'gr','nm':'Articulated knee and shin','it':[hoof_group,lower,knee]}
  return layer(label,[shin,upper],p([x,122,0]),rotation=anim(upper_frames,ease=(0,0,1,1)),op=420)
 # Elements ordered foreground to background for Lottie.
 frontlegs=[leg('Leading front leg',140,12,False,False),leg('Leading hind leg',55,4,False,True)]
 backlegs=[leg('Trailing front leg',136,8,True,False),leg('Trailing hind leg',59,0,True,True)]
 # Keep the bridle on the nodding head, and breast collar/girth on the body.
 head_tack=tack[1:4];body_tack=[tack[0]]+tack[4:]
 headlayer=layer('Head nod and bridle',head_tack+head,p([165,64,0]),rotation=anim([(t,(-2.5 if (t//12)%2==0 else 2)) for t in range(0,421,12)],ease=(.42,0,.58,1)),op=420);headlayer['ks']['a']=p([165,64,0])
 tacklayer=layer('Body harness',body_tack,p([0,0,0]),op=420)

 torso=layer('Body and neck',body,p([0,0,0]),op=420)
 layers=[headlayer,mane_layer,tacklayer]+frontlegs+[torso,tail_layer]+backlegs
 # A shared bob gives weight to each gallop.
 frames=[(t,[0,bounce(t),0]) for t in range(0,421,2)]
 root={'ty':3,'nm':'Gallop bounce','ddd':0,'sr':1,'ks':{'o':p(100),'r':p(0),'p':anim(frames,ease=(.42,0,.58,1)),'a':p([0,0,0]),'s':p([100,100,100])},'ao':0,'ip':0,'op':420,'st':0,'bm':0}
 layers.append(root);enumerate_layers(layers)
 for l in layers[:-1]:l['parent']=root['ind']
 return {'id':name,'w':240,'h':205,'layers':layers}
assets=[horse_asset('horse_silver',[.86,.89,.90,1],[.98,.99,.98,1],[.61,.68,.72,1],[.72,.78,.81,1],0),horse_asset('horse_bay',[.89,.90,.88,1],[1,.99,.96,1],[.63,.68,.68,1],[.79,.82,.81,1],4),horse_asset('horse_chestnut',[.92,.93,.91,1],[1,1,.98,1],[.67,.73,.77,1],[.82,.86,.88,1],8)]

layers=[]
# Three horses arranged close enough to read as a team; height indicates depth.
for i,(asset,x,y,scale) in enumerate([(assets[0],45,22,.84),(assets[1],177,34,.91),(assets[2],325,49,1)]):
 layers.append({'ddd':0,'ty':0,'nm':asset['id'],'refId':asset['id'],'w':240,'h':205,'sr':1,'ks':{'o':p(100),'r':p(0),'p':p([x,y,0]),'a':p([0,0,0]),'s':p([scale*100,scale*100,100])},'ao':0,'ip':0,'op':420,'st':0,'bm':0})
# Draw nearest horse in front.
layers.reverse();enumerate_layers(layers)
d={'v':'5.7.4','fr':60,'ip':0,'op':420,'w':600,'h':260,'nm':'Okko / troika horses','ddd':0,'assets':assets,'layers':layers,'markers':[]}
save('horses.json',d)
