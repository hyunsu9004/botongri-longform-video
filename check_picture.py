"""Make a small contact sheet for a picture or final MP4."""
from pathlib import Path
from PIL import Image,ImageDraw
import subprocess
import sys
import io

ROOT=Path(__file__).resolve().parent
FF=ROOT.parent/'bin'/'ffmpeg.exe'
src=Path(sys.argv[1]).resolve()
times=[4,31,68,87,121,145,171,201,224,245,270,298,329,354,391,412]
sheet=Image.new('RGB',(4*384,4*242),(20,27,32))
d=ImageDraw.Draw(sheet)
for i,t in enumerate(times):
    data=subprocess.check_output([str(FF),'-hide_banner','-loglevel','error','-ss',str(t),'-i',str(src),'-frames:v','1','-vf','scale=384:216','-f','image2pipe','-vcodec','mjpeg','-'])
    thumb=Image.open(io.BytesIO(data));x=(i%4)*384;y=(i//4)*242
    sheet.paste(thumb,(x,y));d.text((x+6,y+219),f'{t//60:02}:{t%60:02}',fill='white')
dest=ROOT/'work'/f'{src.stem}_check.jpg';sheet.save(dest,quality=93)
print(dest)
