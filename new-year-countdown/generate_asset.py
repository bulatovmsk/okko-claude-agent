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
import math, random
rng=random.Random(420)
def stroke(name,points,color,width):
 return group(name,[{'ty':'sh','ks':p({'i':[[0,0] for _ in points],'o':[[0,0] for _ in points],'v':points,'c':False})},{'ty':'st','c':p(color),'o':p(100),'w':p(width),'lc':2,'lj':2}])
def grad(name,pos,size,stops):
 vals=[v for stop in stops for v in stop]
 size0=size[0] if isinstance(size,list) else size
 return group(name,[{'ty':'el','p':p(pos),'s':p(size if isinstance(size,list) else [size,size])},{'ty':'gf','o':p(100),'r':1,'t':2,'s':p([pos[0]-size0*.25,pos[1]-size0*.3]),'e':p([pos[0]+size0*.5,pos[1]+size0*.5]),'g':{'p':len(stops),'k':p(vals)},'h':p(0),'a':p(0)}])
def star(name,x,y,r):
 return poly(name,[[x,y-r],[x+r*.18,y-r*.18],[x+r,y],[x+r*.18,y+r*.18],[x,y+r],[x-r*.18,y+r*.18],[x-r,y],[x-r*.18,y-r*.18]],[1,.88,.64,1])
# Circular mixed evergreen wreath, with a quiet centre for the live countdown.
foliage=[]
# Layered fir sprigs: irregular lengths and angles, with shaded undersides and lit tips.
shadow=[.018,.085,.055,1]; needles=[[.045,.20,.11,1],[.075,.27,.16,1],[.10,.33,.20,1],[.17,.40,.24,1],[.25,.46,.29,1],[.32,.52,.34,1]]
for i in range(100):
 t=2*math.pi*i/100+rng.uniform(-.025,.025);rad=118+rng.uniform(-7,7)
 x=160+rad*math.cos(t);y=180+rad*math.sin(t)
 angle=t+math.pi/2+rng.uniform(-.32,.32);tx=math.cos(angle);ty=math.sin(angle);nx=-ty;ny=tx
 length=rng.uniform(30,49)
 # Needles taper toward the tip; the two sides are slightly offset.
 for side in [-1,1]:
  dark=[];mid=[];light=[]
  for k in range(14):
   along=-length*.46+k*length/15+rng.uniform(-1.1,1.1)
   taper=max(.28,1-abs(along)/(length*.65)); nlen=rng.uniform(10,25)*(.45+.55*taper)
   root=[x+tx*along,y+ty*along];tip=[root[0]+nx*nlen*side+tx*nlen*.64,root[1]+ny*nlen*side+ty*nlen*.64]
   target=light if (k+i)%5==0 else mid if (k+i)%3 else dark
   target.extend([root,tip,root])
  foliage.append(stroke('Sunlit needle tips',light,needles[4 if i%3 else 5],.65))
  foliage.append(stroke('Soft green needles',mid,needles[2+i%2],.85))
  foliage.append(stroke('Deep needle shadows',dark,needles[i%2],1.05))
 foliage.append(stroke('Slender woody stem',[[x-tx*length*.51,y-ty*length*.51],[x+tx*length*.52,y+ty*length*.52]],[.15,.24,.12,1],1.2))
 # Smaller rounded cedar sprays break up the pine texture.
 if i%5==0:
  for k in range(5):
   along=(k-2)*5;xx=x+tx*along+nx*14;yy=y+ty*along+ny*14
   foliage.insert(0,poly('Cedar leaf',[[xx,yy-4],[xx+2,yy],[xx,yy+4],[xx-2,yy]],needles[2+(k%3)]))
# Thick shaded ring gives the overlapping sprays a dark, rounded body.
foliage.append(group('Evergreen shadow core',[{'ty':'el','p':p([160,180]),'s':p([238,238])},{'ty':'st','c':p(shadow),'o':p(100),'w':p(36),'lc':2,'lj':2}]))
branches=layer('Mixed evergreen foliage',foliage,opacity=anim([(0,0),(23,100),(149,100)]))
palettes=[[[0,1,.91,.67],[.32,.90,.59,.16],[1,.35,.16,.03]],[[0,1,.77,.71],[.25,.88,.10,.14],[1,.28,.01,.04]],[[0,1,1,1],[.35,.74,.79,.82],[1,.22,.27,.30]]]
orn=[]
for i in range(26):
 t=2*math.pi*i/26+.09;x=160+119*math.cos(t);y=180+119*math.sin(t);r=rng.uniform(5,8);color=palettes[i%3]
 ball_size=[r*1.35,r*2.6] if i%5==1 else r*2
 soft=ellipse('Soft reflected window',[-r*.30,-r*.35],[r*.60,r*.43],[1,1,1,1]);soft['it'][1]['o']=p(28)
 spot=ellipse('Bright reflection',[-r*.36,-r*.42],[r*.28,r*.19],[1,1,1,1]);spot['it'][1]['o']=p(90)
 reflection=ellipse('Lower warm bounce',[r*.25,r*.50],[r*.48,r*.12],[1,.82,.52,1]);reflection['it'][1]['o']=p(16)
 capshine=rect('Cap highlight',[-r*.12,-r-1],[r*.30,.8],.4,[1,.95,.75,1])
 shapes=[spot,soft,reflection,capshine,rect('Metal cap',[0,-r],[r*.65,3],1,[.72,.55,.29,1]),grad('Glass ornament',[0,0],ball_size,color)]
 if i%2==0:
  begin=30+(i*13)%75
  sparkle=star('Specular sparkle',0,0,2.6)
  transform=tr();transform['p']=p([-r*.35,-r*.42]);transform['s']=anim([(0,[0,0,100]),(begin,[0,0,100]),(begin+7,[100,100,100]),(begin+19,[0,0,100]),(149,[0,0,100])]);transform['o']=anim([(0,0),(begin,0),(begin+7,80),(begin+19,0),(149,0)])
  shapes.insert(0,{'ty':'gr','nm':'Animated glint','it':[sparkle,transform]})
 item=layer('Ornament %02d'%i,shapes,p([x,y,0]),rotation=anim([(0,-3 if i%2 else 3),(42,2 if i%2 else -2),(95,-1 if i%2 else 1),(149,0)]),opacity=anim([(0,0),(25+i//3,100),(149,100)]));orn.append(item)
glint=[]
for i in range(12):
 t=2*math.pi*(i+.3)/12;x=160+119*math.cos(t);y=180+119*math.sin(t);start=15+i*4
 glint.append(layer('Twinkle %02d'%i,[star('Sparkle',0,0,3.5)],p([x+rng.uniform(-5,5),y+rng.uniform(-5,5),0]),anim([(0,[0,0,100]),(start,[0,0,100]),(start+8,[100,100,100]),(start+25,[30,30,100]),(149,[30,30,100])]),anim([(0,0),(start,0),(start+8,100),(start+25,25),(149,25)])))
d=doc('Okko / circular evergreen wreath',360,400,glint+orn+[branches])
# Enlarge artwork around its centre while keeping a 360 dp canvas.
for item in d['layers']:
 pos=item['ks']['p']['k'];pos[0]=(pos[0]-160)*1.1+180;pos[1]=(pos[1]-180)*1.1+200
 scale=item['ks']['s']
 for val in ([k['s'] for k in scale['k']] if scale['a'] else [scale['k']]):
  val[0]*=1.1;val[1]*=1.1
d['markers']=[{'tm':0,'cm':'appear','dr':35}];save('countdown.json',d)
# Snow is a separate looping overlay, composed from two continuous strips per flake.
flakes=[];snowrng=random.Random(776)
for i in range(44):
 x=snowrng.uniform(0,1024);y=snowrng.uniform(0,1024);r=snowrng.uniform(1.2,3.8);phase=snowrng.randrange(0,180)
 alpha=snowrng.randint(25,60)
 for offset in [-1024,0]:
  dot=ellipse('Snowflake',[0,0],[r*2,r*2],[.93,.97,1,1]);dot['it'][1]['o']=p(alpha)
  l=layer('Snow %02d'%i,[dot],anim([(0,[x,y+offset,0],(0,0,1,1)),(480,[x,y+offset+1024,0])]),opacity=anim([(0,70),(80+phase,95),(200+phase,45),(479,70)]),op=480)
  flakes.append(l)
snow=doc('Okko / gentle snow',1024,1024,flakes);snow['op']=480;snow['markers']=[];save('snow.json',snow)
