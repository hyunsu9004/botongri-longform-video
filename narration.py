"""Generate and checkpoint every Korean B-style narration clip locally."""
from pathlib import Path
import json
import os
import re
import sys
import wave

ROOT = Path(__file__).resolve().parent
PARENT = ROOT.parent
AUDIO = ROOT / "audio"
AUDIO.mkdir(exist_ok=True)
os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
# Reuse the previously successful Windows Qwen cache on the ASCII path.
if os.name == 'nt':
    os.environ['NUMBA_CACHE_DIR'] = r'C:\Temp\TubeInsight\numba'
    os.environ['TEMP'] = r'C:\Temp\TubeInsight'
    os.environ['TMP'] = r'C:\Temp\TubeInsight'


def speech_plan():
    """Extract the approved quotations and divide on natural pauses."""
    report = (ROOT / "기획안.md").read_text(encoding="utf-8-sig")
    scenes = []
    for block in re.split(r"(?m)^### (?=\d\d:\d\d~)", report)[1:]:
        title = block.splitlines()[0]
        span, name = title.split(" — ", 1)
        begin, end = span.split("~")
        seconds = lambda value: sum(int(n) * m for n, m in zip(value.split(":"), (60, 1)))
        paragraphs = re.findall(r"(?m)^> (.+)$", block)
        chunks = []
        for paragraph in paragraphs:
            current = ""
            for sentence in re.split(r"(?<=[.!?])\s+", paragraph):
                if current and len(current) + len(sentence) > 91:
                    chunks.append(current)
                    current = ""
                current = (current + " " + sentence).strip()
            if current:
                chunks.append(current)
        if len(scenes)==1:
            # Keep the exact square metres in the land graphic. The equivalent
            # pyeong figure is clearer in speech and avoids numeral errors.
            chunks[0]='임대 대상은 열네 필지입니다. 토지 면적은 약 구천이백칠십육 평입니다. 유원지와 임야, 과수원 등으로 구성되어 있습니다.'
        scenes.append({"id": len(scenes) + 1, "title": name, "start": seconds(begin),
                       "end": seconds(end), "chunks": [
                           {"file": f"s{len(scenes)+1:02d}_{i+1:02d}.wav", "text": line}
                           for i, line in enumerate(chunks)]})
    if len(scenes) != 10 or scenes[-1]["end"] != 420:
        raise RuntimeError("Unexpected narration plan")
    (ROOT / "narration_plan.json").write_text(json.dumps(scenes, ensure_ascii=False, indent=2), encoding="utf-8")
    return scenes


def duration(path):
    with wave.open(str(path), "rb") as source:
        return source.getnframes() / source.getframerate()


def main():
    plan = speech_plan()
    if "--plan-only" in sys.argv:
        print(sum(len(s["chunks"]) for s in plan), "narration clips")
        return
    import numpy as np
    import soundfile as sf
    import torch
    print('Loading Qwen modules...',flush=True)
    from qwen_tts import Qwen3TTSModel
    print('Qwen module loaded, CUDA:',torch.cuda.is_available(),flush=True)
    reference = AUDIO / 'B_reference_excerpt.wav'
    # The excerpt is from the approved, de-reverberated B reference. The long
    # 43-second prompt occasionally generated silence or incomplete speech.
    # Use its two consecutive, clearly spoken sentences to retain the B voice.
    transcript = '넓은 정원과 아름다운 연못, 그리고 자연을 가까이 느낄 수 있는 공간입니다. 일 층의 커다란 창을 열면 시원한 테라스로 이어집니다.'
    if not reference.exists():
        cleaned=PARENT/'voice_recorder'/'소장님_참조음성_울림제거.wav'
        full, rate=sf.read(cleaned,dtype='float32')
        sf.write(reference,full[round(12.95*rate):round(25.55*rate)],rate)
    snapshot = next((Path.home() / ".cache" / "huggingface" / "hub" /
                     "models--Qwen--Qwen3-TTS-12Hz-0.6B-Base" / "snapshots").iterdir())
    model = Qwen3TTSModel.from_pretrained(str(snapshot), device_map="cuda" if torch.cuda.is_available() else "cpu",
                                          dtype=torch.float32, local_files_only=True)
    prompt = model.create_voice_clone_prompt(ref_audio=str(reference), ref_text=transcript, x_vector_only_mode=False)
    print('B reference encoded',flush=True)
    only=set(sys.argv[sys.argv.index('--only')+1:]) if '--only' in sys.argv else set()
    seed_offset=int(os.environ.get('BOTONGRI_SEED_OFFSET','0'))
    alternatives={
        's02_01.wav':'임대 대상은 열네 필지입니다. 토지 면적은 약 구천 이백 칠십육 평입니다. 유원지와 임야, 과수원 등으로 구성되어 있습니다.',
        's01_01.wav':'안녕하세요. 뉴믿음 공인중개사 사무소입니다. 오늘은 원주시 지정면 보통리의 관광농원 임대 매물을 소개합니다.',
        's03_01.wav':'주변에는 서원주역, 만종역, 원주 기업도시, 간현 관광지가 있습니다.',
        's04_02.wav':'건축물대장상 주차 대수는 세 대입니다. 별도 야외 주차장에는 영상 기준 약 마흔두 개 구획이 확인됩니다. 이 별도 주차장도 임차인이 이용할 수 있습니다.',
        's06_02.wav':'폴딩 도어를 열면 목재 데크로 이어집니다. 일 층과 이 층에는 각각 남녀 구분 화장실이 설치되어 있습니다.',
        's07_01.wav':'이 층 면적은 백삼십사 점 일 제곱미터, 약 사십 점 육 평입니다. 승용 승강기 한 대와 계단을 이용할 수 있습니다.',
        's10_01.wav':'임대 보증금은 팔천만 원입니다. 월 임대료는 육백만 원이며, 부가세는 별도입니다. 별도 관리비는 없고 즉시 입주 가능합니다. 매매는 별도로 문의해 주세요.',
    }
    for scene in plan:
        for clip in scene["chunks"]:
            path = AUDIO / clip["file"]
            if only and path.name not in only:continue
            if not only and path.exists() and duration(path) > 1:
                print("already saved", path.name, duration(path), flush=True)
                continue
            text = clip["text"].replace("뉴믿음공인중개사", "뉴믿음 공인중개사")
            text = text.replace("제이종", "제 이 종")
            if only:text=alternatives.get(path.name,text)
            print('Synthesizing',path.name,flush=True)
            for attempt in range(3):
                seed = 74 + scene['id']*7 + int(path.stem[-2:]) + attempt*107 + seed_offset
                torch.manual_seed(seed)
                if torch.cuda.is_available():
                    torch.cuda.manual_seed_all(seed)
                wavs, sr = model.generate_voice_clone(
                    text=text, language="Korean", voice_clone_prompt=prompt,
                    max_new_tokens=max(128, min(384, int(len(text) * 3.5 + 40))),
                    temperature=0.65, top_p=0.92, subtalker_temperature=0.7)
                wav = np.asarray(wavs[0], dtype=np.float32)
                unit=sr//20
                frames=np.pad(wav,(0,-len(wav)%unit)).reshape(-1,unit)
                rms=np.sqrt(np.mean(frames**2,axis=1))
                active=np.mean(rms>max(.006,np.max(rms)*.045))
                if np.all(np.isfinite(wav)) and len(wav)>sr and active>.27:
                    break
                print('Retrying low-activity clip:',path.name,round(float(active),3),flush=True)
            else:
                raise RuntimeError(f"Invalid audio for {path.name}")
            tmp = path.with_suffix(".tmp.wav")
            sf.write(tmp, wav, sr)
            tmp.replace(path)
            print("saved", path.name, round(duration(path), 2), flush=True)
            if torch.cuda.is_available():
                torch.cuda.empty_cache()


if __name__ == "__main__":
    main()
