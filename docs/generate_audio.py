import numpy as np, wave
from scipy.signal import butter,sosfilt
rng=np.random.default_rng(88)
s=22050
def reset(d):
 global a,t
 t=np.arange(round(d*s))/s;a=t*0
def note(start,midi,d=1,vol=.3,kind=0):
 u=np.arange(int(d*s))/s;w=u*440*2*np.pi*2**((midi-69)/12)
 z=(np.sin(w)+.25*np.sin(w*2.003)+.12*np.sin(w*(3 if not kind else 4.19)))*np.exp(-u*6/d)*np.minimum(1,u*160)*np.minimum(1,(d-u)*70)
 np.add.at(a,(np.arange(len(u))+round(start*s))%len(a),z*vol)
def save(n,peak):
 with wave.open('assets/'+str(n)+'.wav','wb') as f:
  f.setparams((1,2,s,0,'NONE','NONE'));f.writeframes((a/np.max(abs(a))*peak*32767).astype('<i2').tobytes())
reset(16)
for j,(root,third,fifth) in enumerate([(48,64,67),(45,60,64),(41,57,60),(43,59,62),(48,64,67),(45,60,64),(41,57,60),(43,59,62)]):
 for i,m in enumerate([root,third,fifth,third]):note(j*2+i*.5,m,2.1,.19 if i else .24)
for i,m in enumerate([76,79,81,79,76,72,0,74,77,76,72,69,71,74,79,0,84,83,79,76,81,79,76,72,74,77,76,72,71,67,0,0]):
 if m:note(i*.5,m,1.52,.17,1)
save(79,.45)
for n,d,notes in [(80,2,[88,95]),(83,1,[84,91]),(84,4,[60,67,72,76,79,84]),(85,3,[72,76,79])]:
 reset(d)
 for j,m in enumerate(notes):
  b=j*{80:.085,83:.092,84:.28,85:.63}[n];note(b,m,min(2.4,d-b-.01),.36,1)
 save(n,.48)
for n,d in [(81,6),(82,1.2)]:
 reset(d)
 noise=rng.normal(size=t.size)
 a=sosfilt(butter(2,250 if n==81 else 1800,fs=s,output='sos'),noise)*.13
 if n==81:
  for start in rng.uniform(.05,5.8,42):
   u=np.maximum(t-start,0);a+=noise*(t>start)*rng.uniform(.05,.38)*np.exp(-u*rng.uniform(90,410))
 else:
  a=(a+.13*np.diff(noise,prepend=0))*sum(np.exp(-((t-x)/w)**2) for x,w in [(.19,.06),(.43,.12),(.78,.07)])
 a*=np.clip(np.minimum(t,d-t)*35,0,1)
 save(n,.29)
