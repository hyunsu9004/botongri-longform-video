"""Artwork for the two visual treatments, with maps based on supplied images."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
import cv2
import numpy as np
import qrcode

ROOT=Path(__file__).resolve().parent
ASSETS=ROOT/'assets'
OUT=ROOT/'work'/'graphics'
OUT.mkdir(parents=True,exist_ok=True)
W,H=1920,1080
FONT=ROOT.parent/'film'/'assets'/'fonts'/'kr.ttf'

def font(size, weight=500):
    f=ImageFont.truetype(str(FONT),size)
    try: f.set_variation_by_axes([weight])
    except OSError: pass
    return f

def label(d,xy,text,size,fill,weight=500,anchor=None):
    d.text(xy,text,font=font(size,weight),fill=fill,anchor=anchor,stroke_width=0)

THEMES={
 'calm': dict(bg='#132f2e', panel=(17,44,43,233), gold='#ddc28b', white='#f8f4e9', sub='#dae5dd',blue='#23568a'),
 'flash': dict(bg='#07182b',panel=(5,23,45,235),gold='#31ddfb',white='#ffffff',sub='#a4cde7',blue='#164f9c'),
}
INFO={
 'intro':('원주 지정면 보통리','관광농원 임대','14필지 · 약 9,276평'),
 'hero':('자연과 건물이 어우러진 공간','정원 · 연못 · 전망','원주시 지정면 보통리'),
 'land2':('토지 전체 면적','30,665㎡  |  약 9,276평','대표지번 보통리 339번지 외 13필지'),
 'drive':('입지와 접근성','실제 차량 진입 영상','서원주역 · 만종역 · 원주기업도시 인근'),
 'garden':('야외 공간','여유로운 정원','잔디와 산책 공간'),
 'pond':('야외 공간','정원 속 연못','실제 현장 촬영'),
 'path':('야외 공간','산책로와 잔디 공간','실내외를 연결하는 동선'),
 'parking':('별도 야외주차장','현장 영상상 약 42면','임차인 자유 이용 가능'),
 'parking2':('주차 안내','대장상 3대','별도 주차장 현장 구획과 구분'),
 'building':('건물 개요','철근콘크리트 · 지상 2층','사용승인 2023.09.18 · 주출입구 남향'),
 'building2':('건축물대장상 용도','제2종 근린생활시설','일반음식점'),
 'deck':('외부 데크','넓은 목재 데크','정원으로 이어지는 공간'),
 'floor1':('01  /  1층','256.5㎡  |  약 77.6평','공실 · 즉시 입주 가능'),
 'hall':('1층 내부','넓은 홀과 자연광','실제 현장 촬영'),
 'fold':('1층 폴딩도어','실내와 데크를 연결','실제 현장 촬영'),
 'restroom':('편의시설','남녀 구분 화장실','1층 및 2층 각각 설치'),
 'stairs':('층별 이동 동선','계단과 승강기','지상 2층 + 옥탑'),
 'elevator':('편의시설','승용 승강기 1대',''),
 'floor2':('02  /  2층','134.1㎡  |  약 40.6평','정원 전망'),
 'terrace':('2층 외부','테라스와 전망',''),
 'roof':('03  /  옥상','정원과 산세 전망','옥탑 24.66㎡ 별도 기재'),
 'area':('건축물 전체','연면적 390.6㎡','약 118.2평 · 옥탑 별도'),
 'cafe_before':('공간 활용 제안 01','현재 1층 내부','실제 현장 촬영'),
 'cafe':('공간 활용 제안 01','대형 베이커리 카페','AI 가상 연출 · 운영 예시'),
 'wedding_before':('공간 활용 제안 02','현재 잔디 공간','실제 현장 촬영'),
 'wedding':('공간 활용 제안 02','야외 스몰웨딩','AI 가상 연출 · 운영 예시'),
 'permit':('공간 활용 제안','관광농원 인허가 유지 안내','개별 영업 · 행사 인허가 별도 확인'),
}

def overlay(style,key):
    t=THEMES[style]; im=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(im)
    if key=='price':
        d.rounded_rectangle((75,72,1005,740),radius=28,fill=t['panel'])
        d.rectangle((76,96,88,718),fill=t['gold'])
        label(d,(124,124),'임대 조건',48,t['gold'],700)
        label(d,(124,220),'보증금',33,t['sub']);label(d,(124,260),'8,000만 원',82,t['white'],800)
        label(d,(124,395),'월 임대료',33,t['sub']);label(d,(124,435),'600만 원',82,t['white'],800)
        label(d,(530,463),'부가세 별도',30,t['sub'])
        d.line((124,555,955,555),fill=t['gold'],width=2)
        label(d,(124,584),'관리비 없음 · 즉시 입주 가능',37,t['white'],600)
        label(d,(124,644),'매매 별도 문의',35,t['sub'])
        return im
    if not key:return im
    small,title,sub=INFO[key]
    # The card stays in the top-left, preserving the lower caption band and the view.
    width=875 if key in {'intro','hero','land2','building','building2','permit'} else 765
    x,y=76,72
    height=245 if key=='intro' else 204
    if style=='calm':
        d.rounded_rectangle((x,y,x+width,y+height),radius=15,fill=t['panel'])
        d.rectangle((x,y,x+5,y+height),fill=t['gold'])
    else:
        d.polygon([(x,y),(x+width-35,y),(x+width,y+35),(x+width,y+height),(x,y+height)],fill=t['panel'])
        d.rectangle((x,y,x+width-36,y+6),fill=t['gold'])
        d.polygon([(x+width-40,y),(x+width,y+40),(x+width,y)],fill='#f59a3e')
    label(d,(x+30,y+19),small,29,t['gold'],650)
    label(d,(x+30,y+65),title,55 if key=='intro' else 43,t['white'],750)
    if sub:label(d,(x+30,y+height-57),sub,29,t['sub'],500)
    if key in {'cafe','wedding'}:
        d.rounded_rectangle((1260,75,1840,148),radius=14,fill=(17,22,30,242))
        label(d,(1550,109),'AI 가상 연출 · 운영 예시',34,'#ffffff',700,'mm')
    return im

def cover(image,size):
    return ImageOps.fit(image.convert('RGB'),size,Image.Resampling.LANCZOS)

def base(style):
    t=THEMES[style]; im=Image.new('RGB',(W,H),t['bg']);d=ImageDraw.Draw(im)
    if style=='flash':
        for k in range(-600,2600,155):d.line((k,0,k+900,H),fill='#0b2940',width=2)
        d.polygon([(1460,0),(1920,0),(1920,270)],fill='#12325a')
        d.rectangle((0,0,1920,8),fill=t['gold'])
    return im

def map_frame(style,key):
    t=THEMES[style]; im=base(style);d=ImageDraw.Draw(im)
    label(d,(80,52),'원주 지정면 보통리  /  '+('토지 현황' if key=='land' else '입지 분석'),30,t['gold'],650)
    d.line((80,105,1840,105),fill=t['gold'],width=2)
    if key=='land':
        src=np.array(Image.open(ASSETS/'cadastral14.png').convert('RGB'))
        crop=src[218:845,510:1030].copy()
        hsv=cv2.cvtColor(crop,cv2.COLOR_RGB2HSV)
        mask=cv2.inRange(hsv,np.array([75,36,60]),np.array([122,255,255]))
        mask=cv2.morphologyEx(mask,cv2.MORPH_CLOSE,np.ones((11,11),np.uint8))
        cnt=max(cv2.findContours(mask,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)[0],key=cv2.contourArea)
        # Source crop retains the exact parcel geometry and all internal lines.
        # Keep its cartographic labels small rather than inventing an aerial overlay.
        polygon=np.zeros(mask.shape,np.uint8);cv2.drawContours(polygon,[cnt],-1,255,cv2.FILLED)
        c=np.array([22,116,122] if style=='calm' else [14,103,169],np.uint8)
        crop[polygon>0]=(crop[polygon>0].astype(float)*.65+c*.35).astype(np.uint8)
        # Fit without distortion.
        mapimg=Image.fromarray(crop).resize((657,792),Image.Resampling.LANCZOS)
        im.paste(mapimg,(80,145)); d=ImageDraw.Draw(im)
        path=(cnt.reshape(-1,2)*np.array([657/crop.shape[1],792/crop.shape[0]])+np.array([80,145])).astype(int)
        np.save(OUT/style/'land_path.npy',path)
        label(d,(860,153),'14필지',72,t['white'],800)
        label(d,(860,272),'30,665㎡',106,t['gold'],850)
        label(d,(865,411),'약 9,276평',58,t['white'],700)
        d.line((865,503,1815,503),fill=t['gold'],width=2)
        label(d,(865,535),'보통리 339번지 외 13필지',36,t['white'],600)
        label(d,(865,615),'유원지 · 임야 · 과수원 · 전 · 답',34,t['sub'])
        label(d,(865,683),'건물 · 정원 · 연못 · 산책로',34,t['sub'])
        label(d,(865,824),'지적도 자료 기준 개략 경계',30,t['gold'],600)
        label(d,(865,871),'실제 경계는 지적측량 등으로 확인',25,t['sub'])
    else:
        box=(200,120,2230,1820); m=Image.open(ASSETS/'location_map.png').convert('RGB').crop(box)
        mw,mh=1130,790;m=m.resize((mw,mh),Image.Resampling.LANCZOS)
        m=Image.blend(m,Image.new('RGB',m.size,(6,19,32)),.28)
        im.paste(m,(80,145));d=ImageDraw.Draw(im)
        pts={'매물':(1215,1120),'서원주역':(600,1054),'만종역':(1882,901),'원주기업도시':(1240,275),'간현관광지':(454,581)}
        def pos(p):return (80+int((p[0]-box[0])*mw/(box[2]-box[0])),145+int((p[1]-box[1])*mh/(box[3]-box[1])))
        center=pos(pts['매물'])
        for name,p in pts.items():
            if name=='매물':continue
            px,py=pos(p)
            d.ellipse((px-9,py-9,px+9,py+9),fill=t['gold'],outline='white',width=2)
            tw=int(d.textlength(name,font=font(27,700))); d.rounded_rectangle((px-tw//2-15,py-57,px+tw//2+15,py-16),radius=10,fill=t['bg'])
            label(d,(px,py-37),name,27,t['white'],700,'mm')
        px,py=center; d.ellipse((px-21,py-21,px+21,py+21),fill='#ff9a30',outline='white',width=4)
        label(d,(px,py+28),'매물 위치',29,'#ffffff',800,'mt')
        label(d,(1270,163),'주변 주요 입지',46,t['white'],800)
        for i,txt in enumerate(['서원주역','만종역','원주기업도시','간현관광지']):
            y=290+i*116;d.ellipse((1273,y+15,1290,y+32),fill=t['gold']);label(d,(1310,y),txt,39,t['white'],650)
        label(d,(1270,806),'지도상 위치 관계',30,t['gold'],600)
        label(d,(1270,858),'실제 이동 시간은 현장 확인',25,t['sub'])
        label(d,(1270,906),'지도 출처  카카오맵',22,t['sub'])
        np.save(OUT/style/'location_path.npy',np.array([[center,pos(p)] for n,p in pts.items() if n!='매물']))
    return im

def contact(style):
    t=THEMES[style]; im=Image.new('RGB',(W,H),t['blue']); d=ImageDraw.Draw(im)
    d.rectangle((0,0,1920,10),fill='#f59731')
    if style=='flash':
        d.polygon([(1340,0),(1920,0),(1920,1080),(1030,1080)],fill='#0d3369')
        d.polygon([(1740,0),(1920,0),(1920,185)],fill='#ef932e')
        d.line((1330,0,1020,1080),fill='#31ddfb',width=6)
    label(d,(100,65),'상가 · 건물 · 토지 전문',36,'#fbd3a2',700)
    label(d,(95,125),'뉴믿음공인중개사 사무소',70,'white',800)
    label(d,(100,238),'공인중개사 김현수 소장',41,'#d8eaff',600)
    d.line((100,315,1820,315),fill='#accce6',width=2)
    label(d,(100,365),'상담 문의',33,'#fbd3a2',600)
    label(d,(95,415),'010-8547-9004',89,'white',800)
    label(d,(100,548),'033-745-2911',47,'white',650)
    label(d,(100,635),'원주시 금불2길 15',34,'white')
    label(d,(100,691),'등록번호 제42130-2016-00141호',32,'#e0ebf6')
    label(d,(100,754),'blog.naver.com/vsdnkim',31,'#e0ebf6')
    qr=qrcode.make('https://blog.naver.com/vsdnkim').convert('RGB').resize((340,340),Image.Resampling.NEAREST)
    im.paste(qr,(1430,360));d=ImageDraw.Draw(im);label(d,(1600,740),'네이버 블로그',33,'white',650,'mm')
    return im

if __name__=='__main__':
    for style in THEMES:
        dest=OUT/style;dest.mkdir(exist_ok=True)
        for key in [*INFO,'price']:
            overlay(style,key).save(dest/f'{key}.png')
        for key in ['land','location']:
            map_frame(style,key).save(dest/f'{key}.png')
        contact(style).save(dest/'contact.png')
    print('Artwork saved for both versions')
