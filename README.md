# GeekNews Bookmarks for Hermes Agent

GeekNews (Hada.io) 글을 주기적으로 확인하고, Discord 메시지로 전달하며, 북마크를 저장·조회·삭제하는 Hermes Agent 스킬입니다.

## 📦 구성 요소

| 구성 요소 | 설명 |
|---|---|
| **Hermes 스킬** (`hada-bookmarks`) | `/hada-bookmarks` 명령과 북마크 CRUD |
| **북마크 helper** (`hada_bookmark.py`) | 검색, 저장, 목록, 상세, 삭제 |
| **피드 모니터** (`hada_bookmarks_monitor.py`) | Atom 피드 변경 감지 및 신규 글 전달 |
| **테스트** | 기준선 생성, 중복 감지, 북마크 CRUD 확인 |

## 🗂️ 디렉토리 구조

```text
GeekNews_Bookmarks_skill/
├── README.md
├── .gitignore
├── cron.md
└── skills/hada-bookmarks/
    ├── SKILL.md
    ├── scripts/
    │   ├── hada_bookmark.py
    │   └── hada_bookmarks_monitor.py
    └── tests/
        └── test_hada_bookmark.py
```

## 🚀 설치

### 1. Hermes 스킬 설치

```bash
hermes skills install https://raw.githubusercontent.com/Geronimolt/GeekNews_Bookmarks_skill/main/skills/hada-bookmarks/SKILL.md --yes
```

스킬의 `name`으로 Hermes 동적 명령 `/hada-bookmarks`가 제공됩니다. 상태와 북마크는 `$HERMES_HOME/data/hada-bookmarks/`에 저장되며, 기본 경로는 `~/.hermes/data/hada-bookmarks/`입니다.

### 2. 피드 모니터 설치와 기준선 생성

크론 모니터 wrapper를 Hermes 스크립트 폴더에 복사합니다. 첫 실행은 현재 피드를 기준선으로만 저장하고 과거 글을 보내지 않습니다.

```bash
HERMES_HOME="${HERMES_HOME:-$HOME/.hermes}"
mkdir -p "$HERMES_HOME/scripts"
cp "$HERMES_HOME/skills/hada-bookmarks/scripts/hada_bookmarks_monitor.py" \
  "$HERMES_HOME/scripts/hada_bookmarks_monitor.py"
python3 "$HERMES_HOME/skills/hada-bookmarks/scripts/hada_bookmark.py" monitor
```

### 3. Discord 크론 등록

`CHANNEL_ID`를 알림을 받을 Discord 채널 ID로 바꿉니다. 아래 예시는 3시간마다 새 글을 확인합니다.

```bash
CHANNEL_ID="<Discord channel ID>"
hermes cron create \
  --name "GeekNews 새 글 모니터" \
  --deliver "discord:${CHANNEL_ID}" \
  --skill hada-bookmarks \
  --monitor-script hada_bookmarks_monitor.py \
  '0 */3 * * *' \
  '새 글이 없으면 [SILENT]만 반환하세요. 새 항목이 있으면 입력된 순서대로 `📰 긱뉴스 새 글 요약` 제목을 쓰고, 각 항목은 `번호. **제목**`, GeekNews 링크, 짧은 요약 순서로 출력하세요. 항목 사이에는 빈 줄 하나만 두고, 구분선·도입/맺음말·저장 안내는 넣지 마세요.'
```

## 💬 사용법

- `/hada-bookmarks` — 저장된 북마크 목록
- `/hada-bookmarks <ID> 보여줘` — 저장된 글 상세 확인
- `/hada-bookmarks <ID> 저장해줘` — 감시 결과에서 글 저장
- 삭제 요청은 대상을 확인하고 사용자 확인을 받은 뒤 처리합니다.

목록과 감시 메시지는 Discord에서 읽기 쉬운 번호 목록과 링크로 표시됩니다.

## 🧪 확인

```bash
hermes chat -q '/hada-bookmarks'
hermes cron list
```

테스트는 저장소를 clone한 뒤 저장소 루트에서 실행합니다.

```bash
python3 -m unittest discover -s skills/hada-bookmarks/tests -p 'test_*.py' -v
```

## 🔧 종속성

- Python 3 (표준 라이브러리만 사용)
- Hermes Agent
- Discord가 연결된 Hermes Gateway (크론 전달용)

## 📝 라이선스

MIT
