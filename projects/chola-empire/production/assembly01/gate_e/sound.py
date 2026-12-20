"""Original, deterministic atmosphere and spot sounds. No source recordings other than the owner's locked voice."""
from pathlib import Path as P
import sys,json,subprocess as sp,math
import numpy as np
from scipy.signal import butter,sosfilt
from scipy.io.wavfile import write
sys.path.insert(0,'production/assembly01')
import cut as c
C=P('cache/gate_e');Q=P('reports/gate_e')
rate=44100; rng=np.random.default_rng(985)
narr=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',str(c.audio),'-map','0:a:0','-f','f32le','-']),np.float32)
N=len(narr);assert abs(N/rate-8068/30)<.003
bed=np.zeros((N,2),dtype=np.float32);records=[]
def noise(n,lo,hi):
 a=sosfilt(butter(2,[lo,hi],btype='bandpass',fs=rate,output='sos'),rng.standard_normal(n)).astype('f')
 return a/a.std()
def time(d):return np.arange(round(d*rate))/rate
def put(start,x,db,pan,name):
 a=round(start*rate);b=min(N,a+len(x))
 amp=10**(db/20);x=x[:b-a]*amp
 bed[a:b,0]+=x*(1-pan)**.5;bed[a:b,1]+=x*(1+pan)**.5
 records.append(dict(sound=name,start_s=start,end_s=round(b/rate,3),gain_db=db,pan=pan))
def env(t,fade):return np.sin(1.570796*np.clip(np.minimum(t,t[-1]-t)/fade,0,1))**2
for a,b,db in [(0,52,-51),(48,84,-50),(80,120,-53),(116,162,-51),(158,192,-54),(190,253,-51),(250,268.93,-53)]:
 t=time(b-a)
 for p in [-.78,.78]:
  wind=noise(len(t),74,440)*(.60+.24*np.sin(1.4*t+p)+.12*np.sin(.61*t))
  put(a,wind*env(t,1.75),db,p,'air')
# Water moves from a quiet river to open water and back.
for a,b,intensity in [(0,6.5,-48),(11.3,18.9,-44),(29,40,-45),(86.9,96,-48),(130.9,149.7,-44),(153.5,168.6,-47),(178.9,184.9,-49),(210,216,-50),(260,268.93,-46)]:
 t=time(b-a)
 for p in [-.82,.82]:
  swell=.14+.7*(.5+.5*np.cos(1.7*t+.42*np.sin(.97*t)+p*.47))**2
  foam=.66*noise(len(t),130,720)+.27*noise(len(t),900,5300)
  put(a,env(t,1.3)*swell*foam,intensity,p,'water')
# A low open fifth under selected changes of scale.
for a,b,f,db in [(0,18.8,110,-43),(49.5,64,98,-45),(80.8,99,110,-46),(104,118.5,110,-44),(117,132,98,-46),(131,159.9,110,-44),(181,191,110,-46),(190.6,205.3,98,-46),(225,249,82.4,-44),(251.6,268.93,110,-43)]:
 t=time(b-a)
 for r,p in [(1,-.23),(1.5,.23)]:
  phase=math.tau*(t*f*r+.035*np.sin(2.3*t))
  put(a,env(t,3.2)*(.62+.11*np.sin(t*.85))*(np.sin(phase)+.16*np.sin(2*phase)),db-(3 if r>1 else 0),p,'resonance')
def chime(a,hz,db,pan):
 t=time(5.8)
 tone=sum(weight*np.sin(math.tau*hz*k*t)*np.exp(-dec*t) for k,weight,dec in [(1,.82,.88),(1.005,.24,1.3),(2.01,.27,1.8),(2.71,.24,2.1),(4.08,.09,2.7)])
 put(a,tone*(1-np.exp(-52*t))*env(t,.029),db,pan,'bronze')
for a,hz,db,p in [(.23,330,-36,-.14),(12,440,-42,.24),(82.67,330,-38,-.27),(106.26,440,-37,.26),(169,494,-39,.21),(185.35,330,-38,-.21),(252.13,330,-36,.16),(264.16,494,-39,-.21)]:chime(a,hz,db,p)
for a in [50.19,63,71.69,72.44,73.94,75.3,82.59,117.97,121.73,123.02,132.27,133.67,135.07,137.87,149.82,198.65,200.11,225.06,227.96,230.94,231.76,233.4,239.33,246.91]:
 t=time(1.3);f=rng.uniform(70,82)
 drum=(np.sin(math.tau*(f*t-1.45*np.exp(-36*t)))+.28*np.sin(math.tau*1.51*f*t))*np.exp(-5*t)
 drum+=.21*noise(len(t),170,900)*np.exp(-21*t)
 put(a,drum*env(t,.012),rng.uniform(-35,-30),rng.uniform(-.19,.19),'low drum')
for a in [103.22,104.12,105.25]:
 t=time(.39)
 put(a,env(t,.007)*(.5*noise(len(t),650,2400)+.55*np.sin(math.tau*897*t))*np.exp(-21*t),-42,.31,'stone')
def db(a):return float(20*np.log10(np.maximum(1e-9,np.mean(a*a)**.5)))
# The gain of the narration stays at unity, ducking is confined to the bed.
ix=np.arange(0,N,441);loud=np.sqrt(np.add.reduceat(narr**2,ix)/441)
gain=np.convolve(np.clip(loud/.04,0,1),np.ones(32)/32,'same')
bed*=np.interp(np.arange(N),ix,1-.37*gain).astype('f')[:,None]
bed[-rate:]*=np.linspace(1,0,rate)[:,None]
assert np.max(abs(narr[:,None]+bed))<.98
write(C/'Atmosphere.wav',rate,bed)
c.table(Q/'Sound_cues.csv',records)
report=dict(narration_samples=N,rate=rate,narration_rms_db=db(narr),atmosphere_rms_db=db(bed),peak=float(abs(narr[:,None]+bed).max()),events=len(records),atmosphere_sha256=c.model.sha(C/'Atmosphere.wav'))
print(report);c.model.write(Q/'Sound.json',report)
