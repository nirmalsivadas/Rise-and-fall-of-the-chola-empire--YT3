from pathlib import Path as P
import json,subprocess,re,hashlib,csv,numpy as np
def write(f,t): P(f).write_text(t,encoding='utf8')
def table(f,rows):
 with open(f,'w',encoding='utf8',newline='') as h: csv.writer(h).writerows(rows)
m=json.loads(P('project.json').read_text(encoding='utf8'))
a=m['assets']['narration']
file=a['file']
assert hashlib.sha256(P(file).read_bytes()).hexdigest()==a['sha256']
write('reports/probe.json',subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',file]).decode())
x=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-xerror','-i',file,'-f','f32le','-']),dtype='<f4')
length=len(x)/44100
print(length,len(x),max(abs(x)))
table('reports/waveform.csv',[['seconds','min','max','rms']]+[[round(i/44100,3),y.min(),y.max(),np.sqrt(np.mean(y*y))] for i in range(0,len(x),441) for y in [x[i:i+441]]])
log=P('reports/analysis.log').read_text(encoding='utf8')
pauses=list(zip(re.findall('silence_start: ([.0-9]+)',log),re.findall('silence_end: ([.0-9]+)',log)))
table('reports/pauses.csv',[['start','end']]+pauses)
s=P('development/segments.txt').read_text(encoding='utf8').strip().split('|')
script=' '.join(s)
def clean(t):return re.sub(r'\[.*?\] |# ','',t)
write('development/NARRATION.txt',script)
write('development/SPOKEN.txt',clean(script))
starts=[0,4.57,19.047,24.421,39.155,50.274,54.675,60.499,62.994,71.616,79.227,82.605,88.073,93.242,98.448,106.154,117.895,121.681,127.027,132.335,142.963,149.829,160.151,163.581,168.77,174.334,179.379,191.166,198.551,205.428,211.292,218.568,225.017,230.869,239.32,251.325,264.003,length]
assert len(starts)==len(s)+1
table('development/timing.csv',[['id','in_s','out_exclusive_s','frame_in','frame_out_exclusive','speech_in_s','verbatim']]+[[f'N{i+1:02}',u,v,round(u*30),round(v*30),{27:192.063,35:252.174}.get(i,u),t] for i,(u,v,t) in enumerate(zip(starts,starts[1:],s))])
print(len(pauses),len(s),round(length*30))
m['editorial'].update(script=script,narration=clean(script))
write('development/ingest.json',json.dumps(m,ensure_ascii=False,indent=2))
