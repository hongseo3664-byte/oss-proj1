# Vertical Shooter (S/W engineering proj 1)

화면 아래쪽 플레이어 비행기를 좌우로 움직이며 총알을 쏘아, 위에서 내려오는 적을 맞히는 종스크롤 슈팅 게임.

> 이 README 는 스타터에 들어 있던 것입니다. 제출 전에 아래 **[학생 작성]** 부분을 직접 채우세요.

## 실행 방법

- Python 3.10–3.13, pygame 2.x
  - Python 3.14 에서는 pygame 2.6.1 이 설치되지 않으니, 3.10–3.13 중 하나를 사용할 것.

```bash
pip install pygame
python main.py
```

## 조작

| 키 | 동작 |
|---|---|
| ← / → | 좌우 이동 |
| Space | 시작 화면에서 게임 시작 / 게임 중 총알 발사 |
| R | 게임 오버 후 다시 시작 |
| Esc | 종료 (시작 화면에서도) |

## 파일 구성

| 파일 | 내용 |
|---|---|
| `main.py` | 게임 루프 — 입력 처리, 갱신, 그리기, 점수·생명·게임 오버 |
| `entities.py` | 그림 불러오기(`load_frame`), 배경(`Background`), 스프라이트 클래스 — `Player`, `Bullet`, `Enemy` |
| `settings.py` | 화면 크기·속도·색 같은 상수 |
| `assets/` | 그림 — ansimuz CC0 픽셀 아트 (출처: `assets/CREDITS.md`) |
| `AI_USAGE.md` | 생성형 AI 사용 기록 |

## 구현한 기능 [학생 작성]

<!-- 구현한 기능을 확인할 것. 예: - [x] F1 플레이어 이동 — 방향키 좌우 이동, 화면 밖으로 나가지 않음 -->

- [v] F1 플레이어 이동
- [v] F2 총알 발사
- [v] F3 적 명중과 점수
- [v] F4 피격과 게임 오버
- [v] F5 재시작과 최고 점수

## 병합된 PR 변경 사항

- **PR #3 (Issue #1, 작성자: `YCJ0033`)** — `[기능] P 키를 이용한 게임 일시정지 및 재개 기능 추가`
  - `self.paused` 상태 전환 및 일시정지 중 갱신 중단 처리
  - 일시정지 화면 어둡게 처리 및 `PAUSED` / `Press P to resume` 안내 문구 표시
  - 시작 안내 화면에 `P: Pause (In-Game)` 추가

- **PR #4 (Issue #2, 작성자: `YCJ0033`)** — `[기능] 적 처치 시 회복 아이템 드롭 및 획득 기능 추가`
  - `entities.py`에 `HealItem` 스프라이트 추가 및 적 처치 시 확률 기반 드롭
  - 플레이어 획득 시 생명 회복(`MAX_LIVES` 상한 적용)

- **PR #7 (Issue #5, 작성자: `DowonBker`)** — `feat: 플레이어 상하 이동 기능 추가`
  - 기존 좌우 이동에 위/아래 방향키 이동 추가
  - 화면 상하좌우 경계 밖으로 벗어나지 않도록 클램핑/제한 처리
  - 시작 안내 화면에 `ARROWS: MOVE` 추가

- **PR #8 (Issue #6, 작성자: `DowonBker`)** — `feat: 게임 진행 시간 표시 기능 추가`
  - HUD 상단 중앙에 초 단위 진행 시간(`TIME`) 표시 및 재시작(`R`) 시 초기화
  - 일시정지(`P`) 시 적 생성 타이머 정지/재개 연동
  - `BEST_TIME_FILE` 기반 최고 생존 시간 저장 및 게임 오버 화면(`BEST TIME`) 표시

- **PR #9 (이슈 없음 · 누락 보완, 작성자: `hongseo3664-byte`)** — `fix: deduct life when enemy passes bottom`
  - 초기 구현에서 누락되었던 화면 하단(`HEIGHT`) 통과 적 제거 시 `self.lives -= 1` 차감 로직 추가 (연속 누락 시 생명 0 이하로 게임 오버 연결)
