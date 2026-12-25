import sherpa_onnx as s, soundfile as sf, subprocess, sys, json, os, numpy as np
shard,n=int(sys.argv[1]),int(sys.argv[2])
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT=os.path.join(ROOT,'app','audio')+'/'
os.makedirs(OUT,exist_ok=True)
MODELS=os.environ.get('MODELS_DIR',os.path.join(ROOT,'models'))
jobs=json.load(open(os.path.join(ROOT,'tools','jobs.json')))
D=os.path.join(MODELS,'sherpa-onnx-supertonic-3-tts-int8-2026-05-11')+'/'
K=os.path.join(MODELS,'kokoro-int8-multi-lang-v1_1')+'/'
st=ko=None
SID={'es':4,'ja':3,'ko':4}
done=0
for i,(lang,h,t) in enumerate(jobs):
    if i%n!=shard: continue
    f=OUT+h+'.ogg'
    if os.path.exists(f): continue
    word=len(t)<14 and not any(c in t for c in '。.!?！？')
    if lang=='zh':
        if ko is None: ko=s.OfflineTts(s.OfflineTtsConfig(model=s.OfflineTtsModelConfig(kokoro=s.OfflineTtsKokoroModelConfig(model=K+'model.int8.onnx',voices=K+'voices.bin',tokens=K+'tokens.txt',lexicon=K+'lexicon-us-en.txt,'+K+'lexicon-zh.txt',data_dir='',dict_dir=''),num_threads=1)))
        a=ko.generate(t,sid=48,speed=0.8 if word else 0.85)
    else:
        if st is None: st=s.OfflineTts(s.OfflineTtsConfig(model=s.OfflineTtsModelConfig(supertonic=s.OfflineTtsSupertonicModelConfig(D+'duration_predictor.int8.onnx',D+'text_encoder.int8.onnx',D+'vector_estimator.int8.onnx',D+'vocoder.int8.onnx',D+'tts.json',D+'unicode_indexer.bin',D+'voice.bin'),num_threads=1)))
        g=s.GenerationConfig();g.sid=SID[lang];g.speed=0.85 if word else 0.9;g.num_steps=5 if word else 8;g.extra={'lang':lang}
        a=st.generate(t,g)
    x=np.array(a.samples,dtype=np.float32);sr=a.sample_rate
    nz=np.where(np.abs(x)>0.01)[0]
    if len(nz): x=x[max(0,nz[0]-int(.05*sr)):nz[-1]+int(.12*sr)]
    x=x/max(1e-6,np.abs(x).max())*0.89
    tmp=f'/tmp/sl{shard}.wav';sf.write(tmp,x,sr)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',tmp,'-ac','1','-c:a','libopus','-b:a','16k','-application','voip',f])
    done+=1
    if done%100==0:print(shard,done,flush=True)
print('shard',shard,'finished',done)
