"""Chola R6 regional animation study. Run from the project root, no release/registry changes."""
import sys
sys.path.insert(0,'production/assembly01')
import cut as c
from pathlib import Path as P
from PIL import Image,ImageDraw,ImageFont
import cv2 as cv,numpy as np,json,math,subprocess as sp
from functools import lru_cache
cv.setNumThreads(2)
C=P('cache/R6');R=P('reviews/maps_R6')
bounds=c.model.read(P('production/geo/R5/work/frames.json'))
W,H=1920,1080
gold=(240,153,19);ochre=(235,116,38);wine=(148,47,25);purple=(117,77,130);green=(69,127,94);teal=(29,127,130)
cream=(255,240,201);ink=(47,31,25);night=(22,43,49)
delta=[(78.35,10.84),(78.98,11.33),(80.3,11.58),(80.29,10.08),(79.1,10.38)]
north=[(78.35,10.84),(78.98,11.33),(78.4,11.6),(78.65,12.67),(79.18,13.35),(80.6,13.52),(80.5,11.36),(79.6,11.08)]
kongu=[(78.95,11.45),(78.32,12.13),(77.5,11.9),(76.85,11.44),(76.93,10.65),(77.71,10.57),(78.56,10.97)]
south=[(77.12,10.79),(78.7,11.12),(79.9,10.58),(79.35,9.13),(77.8,8.07),(77.36,8.32),(77.28,9.58)]
west=[(77.15,10.98),(76.05,11.64),(75.85,12.51),(76.75,13.25),(76.79,13.96),(77.72,14.23),(78.67,13.7),(79.76,13.42),(79.38,11.45)]
lanka=[(79.76,9.93),(80.66,9.89),(81.83,8.85),(81.65,7.8),(80.83,7.64),(80,8.05),(79.57,8.85)]
early=[delta,north,kongu];royal=early+[south,west]
vengi=[(79.8,15.62),(80.1,16.93),(81.68,17.71),(82.82,17.72),(82.18,16.03),(80.68,15.31)]
deccan=[(74.32,15.09),(74.39,17.24),(75.75,18.56),(77.96,18.6),(79.45,17.71),(79.24,16.24),(77.68,15.34),(75.87,14.69)]
sriv=[[(101.2,-.2),(102.99,.68),(104.45,.38),(106.8,-2.56),(105.93,-4.76),(103.35,-4.14),(103,-2.28)],[(99.1,6.36),(100.46,6.73),(101.21,5.29),(101.14,3.35),(99.12,4.52)],[(98.51,7.3),(99.82,8.93),(100.38,8.7),(100.7,7.59),(100,7.14)]]

towns={'Thanjavur':(79.1382,10.786),'Madurai':(78.114,9.926),'Takkolam':(79.7325,13.0164),'Anuradhapura':(80.411,8.335),'Polonnaruwa':(81,7.916),'Barus':(98.39977,2.01026)}
intro={
2:('Southern India','3rd century BCE','Kaveri basin',[(teal,'River setting')]),
12:('Vijayalaya','9th century CE','A base in the delta',[(gold,'Chola heartland')]),
15:('Aditya I','Late 9th century','North into Pallava country',[(gold,'Chola expansion'),(purple,'Pallava region')]),
16:('Parantaka I','Early 10th century','Into Tamil country',[(gold,'Chola power'),(ochre,'Southern advance')]),
18:('Takkolam','949 CE','Rashtrakuta victory',[(gold,'Chola power'),(purple,'Northern reversal')]),
22:('Rajaraja I','From 985 CE','Across the strait',[(gold,'Chola expansion'),(wine,'Northern occupation')]),
29:('Rajendra I','Early 11th century','To the Ganges',[(gold,'Southern base'),(wine,'Campaign direction')]),
32:('Bay of Bengal','1025 CE','The naval expedition',[(gold,'Chola base'),(purple,'Srivijaya network')]),
35:('Multiple reigns','11th century','A southern empire',[(gold,'Chola power'),(ochre,'Wider influence'),(wine,'Occupation')]),
36:('Merchant networks','11th century','Across the Indian Ocean',[(gold,'Chola base'),(teal,'Trade connections')]),
46:('Deccan rivalries','Later 11th century','The contest for Vengi',[(gold,'Chola power'),(purple,'Western Chalukyas'),(wine,'Contested region')]),
50:('Kulottunga I','From 1070 CE','Changing control',[(gold,'Chola power'),(wine,'Island foothold')]),
51:('Vijayabahu','c. 1070 CE','Sri Lankan recovery',[(wine,'Chola occupation'),(green,'Recovery')]),
53:('Pandya resurgence','13th century','Toward the Kaveri',[(gold,'Chola power'),(green,'Pandya advance')]),
59:('Rajendra III','c. 1279 CE','End of imperial rule',[(gold,'Chola heartland'),(green,'Pandya power')])}
@lru_cache(None)
def font(sz,kind=''):return ImageFont.truetype('C:/Windows/Fonts/georgia'+kind+'.ttf',sz)
def ease(t,a=0,b=1):
 u=min(1,max(0,(t-a)/(b-a)));return u*u*(3-2*u)
def xy(pt):return (round((pt[0]-left)*sc),round((top-pt[1])*sc))
def prep(i):
 global n,base,land,sc,left,top,ops,labels,fx,key,bo
 n=i;key={2:'south',22:'south',29:'east',32:'world',35:'world',36:'world',46:'duel',50:'south',51:'isle'}.get(i,'tamil')
 left,b,right,top=bounds[key];sc=W/(right-left)
 base=np.array(Image.open(P('production/geo/R5')/(key+'.png')).convert('RGB'))
 land=cv.resize(cv.imread('production/geo/R5/work/'+key+'land.png',0),(W,H),interpolation=cv.INTER_AREA)
 labels=Image.new('RGBA',(W,H));ops=[];fx=[];bo=[]
geo={}
def area(polys,color,a=0,b=0,source=None,vanish=False,striped=False,alpha=.93):
 def rounded(poly):
  points=np.asarray(poly,float)
  for i in range(2):
   nxt=np.roll(points,-1,axis=0)
   points=np.stack([.83*points+.17*nxt,.17*points+.83*nxt],axis=1).reshape((-1,2))
  return points.tolist()
 polys=[rounded(poly) for poly in polys]
 for poly in polys:
  points=[list(p) for p in poly]
  geo.setdefault(n,[]).append(dict(type='Feature',properties=dict(shot=f'CH{n:03}',colour='#%02x%02x%02x'%color,action='withdraw' if vanish else 'expand' if b else 'hold',start=a,end=b,striped=int(striped),note=meaning(color,striped)),geometry=dict(type='Polygon',coordinates=[points+[points[0]]])))
 mask=np.zeros((H,W),np.uint8)
 for poly in polys:cv.fillPoly(mask,[np.array(list(map(xy,poly)))],255)
 mask=cv.GaussianBlur(mask,(0,0),max(2,min(9,sc*.062)))
 mask=cv.min(land,mask)
 x,y,w,h=cv.boundingRect(mask)
 if not w:return
 sl=np.s_[y:y+h,x:x+w]
 m=mask[sl].astype('float32')/255*alpha
 yy,xx=np.ogrid[y:y+h,x:x+w]
 if color==ally:m*=np.where(((xx%11-5)**2+(yy%11-5)**2)<8,.27,1.)
 elif color==raid:m*=np.where((xx+yy)%14<8,1.,.22)
 elif striped:m*=np.where((xx+yy)%14<7,1.,.43)
 target=np.clip(base[sl].astype('int16')+np.array(color,dtype=np.int16)-[228,206,163],0,255).astype('uint8')
 if color==raid:target[:]=[255,183,39]
 if color in (gold,ochre,green,purple,ally):
  dist=cv.distanceTransform((mask[sl]>122).astype('uint8'),cv.DIST_L2,3)
  target[(dist>0)&(dist<3.7)]=(111,62,27) if color in (gold,ochre,ally) else (62,47,51)
  target[(dist>=3.7)&(dist<5.8)]=(255,224,131) if color in (gold,ochre,ally) else (222,204,174)
 if source:
  X,Y=xy(source);z=np.hypot(xx-X,yy-Y).astype('float32');z/=max(z[mask[sl]>30].max(),1)
 else:z=None
 def paint(f,t):
  u=ease(t,a,b) if b else 1
  if z is not None and 0<u<1: u=np.clip((u*1.2-z)*5,0,1)
  if vanish:u=1-u
  wt=(m*u)[:,:,None]
  f[sl]=f[sl]*(1-wt)+target*wt
 ops.append(paint)
def label(x,y,s,sz=35,kind='b',color=ink,edge=cream,anchor='mm',stroke=2,track=True):
 d=ImageDraw.Draw(labels);f=font(sz,kind)
 box=d.textbbox((x,y),s,font=f,anchor=anchor,stroke_width=stroke)
 if track:bo.append([s,*box])
 d.text((x,y),s,font=f,anchor=anchor,stroke_width=stroke,stroke_fill=edge,fill=color)
def sea(x,y,s,sz=36):label(x,y,s,sz,'i',(241,243,226),(56,83,94))
def call(pt,tx,ty,s,sz=33):
 x,y=xy(pt);d=ImageDraw.Draw(labels);side=1 if tx>x else -1
 for color,width in [(cream,6),(ink,2)]:d.line([(x,y),(tx-side*28,ty),(tx-side*8,ty)],fill=color,width=width)
 label(tx,ty,s,sz,'b',ink,cream,'lm' if side==1 else 'rm')
 d.ellipse((x-11,y-11,x+11,y+11),fill=cream,outline=ink,width=2)
 d.polygon([(x-8,y),(x,y-8),(x+8,y),(x,y+8)],fill=wine)
def town(name,tx,ty):call(towns[name],tx,ty,name)
def pulse(pt,a=.5,b=.96):
 x,y=xy(pt)
 def dot(f,t):
  u=(t-a)/(b-a)
  if 0<u<1:
   rad=int(14+28*u)
   for col,w in [(ink,5),(cream,2)]:cv.circle(f,(x,y),rad,col,w,cv.LINE_AA)
 fx.append(dot)
def route(points,a,b,color=wine,ships=0,dots=False):
 geo.setdefault(n,[]).append(dict(type='Feature',properties=dict(shot=f'CH{n:03}',colour='#%02x%02x%02x'%color,action='trade' if dots else 'fleet' if ships else 'direction',start=a,end=b,note='Schematic only'),geometry=dict(type='LineString',coordinates=points)))
 pts=np.array([xy(p) for p in points],float)
 lengths=np.r_[0,np.linalg.norm(np.diff(pts,axis=0),axis=1).cumsum()]
 L=lengths[-1]
 def point(f):
  return np.array([np.interp(f,lengths,v) for v in pts.T]).round().astype(int)
 def draw(f,t):
  end=L*ease(t,a,b)
  if end<2:return
  for col,w in [((255,225,126),12),(color,6)]:
   for pos in range(0,int(end),24 if dots else 29):
    if dots:cv.circle(f,point(pos),w//2+2,col,-1,cv.LINE_AA)
    else:cv.line(f,point(pos),point(min(end,pos+19)),col,w,cv.LINE_AA)
  if ships:
   for j in range(ships):
    pos=end-j*79
    if pos<12:continue
    x,y=point(pos);y+=(-13,26,-11)[j]
    def poly(p,c):
     arr=np.array(p,np.int32)+[x,y];cv.fillPoly(f,[arr],c,cv.LINE_AA);cv.polylines(f,[arr],True,ink,2,cv.LINE_AA)
    cv.line(f,(x,y+7),(x,y-33),ink,4,cv.LINE_AA)
    poly([(-30,3),(0,7),(30,0),(17,15),(-19,15)],(120,61,32))
    poly([(-20,-35),(17,-30),(23,-14),(21,0),(-17,-3),(-12,-15)],cream)
    cv.line(f,(x,y-25),(x+3,y-3),color,4,cv.LINE_AA)
    cv.line(f,(x-35,y+17),(x+20,y+17),cream,2,cv.LINE_AA)
  elif not dots:
   p=point(end);v=p-point(max(0,end-16));v=v/max(1,np.linalg.norm(v));orth=v[::-1]*[-1,1]
   tri=np.array([p+v*4,p-v*25+orth*14,p-v*25-orth*14],np.int32)
   cv.fillPoly(f,[tri],color,cv.LINE_AA);cv.polylines(f,[tri],True,cream,2,cv.LINE_AA)
 fx.append(draw)

D=P('production/geo/R5')
burnt=(194,86,21);palegold=(255,209,75)
eastbelt=[(79.22,14.6),(79.2,13.82),(80.62,13.48),(81.11,15.22),(82.22,16.31),(82.89,16.88),(82.72,17.5),(81.8,17.56),(80,16.9),(79.55,15.86)]
core=[(77.59,7.96),(77.1,8.53),(76.69,9.76),(76.82,10.78),(75.69,11.77),(75.51,12.45),(76.17,13.09),(76.76,13.45),(76.83,14.22),(77.28,14.42),(77.95,14.34),(78.41,14.1),(79.35,14.33),(80.68,14.06),(80.64,10.39),(79.24,9.33),(78.52,8.47)]
ally=(255,204,98);raid=(255,183,39)
mala=[(74.36,12.62),(75.63,12.66),(76.35,11.72),(76.95,11.11),(77.04,10.44),(77.37,9.53),(77.34,8.75),(77.23,8.18),(76.79,8.16),(75.1,10.04)]
province=[(79.37,10.14),(80.65,10.12),(82.05,8.48),(82.08,6.96),(81.77,6.84),(81.45,7.58),(80.94,7.54),(80.36,7.17),(80.08,6.88),(79.62,6.86),(79.5,8.11)]
ruhana=[(80.94,7.55),(81.45,7.87),(81.95,7.33),(81.96,6.53),(81.33,6.15),(81.07,6.6)]
def meaning(color,striped):
 return {ally:'Variable suzerainty or client ties',raid:'Regional targets of raids, not possession',gold:'Chola power or occupation',ochre:'Campaign reach, not possession',purple:'Srivijaya network' if n in (32,35,36) else 'Rival power',wine:'Contested zone',green:'Regional recovery or expansion',teal:'River basin'}.get(color,'Approximate region')
def grand():
 area([core],gold)
 area([mala,eastbelt],ally,alpha=.98)
 area([ruhana],ochre,striped=True)
 area([province],gold)
def overseas(a,b):
 area([peninsula,sumatra],raid,a,b,(99.6,6) if b else None,striped=True,alpha=1)
kalinga=[(81.46,16.83),(81.07,17.98),(82.13,19.74),(83.17,20.77),(84.12,21.22),(85.42,21.04),(86.37,21.87),(87.34,22.39),(87.92,23.61),(88.34,24.51),(87.37,24.65),(86.82,23.49),(86.61,22.87),(85.93,22.74),(84.85,22.97),(83.16,22.51),(82.61,21.77),(81.63,21.72),(81.2,20.21),(82.06,19.79)]
eastclaim=[(80.95,17.28),(81.1,18.33),(81.93,19.52),(81.98,20.93),(82.59,21.82),(83.21,22.26),(84.72,22.45),(85.28,22.11),(86.13,22.65),(86.73,23.54),(87.28,24.29),(88.21,24.83),(88.65,24.25),(89.54,24.18),(90.49,23.69),(90.28,22.81),(88.52,21.45),(87.16,20.29),(85.26,18.51),(83.54,17.33),(82.1,16.48)]
kamp=[(79.6,12.85),(80.25,15.66),(81.55,17.03),(83.68,19.7),(85.19,20.55),(86.86,22.03),(87.72,24.39)]
od=(85.67,20.36)
sumatra=[(98.71,3.94),(100.15,3.22),(101.28,2.08),(102.12,1.29),(103.64,.78),(104.53,.31),(105.77,-1.79),(106.28,-3.52),(105.02,-3.69),(103.74,-3.11),(103.18,-1.73),(102.83,-.97),(101.32,.24),(100.22,1.04),(99.76,2.14),(98.66,2.59)]
peninsula=[(99.17,8.98),(100.65,8.93),(100.74,7.39),(100.33,6.26),(101.04,5.63),(101.34,4.82),(101.47,3.28),(102.38,2.01),(100.17,2.61),(98.99,5.28),(98.62,7.34)]
network=[[(98.4,4.6),(101.17,2.65),(102.93,1.48),(104.99,.61),(106.94,-1.02),(107.46,-3.3),(106.26,-5.01),(103.14,-4.6),(102.46,-3.37),(101.74,-1.99),(100.57,-.98),(99.19,1.4),(97.82,3.36)],[(98.4,9.7),(100.62,9.44),(101.61,6.56),(103.5,4.05),(104.67,1.28),(102.83,.7),(99.89,2.37),(98.47,5.9)]]
lks=(72.65,10.54);ml=(73.36,4.26);nic=(93.56,7.73)
geoPoints=[]
def signal(pt,delay=.1,r=30,kind='campaign'):
 x,y=xy(pt)
 geoPoints.append(dict(type='Feature',properties=dict(shot=f'CH{n:03}',kind=kind,delay=delay),geometry=dict(type='Point',coordinates=pt)))
 def animate(f,t):
  u=ease(t,delay,delay+.17)
  if u<=0:return
  radius=int(r*(.45+.55*u))
  patch=f[y-r-8:y+r+9,x-r-8:x+r+9];a=patch.copy();loc=(r+8,r+8)
  cv.circle(a,loc,radius,(238,148,23),-1,cv.LINE_AA)
  cv.addWeighted(a,.48*u,patch,1-.48*u,0,dst=patch)
  for col,w in [(ink,6),(palegold,3)]:cv.circle(f,(x,y),radius,col,w,cv.LINE_AA)
  if kind=='tribute':
   v=np.array([(x,y-16),(x+14,y),(x,y+16),(x-14,y)],np.int32)
   cv.fillPoly(f,[v],wine,cv.LINE_AA);cv.polylines(f,[v],True,cream,3,cv.LINE_AA)
  else:
   for sz,col in [(10,ink),(8,cream),(6,gold)]:cv.circle(f,(x,y),sz,col,-1,cv.LINE_AA)
 fx.append(animate)
def inscribe(x,y,s,sz=38):
 label(x,y,s,sz,'b',cream,(67,37,18),'mm',3)
def marker(pt,tx,ty,s,sz=31):
 x,y=xy(pt);side=1 if tx>x else -1
 dist=math.hypot(tx-x,ty-y);x0=x+round(24*(tx-x)/dist);y0=y+round(24*(ty-y)/dist)
 for col,w in [(ink,4),(cream,2)]:ImageDraw.Draw(labels).line([(x0,y0),(tx-side*14,ty)],fill=col,width=w)
 label(tx,ty,s,sz,'b',cream,night,'lm' if side==1 else 'rm',2)
def plate(x,y,w,h):
 d=ImageDraw.Draw(labels)
 d.rounded_rectangle((x+3,y+6,x+w+4,y+h+5),radius=6,fill=(22,17,13,75))
 d.rectangle((x,y,x+w,y+h),fill=(27,38,39,244),outline=(64,39,28),width=3)
 d.rectangle((x+5,y+5,x+w-5,y+h-5),outline=(221,185,109),width=2)
def chrome():
 leader,date,action,items=intro[n]
 if n==35:leader='Across several reigns';date='11th century'
 plate(1405,52,455,150)
 label(1632,95,leader,30,'i',cream,None,'mm',0)
 label(1632,152,date,39,'b',(249,205,127),None,'mm',0)
 d=ImageDraw.Draw(labels)
 d.line((1505,120,1758,120),fill=(196,160,105),width=1)
 if n==32:
  plate(56,52,440,135)
  label(276,99,'CHOLA FLEET',39,'b',cream,None,'mm',0)
  label(276,149,'The raids on Srivijaya',28,'i',(241,198,127),None,'mm',0)
 if n==35:
  plate(56,52,440,135)
  label(276,99,'CHOLA EMPIRE',39,'b',cream,None,'mm',0)
  label(276,149,'Rule and overseas reach',27,'i',(241,198,127),None,'mm',0)
 if n in [2,12,53]:
  sh=c.shots[f'{n:03}'];action=sh['chapter_title']
  sz=29 if n!=2 else 32;ww=int(font(sz,'b').getlength(action))+62
  plate(60,54,ww,116)
  label(90,88,'CHAPTER   '+sh['chapter'][1:],23,'',cream,None,'lm',0)
  label(90,132,action,sz,'b',cream,None,'lm',0)
 keys={
  2:[(teal,'Kaveri basin')],12:[(gold,'Chola heartland')],15:[(gold,'Chola expansion'),(purple,'Pallava country')],
  16:[(gold,'Chola power'),(ochre,'Southern advance')],18:[(gold,'Chola power'),(purple,'Rashtrakuta gains')],
  22:[(gold,'Chola rule'),(ally,'Overlordship'),(palegold,'Island claims')],
  29:[(gold,'Chola rule'),(ally,'Overlordship'),(ochre,'Campaign reach'),(wine,'Tribute reported')],
  32:[(gold,'Chola rule'),(ally,'Overlordship'),(raid,'Campaigns & raids'),(purple,'Srivijaya network')],
  35:[(gold,'Chola rule'),(ally,'Overlordship'),(raid,'Campaigns & raids'),(purple,'Srivijaya network'),(palegold,'Island claims')],
  36:[(gold,'Chola rule'),(ally,'Overlordship'),(raid,'Campaigns & raids'),(purple,'Srivijaya network'),(teal,'Trade links')],46:[(gold,'Cholas'),(ally,'Overlordship'),(purple,'Western Chalukyas'),(wine,'Contested area')],
  50:[(gold,'Chola power'),(ally,'Dependent rulers')],51:[(gold,'Chola occupation'),(green,'Recovery')],53:[(gold,'Chola power'),(green,'Pandya advance')],59:[(gold,'Chola heartland'),(green,'Pandya power')]}
 items=keys[n];y0=845-len(items)*44
 w=410 if n!=46 else 437
 if n in [35,36]: w=365
 plate(46,y0,w,60+len(items)*44)
 for i,(col,nm) in enumerate(items):
  y=y0+35+i*44
  if col==palegold or (n==29 and col==wine):
   d.ellipse((72,y-13,98,y+13),outline=palegold,width=3,fill=wine if n==29 else None)
   if n!=29:d.ellipse((81,y-4,89,y+4),fill=gold)
  elif col==ally:
   d.rectangle((70,y-11,100,y+11),fill=ally,outline=cream)
   for dx in (75,85,95):
    for dy in (-5,5):d.ellipse((dx-2,y+dy-2,dx+2,y+dy+2),fill=(138,75,35))
  elif col in (ochre,raid):
   d.rectangle((70,y-11,100,y+11),fill=(137,75,25),outline=cream)
   for j in range(4):d.line((71+6*j,y+9,80+6*j,y-9),fill=(255,195,76),width=4)
  else:d.rectangle((70,y-11,100,y+11),fill=col,outline=cream)
  label(116,y,nm,26 if n in [35,36] else 30,'',cream,None,'lm',0)
 note={22:'Ties varied over time',46:'Ties varied over time',29:'Campaign schematic',32:'Campaign areas approximate',35:'Different dates · approximate',36:'Different dates · schematic'}.get(n,'Approximate extent')
 label(69,872,note,22 if n in [32,35,36] else 25,'i',(222,192,142),None,'lm',0)

def setup(i):
 prep(i)
 if n==2:
  area([delta],teal,.07,.7,(78.5,11))
  label(856,339,'SOUTHERN INDIA',46)
  call((79.2,10.95),1210,538,'Kaveri delta',38)
 if n==12:
  area([delta],gold,.07,.81,towns['Thanjavur'])
  town('Thanjavur',1280,516);pulse(towns['Thanjavur'],.22,.93)
  label(818,435,'Kaveri',35,'i');label(725,250,'TAMIL COUNTRY',38)
 if n==15:
  area([north],purple);area([delta],gold);area(early,gold,.08,.86,(79.1,10.9))
  route([(79.2,11.07),(79.48,12.13),(79.63,13.12)],.09,.7)
  town('Thanjavur',1290,544);call((79.23,12.9),1220,269,'Pallava country')
  label(726,495,'Kongu',33,'i')
 if n==16:
  area(early,gold);area([south],ochre,.06,.84,(78.71,10.9),striped=True,alpha=.99)
  route([(78.99,10.71),(78.65,10.32),(78.22,9.98)],.1,.48);pulse(towns['Madurai'])
  town('Thanjavur',1244,527);town('Madurai',548,644);inscribe(928,340,'CHOLAS',48)
 if n==18:
  area([delta,kongu,south],gold);area([north],gold);area([north],purple,.28,.84,(79.73,13.01))
  label(698,89,'RASHTRAKUTAS',40)
  route([(77.46,13.57),(78.47,13.32),(79.51,13.05)],.05,.5,purple)
  town('Takkolam',1240,293);pulse(towns['Takkolam'],.39,.86)
  town('Thanjavur',1212,566);inscribe(825,522,'CHOLAS',38)
 if n in [22,50]:
  if n==22:
   atoll=(73.15,6.46)
   route([(75.46,11.31),(74.13,11.06),(73.05,10.65)],.16,.43,wine,0,True)
   route([(76.62,8.31),(74.62,7.09),(73.57,6.68)],.24,.59,wine,0,True)
   area([delta],gold)
   area([core],gold,.02,.49,(79.138,10.8))
   area([mala,eastbelt],ally,.12,.55,(79,11))
   call((76.42,10.44),585,378,'Kerala · Cheras',32)
   area([lanka],gold,.62,.93,(80.3,9.76))
   route([(80.02,10.52),(80.27,10.06),(80.39,9.75)],.45,.74,wine,1)
   town('Anuradhapura',1237,713);pulse(towns['Anuradhapura'],.75,.98)
   marker(atoll,625,871,'Maldives');marker(lks,353,508,'Lakshadweep')
   signal(lks,.21,31,'Island claim');signal(atoll,.33,31,'Island claim')
   label(1060,828,'SRI LANKA',34)
  else:
   area([early[0],kongu,north,south],gold)
   area([west],gold,.15,.86,(76,14),True)
   area([province],gold,.45,.97,(81.2,7.72),True)
   area([eastbelt],ally)
   label(1050,815,'SRI LANKA',34)
   label(720,163,'Deccan',38,'i')
  inscribe(855,414,'CHOLAS',40);town('Thanjavur',1188,528)
  call((81.08,16.69),1199,261,'Vengi')
 if n==29:
  grand()
  call((76.39,10.45),435,615,'Kerala · Cheras',32)
  call((80.6,8.59),900,851,'Sri Lanka',33)
  area([eastclaim],ochre,.15,.83,(81.3,17.1),striped=True,alpha=.99)
  route(kamp,.07,.83);signal(od,.42,24,'tribute')
  label(582,300,'INDIA',47);label(979,99,'Ganges',38,'i')
  marker(od,1265,429,'Odda · tribute',33)
  call((89.44,23.52),1338,245,'Bengal',35)
  call((81.06,16.37),656,471,'Vengi',35)
  inscribe(652,708,'CHOLAS',37);sea(1402,673,'Bay of Bengal',43)
  pulse((87.72,24.39),.68,.99)
 if n==32:
  grand()
  area([eastclaim],ochre,striped=True,alpha=.97)
  call((87.83,23.71),1051,126,'Bengal',36)
  label(1052,174,'Earlier campaign',30,'i',ink,cream,'lm')
  call((81.3,16.7),828,322,'Vengi',31)
  call((76.43,10.36),375,421,'Kerala · Cheras',31)
  call((80.58,7.48),763,684,'Sri Lanka',33)
  area(network,purple,.0,.22,(104,-2),alpha=.95)
  area([peninsula],raid,.51,.83,(99.57,6.1),striped=True,alpha=1)
  area([sumatra],raid,.58,.93,(99.46,3.44),striped=True,alpha=1)
  inscribe(589,485,'CHOLAS',33);sea(1004,443,'Bay of Bengal',42)
  route([(80.19,10.9),(84,10.41),(89.5,8.8),(93.56,7.73),(96.43,6.82),(99.25,6.11)],.09,.74,wine,3)
  signal(nic,.44,23);marker(nic,1043,735,'Nicobars',31)
  signal((100.49,5.8),.63,31);signal((100.1,2.5),.66,26);signal((104.35,-2.46),.75,31)
  marker((100.49,5.8),1494,595,'Kadaram',36)
  label(1600,651,'Malay Peninsula',30,'i')
  label(1282,871,'Sumatra',34,'i');inscribe(1624,812,'SRIVIJAYA',44)
  label(1390,363,'SOUTHEAST ASIA',40)
 if n in [35,36]:
  call((76.4,10.33),373,414,'Kerala · Cheras',31)
  area([core],gold)
  if n==35:
   area([ruhana],ochre,.15,.35,(81.4,7.48),striped=True)
   area([province],gold,.08,.35,(80.2,9.78))
   area([mala,eastbelt],ally,.01,.31,(77.88,12.55))
   area([eastclaim],ochre,.06,.49,(81,17),striped=True)
   area(network,purple,alpha=.78)
   overseas(.52,.83)
   route(kamp,.05,.49)
   signal(od,.26,18,'tribute');marker(od,1005,255,'Odda · tribute',28)
   signal((87.72,24.39),.38,21)
   route([(75.35,11.22),(73.16,10.61)],.1,.36,wine,0,True)
   route([(76.47,8.35),(74.46,6.59),(73.61,4.87)],.19,.46,wine,0,True)
   marker((87.72,24.39),1070,125,'Ganges',35)
   call((81.3,16.7),823,339,'Vengi',29)
   inscribe(588,485,'CHOLAS',32)
   route([(80.02,10.87),(86.13,10.35),(90.18,9),(93.56,7.73),(96.43,6.82),(99.15,6.05)],.25,.73,wine,2)
   signal((100.49,5.8),.64,24);signal((100.14,2.44),.68,20);signal((104.17,-2.06),.73,22)
   signal(nic,.48,19);marker(nic,1032,726,'Nicobars',29)
   inscribe(1581,804,'SRIVIJAYA',36)
   marker((100.49,5.8),1450,605,'Malay Peninsula',31)
   label(1294,866,'Sumatra',29,'i')
   label(526,283,'INDIA',44)
  else:
   area([mala,eastbelt],ally)
   area([eastclaim,ruhana],ochre,striped=True,alpha=.86)
   area([province],gold)
   call((87.83,23.71),1051,126,'Bengal',35)
   call((81.3,16.7),828,322,'Vengi',30)
   area(network,purple,alpha=.61)
   overseas(0,0)
   inscribe(586,482,'CHOLAS',32)
   route([(80.12,10.78),(86,9.47),(92,6.59),(97.93,2.13)],.06,.83,teal,1,True)
   town('Barus',1142,853);label(1087,895,'1088 CE',26,'i')
   label(1456,837,'SUMATRA',33)
   label(501,241,'INDIA',43)
   label(1370,371,'SOUTHEAST ASIA',41)
  signal(lks,.12,19,'Island group');signal(ml,.18,20,'Island group')
  marker(lks,303,535,'Lakshadweep',28);marker(ml,498,790,'Maldives',31)
  call((80.58,7.48),766,683,'Sri Lanka',32)
  sea(983,440,'Bay of Bengal',38);sea(757,831,'Indian Ocean',39)
 if n==46:
  area([core],gold);area([deccan],purple);area([eastbelt,mala],ally)
  call((76.22,11.35),824,861,'Kerala',34)
  area([vengi],wine,.28,.74,(81.2,16.6),striped=True)
  inscribe(567,269,'WESTERN',34);inscribe(568,314,'CHALUKYAS',34);inscribe(737,740,'CHOLAS',41)
  route([(77.45,17.08),(78.6,16.77),(80.75,16.63)],.04,.62,purple)
  route([(79.39,13.38),(79.8,14.84),(80.88,16.32)],.12,.71,wine)
  call((81.22,16.68),1269,315,'Vengi',38);pulse((81.1,16.5),.6,.99);sea(1480,645,'Bay of Bengal',42)
 if n==51:
  area([[(79.65,10.03),(80.7,10.25),(82.48,8.09),(82.5,5.25),(79.36,5.17),(79.32,8.78)]],green)
  area([province],gold,.12,.84,(81.43,7.39),vanish=True,alpha=1)
  label(906,383,'Rajarata',32,'i')
  route([(81.41,6.82),(81.18,7.41),(81.04,7.8)],.06,.45,green)
  route([(80.89,8.02),(80.51,8.28)],.44,.71,green)
  town('Polonnaruwa',1326,608);town('Anuradhapura',699,440)
  label(1078,790,'Rohana',33,'i');label(1065,323,'SRI LANKA',36);sea(1546,819,'Indian Ocean',34)
 if n in [53,59]:
  area(early,gold);area([south],green)
  if n==53:
   area([delta,kongu],green,.15,.91,towns['Madurai'],striped=True,alpha=.97)
   route([(78.22,10.02),(78.35,10.44),(78.83,10.92)],.08,.71,green)
   inscribe(905,343,'CHOLAS',41);inscribe(767,789,'PANDYAS',36)
  else:
   area([north,kongu],green,striped=True,alpha=.8)
   area([delta],green,.15,.85,(78.41,10.82),alpha=.94)
   inscribe(769,794,'PANDYAS',37);label(719,443,'Kaveri',32,'i')
  town('Madurai',541,608);town('Thanjavur',1255,505)
 if n in [2,12,15,16,18,22,50,53,59]:sea(1516,708 if n not in [22,50] else 434,'Bay of Bengal',39)

 chrome()
 for j,(name,x,y,X,Y) in enumerate(bo):
  assert x>=25 and y>=28 and X<W-25 and Y<=908,(n,name,x,y,X,Y)
  for nm,l,t,r,b in bo[:j]:
   assert min(X,r)<=max(x,l) or min(Y,b)<=max(t,y),(n,name,nm)
def layer():
 ar=np.asarray(labels);m=ar[:,:,3]>0;idx=np.where(m)
 return idx,ar[idx][:,:3],ar[idx][:,3:4].astype('float32')/255
def frame(t,lay):
 f=base.copy()
 for op in ops+fx:op(f,t)
 idx,fg,a=lay;f[idx]=f[idx]*(1-a)+fg*a
 return f
def tile():
 keys=list(intro);im=Image.new('RGB',(3*520,5*300))
 for j,i in enumerate(keys):
  setup(i);pic=Image.fromarray(frame(.93,layer()))
  if i==32:pic.save(R/'Srivijaya.png')
  if i==35:pic.save(R/'Reach.png')
  im.paste(pic.resize((512,288),Image.Resampling.LANCZOS),(j%3*520,j//3*300))
 im.save(R/'MAPS.jpg',quality=93)
if __name__=='__main__':
 tile()
 (P('production/geo/R6')/'Signals.geojson').write_text(json.dumps(dict(type='FeatureCollection',features=geoPoints)),encoding='utf8')
 for typ in ['Polygon','LineString']:
  dest=P('production/geo/R6')/(typ+'.geojson')
  dest.write_text(json.dumps(dict(type='FeatureCollection',features=[f for ff in geo.values() for f in ff if f['geometry']['type']==typ])),encoding='utf8')
