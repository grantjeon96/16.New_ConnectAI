# 16.New_ConnectAI (멀티 에이전트 콘텐츠 자동화 시스템)

이 프로젝트는 **Connect AI**의 멀티 에이전트(Multi-Agent) 아키텍처를 기반으로 기획, 대본 작성, 디자인 도출, 그리고 최종 미디어 리소스(이미지/음성/HTML 플레이어) 생성을 완전 자동화하는 시스템입니다.

## 🌟 주요 특징 (Core Features)
- **자율형 멀티 에이전트 협업**: `CEO` 에이전트가 사용자의 명령(예: "퇴직금 운용 전략 숏츠 만들어줘")을 분석하고, `Writer`(작가), `Designer`(디자이너), `Developer`(개발자) 등 특화된 에이전트에게 작업을 분배하여 산출물을 만듭니다.
- **유튜브 숏츠(Shorts) 자동 생성**: 주제만 던져주면 AI가 5개 씬(Scene) 단위로 대본을 쓰고, 시각적 프롬프트를 생성하며, TTS(음성)와 생성형 이미지 자산을 동적으로 만들어 냅니다.
- **인터랙티브 웹 미리보기**: 생성된 숏츠 영상은 단순한 영상 파일이 아닌, 9:16 비율의 웹 플레이어(`output/index.html`)로 제공되어 재생률에 맞춰 시각 자료와 음성이 동기화됩니다.

## 📂 폴더 구조 (Project Structure)
- `make_content.py`: 메인 자동화 스크립트로, Gemini API를 통해 각 에이전트를 기동하고 이미지 및 음성을 합성하여 디스크에 저장합니다.
- `output/`: 자동 생성된 숏츠 프리뷰어. `index.html`과 각 씬별 오디오(`scene_X.mp3`), 이미지(`scene_X.png`)가 저장됩니다.
- `sessions/`: 에이전트들이 작업하며 남긴 사고 과정과 중간 컨셉 파일(`final_designer_concept.md` 등)이 저장되는 로그 폴더입니다.
- `backup_secrets.py` / `restore_secrets.py`: 로컬의 `~/.connect-ai-brain` 폴더 내 API Key 및 시스템 프롬프트 설정을 백업하고 복구하는 유틸리티입니다.

## 🚀 시작하기 (Getting Started)
> **보안 알림**: 이 레포지토리는 API 키나 비밀번호 등 민감한 환경 변수(`.env`, `scratch/`)를 제외한 안전한 코드와 산출물만을 포함하고 있습니다.

1. `make_content.py`를 실행하기 전 환경 변수 `GEMINI_API_KEY`를 설정하세요.
2. `python make_content.py`를 실행하면 자동화된 콘텐츠 제작 파이프라인이 시작됩니다.
3. 작업이 완료되면 `output/index.html`을 브라우저에서 열어 결과물을 확인합니다.
