"""Re-create the original 17:37 voice-test profile for the flashy edit."""
import argparse
import json
import os
from pathlib import Path
import numpy as np
import soundfile as sf
import torch

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'audio'/'contract_voice'
OUT.mkdir(parents=True,exist_ok=True)
os.environ['HF_HUB_OFFLINE']='1'
os.environ['TRANSFORMERS_OFFLINE']='1'
os.environ['NUMBA_CACHE_DIR']=r'C:\Temp\TubeInsight\numba'
os.environ['TEMP']=r'C:\Temp\TubeInsight'
os.environ['TMP']=r'C:\Temp\TubeInsight'

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--only',nargs='+')
    parser.add_argument('--seed-offset',type=int,default=0)
    args=parser.parse_args()
    print('Loading the original voice profile',flush=True)
    from qwen_tts import Qwen3TTSModel
    voices=Path.home()/'Desktop'/'TubeInsight'/'data'/'voices'
    profile=json.loads((voices/'profiles.json').read_text(encoding='utf-8-sig'))['my_voice_contract']
    reference=voices/profile['clean_audio_file']
    snapshot=next((Path.home()/'.cache'/'huggingface'/'hub'/'models--Qwen--Qwen3-TTS-12Hz-0.6B-Base'/'snapshots').iterdir())
    model=Qwen3TTSModel.from_pretrained(str(snapshot),device_map='cuda' if torch.cuda.is_available() else 'cpu',dtype=torch.float32,local_files_only=True)
    # The 17:37 sample used this exact profile and the model defaults.
    prompt=model.create_voice_clone_prompt(ref_audio=str(reference),ref_text=profile['ref_text'],x_vector_only_mode=False)
    plan=json.loads((ROOT/'narration_plan.json').read_text(encoding='utf-8'))
    print('Original profile ready',flush=True)
    for scene in plan:
        for clip in scene['chunks']:
            name=clip['file'];path=OUT/name
            if args.only and name not in args.only:continue
            if not args.only and path.exists() and sf.info(path).duration>1:continue
            text=clip['text'].replace('뉴믿음공인중개사','뉴믿음 공인중개사').replace('제이종','제 이 종').replace('폴딩도어','폴딩 도어')
            text=text.replace('구천이백칠십육','구천 이백 칠십육')
            if args.only and name=='s01_01.wav':
                text='안녕하세요. 뉴 믿음 공인중개사 사무소입니다. 오늘은 원주시 지정면 보통리의 관광농원 임대 매물을 소개합니다.'
            if args.only and name=='s03_01.wav':
                text='주변에는 서원주 역과 만종 역, 원주 기업도시, 간현 관광지가 있습니다.'
            print('Synthesizing',name,flush=True)
            for n in range(4):
                seed=193+scene['id']*11+int(Path(name).stem[-2:])+n*107+args.seed_offset
                torch.manual_seed(seed)
                if torch.cuda.is_available():torch.cuda.manual_seed_all(seed)
                wavs,sr=model.generate_voice_clone(text=text,language='Korean',voice_clone_prompt=prompt,max_new_tokens=max(256,min(2048,len(text)*4)))
                wav=np.asarray(wavs[0],dtype=np.float32)
                unit=sr//20
                frames=np.pad(wav,(0,-len(wav)%unit)).reshape(-1,unit)
                rms=np.sqrt(np.mean(frames**2,axis=1));active=np.mean(rms>max(.006,np.max(rms)*.045))
                if np.all(np.isfinite(wav)) and len(wav)>sr and active>.27:
                    break
                print('Retrying low activity',name,round(float(active),2),flush=True)
            else:raise RuntimeError(f'Voice generation failed: {name}')
            temp=path.with_suffix('.tmp.wav');sf.write(temp,wav,sr);temp.replace(path)
            print('Saved',name,round(len(wav)/sr,2),flush=True)
            if torch.cuda.is_available():torch.cuda.empty_cache()

if __name__=='__main__':main()
