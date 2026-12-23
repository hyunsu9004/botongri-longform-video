# 원주 보통리 관광농원 임대 소개 영상

각 7분, 1920×1080 30fps의 차분한 버전과 활력 있는 버전. 승인한 매물 정보는 `기획안.md`, 내레이션은 `narration_plan.json`, 컷 원본 위치와 시간은 `edit_plan.py` 및 두 편집표에 있다.

## 재제작

이 프로젝트는 로컬 영상과 이미지, B형 참조 음성을 이용한다. 작업 상위 폴더의 `bin/ffmpeg.exe`, `film/assets/fonts/kr.ttf`, `voice_recorder` 및 사용자의 제공 원본 영상이 필요하다. Python 환경은 그래픽용 Pillow/OpenCV/NumPy/qrcode와 음성용 TubeInsight Qwen3-TTS/Whisper 환경을 사용한다.

1. `python edit_plan.py`, `python graphics.py`
2. TubeInsight Python으로 `narration.py`, `verify_narration.py`
3. `python render.py` (장면별 MP4 체크포인트 및 영상 조립)
4. TubeInsight Python으로 `audio_finish.py`, `finalize.py`
5. `python check_picture.py renders/파일명.mp4` (장면 검토)

`assets/`, `audio/`, `work/`, `renders/`는 로컬에 보관한다. Git에 소장님 녹음과 원본 촬영물은 올리지 않는다.
