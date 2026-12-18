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
import copy, math, random
FPS=60; END=420
VIOLET=[.45,.23,.88,1];GOLD=[1,.76,.30,1];PINK=[1,.38,.60,1];WHITE=[1,.96,.82,1]
def circle(n,x,y,w,h,c):return ellipse(n,[x,y],[w,h],c)
def star(n,x,y,r,c):return poly(n,[[x,y-r],[x+r*.22,y-r*.22],[x+r,y],[x+r*.22,y+r*.22],[x,y+r],[x-r*.22,y+r*.22],[x-r,y],[x-r*.22,y-r*.22]],c)
# A metallic-paper cone with a rolled rim, printed motifs and a pull-ring.
def cone_gradient():
 stops=[0,.22,.09,.46,.28,.43,.22,.80,.52,.68,.46,.94,.76,.32,.14,.64,1,.15,.055,.32]
 return group('Metallic paper wrapping',[{'ty':'sh','ks':p({'i':[[0,0]]*4,'o':[[0,0]]*4,'v':[[151,177],[187,108],[208,96],[217,105]],'c':True})},{'ty':'gf','o':p(100),'r':1,'t':1,'s':p([150,150]),'e':p([207,165]),'g':{'p':5,'k':p(stops)},'h':p(0),'a':p(0)}])
def outline(name,points,color,width):return group(name,[{'ty':'sh','ks':p({'i':[[0,0]]*len(points),'o':[[0,0]]*len(points),'v':points,'c':False})},{'ty':'st','c':p(color),'o':p(100),'w':p(width),'lc':2,'lj':2}])
RIM=[.77,.51,.16,1];DARK=[.15,.06,.30,1];FUR=[.95,.97,1,1];BLUE=[.10,.28,.60,1]
popper=[circle('Rim metallic shine',207,103,21,11,GOLD),circle('Opening shadow',207,102,16,6,DARK),star('Embossed star',185,128,5,WHITE),star('Small embossed star',179,146,3,GOLD),poly('Foil ribbon',[[165,155],[169,148],[184,157],[180,163]],GOLD),outline('Paper folded seam',[[155,172],[190,110],[205,100]],[.83,.71,1,1],1),cone_gradient()]
import json
santa=json.loads((Path(__file__).parent.parent/'new-year-santa'/'santa-rider-source.json').read_text());santa['id']='santa_with_popper';santa['layers']=[l for l in santa['layers'] if not (l['nm'].startswith('Flying magic') or l['nm'] in ['Magic halo','Staff casting motion'])]
# Body weight shifts and a restrained anticipation / recoil around the pop.
root=next(l for l in santa['layers'] if l['nm']=='Walking body sway')
root['ks']['r']=anim([(0,1),(16,-.7),(32,1),(48,-.7),(64,1),(80,-.7),(100,.5),(112,0),(128,-.5),(142,-1.8),(154,-1),(160,0),(166,-2.3),(176,.8),(189,0),(203,.5),(220,1),(236,-.7),(252,1),(268,-.7),(284,1),(300,-.7),(316,1),(332,-.7),(348,1),(364,0),(419,0)],ease=(.42,0,.58,1))
root['ks']['s']=anim([(0,[100,100,100]),(126,[100,100,100]),(142,[98.8,101.2,100]),(160,[100,100,100]),(166,[101.5,98.5,100]),(180,[100,100,100]),(419,[100,100,100])],ease=(.42,0,.58,1))
# Lift the swinging foot between contacts, retaining the separate ankle motion.
for nm in ['Near leg','Far leg']:
 leg=next(l for l in santa['layers'] if l['nm']==nm)
 keys=leg['ks']['r']['k'];walk=[]
 for idx,key in enumerate(keys):
  t=key['t'];angle=key['s'][0];walk.append((t,[111,244,0]))
  if idx+1<len(keys):
   nxt=keys[idx+1];dt=nxt['t']-t
   if dt<=16 and nxt['s'][0]<angle-8:walk.append((round(t+dt*.5,3),[111,240.5,0]))
 leg['ks']['p']=anim(walk,ease=(.42,0,.58,1))
# Beard and coat lag the body slightly, then settle after the recoil.
for nm,delay,impact in [('Beard / soft secondary motion',3,2.4),('Embroidered shuba / fabric sway',2,1.1)]:
 detail=next(l for l in santa['layers'] if l['nm']==nm)
 original=detail['ks']['r']['k'];values=[]
 for k in original:
  t=k['t'];v=k['s'][0]
  if t<108:values.append((0 if t==0 else round(t+delay,3),v))
  elif t>203 and t<415:values.append((round(t+delay,3),v))
 values.extend([(112,0),(145,impact*.4),(160,0),(169,-impact),(183,impact*.35),(200,0),(419,0)])
 values=sorted({t:v for t,v in values}.items());detail['ks']['r']=anim(values,ease=(.42,0,.58,1))
arm=next(l for l in santa['layers'] if l['nm']=='Forward arm')
arm['ks']['r']=anim([(0,-4),(16,4),(32,-4),(48,4),(64,-4),(80,4),(100,0),(112,0),(136,-10),(160,-10),(176,0),(189,0),(205,4),(220,-4),(235,4),(250,-4),(265,4),(280,-4),(295,4),(310,-4),(325,4),(340,-4),(355,4),(370,0),(419,0)],ease=(.42,0,.58,1))
head=next(l for l in santa['layers'] if l['nm']=='Profile head');head['ks']['a']=p([115,94,0]);head['ks']['p']=p([115,94,0]);head['ks']['r']=anim([(0,0),(112,0),(130,-2),(146,-6),(160,-5),(166,-2),(175,1.5),(190,0),(419,0)],ease=(.42,0,.58,1))
# The ring and near hand move together as he pulls down, then release on the pop.
ring=group('Pull ring',[{'ty':'el','p':p([149,181]),'s':p([8,8])},{'ty':'st','c':p(GOLD),'o':p(100),'w':p(1.6),'lc':2,'lj':2}])
hand_shapes=[circle('Near hand',148,183,13,12,BLUE),rect('Fur cuff',[141,179],[12,8],3,FUR),poly('Near sleeve',[[105,145],[115,147],[140,171],[145,179],[137,186],[127,179],[106,160]],BLUE)]
hand_motion=anim([(0,[0,0,0]),(119,[0,0,0]),(142,[-3,4,0]),(155,[-8,14,0]),(169,[-7,14,0]),(177,[-9,17,0]),(190,[1,-2,0]),(207,[0,0,0]),(419,[0,0,0])],ease=(.42,0,.58,1))
hand=layer('Near hand pulls the ring',hand_shapes,hand_motion,op=420);hand['ind']=20;hand['parent']=18
ring_layer=layer('Pull ring',[ring],copy.deepcopy(hand_motion),opacity=anim([(0,100),(159,100),(160,0),(419,0)]),op=420);ring_layer['ind']=21;ring_layer['parent']=18
# A taut cord links the turning cone to the moving ring during the pull.
cord_keys=[]
for t,ang,dx,dy in [(0,-4,0,0),(100,0,0,0),(119,0,0,0),(142,-10,-3,4),(155,-10,-8,14),(159,-10,-8,14),(160,-10,-8,14),(419,0,0,0)]:
 a=math.radians(ang);start=[116+35*math.cos(a)-35*math.sin(a),142+35*math.sin(a)+35*math.cos(a)];end=[149+dx,181+dy]
 cord_keys.append({'t':t,'s':[{'i':[[0,0],[0,0]],'o':[[0,0],[0,0]],'v':[start,end],'c':False}],'i':{'x':[.42],'y':[1]},'o':{'x':[.58],'y':[0]}})
cord_keys[-1].pop('i');cord_keys[-1].pop('o')
cord_shape=group('Taut pull cord',[{'ty':'sh','ks':{'a':1,'k':cord_keys}},{'ty':'st','c':p(WHITE),'o':p(100),'w':p(1),'lc':2,'lj':2}])
cord_layer=layer('Pull cord',[cord_shape],p([0,0,0]),opacity=anim([(0,100),(159,100),(160,0),(419,0)]),op=420);cord_layer['ind']=22;cord_layer['parent']=18
pop=layer('Oversized party popper',popper,p([175,170,0]),opacity=anim([(0,100),(159,100),(160,0),(419,0)]),op=420)
pop['ks']['a']=p([175,170,0]);pop['ind']=19;pop['parent']=arm['ind']
# After firing the opened cone stays attached to the supporting hand.
used_shapes=[circle('Opened paper interior',207,102,14,5,[.12,.06,.20,1]),outline('Torn foil edge',[[200,100],[202,96],[205,99],[209,96],[212,100]],[1,.82,.49,1],1.2)]+copy.deepcopy(popper)
used=layer('Opened popper in hand',used_shapes,p([175,170,0]),opacity=anim([(0,0),(159,0),(160,100),(419,100)]),op=420)
used['ks']['a']=p([175,170,0]);used['ind']=23;used['parent']=arm['ind'];santa['layers'][0:0]=[ring_layer,hand,cord_layer,used,pop]
for name,w,h,scale in [('phone',360,780,.58),('tablet-portrait',640,960,.78),('tablet-landscape',1024,640,.78)]:
 base=json.loads((Path(__file__).parent.parent/'new-year-santa'/('santa-'+name+'.json')).read_text());old=next(l for l in base['layers'] if l['nm']=='Santa walks, casts and exits')
 santa_layer=copy.deepcopy(old);santa_layer['refId']='santa_with_popper';santa_layer['nm']='Santa walks with party popper'
 for key in santa_layer['ks']['p']['k']:
  if key['t']==189:key['t']=203
 origin=[w*.5+(198.85-120)*scale,h-14+(87.78-312)*scale]
 rng=random.Random(722);particles=[]
 colors=[VIOLET,[.67,.48,1,1],GOLD,PINK,[1,.93,.70,1],[.27,.78,.85,1]]
 # Staggered ballistic arcs with air drag and individual sideways flutter.
 for i in range(108):
  start=160+rng.randint(0,16);apex=start+rng.randint(38,73);end=rng.randint(365,405)
  target_x=rng.uniform(-w*.08,w*1.08);apex_y=rng.uniform(-h*.05,h*.30)
  flutter=rng.uniform(4,15)*(1 if w==360 else 1.25);period=rng.uniform(32,61);phase=rng.uniform(0,2*math.pi)
  ww=rng.uniform(2.8,6.5)*(1 if w==360 else 1.2);hh=rng.uniform(5,13)*(1 if w==360 else 1.2)
  is_dot=i%6==0
  color=colors[(i*5+i//6)%len(colors)]
  shape=circle('Dot',0,0,ww,ww,color) if is_dot else poly('Ribbon',[[-ww/2,-hh/2],[ww/2,-hh/2],[ww/2,hh/2],[-ww/2,hh/2]],color)
  def xy(t):
   elapsed=max(0,t-start);total=end-start;travel=(1-math.exp(-4.2*elapsed/total))/(1-math.exp(-4.2))
   x=origin[0]+(target_x-origin[0])*travel
   # Wind catches the paper after it leaves the explosive jet.
   envelope=min(1,elapsed/32);x+=flutter*envelope*math.sin(2*math.pi*elapsed/period+phase)
   if t<=apex:
    q=elapsed/(apex-start);y=origin[1]-(origin[1]-apex_y)*(2*q-q*q)
   else:
    q=(t-apex)/(end-apex);tau=.23;drag=(q-tau*(1-math.exp(-q/tau)))/(1-tau*(1-math.exp(-1/tau)))
    y=apex_y+(h+45-apex_y)*drag
   return [x,y,0]
  times=sorted(set([0,start,apex,end,419]+list(range(start+10,end,10))))
  frames=[(t,[*origin,0] if t<=start else xy(min(t,end))) for t in times]
  pos=anim(frames,ease=(.33,.33,.67,.67))
  op=anim([(0,0),(start,0),(start+2,100),(419,100)])
  direction=-1 if i%2 else 1;turns=rng.uniform(1.2,3.4);base=rng.uniform(-80,80)
  spin=anim([(0,base),(start,base),(apex,base+direction*360*turns*.48),(end,base+direction*360*turns),(419,base+direction*360*turns)],ease=(.33,.33,.67,.67))
  if is_dot: scale_prop=p([100,100,100])
  else:
   flip_times=sorted(set([0,start,end,419]+list(range(start+14,end,14))))
   scales=[]
   for t in flip_times:
    q=max(0,t-start);fold=18+82*abs(math.cos(math.pi*q/period+phase))
    scales.append((t,[fold,100,100]))
   scale_prop=anim(scales,ease=(.42,0,.58,1))
  l=layer('Falling confetti %03d'%i,[shape],pos,scale=scale_prop,rotation=spin,opacity=op,op=420);particles.append(l)
 burst=layer('Popper burst',[star('Gold flash',0,0,22,GOLD),star('Bright flash',0,0,10,WHITE)],p([*origin,0]),anim([(0,[0,0,100]),(159,[0,0,100]),(166,[120,120,100]),(182,[0,0,100]),(419,[0,0,100])]),op=420)
 layers=enumerate_layers([burst]+particles+[santa_layer]);data={'v':'5.7.4','fr':60,'ip':0,'op':420,'w':w,'h':h,'nm':'Okko / Santa party popper / '+name,'ddd':0,'assets':[santa],'layers':layers,'markers':[{'tm':0,'cm':'release','dr':0},{'tm':160,'cm':'pop','dr':0}]};save('popper-'+name+'.json',data)
