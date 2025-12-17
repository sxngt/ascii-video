# ASCII Video Player

터미널에서 영상을 ASCII 아트로 재생하는 Python 프로젝트입니다.

## 설치

```bash
# uv 사용
uv sync
```

## 사용법

### 비디오 재생
```bash
uv run python main.py video.mp4
```

### 크기 조절
```bash
uv run python main.py video.mp4 -w 80 -H 40    # 80x40 크기
uv run python main.py video.mp4 -w 60 -H 25    # 더 큰 문자로 보기
```

### FPS 조절
```bash
uv run python main.py video.mp4 --fps 15
```

### 루프 재생
```bash
uv run python main.py video.mp4 --loop
```

### 밝은 터미널용 (색상 반전)
```bash
uv run python main.py video.mp4 --invert
```

### 웹캠 사용
```bash
uv run python main.py --webcam
```

### 테스트용 샘플 비디오 생성
```bash
uv run python create_sample.py
```

## 주요 기능

- 터미널 크기에 맞게 자동 조절
- 비디오 원본 비율 유지
- 실시간 FPS 및 진행률 표시
- 커스텀 ASCII 문자셋 지원
- 웹캠 실시간 변환

## 옵션

| 옵션 | 설명 |
|------|------|
| `-w, --width` | ASCII 너비 (문자 수) |
| `-H, --height` | ASCII 높이 (줄 수) |
| `--fps` | 재생 FPS |
| `--chars` | ASCII 문자셋 (어두운 순서) |
| `--invert` | 밝기 반전 |
| `--loop` | 반복 재생 |
| `--webcam` | 웹캠 모드 |
| `--camera-id` | 카메라 ID (기본: 0) |
