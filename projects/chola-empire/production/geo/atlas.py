from pathlib import Path as P
import numpy as np,cv2 as cv,json,sys,math
from PIL import Image,ImageDraw,ImageFont
cv.setNumThreads(3)
g=P('production/geo');w=g/'work'
frames=json.loads((w/'frames.json').read_text());rivers=json.loads((w/'hydro.json').read_text())
places={'Thanjavur':(79.1382,10.786),'Madurai':(78.1141,9.9261),'Takkolam':(79.73252,13.01643),'Anuradhapura':(80.411,8.335),'Polonnaruwa':(81.00056,7.91583),'Barus':(98.39977,2.01026)}
dates={
2:('3rd century BCE','Early Cholas','300 BCE','200 BCE',.5,'Regional context'),
12:('9th century CE','Vijayalaya','800','900',.5,'Delta setting approximate'),
15:('Late 9th century','Aditya I','800','900',.84,'Campaign area approximate'),
16:('Early 10th century','Parantaka I','900','1000',.22,'Influence approximate'),
18:('949 CE','Rashtrakuta victory','900','1000',.49,'Battle locality approximate'),
22:('From 985 CE','Rajaraja I','950','1050',.35,'Borders approximate'),
29:('Early 11th century','Rajendra I','1000','1100',.22,'Campaign direction schematic'),
32:('1025 CE','Naval expedition','1000','1100',.25,'Expedition schematic'),
35:('11th century','Multiple reigns','1000','1100',.5,'Core approximate · different dates'),
36:('11th century','Maritime connections','1000','1100',.5,'Trade links schematic'),
46:('Later 11th century','Regional rivalry','1000','1100',.74,'Regions approximate'),
50:('From 1070 CE','Kulottunga I','1000','1100',.7,'Reach approximate'),
51:('c. 1070 CE','Vijayabahu','1000','1100',.7,'Rohana approximate'),
53:('13th century','Pandya resurgence','1200','1300',.5,'Advance schematic'),
59:('c. 1279 CE','End of imperial rule','1200','1300',.79,'Date approximate')}
def base(k):
 global x0,y0,x1,y1,sc,land
 x0,y0,x1,y1=frames[k];sc=1920/(x1-x0)
 def raster(tag):return cv.imread(str(w/(k+tag+'.png')),0)
 orig=raster('land')
 land=cv.resize(orig,(1920,1080),interpolation=cv.INTER_AREA).astype('float32')/255
 rel=cv.resize(raster('relief'),(1920,1080)).astype('float32')-193
 rel=cv.GaussianBlur(rel,(0,0),max(.55,sc/45*.55))
 rng=np.random.default_rng(456)
 grain=sum(cv.resize(rng.standard_normal((h,round(h*16/9)),dtype='float32'),(1920,1080),interpolation=cv.INTER_CUBIC)*s for h,s in [(9,3),(38,3),(120,3),(365,3),(800,3)])
 yy,xx=np.ogrid[:1080,:1920]
 vig=((xx/960-1)**2+(yy/540-1)**2).astype('float32')
 earth=np.array([236,213,170],np.float32)+ (np.clip(rel*1.12,-85,29)+grain-7*vig)[:,:,None]
 sea=np.array([81,113,130],np.float32)+(grain*.23-11*vig+cv.GaussianBlur(land,(0,0),16)*35)[:,:,None]
 def tint(lon,lat,rx,ry,color,strength=.74):
  cx,cy=xy(lon,lat)
  dist=((xx-cx)/(rx*sc))**2+((yy-cy)/(ry*sc))**2
  alpha=(np.clip((1.15-dist+grain*.012)*1.5,0,1)*strength).astype('float32')
  earth[:]+=alpha[:,:,None]*np.array(color,np.float32)
 gold=(-20,-65,-92)
 if n in (2,12,22,35,50):tint(79.25,10.89,1.08,.52,gold,.53 if n in (2,12) else .94)
 if n==15:tint(79.43,12.88,1.09,.76,(-46,-81,-81))
 if n==16:tint(78.114,9.92,.72,.57,gold)
 if n==18:tint(79.23,13.15,1.3,.7,(-60,-91,-75),.54)
 if n==46:
  tint(76.3,16.8,2.9,2.05,(-75,-93,-60))
  tint(81.2,16.71,1.3,.75,gold)
 if n==51:tint(81.23,6.72,.88,.67,(-77,-67,-66))
 if n==53:tint(78.05,9.54,1.34,.97,(-86,-66,-67))
 coast=cv.distanceTransform((land<.5).astype('uint8'),cv.DIST_L2,3)
 sea+=((np.abs(coast-12)<.8)*11+(np.abs(coast-24)<.7)*6)[:,:,None].astype('float32')
 earth-=((cv.GaussianBlur(1-land,(0,0),3)*78)[:,:,None])
 def large(x):return cv.resize(np.clip(x,0,255).astype('uint8'),(3840,2160),interpolation=cv.INTER_CUBIC)
 im=Image.composite(Image.fromarray(large(earth)),Image.fromarray(large(sea)),Image.fromarray(orig))
 draw=ImageDraw.Draw(im)
 for name,geo in rivers:
  for pts in (geo['coordinates'] if geo['type']=='MultiLineString' else [geo['coordinates']]):
   hi=(name in ['Cauvery','Kolidam'] and n in [2,12,15,16,18,22,35,50,53,59]) or (n==29 and name=='Ganges')
   draw.line([px(*xy(*point)) for point in pts],fill='#477985' if hi else '#919789',width=(6 if sc>140 else 4) if hi else 2,joint='curve')
 return im
def px(*a):return tuple(round(t*2) for t in a)
def xy(lon,lat):return (lon-x0)*sc,(y1-lat)*sc
cream='#fff0cb';ink='#39271e';rust='#943c28';teal='#105960'
def font(sz,kind=''):return ImageFont.truetype('C:/Windows/Fonts/georgia'+kind+'.ttf',sz*2)
def txt(x,y,s,sz=36,kind='b',color=ink,halo=cream,sw=2,anchor='mm'):
 f=font(sz,kind)
 box=d.textbbox(px(x,y),s,font=f,anchor=anchor,stroke_width=sw*2)
 boxes.append((s,box))
 d.text(px(x,y),s,font=f,anchor=anchor,fill=color,stroke_width=sw*2,stroke_fill=halo)
def region(x,y,s,sz=44):txt(x,y,s,sz,'b',cream,'#60422a',3)
def sea(x,y,s,sz=37):txt(x,y,s,sz,'i','#eff4ed','#415b69',2)
def oval(x,y,rx,ry,c=rust,sz=3,fill=None):
 d.ellipse(px(x-rx,y-ry,x+rx,y+ry),outline=c,width=sz*2,fill=fill)
def line(pts,c,width):d.line([px(*a) for a in pts],fill=c,width=width*2,joint='curve')
def mark(x,y,t='town'):
 if t=='trade':
  oval(x,y,15,15,cream,5,teal);oval(x,y,8,8,teal,2,cream);return
 if t=='square':
  d.rectangle(px(x-12,y-12,x+12,y+12),fill=rust,outline=cream,width=5);return
 if t=='cross':
  for color,width in [(cream,12),(rust,7)]:
   for a in [-1,1]:line([(x-13,y-a*13),(x+13,y+a*13)],color,width)
  return
 oval(x,y,16,16,cream,2,'#b78048')
 d.polygon([px(x,y-12),px(x+12,y),px(x,y+12),px(x-12,y)],fill=rust,outline=cream,width=4)
def town(name,dx,dy,t='town',size=36):
 x,y=xy(*places[name]);points[name]=(x,y)
 if abs(dx)>70:
  line([(x,y),(x+dx*.82,y+dy),(x+dx,y+dy)],cream,5)
  line([(x,y),(x+dx*.82,y+dy),(x+dx,y+dy)],ink,2)
 mark(x,y,t)
 txt(x+dx+(8 if dx>70 else -8 if dx< -70 else 0),y+dy,name,size,anchor='lm' if dx>=0 else 'rm')
def arrow(x,y,X,Y,dash=False):
 L=math.hypot(X-x,Y-y);u=(X-x)/L;v=(Y-y)/L
 for c,width in [(cream,12),(rust,7)]:
  if dash:
   for j in range(0,int(L-6),43):
    end=min(L,j+24);line([(x+u*j,y+v*j),(x+u*end,y+v*end)],c,width)
  else:line([(x,y),(X,Y)],c,width)
  line([(X-26*u+15*v,Y-26*v-15*u),(X,Y),(X-26*u-15*v,Y-26*v+15*u)],c,width)
def card(a,b,c,e):
 d.rectangle(px(a,b,c,e),fill='#30241e',outline='#d4b17a',width=3)
 d.rectangle(px(a+4,b+4,c-4,e-4),outline='#92754e',width=2)
def key():
 date,sub,l,r,t,qual=dates[n];cx=1623
 card(1390,45,1856,224)
 txt(cx,82,sub,28,'i','#f0e0bc',ink,0)
 txt(cx,132,date,41,'','#f4cb86',ink,0)
 line([(1427,179),(1819,179)],'#d8b77e',2)
 for i in range(11):line([(1427+i*39.2,174),(1427+i*39.2,184)],'#e2c495',2)
 if n in (18,22,32,50):mark(1427+392*t,179)
 else:
  a,b={2:(0,1),12:(0,1),35:(0,1),36:(0,1),53:(0,1),46:(.5,1),29:(0,.4),16:(0,.4),15:(.67,1)}.get(n,(t-.07,t+.07))
  line([(1427+392*a,179),(1427+392*b,179)],'#eec477',7)
 txt(1427,201,l,23,'',cream,ink,0,'lm');txt(1819,201,r,23,'',cream,ink,0,'rm')
 wid=font(26,'i').getlength(qual)/2+46
 card(62,955,62+wid,1016);txt(85,984,qual,26,'i',cream,ink,0,'lm')
def inset():
 crop=cv.imread(str(w/'029land.png'),0)
 thumb=Image.fromarray(crop).crop((765,880,2175,1990)).resize((420,330))
 card(69,56,293,235)
 im.paste(Image.composite(Image.new('RGB',thumb.size,'#e4cd9e'),Image.new('RGB',thumb.size,'#527584'),thumb),(152,126))
 x,y=xy(79.14,10.79)
 mark(76+(2*(79.14-frames['029'][0])*1920/(frames['029'][2]-frames['029'][0])-765)*210/1410,63+(2*(frames['029'][3]-10.79)*1920/(frames['029'][2]-frames['029'][0])-880)*165/1110)
def layout():
 if n==2:
  region(602,308,'SOUTHERN INDIA',50);txt(608,592,'Kaveri',36,'i');sea(1370,565,'Bay of Bengal',51)
 if n==12:
  inset();town('Thanjavur',34,5);region(859,377,'KAVERI DELTA',47);sea(1610,553,'Bay of Bengal')
 if n==15:
  region(650,317,'PALLAVA COUNTRY',42);town('Thanjavur',31,2);arrow(718,665,745,495);sea(1440,510,'Bay of Bengal')
 if n==16:
  x,y=xy(*places['Madurai']);oval(x,y,39,39)
  town('Madurai',-55,0);town('Thanjavur',31,10);txt(546,245,'Kaveri',32,'i');sea(1550,545,'Bay of Bengal')
 if n==18:
  for yy in range(168,359,18):
   for xx in range(593+(yy%4)*4,993,18):
    if ((xx-798)/196)**2+((yy-265)/90)**2<1 and xx<877:oval(xx,yy,2,2,'#8b5840',1,'#8b5840')
  town('Takkolam',39,-1,'cross',41);town('Thanjavur',32,0);sea(1470,532,'Bay of Bengal')
 if n==22:
  town('Thanjavur',31,-6);town('Madurai',-35,9);arrow(869,379,877,451);town('Anuradhapura',84,7,'square',34)
  region(843,228,'CHOLA CORE',35);line([(900,257),(955,337)],ink,2);sea(1471,389,'Bay of Bengal')
  txt(1420,704,'Northern Sri Lanka',31,'i');txt(1420,745,'Occupied centre',26,'i')
 if n==29:
  region(700,348,'INDIA',54);txt(1035,206,'Ganges',39,'i')
  arrow(798,736,825,595);arrow(906,489,1038,341)
  txt(872,819,'Kaveri delta',33,'i',anchor='rm');sea(1322,674,'Bay of Bengal',42)
 if n==32:
  txt(223,247,'Tamil coast',32,'i');sea(816,296,'Bay of Bengal',46)
  arrow(328,274,1080,472,True)
  oval(1293,602,119,104,cream,3);oval(1293,602,113,98,rust,3)
  line([(1310,589),(1423,499),(1493,499)],cream,5);line([(1310,589),(1423,499),(1493,499)],ink,2);txt(1534,475,'Malacca Strait',31,'i');region(1345,776,'SRIVIJAYA',46)
 if n==35:
  region(830,300,'KAVERI DELTA',38);line([(900,330),(960,387)],ink,2);town('Anuradhapura',90,-13,'square',34)
  txt(1432,708,'Occupied centre',28,'i');region(1101,806,'SRI LANKA',33);sea(563,684,'Indian Ocean')
 if n==36:
  x,y=xy(*places['Barus']);u,v=xy(79.86,10.76)
  for t in np.linspace(0,1,32):
   if .42<t<.58:continue
   a=u+(x-u)*t;b=v+(y-v)*t+54*math.sin(t*math.pi)
   oval(a,b,6,6,cream,2,teal)
  mark(u,v,'trade');town('Barus',-94,72,'trade');txt(x-153,y+116,'1088 CE',27,'i')
  region(490,241,'SOUTH INDIA',38);region(1425,713,'SUMATRA',35);sea(550,690,'Indian Ocean',45)
 if n==46:
  region(513,191,'DECCAN',40);oval(565,461,301,212,'#735456',2);oval(1088,463,139,90,'#9f6930',2);region(506,455,'WESTERN',44);region(506,520,'CHALUKYAS',44)
  region(1076,470,'VENGI',42);sea(1491,727,'Bay of Bengal')
 if n==50:
  region(692,310,'SOUTHERN INDIA',39);line([(868,486),(989,490)],cream,5);line([(868,486),(989,490)],ink,2);txt(1002,490,'Kaveri delta',34,'i',anchor='lm')
  x,y=xy(80.6,7.9);oval(x,y,92,106,cream,4);oval(x,y,86,100,rust,3)
  region(1245,752,'SRI LANKA',35);txt(1245,802,'Changing control',29,'i');sea(1407,507,'Bay of Bengal')
 if n==51:
  town('Anuradhapura',-152,-83);town('Polonnaruwa',133,-67);region(1015,261,'SRI LANKA',39);region(1028,808,'ROHANA',35)
  sea(1515,748,'Indian Ocean')
 if n==53:
  region(651,856,'PANDYAS',45);town('Madurai',-32,1);arrow(804,598,752,381)
  txt(855,244,'Middle Kaveri',35,'i');sea(1510,514,'Bay of Bengal')
 if n==59:
  town('Thanjavur',33,-5);town('Madurai',-31,3);txt(465,428,'Kaveri',36,'i');sea(1463,552,'Bay of Bengal',41)
 key()
for arg in sys.argv[1:]:
 n=int(arg);k=f'{n:03}';boxes=[];points={}
 im=base(k);d=ImageDraw.Draw(im);layout()
 issues=[]
 for i,(s,(x,y,X,Y)) in enumerate(boxes):
  if min(x,y,3840-X,2160-Y)<25:issues.append('edge '+s)
  for b,(u,v,U,V) in boxes[:i]:
   if min(X,U)>max(x,u) and min(Y,V)>max(y,v):issues.append(s+'/'+b)
 for name,(x,y) in points.items():
  if land[int(y),int(x)]<.5:issues.append('coast '+name)
 print(k,issues,flush=True)
 (w/(k+'.json')).write_text(json.dumps(dict(labels=boxes,points=points,issues=issues),ensure_ascii=False),encoding="utf8")
 im.save(g/f'plates/CH{k}_MAP{k}_v01.png',compress_level=2)
 im.resize((640,360),Image.Resampling.LANCZOS).save(w/(k+'.jpg'),quality=92)

