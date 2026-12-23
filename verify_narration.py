"""Local speech-recognition check of a newly synthesized narration."""
import json
import re
import time
import sys
from pathlib import Path
from difflib import SequenceMatcher
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly
import torch
import whisper

ROOT=Path(__file__).resolve().parent
torch.set_num_threads(4)
MODEL=Path.home()/'.cache'/'whisper'/'small.pt'
model=whisper.load_model(str(MODEL),device='cpu')
plan=json.loads((ROOT/'narration_plan.json').read_text(encoding='utf-8'))
expected=[c for s in plan for c in s['chunks']]
audio_dir=ROOT/'audio'
prefix='voice'
if '--contract' in sys.argv:
    audio_dir=audio_dir/'contract_voice'
    prefix='contract_voice'
dest=ROOT/'work'/f'{prefix}_verification.json'
if '--only' in sys.argv:
    names=set(sys.argv[sys.argv.index('--only')+1:])
    expected=[c for c in expected if c['file'] in names]
    dest=ROOT/'work'/f'{prefix}_retry_verification.json'
checked={}

def clean(text):return re.sub(r'[^가-힣0-9]','',text)

while len(checked)<len(expected):
    did_work=False
    for clip in expected:
        name=clip['file'];path=audio_dir/name
        if name in checked or not path.exists():continue
        wav,sr=sf.read(path,dtype='float32');sample=resample_poly(wav,16000, sr)
        model_output=model.transcribe(sample,language='ko',fp16=False,temperature=0.0,condition_on_previous_text=False)
        detected=model_output['text'].strip()
        score=round(SequenceMatcher(None,clean(clip['text']),clean(detected)).ratio(),3)
        checked[name]={'expected':clip['text'],'recognized':detected,'match':score,'seconds':round(len(wav)/sr,2)}
        dest.write_text(json.dumps(checked,ensure_ascii=False,indent=2),encoding='utf-8')
        print(name,'score',score,detected,flush=True);did_work=True
    if not did_work:time.sleep(8)
