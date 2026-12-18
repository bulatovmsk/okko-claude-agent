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
# Rocket: highlight, enamel body, brass collar, star emblem and layered flame.
v=COLORS['violet'];g=COLORS['gold'];wh=COLORS['white']
rocket=[poly('Star emblem',[[0,-7],[1,-3],[5,-2],[1,0],[0,4],[-1,0],[-5,-2],[-1,-3]],wh),rect('Specular edge',[-5,-4],[2,20],1,[.83,.73,1,1]),rect('Gold collar',[0,12],[18,4],2,g),poly('Coral nose',[[0,-27],[9,-13],[-9,-13]],[1,.35,.55,1]),poly('Nose light',[[0,-27],[0,-14],[-7,-14]],[1,.62,.65,1]),rect('Violet enamel',[0,0],[18,28],4,v),poly('Left fin',[[-8,4],[-16,17],[-8,13]],[.37,.21,.80,1]),poly('Right fin',[[8,4],[16,17],[8,13]],[.67,.43,1,1])]
body=layer('Rocket / anticipate then accelerate',rocket,anim([(0,[36,39,0]),(9,[36,42,0]),(15,[36,42,0],(.55,0,1,.45)),(26,[36,-20,0]),(149,[36,-20,0])]),anim([(0,[100,100,100]),(9,[108,92,100]),(15,[94,108,100]),(26,[86,115,100]),(149,[86,115,100])]),anim([(0,100),(23,100),(27,0),(149,0)]),anim([(0,0),(7,-4),(12,3),(17,0),(149,0)]))
flame=layer('Ignition / warm core', [poly('Flame gold',[[0,18],[-6,0],[6,0]],g),poly('Flame pink',[[0,23],[-8,0],[8,0]],COLORS['pink']),poly('White core',[[0,10],[-3,0],[3,0]],wh)],anim([(0,[36,55,0]),(9,[36,57,0]),(15,[36,57,0],(.55,0,1,.45)),(26,[36,-5,0]),(149,[36,-5,0])]),anim([(0,[45,25,100]),(7,[65,40,100]),(12,[95,75,100]),(16,[85,115,100]),(23,[60,145,100]),(27,[0,0,100]),(149,[0,0,100])]),anim([(0,0),(4,0),(8,100),(24,100),(28,0),(149,0)]))
# A little glint at the exit, timed with the first large burst.
glint=layer('Exit sparkle',[poly('Cross',[[0,-10],[2,-2],[10,0],[2,2],[0,10],[-2,2],[-10,0],[-2,-2]],wh)],p([36,10,0]),anim([(0,[0,0,100]),(25,[0,0,100]),(29,[100,100,100]),(38,[0,0,100]),(149,[0,0,100])]))
save('firework.json',doc('Okko / jewel rocket',72,72,[glint,body,flame]))
# Each firework is a reusable precomposition. Individual rays travel independently
# with ease-out movement, thinning tails, fading halos and twinkling embers.
assets=[]
for palette in range(3):
 rng=random.Random(310+palette);ls=[]
 color_sets=[['violet','pink','gold'],['cyan','violet','white'],['gold','pink','white']]
 palette_colors=[COLORS[c] for c in color_sets[palette]]
 for i in range(28):
  a=2*math.pi*i/28+rng.uniform(-.045,.045);radius=rng.uniform(49,85);delay=rng.randint(0,3);life=rng.randint(42,57);c=palette_colors[i%3]
  dx=math.cos(a)*radius;dy=math.sin(a)*radius
  shapes=[rect('White-hot tip',[0,-6],[1.5,3],.75,wh),rect('Colored streak',[0,2],[2.2,17],1.1,c),ellipse('Soft colored halo',[0,-5],[5,5],c)]
  # Halo uses low fill opacity; no blur filters or blend modes required.
  shapes[-1]['it'][1]['o']=p(32)
  ls.append(layer('Ray %02d'%i,shapes,anim([(0,[110,110,0]),(delay,[110,110,0])] if delay else [(0,[110,110,0])]),op=72))
  ls[-1]['ks']['p']=anim([(0,[110,110,0]),(30+delay,[110+dx,110+dy,0]),(65,[110+dx*1.12,110+dy*1.12+8,0])])
  ls[-1]['ks']['r']=p(a*180/math.pi+90)
  ls[-1]['ks']['s']=anim([(0,[0,0,100]),(4+delay,[100,55,100]),(12+delay,[100,110,100]),(31,[65,35,100]),(life,[0,0,100]),(71,[0,0,100])])
  ls[-1]['ks']['o']=anim([(0,0),(2+delay,100),(20,100),(life,0),(71,0)])
 for i in range(18):
  a=rng.uniform(0,2*math.pi);rad=rng.uniform(35,90);dx=math.cos(a)*rad;dy=math.sin(a)*rad;t=rng.randint(15,25)
  ls.append(layer('Ember %02d'%i,[ellipse('Ember',[0,0],[2.2,2.2],palette_colors[i%3])],anim([(0,[110,110,0]),(t,[110+dx*.8,110+dy*.8,0]),(66,[110+dx*1.13,110+dy*1.13+12,0])]),opacity=anim([(0,0),(t-2,0),(t,100),(t+6,35),(t+9,90),(t+19,0),(71,0)]),op=72))
 ring=group('Expanding ring',[{'ty':'el','p':p([0,0]),'s':p([90,90])},{'ty':'st','c':p(palette_colors[0]),'o':p(100),'w':p(1.5),'lc':2,'lj':2}])
 ls.extend([layer('Shock ring',[ring],p([110,110,0]),anim([(0,[0,0,100]),(16,[100,100,100]),(30,[130,130,100]),(71,[130,130,100])]),anim([(0,0),(2,65),(18,0),(71,0)]),op=72),layer('Flash',[ellipse('Flash',[0,0],[12,12],wh)],p([110,110,0]),anim([(0,[0,0,100]),(3,[160,160,100]),(10,[0,0,100]),(71,[0,0,100])]),op=72)])
 assets.append({'id':'burst'+str(palette),'w':220,'h':220,'layers':enumerate_layers(ls)})
for name,w,h in [('phone',360,590),('tablet-portrait',640,730),('tablet-landscape',1024,484)]:
 specs=[(.5,.10,26,0,1),(.22,.35,40,2,.90),(.80,.29,49,1,.88),(.40,.59,62,1,1),(.76,.71,76,2,.85)]
 if w>=640:specs +=[(.13,.76,68,0,.85),(.65,.45,56,0,.85)]
 ls=[]
 for i,(x,y,t,pa,sz) in enumerate(specs):
  factor=sz*(1 if w==360 else 1.25 if w==640 else 1.35)
  z={'ddd':0,'ty':0,'nm':'Firework %d'%(i+1),'refId':'burst'+str(pa),'w':220,'h':220,'sr':1,'ks':{'p':p([x*w,y*h,0]),'a':p([110,110,0]),'s':p([factor*100,factor*100,100]),'r':p(i*11),'o':p(100)},'ao':0,'ip':t,'op':min(150,t+72),'st':t,'bm':0}
  ls.append(z)
 save('fireworks-'+name+'.json',doc('Okko / fireworks / '+name,w,h,ls,assets))
# Refresh embedded data in the standalone preview.
pth=D/'preview.html';s=pth.read_text();a=s.index('const pop=')+len('const pop=');b=s.index(';const animations=[]',a)
s=s[:a]+(D/'firework.json').read_text()+',conf='+json.dumps([json.loads((D/('fireworks-'+n+'.json')).read_text()) for n in ['phone','tablet-portrait','tablet-landscape']],separators=(',',':'))+s[b:]
pth.write_text(s)
