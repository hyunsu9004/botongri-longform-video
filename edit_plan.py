"""Seven-minute edit decisions. Each duration is in seconds."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent
SOURCE = Path.home() / 'Desktop' / '04_영상_이미지_유튜브'
DRONE = SOURCE / '드론 태장주택 보통리'
ACTION = SOURCE / '액션카메라 태장동 주택 보통리'
FILES = {
    'd1': DRONE / '보통리1.MP4', 'd2': DRONE / '보통리2 최상단.MP4',
    'd3': DRONE / '보통리3 저공비행.MP4', 'drive': ACTION / '보통리 가는길1.MP4',
    'g1': ACTION / '가로1 데스크~2층까지.MP4', 'g2': ACTION / '가로2 옥상3층.MP4',
}

# Each shot: asset, source in, output length, speed, graphic key.
CALM = [
 [('d2',245,8,1,'intro'),('d1',16,7,1,'hero'),('d3',30,5,1,'hero'),('d2',71,5,1,'')],
 [('land',0,16,1,''),('d2',154,12,1,'land2'),('d1',70,6,1,'land2'),('d2',170,6,1,'')],
 [('location',0,12,1,''),('drive',35,8,2.4,'drive'),('drive',90,7,2.4,''),('drive',145,5,2.1,''),('drive',280,7,1.4,'drive'),('drive',320,6,1,'')],
 [('d1',29,10,1,'garden'),('d2',202,10,1,'pond'),('d3',51,9,1,'path'),('d2',25,8,0.85,'parking'),('d2',33,6,0.75,'parking2'),('d2',253,7,1,'')],
 [('d3',23,9,1,'building'),('d3',37,7,1,'building2'),('g1',2,9,1,'deck'),('g1',16,10,1,'')],
 [('g1',39,8,1,'floor1'),('g1',53,10,1,'floor1'),('g1',85,10,1,'hall'),('g1',94,10,1,'fold'),('g1',63,7,1,'restroom')],
 [('g1',109,8,1,'stairs'),('g1',119,8,1,'elevator'),('g1',140,8,1,'floor2'),('g1',158,8,1,'floor2'),('g1',177,8,1,'terrace')],
 [('g2',14,8,1,'roof'),('g2',31,10,1,'roof'),('g2',47,10,1,'area'),('g2',61,7,1,'')],
 [('g1',94,8,1,'cafe_before'),('cafe_concept',0,14,1,'cafe'),('g1',18,8,1,'deck'),('d3',57,4,1,'wedding_before'),('wedding_concept',0,15,1,'wedding'),('d1',22,10,1,'permit'),('d2',241,11,1,'permit')],
 [('d2',250,8,1,'price'),('d1',43,10,1,'price'),('contact',0,17,1,'')],
]
FLASH = [
 [('d1',27,5,1,'intro'),('d3',26,5,1.2,'hero'),('d1',18,5,1.35,'hero'),('d2',249,5,1.4,''),('d1',35,5,1,'')],
 [('land',0,16,1,''),('d2',154,8,1.3,'land2'),('d1',68,8,1,'land2'),('d2',170,8,1.25,'')],
 [('location',0,12,1,''),('drive',45,7,3.1,'drive'),('drive',94,7,3.1,''),('drive',142,7,2.1,''),('drive',280,6,1.5,'drive'),('drive',320,6,1,'')],
 [('d3',49,8,1,'garden'),('d2',205,8,1.25,'pond'),('d3',56,7,1,'path'),('d2',24,9,1,'parking'),('d2',33,7,.8,'parking2'),('d1',31,6,1.3,''),('d2',253,5,1.2,'')],
 [('d3',15,7,1.3,'building'),('d3',37,7,1.3,'building2'),('g1',3,7,1.25,'deck'),('g1',15,7,1.3,''),('d1',24,7,1.3,'')],
 [('g1',39,8,1.2,'floor1'),('g1',53,9,1,'floor1'),('g1',85,8,1.1,'hall'),('g1',94,10,1.05,'fold'),('g1',63,10,1,'restroom')],
 [('g1',109,7,1.2,'stairs'),('g1',119,8,1.05,'elevator'),('g1',140,8,1.1,'floor2'),('g1',158,8,1.1,'floor2'),('g1',177,9,1.1,'terrace')],
 [('g2',14,7,1.2,'roof'),('g2',31,9,1.1,'roof'),('g2',47,11,1,'area'),('g2',61,8,1,'')],
 [('g1',94,8,1,'cafe_before'),('cafe_concept',0,14,1,'cafe'),('g1',18,8,1.3,'deck'),('d3',57,4,1,'wedding_before'),('wedding_concept',0,15,1,'wedding'),('d1',22,10,1.15,'permit'),('d2',241,11,1.1,'permit')],
 [('d2',252,8,1.2,'price'),('d1',43,10,1.1,'price'),('contact',0,17,1,'')],
]
EXPECTED=[25,40,45,50,35,45,40,35,70,35]

if __name__=='__main__':
    for name, plan in [('calm',CALM),('flash',FLASH)]:
        assert [sum(s[2] for s in scene) for scene in plan]==EXPECTED
        (ROOT / f'{name}_edit.json').write_text(json.dumps(plan, ensure_ascii=False, indent=2),encoding='utf-8')
    print('420 seconds per version')
