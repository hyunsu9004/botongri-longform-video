"""Burn subtitles, mix audio and validate final 1080p H.264 MP4 deliveries."""
import subprocess
import json
from pathlib import Path
import av

ROOT=Path(__file__).resolve().parent
FF=ROOT.parent/'bin'/'ffmpeg.exe'
NAMES={'calm':'보통리_관광농원_7분_차분한버전.mp4','flash':'보통리_관광농원_7분_화려한버전.mp4'}

def render(style,sound=None,caption=None,dest=None):
    picture=ROOT/'work'/f'{style}_picture.mp4'
    if sound is None:sound=ROOT/'audio'/f'{style}_mix.wav'
    if caption is None:caption=f'work/{style}.ass'
    if dest is None:dest=ROOT/'renders'/NAMES[style]
    temp=dest.with_suffix('.tmp.mp4')
    command=[str(FF),'-hide_banner','-loglevel','error','-y','-i',str(picture),'-i',str(sound),'-map','0:v:0','-map','1:a:0','-vf',f'ass={caption}','-c:v','libx264','-preset','veryfast','-crf','19','-threads','6','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000','-t','420','-movflags','+faststart',str(temp)]
    subprocess.run(command,cwd=ROOT,check=True)
    temp.replace(dest)
    with av.open(str(dest)) as c:
        v=c.streams.video[0]; a=c.streams.audio[0]
        duration=c.duration/av.time_base
        info={'file':dest.name,'duration_seconds':duration,'width':v.width,'height':v.height,'video_codec':v.codec_context.name,'fps':float(v.average_rate),'audio_codec':a.codec_context.name,'bytes':dest.stat().st_size}
        assert abs(duration-420)<.06 and v.width==1920 and v.height==1080 and v.codec_context.name=='h264' and a.codec_context.name=='aac',info
    print(info,flush=True)
    return info

if __name__=='__main__':
    result=[render(style) for style in NAMES]
    (ROOT/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
