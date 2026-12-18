"""Deterministic, vector-only frost and snowfall for the troika scene."""
from pathlib import Path
import random, math, json
D=Path(__file__).parent
FR=60;END=420
rng=random.Random(26359)
def p(v):return {'a':0,'k':v}
def ani(fs,ease=(.25,0,.4,1)):
 result=[]
 for i,(t,v) in enumerate(fs):
  v=v if isinstance(v,list) else [v];k={'t':t,'s':v}
  if i<len(fs)-1:k.update({'o':{'x':[ease[0]],'y':[ease[1]]},'i':{'x':[ease[2]],'y':[ease[3]]}})
  result.append(k)
 return {'a':1,'k':result}
def shape_path(points,closed=False):
 vertices=[list(q) for q in points];inn=[[0,0] for _ in vertices];out=[[0,0] for _ in vertices]
 if len(vertices)>2:
  for i in range(1,len(vertices)-1):
   dx=(vertices[i+1][0]-vertices[i-1][0])/8;dy=(vertices[i+1][1]-vertices[i-1][1])/8;inn[i]=[-dx,-dy];out[i]=[dx,dy]
 return {'i':inn,'o':out,'v':vertices,'c':closed}
def transform():return {'ty':'tr','p':p([0,0]),'a':p([0,0]),'s':p([100,100]),'r':p(0),'o':p(100),'sk':p(0),'sa':p(0)}
def group(n,items):return {'ty':'gr','nm':n,'it':items+[transform()]}
def path(n,pts,c,width,alpha=100):
 return group(n,[{'ty':'sh','ks':p(shape_path(pts))},{'ty':'st','c':p(c),'o':p(alpha),'w':p(width),'lc':2,'lj':2}])
def facet(n,pts,col,alpha):
 return group(n,[{'ty':'sh','ks':p(shape_path(pts,True))},{'ty':'fl','c':p(col),'o':p(alpha),'r':1}])
def oval(n,point,r,col,alpha):
 return group(n,[{'ty':'el','p':p(point),'s':p([r*2,r*2])},{'ty':'fl','c':p(col),'o':p(alpha),'r':1}])
def star(n,r):
 pts=[[0,-r],[r*.16,-r*.16],[r,0],[r*.16,r*.16],[0,r],[-r*.16,r*.16],[-r,0],[-r*.16,-r*.16]]
 return facet(n,pts,[.92,.98,1,1],80)
def layer(n,items,opacity,position=None,scale=None):
 return {'ddd':0,'ty':4,'nm':n,'sr':1,'ks':{'o':opacity,'r':p(0),'p':position or p([0,0,0]),'a':p([0,0,0]),'s':scale or p([100,100,100])},'ao':0,'shapes':items,'ip':0,'op':END,'st':0,'bm':0}
def alpha(t1,t2,op=100):return ani(([(0,0),(t1,0)] if t1 else [(0,0)])+[(t2,op),(360,op),(419,0)])
def fade_edge(n,points,start,end,opacity):
 # Gradient fill includes explicit opacity stops to keep the middle fully transparent.
 return group(n,[{'ty':'sh','ks':p(shape_path(points,True))},{'ty':'gf','o':p(opacity),'r':1,'t':1,'s':p(start),'e':p(end),'g':{'p':3,'k':p([0,.67,.83,.93,.47,.42,.62,.77,1,.28,.47,.63,0,.82,.45,.18,1,0])},'h':p(0),'a':p(0)}])
def frond(origin,ux,uy,length,seed):
 """Create a delicate ice fern growing in the direction u with secondary crystal veins."""
 r=random.Random(seed);vx=-uy;vy=ux
 def to(a,b):return [origin[0]+ux*a+vx*b,origin[1]+uy*a+vy*b]
 s=[]
 s.append(path('Main ice vein',[to(0,0),to(length*.48,-length*.025),to(length,0)],[.74,.91,1,1],.85,72))
 # Rich layered branching; local shapes taper toward the very tip.
 for i in range(1,8):
  a=length*(.11+i*.10);branch_len=length*(.29-i*.023)*r.uniform(.82,1.15)
  for sign in [-1,1]:
   root=to(a,0);end=to(min(length,a+branch_len*.82),sign*branch_len)
   halfway=to(min(length,a+branch_len*.44),sign*branch_len*.61)
   s.append(path('Feather crystal',[root,halfway,end],[.72,.90,1,1],.58,60))
   for j in [0.4,0.68]:
    q=[root[k]+(end[k]-root[k])*j for k in [0,1]]
    tip=[q[0]+ux*branch_len*.25+vx*sign*branch_len*.20,q[1]+uy*branch_len*.25+vy*sign*branch_len*.20]
    s.append(path('Needle ice',[q,tip],[.84,.95,1,1],.38,56))
 return s

# A snow crystal is a radial sixfold geometric structure, built from thin
# edges and translucent, alternating faces instead of a solid icon.
def crystal(r,variant):
 items=[]
 center=[[math.cos(math.pi/3*j)*r*.16, math.sin(math.pi/3*j)*r*.16] for j in range(6)]
 items.append(facet('Frosted crystal heart',center,[.82,.94,1,1],20))
 for j in range(6):
  a=math.pi*j/3;ux,uy=math.cos(a),math.sin(a);vx,vy=-uy,ux
  def q(rad,side=0):return [ux*rad+vx*side,uy*rad+vy*side]
  # Central spear is faceted down its length.
  items.append(facet('Blue crystal plane',[q(r*.15),q(r*.50,-r*.075),q(r*.95),q(r*.50,0)],[.57,.80,.95,1],20))
  items.append(facet('Bright crystal plane',[q(r*.15),q(r*.50,0),q(r*.95),q(r*.50,r*.075)],[.95,1,1,1],22))
  items.append(path('Rim of icy arm',[q(r*.12),q(r*.96)],[.92,.98,1,1],.75,80))
  # Side forks plus finer subforks result in a dense, round outline.
  for f in (.37,.59,.77):
   bl=r*(.22 if f==.37 else .17 if f==.59 else .10)
   for side in (-1,1):
    root=q(r*f);tip=q(min(r*.95,r*f+bl*.68),side*bl)
    items.append(path('Branch of ice',[root,tip],[.83,.96,1,1],.55,72))
    if f<.7:
     root2=q(r*f+bl*.34,side*bl*.5);tip2=q(r*f+bl*.38,side*bl*.85)
     items.append(path('Crystal twig',[root2,tip2],[.84,.96,1,1],.38,65))
  # Alternating solid diamonds add multi-faceted highlights.
  z=.56 if variant%2 else .66
  items.append(facet('Gleaming diamond',[q(r*z-r*.09),q(r*z,r*.045),q(r*z+r*.09),q(r*z,-r*.045)],[.95,1,1,1],30))
 return items
for key,w,h in [('phone',360,780),('tablet-portrait',640,960),('tablet-landscape',1024,640)]:
 randomizer=random.Random(491+int(w)); scale=min(w/360,1.5);unit=min(w,h);side=min(unit*.23,145);top=min(h*.15,105)
 edges=[fade_edge('Left translucent ice',[[0,0],[side,0],[side,h],[0,h]],[0,0],[side,0],38),fade_edge('Right translucent ice',[[w-side,0],[w,0],[w,h],[w-side,h]],[w,0],[w-side,0],38),fade_edge('Top translucent ice',[[0,0],[w,0],[w,top],[0,top]],[0,0],[0,top],38)]
 facets=[]
 for edge in ('left','right','top'):
  span=h if edge!='top' else w;count=math.ceil(span/(28*scale))
  for i in range(count):
   q=span*(i+.3+randomizer.uniform(-.3,.3))/count;length=randomizer.uniform(12,55)*scale;wide=randomizer.uniform(8,24)*scale
   if edge=='left':pts=[[0,q-wide],[length*.8,q-3],[length,q+wide*.25],[0,q+wide]]
   elif edge=='right':pts=[[w,q-wide],[w-length*.8,q-3],[w-length,q+wide*.25],[w,q+wide]]
   else:pts=[[q-wide,0],[q-3,length*.8],[q+wide*.25,length],[q+wide,0]]
   facets.append(facet('Layered glass ice',pts,[.64,.84,.95,1],randomizer.uniform(4,10)))
 layers=[]
 # Layers intentionally overlap and partially clip at the boundary.
 for edge in ('left','right','top'):
  span=h if edge!='top' else w;spacing=57*scale if edge!='top' else 62*scale;count=math.ceil(span/spacing)
  for i in range(count):
   q=span*(i+.35+randomizer.uniform(-.2,.2))/count;r=randomizer.uniform(22,41)*scale
   if edge=='left':x=randomizer.uniform(3,side*.50);y=q
   elif edge=='right':x=w-randomizer.uniform(3,side*.50);y=q
   else:x=q;y=randomizer.uniform(2,top*.45)
   t1=5+(i*7)%35;t2=t1+50;opacity=randomizer.uniform(58,88)
   l=layer(edge+' sixfold ice crystal %02d'%i,crystal(r,i),alpha(t1,t2,opacity),p([x,y,0]),ani([(0,[58,58,100]),(t1,[58,58,100]),(t2,[100,100,100]),(360,[100,100,100]),(419,[105,105,100])]))
   l['ks']['r']=p(randomizer.uniform(0,55));layers.append(l)
   # A smaller overlapping crystal enriches the ice near the edge.
   if i%2==0:
    dx=randomizer.uniform(-r*.6,r*.6);dy=randomizer.uniform(-r*.6,r*.6);rr=r*randomizer.uniform(.4,.58)
    k=layer(edge+' small ice crystal %02d'%i,crystal(rr,i+1),alpha(t1+4,t2+10,55),p([x+dx,y+dy,0]))
    k['ks']['r']=p(randomizer.uniform(0,55));layers.append(k)
 # A few small highlights glimmer on the stationary crystals, not snowfall.
 for i in range(12):
  edge=i%3;x=randomizer.uniform(4,side*.55) if edge==0 else w-randomizer.uniform(4,side*.55) if edge==1 else randomizer.uniform(0,w);y=randomizer.uniform(0,h) if edge<2 else randomizer.uniform(0,top*.65);t=70+(i*19)%220
  layers.insert(0,layer('Crystal glint %02d'%i,[star('Glint',randomizer.uniform(1.5,2.5)*scale)],ani([(0,0),(t,0),(t+10,65),(t+28,0),(419,0)]),p([x,y,0])))
 layers.append(layer('Glass ice facets',facets,alpha(10,90,80)));layers.append(layer('Translucent edge ice',edges,alpha(0,88,100)))
 for i,l in enumerate(layers):l['ind']=i+1
 d={'v':'5.7.4','fr':FR,'ip':0,'op':END,'w':w,'h':h,'nm':'Okko / crystal frost / '+key,'ddd':0,'assets':[],'layers':layers,'markers':[{'tm':0,'cm':'freeze','dr':100},{'tm':360,'cm':'melt','dr':59}]}
 (D/('frost-'+key+'.json')).write_text(json.dumps(d,separators=(',',':')))
