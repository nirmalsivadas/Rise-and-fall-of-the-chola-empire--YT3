"""Chola R4 regional animation study. Run from the project root, no release/registry changes."""
import sys
sys.path.insert(0,'production/assembly01')
import cut as c
from pathlib import Path as P
from PIL import Image,ImageDraw,ImageFont
import cv2 as cv,numpy as np,json,math,subprocess as sp
from functools import lru_cache
cv.setNumThreads(2)
C=P('cache/R4');R=P('reviews/visuals_R4')
bounds=c.model.read(P('production/geo/work/frames.json'))
W,H=1920,1080
gold=(211,135,36);ochre=(190,111,54);wine=(142,57,56);purple=(138,90,137);green=(93,137,80);teal=(28,131,124)
cream=(255,240,201);ink=(47,31,25);night=(22,43,49)
delta=[(78.35,10.84),(78.98,11.33),(79.98,11.43),(79.98,10.18),(79.1,10.38)]
north=[(78.35,10.84),(78.98,11.33),(78.4,11.6),(78.65,12.67),(79.18,13.35),(80.6,13.52),(80.5,11),(79.6,10.74)]
kongu=[(78.95,11.45),(78.32,12.13),(77.5,11.9),(76.85,11.44),(76.93,10.65),(77.71,10.57),(78.56,10.97)]
south=[(77.12,10.79),(78.7,11.12),(79.9,10.58),(79.35,9.13),(77.8,8.07),(77.36,8.32),(77.28,9.58)]
west=[(77.15,10.98),(76.05,11.64),(75.85,12.51),(76.75,13.25),(76.79,13.96),(77.72,14.23),(78.67,13.7),(79.76,13.42),(79.38,11.45)]
lanka=[(79.76,9.93),(80.66,9.89),(81.83,8.85),(81.65,7.8),(80.83,7.64),(80,8.05),(79.57,8.85)]
early=[delta,north,kongu];royal=early+[south,west]
vengi=[(79.8,15.62),(80.1,16.93),(81.68,17.71),(82.82,17.72),(82.18,16.03),(80.68,15.31)]
deccan=[(74.32,15.09),(74.39,17.24),(75.75,18.56),(77.96,18.6),(79.45,17.71),(79.24,16.24),(77.68,15.34),(75.87,14.69)]
sriv=[[(101.2,-.2),(102.99,.68),(104.45,.38),(106.8,-2.56),(105.93,-4.76),(103.35,-4.14),(103,-2.28)],[(99.1,6.36),(100.46,6.73),(101.21,5.29),(101.14,3.35),(99.12,4.52)],[(98.51,7.3),(99.82,8.93),(100.38,8.7),(100.7,7.59),(100,7.14)]]
T=c.model.read(P('production/geo/work/035.json'))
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
 n=i;key='%03d'%(i if i in [29,32,36,46,51] else 35)
 left,b,right,top=bounds[key];sc=W/(right-left)
 base=np.array(Image.open(C/(key+'.png')).convert('RGB'))
 land=cv.resize(cv.imread('production/geo/work/'+key+'land.png',0),(W,H),interpolation=cv.INTER_AREA)
 labels=Image.new('RGBA',(W,H));ops=[];fx=[];bo=[]
geo={}
def area(polys,color,a=0,b=0,source=None,vanish=False,striped=False,alpha=.79):
 for poly in polys:
  points=[list(p) for p in poly]
  geo.setdefault(n,[]).append(dict(type='Feature',properties=dict(shot=f'CH{n:03}',colour='#%02x%02x%02x'%color,action='withdraw' if vanish else 'expand' if b else 'hold',start=a,end=b,striped=int(striped),note='Approximate regional emphasis'),geometry=dict(type='Polygon',coordinates=[points+[points[0]]])))
 mask=np.zeros((H,W),np.uint8)
 for poly in polys:cv.fillPoly(mask,[np.array(list(map(xy,poly)))],255)
 mask=cv.GaussianBlur(mask,(0,0),max(3,min(12,sc*.1)))
 mask=cv.min(land,mask)
 x,y,w,h=cv.boundingRect(mask)
 if not w:return
 sl=np.s_[y:y+h,x:x+w]
 m=mask[sl].astype('float32')/255*alpha
 yy,xx=np.ogrid[y:y+h,x:x+w]
 if striped:m*=np.where((xx+yy)%14<5,1.,.42)
 target=np.clip(base[sl].astype('int16')+np.array(color,dtype=np.int16)-[228,206,163],0,255).astype('uint8')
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
  for col,w in [(cream,11),(color,6)]:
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
    poly([(-17,-29),(15,-24),(21,-14),(19,0),(-14,-3),(-11,-15)],cream)
    cv.line(f,(x,y-25),(x+3,y-3),color,4,cv.LINE_AA)
    cv.line(f,(x-35,y+17),(x+20,y+17),cream,2,cv.LINE_AA)
  elif not dots:
   p=point(end);v=p-point(max(0,end-16));v=v/max(1,np.linalg.norm(v));orth=v[::-1]*[-1,1]
   tri=np.array([p+v*4,p-v*25+orth*14,p-v*25-orth*14],np.int32)
   cv.fillPoly(f,[tri],color,cv.LINE_AA);cv.polylines(f,[tri],True,cream,2,cv.LINE_AA)
 fx.append(draw)
def chrome():
 leader,date,action,items=intro[n];d=ImageDraw.Draw(labels)
 def panel(x,y,w,h):
  d.rectangle((x,y,x+w,y+h),fill=(25,40,42,244),outline=ink,width=2)
  d.rectangle((x+5,y+5,x+w-5,y+h-5),outline=(216,179,113),width=2)
 panel(1400,55,455,158)
 label(1627,99,leader,30,'i',cream,None,'mm',0)
 label(1627,159,date,39,'b',(249,205,127),None,'mm',0)
 d.line((1502,125,1752,125),fill=(196,160,105),width=1)
 if n in [2,12,53]:
  sh=c.shots[f'{n:03}'];action=sh['chapter_title']
  sz=29 if n!=2 else 32;ww=int(font(sz,'b').getlength(action))+62
  panel(60,54,ww,116)
  label(90,88,'CHAPTER   '+sh['chapter'][1:],23,'',cream,None,'lm',0)
  label(90,132,action,sz,'b',cream,None,'lm',0)
 topy=840-len(items)*45
 width=max(370,round(max(font(30).getlength(nm) for col,nm in items))+105)
 panel(60,topy,width,67+len(items)*45)
 for i,(col,nm) in enumerate(items):
  cy=topy+38+45*i
  d.rectangle((89,cy-10,115,cy+10),fill=col,outline=cream)
  label(134,cy,nm,30,'',cream,None,'lm',0)
 sub='Areas and routes schematic' if n in [29,32,36] else 'Approximate areas'
 label(88,871,sub,25,'i',(222,192,142),None,'lm',0)
def setup(i):
 prep(i)
 if n==2:
  area([delta],teal,.09,.78,(78.5,11))
  label(776,232,'SOUTHERN INDIA',44)
  call((79.2,10.95),1170,406,'Kaveri delta')
 if n==12:
  area([delta],gold,.08,.8,towns['Thanjavur']);pulse(towns['Thanjavur'],.14,.87)
  town('Thanjavur',1150,423);label(659,280,'Kaveri',34,'i')
 if n==15:
  area([north],purple);area([delta],gold);area(early,gold,.08,.84,(79.1,10.9))
  route([(79.13,11.14),(79.4,12),(79.6,13.02)],.09,.7)
  town('Thanjavur',1140,430);call((79.2,12.8),1160,252,'Pallava country')
  label(710,334,'Kongu',30,'i')
 if n==16:
  area(early,gold);area([south],ochre,.12,.86,(78.71,10.9),striped=True,alpha=.96)
  route([(78.99,10.71),(78.65,10.32),(78.22,9.98)],.1,.48);pulse(towns['Madurai'])
  town('Thanjavur',1190,389);town('Madurai',659,521);label(898,247,'CHOLAS',38)
 if n==18:
  area([delta,kongu,south],gold);area([north],gold);area([north],purple,.3,.84,(79.73,13.01),alpha=.96)
  label(752,80,'RASHTRAKUTAS',37)
  route([(77.46,13.57),(78.47,13.32),(79.51,13.05)],.05,.5,purple)
  town('Takkolam',1194,242);pulse(towns['Takkolam'],.39,.86)
  town('Thanjavur',1120,429);label(838,370,'CHOLAS',34)
 if n==22:
  area([delta,kongu],gold);area(royal,gold,.02,.54,towns['Thanjavur']);area([lanka],wine,.64,.95,(80.2,9.65),striped=True,alpha=1)
  route([(79.93,10.26),(79.73,10.19),(80.25,9.74)],.45,.74,wine,1)
  label(820,250,'CHOLAS',42);town('Thanjavur',1150,376);town('Madurai',649,513)
  town('Anuradhapura',1300,638);pulse(towns['Anuradhapura'],.73,.99);label(1106,799,'SRI LANKA',34)
 if n==29:
  area(royal,gold)
  route([(79.6,11.4),(79.86,14.85),(81.55,17.03),(84.24,19.43),(86.47,21),(87.67,24.5)],.07,.83)
  label(676,320,'INDIA',49);label(1039,190,'Ganges',38,'i');call((88.17,23.68),1360,286,'Bengal',31)
  call((79.1,10.78),946,811,'Kaveri delta');sea(1371,666,'Bay of Bengal',39);pulse((87.67,24.5),.68,.98)
 if n in [32,36]:
  area(royal,gold);area([lanka],wine,striped=True,alpha=.58) if n==32 else None
  if n==32:
   area(sriv,purple,0,.29,(104,-2.0),striped=True,alpha=.97)
   label(208,215,'CHOLAS',35);sea(724,279,'Bay of Bengal',40)
   label(1444,799,'SRIVIJAYA',41)
   call((100.34,5.69),1451,458,'Malay Peninsula',31)
   label(1234,705,'Sumatra',30,'i');sea(1581,640,'Strait of Malacca',30)
   route([(80.15,10.85),(84,10.4),(89.1,8.51),(93.4,7.22),(96.24,6.52),(99.29,5.95)],.13,.81,wine,3)
   pulse((99.37,5.95),.76,.99)
  else:
   label(402,260,'SOUTH INDIA',33);sea(946,263,'Bay of Bengal',36)
   label(1424,743,'SUMATRA',31);town('Barus',1098,782)
   label(1018,827,'1088 CE',27,'i');sea(712,607,'Indian Ocean',36)
   route([(80.07,10.78),(84,8.49),(88,6.2),(92,4.6),(96,3.02),(98.19,2.12)],.1,.87,teal,1,True)
 if n==35:
  area(royal,gold,.01,.46,(79.1,10.78));area([lanka],wine,.38,.72,(80.2,9.8),striped=True)
  area([[(74.6,13.97),(76.45,14.43),(76.36,12.18),(77.35,10.4),(77.27,8.18),(76,8.58),(74.52,11.45)]],ochre,.15,.74,(76.1,11.8),striped=True)
  label(826,256,'CHOLAS',42);town('Thanjavur',1142,419);town('Anuradhapura',1268,657)
  label(1110,801,'SRI LANKA',35);call((76.11,11.56),529,318,'Western coast',30)
 if n==46:
  area(royal,gold);area([deccan],purple);area([vengi],wine,.32,.72,(81.2,16.6),striped=True)
  label(557,346,'WESTERN',36);label(557,393,'CHALUKYAS',36);label(767,833,'CHOLAS',37)
  route([(77.4,17.08),(78.6,16.77),(80.75,16.63)],.04,.62,purple)
  route([(79.39,13.38),(79.8,14.84),(80.88,16.32)],.12,.71,wine)
  call((81.22,16.68),1280,415,'Vengi',38);pulse((81.1,16.5),.6,.99);sea(1523,659,'Bay of Bengal')
 if n==50:
  area(early+[south],gold);area([west],gold,.15,.84,(76,14),True);area([deccan],purple)
  area([lanka],wine,.45,.97,(81.2,7.72),True,True)
  label(891,311,'CHOLAS',37);town('Thanjavur',1198,429)
  label(1104,775,'SRI LANKA',32);label(743,100,'Deccan',33,'i')
 if n==51:
  area([lanka],wine,striped=True)
  area([[(80.55,5.8),(82.2,6.2),(81.93,7.68),(81.19,7.58),(80.48,6.57)]],green)
  area([lanka],green,.12,.84,(81.43,7.39),alpha=1)
  route([(81.41,6.82),(81.18,7.41),(81.04,7.8)],.06,.45,green)
  route([(80.89,8.02),(80.51,8.28)],.44,.71,green)
  town('Polonnaruwa',1326,608);town('Anuradhapura',699,440)
  label(1078,790,'Rohana',33,'i');label(1065,323,'SRI LANKA',36)
  sea(1546,819,'Indian Ocean',34)
 if n in [53,59]:
  area(early,gold,alpha=.7);area([south],green)
  if n==53:
   area([delta,kongu],green,.15,.91,towns['Madurai'],striped=True,alpha=.97)
   route([(78.22,10.02),(78.35,10.44),(78.83,10.92)],.08,.71,green)
   label(911,241,'CHOLAS',36);label(651,630,'PANDYAS',36)
  else:
   area([north,kongu],green,striped=True,alpha=.8)
   area([delta],green,.15,.85,(78.41,10.82),alpha=.94)
   label(680,644,'PANDYAS',37);label(725,324,'Kaveri',32,'i')
  town('Madurai',654,524);town('Thanjavur',1174,401)
 if n in [2,12,15,16,18,22,35,50,53,59]:sea(1495,544 if n not in [22,35] else 486,'Bay of Bengal',39)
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
  setup(i);pic=Image.fromarray(frame(.74,layer()))
  im.paste(pic.resize((512,288),Image.Resampling.LANCZOS),(j%3*520,j//3*300))
 im.save(R/'MAPS.jpg',quality=93)
if __name__=='__main__':
 tile()
 for typ in ['Polygon','LineString']:
  dest=P('production/geo/R4')/(typ+'.geojson')
  dest.write_text(json.dumps(dict(type='FeatureCollection',features=[f for ff in geo.values() for f in ff if f['geometry']['type']==typ])),encoding='utf8')
