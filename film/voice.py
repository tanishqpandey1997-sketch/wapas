"""The voiceover: Kokoro (open model, Apache 2.0), same voice as the Slipkey and Likeness films.
uv run --with kokoro-onnx --with scipy voice.py vo [voice]"""
import os,sys,json,numpy as np
from kokoro_onnx import Kokoro
from scipy.io import wavfile
from scipy.signal import resample_poly
# start, latest end, speed, words
LINES=[(.6,2.95,.88,'Every shelf has a clock on it.'),(4.6,6.7,.92,'Miss it, and the money goes too.'),
(7.1,9.5,.92,'Wapas shows what can still come back.'),(10.95,12.75,.92,'It works out what will sell,'),(12.95,14.7,.9,'and what should go back.'),
(15.6,17.7,.92,'One tap makes the return slip.'),(18.35,21.45,.92,'Send it to your supplier, and see the money come back.'),
(22.15,23.75,.92,'Order before it runs out.'),(24.2,25.9,.9,'In English, or in Hindi.'),
(27.1,28.0,.86,'Wapas.'),(28.05,30.0,.9,"Don't let it expire. Send it back.")]
if __name__=='__main__':
    d=sys.argv[1];v=sys.argv[2] if len(sys.argv)>2 else 'af_heart';os.makedirs(d,exist_ok=True);c=os.path.expanduser('~/.cache/kokoro/');k=Kokoro(c+'kokoro-v1.0.onnx',c+'voices-v1.0.bin');meta=[]
    for i,(t,end,sp,s) in enumerate(LINES):
        ph=k.tokenizer.phonemize(s.replace('Wapas','Zed'),'en-us');z=k.tokenizer.phonemize('Zed','en-us').strip(' .')
        if 'Wapas' in s:
            assert z in ph,(z,ph);ph=ph.replace(z,'vˈɑːpəs')   # Hindi word: vaa-pas
        x,sr=k.create(ph,voice=v,speed=sp,lang='en-us',is_phonemes=True);on=np.where(np.abs(x)>.012)[0];x=x[max(0,on[0]-int(.02*sr)):on[-1]+int(.12*sr)];x[-int(.05*sr):]*=np.linspace(1,0,int(.05*sr))
        wavfile.write(f'{d}/{i}.wav',48000,(np.clip(resample_poly(x,2,1),-1,1)*32767).astype(np.int16));n=len(x)/sr;meta.append({'t':t,'dur':n,'text':s});print(f'{t:6.2f} to {t+n:6.2f} (room until {end}) {"OK  " if t+n<=end else "LONG"} {s}  [{ph}]')
    json.dump(meta,open(f'{d}/lines.json','w'))
