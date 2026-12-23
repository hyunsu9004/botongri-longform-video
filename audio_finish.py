"""Place the B narration in its approved chapters, create captions and original BGM."""
import json
import math
import re
import subprocess
from pathlib import Path
import numpy as np
import soundfile as sf

ROOT=Path(__file__).resolve().parent
FFMPEG=ROOT.parent/'bin'/'ffmpeg.exe'
SR=24000
LENGTH=420
AUDIO=ROOT/'audio'
ANCHORS=[[.5,12.4],[.5,18],[.4,12.5,36],[.5,27],[.5,20],[.5,27],[.5,19],[.6,13],[.4,21,30,47.5,53],[.4,18.3]]

def ff(args):
    subprocess.run([str(FFMPEG),'-hide_banner','-loglevel','error','-y',*map(str,args)],check=True,cwd=ROOT)

def trim(x):
    size=SR//50
    rms=np.sqrt(np.mean(np.pad(x,(0,-len(x)%size)).reshape(-1,size)**2,axis=1))
    active=np.flatnonzero(rms>max(.003, np.max(rms)*.04))
    if not len(active):raise RuntimeError('Silent narration')
    return x[max(0,(active[0]-6)*size):min(len(x),(active[-1]+9)*size)]

def tempo(x,rate,audio_dir=AUDIO):
    if rate<1.004:return x
    inp=audio_dir/'tempo_in.wav';out=audio_dir/'tempo_out.wav';sf.write(inp,x,SR)
    factors=[]
    while rate>2:factors.append('atempo=2');rate/=2
    factors.append(f'atempo={rate:.5f}')
    ff(['-i',inp,'-af',','.join(factors),'-ar',SR,'-ac',1,out]);return sf.read(out,dtype='float32')[0]

def ass_time(sec):
    cs=round(sec*100);return f'{cs//360000}:{(cs//6000)%60:02}:{(cs//100)%60:02}.{cs%100:02}'

def subtitle_text(text):
    pairs=[('구천이백칠십육 평','9,276평'),('삼만 육백육십오 제곱미터','30,665㎡'),('열네 필지','14필지'),('사십이 개','42개'),('이천이십삼년 구월 십팔일','2023년 9월 18일'),('제이종','제2종'),('이백오십육 점 오 제곱미터','256.5㎡'),('칠십칠 점 육 평','77.6평'),('백삼십사 점 일 제곱미터','134.1㎡'),('사십 점 육 평','40.6평'),('삼백구십 점 육 제곱미터','390.6㎡'),('백십팔 평','118평'),('팔천만 원','8,000만 원'),('육백만 원','600만 원'),('일 층','1층'),('이 층','2층'),('세 대','3대'),('한 대','1대')]
    for old,new in pairs:text=text.replace(old,new)
    return text

def caption_pieces(text):
    pieces=[]
    for sentence in re.split(r'(?<=[.!?])\s+',subtitle_text(text)):
        if len(sentence)<=35:pieces.append(sentence);continue
        words=sentence.split()
        # Split long sentences into evenly sized caption events, then balance
        # each event across two lines. Avoid an isolated sentence ending.
        count=max(1,math.ceil(len(sentence)/67))
        groups=[]
        for remaining in range(count,1,-1):
            target=len(' '.join(words))/remaining
            cut=min(range(1,len(words)),key=lambda i:abs(len(' '.join(words[:i]))-target))
            groups.append(words[:cut]);words=words[cut:]
        groups.append(words)
        for group in groups:
            line=' '.join(group)
            if len(line)<=35 or len(group)==1:pieces.append(line);continue
            cut=min(range(1,len(group)),key=lambda i:abs(len(' '.join(group[:i]))-len(' '.join(group[i:]))))
            pieces.append(' '.join(group[:cut])+r'\N'+' '.join(group[cut:]))
    return pieces

def narration(audio_dir=AUDIO,timing_path=None,filters=None):
    plan=json.loads((ROOT/'narration_plan.json').read_text(encoding='utf-8'))
    if timing_path is None:timing_path=ROOT/'work'/'narration_timing.json'
    if filters is None:
        filters='highpass=f=82:p=2,equalizer=f=280:t=q:w=1.0:g=-1.4,equalizer=f=920:t=q:w=1.0:g=-2.8,equalizer=f=2250:t=q:w=1.15:g=-1.5,deesser=i=0.22:m=0.4:f=0.5,loudnorm=I=-23:TP=-4:LRA=8,aresample=24000'
    track=np.zeros(SR*LENGTH,np.float32);events=[];timing=[]
    for scene,offsets in zip(plan,ANCHORS):
        for i,(clip,offset) in enumerate(zip(scene['chunks'],offsets)):
            raw=audio_dir/clip['file']; polished=audio_dir/f'clean_{clip["file"]}'
            if not raw.exists():raise FileNotFoundError(raw)
            if not polished.exists():
                ff(['-i',raw,'-af',filters,'-ar',SR,'-ac',1,polished])
            data,sr=sf.read(polished,dtype='float32');assert sr==SR
            data=trim(data); start=scene['start']+offset
            next_at=scene['start']+offsets[i+1] if i+1<len(offsets) else scene['end']
            max_seconds=next_at-start-.18
            original=len(data)/SR; rate=max(1.,original/max_seconds)
            data=tempo(data,rate,audio_dir);data=data[:int(max_seconds*SR)]
            ramp=min(len(data)//2,SR//25);data[:ramp]*=np.linspace(0,1,ramp);data[-ramp:]*=np.linspace(1,0,ramp)
            first=round(start*SR);track[first:first+len(data)]=data
            dur=len(data)/SR;pieces=caption_pieces(clip['text']);total=sum(len(p) for p in pieces);at=start
            for j,p in enumerate(pieces):
                end=start+dur if j==len(pieces)-1 else at+dur*len(p)/total
                events.append((at,end,p));at=end
            timing.append({'file':clip['file'],'start':start,'duration':dur,'original':original,'tempo':rate})
            print(clip['file'],round(dur,2),'tempo',round(rate,2),flush=True)
    sf.write(audio_dir/'narration_final.wav',track,SR)
    timing_path.write_text(json.dumps(timing,indent=2),encoding='utf-8')
    return track,events

def music(style):
    size=SR*LENGTH;out=np.zeros((size,2),np.float32)
    chords=[(48,55,60,64),(45,52,57,60),(41,48,53,57),(43,50,55,59),(48,55,60,67),(45,52,57,64),(41,48,53,60),(43,50,55,62)]
    step=8 if style=='calm' else 6
    def note(start,duration,midi,amp,kind,pan=0):
        i=int(start*SR);n=min(int(duration*SR),size-i)
        if n<=1:return
        t=np.arange(n,dtype=np.float32)/SR;f=440*2**((midi-69)/12)
        if kind=='piano':
            e=(1-np.exp(-t*80))*np.exp(-t*1.45);a=np.sin(2*np.pi*f*t)+.27*np.sin(4*np.pi*f*t)+.10*np.sin(6*np.pi*f*t)
        else:
            e=np.sin(np.pi*np.minimum(t/duration,1))**.85;a=np.sin(2*np.pi*f*t)+.2*np.sin(2*np.pi*f*1.002*t)+.16*np.sin(4*np.pi*f*t)
        sig=amp*e*a;out[i:i+n,0]+=sig*(1-pan*.35);out[i:i+n,1]+=sig*(1+pan*.35)
    for i,start in enumerate(range(0,LENGTH,step)):
        chord=chords[i%len(chords)]
        for j,m in enumerate(chord):note(start,step+1,m,.014,'pad',(-1)**j*.6)
        for j,d in enumerate([.1,step/4,step/2,step*.75]):
            note(start+d,min(3.4,step-d+1),chord[1+j%3]+12,.025 if style=='calm' else .033,'piano',(-1)**j*.6)
        if style=='flash':
            for d in [0,step/2]:note(start+d,1.5,chord[0]-12,.022,'piano')
    target=.022 if style=='calm' else .026
    out*=target/max(np.sqrt(np.mean(out**2)),1e-6)
    out[:SR*2]*=np.linspace(0,1,SR*2)[:,None];out[-SR*3:]*=np.linspace(1,0,SR*3)[:,None]
    return out

def captions(style,events,path=None):
    # Solid, unobtrusive caption box for legibility on all material.
    color='&H00FFFFFF' if style=='flash' else '&H00F8F4E9'
    header=f'''[Script Info]\nScriptType: v4.00+\nPlayResX: 1920\nPlayResY: 1080\nWrapStyle: 2\nScaledBorderAndShadow: yes\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\nStyle: Default,Malgun Gothic,45,{color},&H00FFFFFF,&H88101D23,&H88101D23,-1,0,0,0,100,100,0,0,3,14,0,2,100,100,74,1\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n'''
    lines=[f'Dialogue: 0,{ass_time(a)},{ass_time(b)},Default,,0,0,0,,{p}' for a,b,p in events]
    if style=='flash':
        # A crisp cyan/amber diagonal sweep marks chapter transitions; it never
        # covers the complete picture and avoids competing with narration text.
        for mark in [25,65,110,160,195,240,280,315,385]:
            sweep=r'{\an7\move(-420,0,1960,0,0,370)\bord0\shad0\1c&HFBDE31&\1a&H58&\p1}m 0 0 l 150 0 430 1080 280 1080'
            lines.append(f'Dialogue: 1,{ass_time(mark)},{ass_time(mark+.39)},Default,,0,0,0,,{sweep}')
    if path is None:path=ROOT/'work'/f'{style}.ass'
    path.write_text(header+'\n'.join(lines),encoding='utf-8-sig')

def main():
    voice,events=narration()
    for style in ['calm','flash']:
        captions(style,events);bg=music(style)
        env=np.convolve((np.abs(voice)>.008).astype(np.float32),np.ones(240)/240,mode='same')
        bg*=1-(.35*np.minimum(1,env*2))[:,None]
        mix=bg+voice[:,None]*.94
        peak=np.max(np.abs(mix));mix*=min(1,.89/max(.01,peak))
        sf.write(AUDIO/f'{style}_mix.wav',mix,SR)
        print('Audio mix complete:',style,flush=True)

if __name__=='__main__':main()
