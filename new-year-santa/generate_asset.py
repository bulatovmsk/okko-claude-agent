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
FPS=60; END=300
BLUE=[.06,.19,.49,1]; MID=[.09,.31,.68,1]; LIGHT=[.23,.50,.83,1]; DEEP=[.035,.10,.29,1]; FUR=[.94,.96,.98,1]; FURSH=[.68,.78,.89,1]; SKIN=[1,.77,.66,1]; GOLD=[.93,.76,.45,1]; ICE=[.65,.90,1,1]; WHITE=[1,1,1,1]; BLACK=[.075,.095,.16,1]
def circle(n,x,y,w,h,c):return ellipse(n,[x,y],[w,h],c)
def star(n,x,y,r,c):return poly(n,[[x,y-r],[x+r*.2,y-r*.2],[x+r,y],[x+r*.2,y+r*.2],[x,y+r],[x-r*.2,y+r*.2],[x-r,y],[x-r*.2,y-r*.2]],c)
def pathstroke(name,pts,c,w):return group(name,[{'ty':'sh','ks':p({'i':[[0,0]]*len(pts),'o':[[0,0]]*len(pts),'v':pts,'c':False})},{'ty':'st','c':p(c),'o':p(100),'w':p(w),'lc':2,'lj':2}])
def lineart(name,pts,col=ICE,width=1.15):return pathstroke(name,pts,col,width)
def snowflake(x,y,r):
 out=[]
 for a in [0,math.pi/3,2*math.pi/3]:
  dx=r*math.cos(a);dy=r*math.sin(a);out.append(lineart('Frost embroidery',[[x-dx,y-dy],[x+dx,y+dy]],ICE,.9))
 return out
# Smooth closed silhouettes and native Lottie gradients add shape and volume.
def smoothpath(pts):
 i=[];o=[]
 for n,(x,y) in enumerate(pts):
  prev=pts[(n-1)%len(pts)];nxt=pts[(n+1)%len(pts)];dx=(nxt[0]-prev[0])/7;dy=(nxt[1]-prev[1])/7
  i.append([-dx,-dy]);o.append([dx,dy])
 return {'i':i,'o':o,'v':pts,'c':True}
def gradient_shape(name,shape,stops,start,end,radial=False):
 return group(name,[shape,{'ty':'gf','o':p(100),'r':1,'t':2 if radial else 1,'s':p(start),'e':p(end),'g':{'p':len(stops),'k':p([v for stop in stops for v in stop])},'h':p(0),'a':p(0)}])
def softshape(name,pts,stops,start,end):return gradient_shape(name,{'ty':'sh','ks':p(smoothpath(pts))},stops,start,end)
def softellipse(name,x,y,w,h,stops,start,end):return gradient_shape(name,{'ty':'el','p':p([x,y]),'s':p([w,h])},stops,start,end,True)
beard_shape=softshape('Long beard sculpted',[[108,71],[100,76],[94,88],[96,111],[102,134],[110,151],[120,165],[127,170],[137,154],[142,137],[145,121],[149,106],[145,95],[135,101],[120,98]],[[0,1,1,1],[.55,.88,.92,.96],[1,.61,.72,.83]],[118,105],[130,167])
beard_shapes=[lineart('Beard lock A',[[102,100],[104,116],[109,132],[119,149]],FURSH,1.15),lineart('Beard lock B',[[110,110],[113,127],[119,140],[126,150]],FURSH,.85),lineart('Beard lock C',[[121,118],[125,134],[130,142]],FURSH,.8),beard_shape]
beard_rot=anim([(0,-1.2),(12,1),(24,-1.2),(36,1),(48,-1.2),(60,1),(72,0),(88,0),(108,-2.5),(126,1.5),(145,0),(157,1),(169,-1.2),(181,1),(193,-1.2),(205,1),(217,-1.2),(229,1),(241,-1.2),(253,1),(265,-1),(299,0)],ease=(.42,0,.58,1))
beard_layer=layer('Beard / soft secondary motion',beard_shapes,p([108,81,0]),rotation=beard_rot);beard_layer['ks']['a']=p([108,81,0]);beard_layer['op']=300
skin=softellipse('Face modelling',128,86,39,36,[[0,1,.86,.76],[.58,.98,.71,.62],[1,.76,.46,.40]],[122,78],[149,104])
ear=circle('Ear',110,87,9,12,[.93,.64,.57,1]);cheek=circle('Cheek flush',141,93,11,6,[.94,.59,.56,1]);cheek['it'][1]['o']=p(30)
face=[circle('Nose highlight',150,86,4,3,[1,.89,.77,1]),softellipse('Nose',147,88,13,10,[[0,1,.88,.75],[1,.85,.53,.47]],[144,84],[154,92]),circle('Eye',138,78,3,4,BLACK),lineart('Eyebrow',[[130,72],[136,70],[142,72]],FUR,2),circle('Moustache highlight',143,98,16,7,FUR),circle('Moustache shadow',138,100,18,7,FURSH),cheek,skin,ear,
 softshape('Hat cap',[[99,60],[101,40],[106,27],[116,22],[131,24],[141,31],[147,45],[149,60]],[[0,.28,.50,.78],[.4,.12,.30,.60],[1,.035,.11,.29]],[103,27],[150,62]),
 lineart('Hat embroidery',[[112,40],[119,34],[126,40],[133,34]],ICE,1.15),
 rect('Fur hat band',[123,64],[53,13],6,FUR),rect('Fur band shadow',[123,68],[50,3],1.5,FURSH)]
# Foreground ordering places the band and embroidery over the cap.
face[-4:]=[face[-3],face[-2],face[-1],face[-4]]
head_layer=layer('Profile head',face,p([0,0,0]));head_layer['op']=300
coat_decor=[]
for x,y,r in [(100,169,6),(113,196,7),(98,220,5),(131,218,5)]:coat_decor+=snowflake(x,y,r)
coat_decor += [lineart('Silver vine',[[91,155],[98,151],[105,157],[100,165],[91,168]],ICE,1),lineart('Silver vine',[[112,180],[120,173],[128,180],[124,188],[116,190]],ICE,1),lineart('Silver vine',[[88,215],[94,210],[100,216],[96,224],[88,226]],ICE,1),lineart('Hem stitching',[[76,242],[82,239],[88,242],[94,239],[100,242],[106,239],[112,242],[118,239],[124,242],[130,239],[136,242],[142,239],[149,242]],ICE,1)]
coat_fill=softshape('Shuba velvet gradient',[[99,124],[135,122],[144,134],[153,236],[148,241],[77,241],[75,234],[79,173],[84,139]],[[0,.29,.52,.80],[.38,.09,.30,.64],[1,.025,.11,.30]],[79,140],[152,230])
coat_shadow=poly('Velvet side shade',[[91,128],[106,124],[97,232],[75,236],[79,173],[84,139]],[.045,.17,.39,1])
collar=softshape('Fur collar',[[95,120],[110,117],[121,128],[136,120],[147,126],[145,137],[127,137],[111,130],[97,136],[88,131]],[[0,1,1,1],[1,.67,.76,.86]],[100,117],[140,141])
coat=coat_decor+[rect('Silver clasp',[130,152],[5,6],2,GOLD),rect('Fur front highlight',[138,188],[3,103],1,FUR),rect('Fur front edge',[140,188],[9,103],4,FURSH),poly('Fur hem',[[73,239],[151,239],[157,250],[150,257],[77,257],[69,250]],FUR),collar,coat_shadow,coat_fill]

front=layer('Embroidered shuba / fabric sway',coat,p([104,130,0]),rotation=anim([(0,-.8),(12,.6),(24,-.8),(36,.6),(48,-.8),(60,.6),(72,0),(145,0),(157,.6),(169,-.8),(181,.6),(193,-.8),(205,.6),(217,-.8),(229,.6),(241,-.8),(253,.6),(265,-.5),(299,0)],ease=(.42,0,.58,1)));front['ks']['a']=p([104,130,0]);front['op']=300
# Staff rotates around the hand; raised-arm silhouette remains readable in profile.
staff=[star('Crystal glint',182,41,5,WHITE),poly('Crystal',[[182,27],[190,41],[182,55],[174,41]],ICE),poly('Crystal dark facet',[[182,27],[182,55],[174,41]],[.30,.65,.82,1]),circle('Crystal holder',182,54,9,7,GOLD),rect('Polished staff',[182,175],[5,242],2.5,[.68,.79,.85,1]),rect('Staff fine highlight',[180.5,175],[1,230],.5,WHITE)]
arm=[circle('Mitten',176,170,17,16,BLUE),rect('Fur cuff',[165,166],[19,12],5,FUR),lineart('Sleeve stitch',[[112,147],[125,151],[139,159],[151,159]],ICE,1.2),poly('Sleeve',[[109,132],[119,132],[138,147],[163,158],[160,173],[141,170],[124,160],[106,149]],MID)]
arm_layer=layer('Forward arm',arm,p([116,142,0]),rotation=anim([(0,-4),(12,4),(24,-4),(36,4),(48,-4),(60,4),(72,0),(88,0),(108,-13),(122,6),(140,0),(155,0),(167,4),(179,-4),(191,4),(203,-4),(215,4),(227,-4),(239,4),(251,-4),(263,4),(299,0)],ease=(.42,0,.58,1)));arm_layer['ks']['a']=p([116,142,0]);arm_layer['op']=300
staff_layer=layer('Staff casting motion',staff,p([175,170,0]),rotation=anim([(0,0),(88,0),(108,-18),(122,8),(140,0),(299,0)]));staff_layer['ks']['a']=p([175,170,0]);staff_layer['op']=300
# Alternating legs rotate about a single hip. Boots point forwards.
def leg(name,phase):
 # Boot is articulated at the ankle; its counter-rotation keeps the toe stable as the leg swings.
 boot_body=softshape('Felt boot',[[0,0],[15,0],[17,20],[28,24],[32,28],[31,34],[5,35],[-2,30]],[[0,.59,.67,.75],[.48,.39,.47,.55],[1,.18,.23,.30]],[0,0],[27,35])
 boot_shapes=[lineart('Boot edge',[[1,29],[8,31],[24,31]],FURSH,.8),lineart('Felt stitching',[[7,5],[7,20]],FURSH,.7),boot_body]
 fs=[(0,phase*22)]
 for t in range(8,73,8):fs.append((t,phase*(22 if (t//8)%2==0 else -22)))
 fs.extend([(80,0),(145,0)])
 for t in range(153,266,8):fs.append((t,phase*(22 if ((t-153)//8)%2 else -22)))
 fs.append((299,0))
 boot_trans=tr();boot_trans['p']=p([0,35]);boot_trans['a']=p([0,0]);boot_trans['r']=anim([(t,-angle*.65) for t,angle in fs],ease=(.42,0,.58,1))
 foot={'ty':'gr','nm':'Ankle and felt boot','it':boot_shapes+[boot_trans]}
 trouser=softshape('Trouser leg',[[-8,-1],[8,-1],[9,36],[5,40],[-8,38]],[[0,.20,.30,.43],[1,.04,.08,.18]],[-8,0],[10,35])
 return layer(name,[foot,trouser],p([111,244,0]),rotation=anim(fs,ease=(.42,0,.58,1)),op=300)

legs=[leg('Near leg',1),leg('Far leg',-1)]
# A rotating halo, a soft burst and flying magic points make the casting legible.
ring=group('Ice halo',[{'ty':'el','p':p([0,0]),'s':p([36,36])},{'ty':'st','c':p(ICE),'o':p(65),'w':p(1.3),'lc':2,'lj':2}])
magic_shapes=[star('Crystal flare',0,0,12,WHITE),star('Outer icy rays',0,0,24,ICE),ring]
glow=layer('Magic halo',magic_shapes,p([182,41,0]),anim([(0,[0,0,100]),(92,[0,0,100]),(108,[105,105,100]),(122,[130,130,100]),(144,[0,0,100]),(299,[0,0,100])]),anim([(0,0),(92,0),(104,85),(124,85),(144,0),(299,0)]),rotation=anim([(0,0),(92,0),(144,75),(299,75)]),op=300)
particles=[]
for i in range(9):
 a=i*2*math.pi/9;xx=math.cos(a)*35;yy=math.sin(a)*28;start=96+i*2
 particles.append(layer('Flying magic %02d'%i,[star('Ice spark',0,0,2.7,WHITE)],anim([(0,[182,41,0]),(start,[182,41,0]),(start+20,[182+xx,41+yy,0]),(150,[182+xx*1.2,41+yy*1.2,0]),(299,[182+xx*1.2,41+yy*1.2,0])]),opacity=anim([(0,0),(start,0),(start+5,100),(start+27,0),(299,0)]),op=300))
# Parent transforms keep the staff in the moving hand and the magic on the staff.
all_santa=particles+[glow,staff_layer,arm_layer,head_layer,beard_layer,front]+legs
bounce=[]
for t in range(0,81,8):bounce.append((t,[120,244+(0 if t%16==0 else -2.5),0]))
bounce.append((145,[120,244,0]))
for t in range(153,266,8):bounce.append((t,[120,244+(0 if (t-153)%16==0 else -2.5),0]))
bounce.append((299,[120,244,0]))
root={'ty':3,'nm':'Walking body sway','ddd':0,'sr':1,'ks':{'o':p(100),'r':p(0),'p':anim(bounce,ease=(.42,0,.58,1)),'a':p([120,244,0]),'s':p([100,100,100])},'ao':0,'ip':0,'op':300,'st':0,'bm':0}
all_santa.append(root);enumerate_layers(all_santa)
for l in all_santa[:-1]:l['parent']=root['ind']
staff_layer['parent']=arm_layer['ind']
glow['parent']=staff_layer['ind']
for l in particles:l['parent']=staff_layer['ind']
santa_asset={'id':'santa','w':240,'h':320,'layers':all_santa}
for suffix,w,h,scale in [('phone',360,780,.58),('tablet-portrait',640,960,.78),('tablet-landscape',1024,640,.78)]:
 import json
 original=json.loads((Path(__file__).parent/('fx-'+suffix+'.json')).read_text())
 fw,fh=original['w'],original['h']; assets=[santa_asset]+original['assets']
 fx={'id':'fireworks','w':fw,'h':fh,'layers':original['layers']};assets.append(fx)
 bottom=h-14; pos=anim([(0,[-130,bottom,0],(.35,0,.65,1)),(80,[w*.5,bottom,0]),(135,[w*.5,bottom,0],(.42,0,.58,1)),(260,[w+145,bottom,0]),(299,[w+145,bottom,0])])
 santa={'ddd':0,'ty':0,'nm':'Santa walks, casts and exits','refId':'santa','w':240,'h':320,'sr':1,'ks':{'o':p(100),'r':p(0),'p':pos,'a':p([120,312,0]),'s':p([scale*100,scale*100,100])},'ao':0,'ip':0,'op':300,'st':0,'bm':0}
 fire={'ddd':0,'ty':0,'nm':'Fireworks after staff cast','refId':'fireworks','w':fw,'h':fh,'sr':1.25,'ks':{'o':p(100),'r':p(0),'p':p([0,h*.06,0]),'a':p([0,0,0]),'s':p([100,100*h*.68/fh,100])},'ao':0,'ip':105,'op':300,'st':85,'bm':0}
 # Santa is foreground; fireworks render behind him.
 obj={'v':'5.7.4','fr':60,'ip':0,'op':300,'w':w,'h':h,'nm':'Okko / Santa surprise / '+suffix,'ddd':0,'assets':assets,'layers':enumerate_layers([santa,fire]),'markers':[{'tm':0,'cm':'release','dr':0},{'tm':105,'cm':'cast','dr':0},{'tm':135,'cm':'exit','dr':0}]}
 # Slow the entire performance uniformly to leave time for a readable walk.
 def stretch_time(v):
  if isinstance(v,dict):
   for key,value in v.items():
    if (key in ('ip','op','st','tm','dr') or (key=='t' and isinstance(v.get('s'),list) and 'ty' not in v)) and isinstance(value,(int,float)):
     v[key]=round(value*1.4,4)
    else:stretch_time(value)
  elif isinstance(v,list):
   for item in v:stretch_time(item)
 stretch_time(obj)
 save('santa-'+suffix+'.json',obj)
