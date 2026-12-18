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
import math, copy
FPS=60;END=420
GOLD=[.92,.70,.34,1]; LIGHT=[1,.93,.68,1]; RED=[.55,.035,.08,1];WHITE=[.97,.97,1,1];BLUE=[.13,.38,.72,1]
def stroke(name,pts,c,w):return group(name,[{'ty':'sh','ks':p({'i':[[0,0] for _ in pts],'o':[[0,0] for _ in pts],'v':pts,'c':False})},{'ty':'st','c':p(c),'o':p(100),'w':p(w),'lc':2,'lj':2}])
def curved(pts):
 i=[];o=[]
 for n,(x,y) in enumerate(pts):
  prev=pts[(n-1)%len(pts)];next=pts[(n+1)%len(pts)];dx=(next[0]-prev[0])/7;dy=(next[1]-prev[1])/7;i.append([-dx,-dy]);o.append([dx,dy])
 return {'i':i,'o':o,'v':pts,'c':True}
def gradient(name,pts):
 return group(name,[{'ty':'sh','ks':p(curved(pts))},{'ty':'gf','o':p(100),'r':1,'t':1,'s':p([45,180]),'e':p([190,275]),'g':{'p':4,'k':p([0,.74,.08,.14,.34,.57,.025,.06,.72,.38,.025,.06,1,.22,.018,.04])},'h':p(0),'a':p(0)}])
def star(name,x,y,r,c):return poly(name,[[x,y-r],[x+r*.2,y-r*.2],[x+r,y],[x+r*.2,y+r*.2],[x,y+r],[x-r*.2,y+r*.2],[x-r,y],[x-r*.2,y-r*.2]],c)
def static_layer(name,shapes):return layer(name,shapes,p([0,0,0]),op=420)
# Curved ornamental drawing inspired by historical painted sleighs.
def openpath(pts):
 ins=[];outs=[]
 for k,(x,y) in enumerate(pts):
  before=pts[max(0,k-1)];after=pts[min(len(pts)-1,k+1)];dx=(after[0]-before[0])/6;dy=(after[1]-before[1])/6;ins.append([-dx,-dy]);outs.append([dx,dy])
 return {'i':ins,'o':outs,'v':pts,'c':False}
def smoothstroke(name,pts,color,width):return group(name,[{'ty':'sh','ks':p(openpath(pts))},{'ty':'st','c':p(color),'o':p(100),'w':p(width),'lc':2,'lj':2}])
def paint(name,pts,stops,start,end):return group(name,[{'ty':'sh','ks':p(curved(pts))},{'ty':'gf','o':p(100),'r':1,'t':1,'s':p(start),'e':p(end),'g':{'p':len(stops),'k':p([q for stop in stops for q in stop])},'h':p(0),'a':p(0)}])
# The runners are built as layered polished wood and metal, with rounded scrolls.
runner=[smoothstroke('Polished runner glint',[[13,292],[24,306],[52,311],[165,311],[210,304],[235,284],[241,270]],LIGHT,1),smoothstroke('Near runner gold',[[12,285],[12,300],[28,311],[64,314],[166,313],[210,306],[237,285],[241,270],[235,264],[229,270],[233,276]],GOLD,4),smoothstroke('Runner wood shadow',[[14,286],[15,303],[30,314],[168,316],[213,309],[240,286],[243,272]], [.26,.12,.055,1],6),smoothstroke('Rear support',[[58,257],[51,300],[61,307]],GOLD,4),smoothstroke('Front support',[[174,260],[185,302],[201,300]],GOLD,4),smoothstroke('Far runner',[[32,297],[42,311],[180,312],[229,298],[250,277]], [.46,.27,.12,1],4)]
back=[paint('High carved back',[[27,178],[25,140],[31,120],[44,119],[57,130],[57,163],[66,177],[223,179],[231,195],[222,239],[201,257],[54,257],[34,240]],[[0,.53,.09,.11],[.4,.30,.025,.05],[1,.12,.01,.025]],[30,125],[175,250]),smoothstroke('Seat edging',[[29,181],[32,137],[38,124],[49,126],[54,140],[55,164]],GOLD,2.2)]
# Lacquered side, border, mouldings, highlights and traditional floral curls.
front_detail=[star('Gold rosette',122,218,9,LIGHT),smoothstroke('Left floral scroll',[[63,224],[69,213],[81,207],[93,209],[98,216],[93,224],[87,224],[85,219],[91,218]],GOLD,1.5),smoothstroke('Right floral scroll',[[142,218],[151,209],[163,207],[174,212],[177,219],[171,224],[164,222]],GOLD,1.5),smoothstroke('Gold pinstripe',[[45,199],[65,206],[180,205],[220,191]],LIGHT,.8),smoothstroke('Upper golden moulding',[[37,180],[62,190],[176,190],[225,176]],GOLD,3),smoothstroke('Gold lower moulding',[[46,240],[60,251],[81,257],[162,258],[190,253],[210,237],[219,220]],GOLD,2.5),smoothstroke('Rim glint',[[45,181],[66,187],[175,187],[217,177]],LIGHT,.8),ellipse('Raised gold stud',[203,200],[5,5],LIGHT)]
front=front_detail+[paint('Lacquer highlight',[[45,187],[75,194],[177,194],[218,183],[213,205],[197,218],[91,216],[51,205]],[[0,.95,.26,.19],[.55,.66,.08,.10],[1,.40,.025,.06]],[50,184],[180,225]),paint('Deep curved carriage body',[[35,178],[59,190],[181,190],[229,175],[229,199],[218,239],[192,263],[78,267],[48,253],[37,225]],[[0,.82,.12,.14],[.3,.59,.035,.07],[.72,.35,.02,.04],[1,.20,.01,.025]],[50,180],[190,260])]
# Wrist and the three reins share the same slow driving gesture.
drive=[(0,-3),(45,-8),(95,1),(145,-7),(195,2),(245,-8),(295,1),(345,-6),(395,0),(420,-3)]
def rein_shape(name,target,color,width):
 keys=[]
 for t,degrees in drive:
  r=math.radians(degrees);dx=60*math.cos(r)-28*math.sin(r)-60;dy=60*math.sin(r)+28*math.cos(r)-28
  x=177+dx;y=166+dy;endx,endy=target
  points=[[x,y],[x+48,y+6],[endx-42,endy+12],[endx,endy]]
  keys.append({'t':t,'s':[openpath(points)],'i':{'x':[.42],'y':[1]},'o':{'x':[.58],'y':[0]}})
 keys[-1].pop('i');keys[-1].pop('o')
 return group(name,[{'ty':'sh','ks':{'a':1,'k':keys}},{'ty':'st','c':p(color),'o':p(100),'w':p(width),'lc':2,'lj':2}])
reins=[rein_shape('Far leather rein',[350,137],[.66,.46,.22,1],1),rein_shape('Middle leather rein',[450,149],[.82,.60,.30,1],1.1),rein_shape('Near leather rein',[550,164],[.96,.74,.39,1],1.2)]
import json
base=json.loads((D/'santa-rider-source.json').read_text());base['id']='rider'
keep=['Forward arm','Profile head','Beard / soft secondary motion','Embroidered shuba / fabric sway','Walking body sway']
base['layers']=[x for x in base['layers'] if x['nm'] in keep]
# A seated figure gently rocks with the sleigh; there is no walking or casting gesture.
for l in base['layers']:
 if l['nm']=='Forward arm':l['ks']['r']=anim(drive,ease=(.42,0,.58,1))
 if l['nm']=='Beard / soft secondary motion':l['ks']['r']=anim([(0,0),(60,1.4),(120,-1.2),(180,1.4),(240,-1.2),(300,1.4),(360,-1.2),(420,0)],ease=(.42,0,.58,1))
 if l['nm']=='Embroidered shuba / fabric sway':l['ks']['r']=anim([(0,0),(60,.7),(120,-.7),(180,.7),(240,-.7),(300,.7),(360,-.7),(420,0)],ease=(.42,0,.58,1))
 if l['nm']=='Walking body sway':l['ks']['p']=anim([(0,[120,244,0]),(60,[120,242,0]),(120,[120,244,0]),(180,[120,242,0]),(240,[120,244,0]),(300,[120,242,0]),(360,[120,244,0]),(420,[120,244,0])],ease=(.42,0,.58,1))
 l['ip']=0;l['op']=420;l['st']=0
rider=base
def comp_layer(name,ref,w,h,pos,op=420):
 return {'ddd':0,'ty':0,'nm':name,'refId':ref,'w':w,'h':h,'sr':1,'ks':{'o':p(100),'r':p(0),'p':p(pos),'a':p([0,0,0]),'s':p([100,100,100])},'ao':0,'ip':0,'op':op,'st':0,'bm':0}
horses=json.loads((D/'horses.json').read_text());horse_layers=copy.deepcopy(horses['layers'])
# Stagger the three horses in depth, with overlapping outlines like a troika.
for l in horse_layers:
 l['ks']['p']['k'][0]={'horse_silver':130,'horse_bay':225,'horse_chestnut':320}[l['nm']]
horse_asset={'id':'horses','w':600,'h':260,'layers':horse_layers}
team_layers=[comp_layer('Three galloping horses','horses',600,260,[80,58,0]),static_layer('Reins',reins),static_layer('Sleigh foreground',front),comp_layer('Ded Moroz in sleigh','rider',240,320,[0,0,0]),static_layer('Sleigh back',back),static_layer('Gilded runners',runner)]
team_asset={'id':'troika','w':720,'h':340,'layers':enumerate_layers(team_layers)}
team_only={'v':'5.7.4','fr':60,'ip':0,'op':420,'w':720,'h':340,'nm':'Okko / troika in place','ddd':0,'assets':[rider]+horses['assets']+[horse_asset],'layers':enumerate_layers(copy.deepcopy(team_layers)),'markers':[]}
save('troika-team.json',team_only)
for name,w,h,scale in [('phone',360,780,.42),('tablet-portrait',640,960,.72),('tablet-landscape',1024,640,.90)]:
 frost=json.loads((D/('frost-'+name+'.json')).read_text());frost_asset={'id':'frost','w':w,'h':h,'layers':frost['layers']}
 ice=comp_layer('Ice on edges','frost',w,h,[0,0,0])
 troika=comp_layer('Troika crosses screen','troika',720,340,[0,h-12,0]);troika['ks']['a']=p([0,310,0]);troika['ks']['s']=p([scale*100,scale*100,100]);troika['ks']['p']=anim([(0,[-720*scale-14,h-12,0],(0,0,1,1)),(360,[w+14,h-12,0]),(419,[w+14,h-12,0])])
 obj={'v':'5.7.4','fr':60,'ip':0,'op':420,'w':w,'h':h,'nm':'Okko / Troika and frost / '+name,'ddd':0,'assets':[rider]+horses['assets']+[horse_asset,team_asset,frost_asset],'layers':enumerate_layers([ice,troika]),'markers':[{'tm':0,'cm':'pull-to-refresh','dr':0},{'tm':360,'cm':'frost melts','dr':60}]}
 save('troika-'+name+'.json',obj)
