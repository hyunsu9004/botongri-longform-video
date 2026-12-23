"""Render checkpointed, independently editable shots and assemble each picture."""
import os
import subprocess
import sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import cv2
from PIL import Image
from edit_plan import ROOT, FILES, CALM, FLASH

FFMPEG=ROOT.parent/'bin'/'ffmpeg.exe'
ASSETS=ROOT/'assets'
GRAPHICS=ROOT/'work'/'graphics'
FPS=30
ENC=['-c:v','libx264','-preset','veryfast','-crf','19','-threads','4','-pix_fmt','yuv420p','-movflags','+faststart']

def run(args):
    subprocess.run([str(FFMPEG),'-hide_banner','-loglevel','error','-y',*map(str,args)],check=True,cwd=ROOT)

def map_motion(style,key,duration):
    dest=GRAPHICS/style/f'{key}.mp4'
    if dest.exists() and dest.stat().st_size>10000:return dest
    bg=np.array(Image.open(GRAPHICS/style/f'{key}.png').convert('RGB'))
    paths=np.load(GRAPHICS/style/f'{key}_path.npy')
    color=(255,218,137) if style=='calm' else (45,230,255)
    tmp=dest.with_suffix('.tmp.mp4')
    process=subprocess.Popen([str(FFMPEG),'-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','30','-i','-','-an',*ENC,str(tmp)],stdin=subprocess.PIPE)
    last=None
    for f in range(duration*FPS):
        pct=min(1,(f+1)/(100 if style=='calm' else 60)); pct=pct*pct*(3-2*pct)
        if pct==1 and last is not None:
            process.stdin.write(last);continue
        frame=bg.copy()
        if key=='land':
            loop=np.vstack([paths,paths[0]])
            n=max(2,int(len(loop)*pct)); cv2.polylines(frame,[loop[:n]],False,color,5,cv2.LINE_AA)
        else:
            for start,end in paths:
                point=(start+(end-start)*pct).astype(int)
                cv2.line(frame,tuple(start),tuple(point),color,4,cv2.LINE_AA)
        data=frame.tobytes();process.stdin.write(data)
        if pct==1:last=data
    process.stdin.close()
    if process.wait()!=0:raise RuntimeError('Map rendering failed')
    tmp.replace(dest);print('Map complete',style,key,flush=True)
    return dest

def shot(style,scene,index,entry):
    key,start,duration,speed,overlay=entry
    directory=ROOT/'work'/'shots'/style; directory.mkdir(parents=True,exist_ok=True)
    dest=directory/f'{scene:02d}_{index:02d}.mp4'
    if dest.exists() and dest.stat().st_size>20000:return dest
    tmp=dest.with_suffix('.tmp.mp4')
    n=round(duration*FPS)
    graphic=key in {'land','location','contact'}
    still=key in {'cafe_concept','wedding_concept','contact'}
    if key in {'land','location'}:
        src=map_motion(style,key,duration)
        # map clip already has correct time and format
        import shutil
        shutil.copyfile(src,tmp);tmp.replace(dest);return dest
    if still:
        src=GRAPHICS/style/'contact.png' if key=='contact' else ASSETS/f'{key}.png'
        input_args=['-loop','1','-framerate','30','-i',str(src)]
        if key=='contact':
            filt='scale=1920:1080,setsar=1'
        else:
            zoom="1.015+0.035*on/"+str(n)
            filt=f"scale=2200:1238:force_original_aspect_ratio=increase,crop=2200:1238,zoompan=z='{zoom}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1920x1080:fps=30,setsar=1"
    else:
        src=FILES[key]
        input_args=['-ss',str(start),'-threads','2','-i',str(src)]
        grade='eq=contrast=1.025:saturation=1.04:brightness=0.007' if style=='calm' else 'eq=contrast=1.055:saturation=1.13:brightness=0.012'
        filt=f'setpts=PTS/{speed},fps=30,scale=1920:1080:flags=lanczos,setsar=1,{grade},tpad=stop_mode=clone:stop_duration=1'
    vf=f'[0:v]{filt},format=yuv420p[v]'
    if overlay:
        input_args+=['-loop','1','-framerate','30','-i',str(GRAPHICS/style/f'{overlay}.png')]
        # Quick left reveal. The transparent graphics canvas preserves the view.
        reveal=.65 if style=='calm' else .38
        x=f"-220*max(0,1-t/{reveal})"
        vf+=f";[v][1:v]overlay=x='{x}':y=0:shortest=1,format=yuv420p[out]"
    else:vf+=';[v]null[out]'
    run([*input_args,'-filter_complex_threads','2','-filter_complex',vf,'-map','[out]','-an','-frames:v',n,*ENC,tmp])
    tmp.replace(dest)
    print(style,scene,index,key,duration,flush=True)
    return dest

def picture(style,plan):
    jobs=[(style,i+1,j+1,e) for i,scene in enumerate(plan) for j,e in enumerate(scene)]
    with ThreadPoolExecutor(max_workers=2) as executor:
        paths=list(executor.map(lambda args:shot(*args),jobs))
    listing=ROOT/'work'/f'{style}_concat.txt'
    listing.write_text('\n'.join(f"file '{p.as_posix()}'" for p in paths)+'\n',encoding='utf-8')
    out=ROOT/'work'/f'{style}_picture.mp4'
    run(['-f','concat','-safe','0','-i',listing,'-c:v','copy','-an',out])
    print('Picture complete',out,flush=True)

if __name__=='__main__':
    styles=sys.argv[1:] or ['calm','flash']
    for style in styles:picture(style,CALM if style=='calm' else FLASH)
