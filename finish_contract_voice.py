"""Mix the requested original voice into the existing flashy picture edit."""
import json
from pathlib import Path
import numpy as np
import soundfile as sf
from audio_finish import narration, captions, music, SR
from finalize import render

ROOT=Path(__file__).resolve().parent
AUDIO=ROOT/'audio'/'contract_voice'
CAPTION=ROOT/'captions'/'flash_contract_voice.ass'
TIMING=ROOT/'narration_timing_contract_voice.json'
OUT=ROOT/'renders'/'보통리_관광농원_7분_화려한버전_초기테스트목소리.mp4'

def main():
    # The original test already sounded the way the owner wanted. Keep that
    # timbre and use modest low-cut and level matching only.
    voice,events=narration(AUDIO,TIMING,'highpass=f=68:p=2,loudnorm=I=-23:TP=-4:LRA=8,aresample=24000')
    captions('flash',events,CAPTION)
    bg=music('flash')
    env=np.convolve((np.abs(voice)>.008).astype(np.float32),np.ones(240)/240,mode='same')
    bg*=1-(.35*np.minimum(1,env*2))[:,None]
    mix=bg+voice[:,None]*.94
    mix*=min(1,.89/max(.01,np.max(np.abs(mix))))
    sound=AUDIO/'flash_mix.wav';sf.write(sound,mix,SR)
    print('Original voice mix saved',flush=True)
    info=render('flash',sound,'captions/flash_contract_voice.ass',OUT)
    info['peak_dbfs']=round(float(20*np.log10(np.max(np.abs(mix)))),2)
    (ROOT/'verification_contract_voice.json').write_text(json.dumps(info,ensure_ascii=False,indent=2),encoding='utf-8')

if __name__=='__main__':main()
