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
# Rich jewel-toned fireworks for Santa's magic. Shared precompositions keep
# the final Lottie self-contained and efficient across the three viewports.
import math,random
FPS=60;END=160
white=[1,.98,.88,1]
palettes=[[[.40,.91,1,1],[.74,.91,1,1],[1,1,1,1]],[[1,.76,.22,1],[1,.94,.59,1],[1,.45,.13,1]],[[1,.31,.43,1],[1,.59,.59,1],[1,.91,.75,1]],[[.76,.45,1,1],[1,.61,.85,1],[.64,.89,1,1]]]
def star(size,c):return poly('Diamond spark',[[0,-size],[size*.19,-size*.2],[size,0],[size*.19,size*.2],[0,size],[-size*.19,size*.2],[-size,0],[-size*.19,-size*.2]],c)
def eachlayer(name,shapes,pos,sc,op,rot=0):
 l=layer(name,shapes,pos,sc,op,p(rot),op=100);return l
assets=[]
for pi,pal in enumerate(palettes):
 randomizer=random.Random(1000+pi);ls=[]
 # Expanding core, warm halo and radiating comet rays.
 for i in range(32):
  a=math.pi*2*i/32+randomizer.uniform(-.025,.025);radius=randomizer.uniform(55,94);vx=math.cos(a)*radius;vy=math.sin(a)*radius;delay=i%4;life=55+randomizer.randint(0,14);c=pal[i%3]
  tip=ellipse('White tip',[0,-9],[2.8,3.3],white)
  trace=rect('Bright comet trail',[0,0],[2.7,22],1.35,c)
  center=ellipse('Soft glow',[0,-8],[7,7],c);center['it'][1]['o']=p(35)
  shapes=[tip,trace,center]
  pos=anim([(0,[110,110,0]),(5+delay,[110,110,0]),(34+delay,[110+vx,110+vy,0]),(76,[110+vx*1.12,110+vy*1.12+13,0]),(99,[110+vx*1.12,110+vy*1.12+13,0])])
  scale=anim([(0,[0,0,100]),(5+delay,[20,25,100]),(10+delay,[100,110,100]),(32,[85,80,100]),(life,[20,15,100]),(99,[20,15,100])])
  opacity=anim([(0,0),(5+delay,0),(9+delay,100),(28,100),(life,0),(99,0)])
  ls.append(eachlayer('Comet ray %02d'%i,shapes,pos,scale,opacity,a*180/math.pi+90))
 # Tiny scattered embers fall and flicker after the initial explosion.
 for i in range(28):
  a=randomizer.uniform(0,math.pi*2);r=randomizer.uniform(38,100);vx=math.cos(a)*r;vy=math.sin(a)*r;start=randomizer.randint(18,29);end=randomizer.randint(72,92)
  dot=star(randomizer.uniform(1.4,2.8),pal[i%3]) if i%3==0 else ellipse('Ember',[0,0],[2.8,2.8],pal[i%3]);
  pos=anim([(0,[110,110,0]),(start,[110+vx*.65,110+vy*.65,0]),(end,[110+vx,110+vy+22,0]),(99,[110+vx,110+vy+22,0])])
  opacity=anim([(0,0),(start-2,0),(start,100),(start+8,35),(start+14,95),(end,0),(99,0)])
  ls.append(eachlayer('Twinkling ember %02d'%i,[dot],pos,p([100,100,100]),opacity))
 ring=group('Illuminated ring',[{'ty':'el','p':p([0,0]),'s':p([95,95])},{'ty':'st','c':p(pal[0]),'o':p(90),'w':p(2),'lc':2,'lj':2}])
 ls.append(eachlayer('Expanding halo',[ring],p([110,110,0]),anim([(0,[0,0,100]),(16,[110,110,100]),(35,[160,160,100]),(99,[160,160,100])]),anim([(0,0),(3,85),(22,0),(99,0)])))
 ls.append(eachlayer('White flash',[star(9,white)],p([110,110,0]),anim([(0,[0,0,100]),(5,[180,180,100]),(15,[0,0,100]),(99,[0,0,100])]),anim([(0,0),(3,100),(15,0),(99,0)])))
 assets.append({'id':'celebration'+str(pi),'w':220,'h':220,'layers':enumerate_layers(ls)})
for suffix,w,h in [('phone',360,590),('tablet-portrait',640,730),('tablet-landscape',1024,484)]:
 # Staggered asymmetrical bursts: the final one continues as Santa exits.
 positions=[(.50,.13,20,0,1.02),(.20,.34,34,1,.84),(.80,.29,48,2,1.0),(.36,.56,62,3,.89),(.72,.55,76,0,1.03),(.50,.72,92,1,.84)]
 if w>=640:positions += [(.12,.60,54,2,.75),(.88,.70,95,3,.82)]
 ls=[]
 for i,(x,y,start,palette,size) in enumerate(positions):
  scale=size*(1 if w==360 else 1.3 if w==640 else 1.45)
  ls.append({'ddd':0,'ty':0,'nm':'Firework %02d'%i,'refId':'celebration'+str(palette),'w':220,'h':220,'sr':1,'ks':{'p':p([x*w,y*h,0]),'a':p([110,110,0]),'s':p([scale*100,scale*100,100]),'r':p(i*13),'o':p(100)},'ao':0,'ip':start,'op':min(160,start+100),'st':start,'bm':0})
 data={'v':'5.7.4','fr':60,'ip':0,'op':160,'w':w,'h':h,'nm':'Santa / bright magical fireworks / '+suffix,'ddd':0,'assets':assets,'layers':enumerate_layers(ls),'markers':[]}
 save('fx-'+suffix+'.json',data)
