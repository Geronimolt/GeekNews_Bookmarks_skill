# GeekNews Bookmarks: OpenClaw/Telegram + Hermes Agent

GeekNews 긱뉴스 기사를 모니터링하고 저장/조회/삭제하는 스킬 모음입니다. 기존 OpenClaw Agent 스킬과 Telegram 플러그인을 유지하며, Hermes Agent용 스킬과 Discord 크론 모니터도 제공합니다.

## 📦 구성 요소

| 구성 요소 | 설명 |
|-----------|------|
| **스킬** (`hada-bookmarks`) | GeekNews 모니터링, 북마크 CRUD |
| **텔레그램 플러그인** (`hada-bookmarks-telegram`) | `/hada_bookmarks` 슬래시 커맨드 + 인라인 UI |
| **헬퍼 스크립트** (`hada_bookmark.py`) | JSON 기반 북마크/상태 관리 |
| **Hermes Agent 스킬** (`skills/hada-bookmarks`) | Hermes 동적 `/hada-bookmarks` 명령과 북마크 CRUD |
| **Hermes 피드 모니터** (`hada_bookmarks_monitor.py`) | Atom 피드 변경 감지와 Discord 크론 전달 |

## 🗂️ 디렉토리 구조

```
GeekNews_Bookmarks_skill/
├── README.md                                    # 본 문서
├── skill/
│   ├── SKILL.md                                 # 스킬 매니페스트
│   └── scripts/
│       └── hada_bookmark.py                     # 북마크 관리 스크립트
├── plugin/
│   ├── index.js                                 # 텔레그램 UI & 명령 처리
│   ├── openclaw.plugin.json                     # 플러그인 매니페스트
│   └── package.json                             # 패키지 정보
├── skills/hada-bookmarks/                       # Hermes Agent용 skill
│   ├── SKILL.md
│   ├── scripts/                                 # 북마크 helper + cron monitor
│   └── tests/                                   # 표준 라이브러리 테스트
├── memory/
│   ├── hada-news-state.json                     # 모니터링 상태 (자동 생성)
│   └── hada-news-bookmarks.json                 # 북마크 데이터 (자동 생성)
└── cron.md                                      # 추천 cron 설정 예시
```

## 🚀 설치 & 재현 절차

> **환경 변수 안내**: 별도 표시가 없는 한 `<USER_HOME>`은 사용자 홈 디렉토리를 의미합니다.

### 1. 저장소 클론

```bash
git clone https://github.com/owjxyz/GeekNews_Bookmarks_skill.git
```

### 2. 스킬 설치

OpenClaw 에이전트의 스킬 폴더에 복사합니다.

```bash
mkdir -p <USER_HOME>/.agents/skills/hada-bookmarks/scripts
cp GeekNews_Bookmarks_skill/skill/SKILL.md <USER_HOME>/.agents/skills/hada-bookmarks/
cp GeekNews_Bookmarks_skill/skill/scripts/hada_bookmark.py <USER_HOME>/.agents/skills/hada-bookmarks/scripts/
chmod +x <USER_HOME>/.agents/skills/hada-bookmarks/scripts/hada_bookmark.py
```

**핵심:** Python 스크립트의 경로는 플러그인 `index.js`에서 하드 코딩되어 있으므로 **정확하게 위 경로에 배치**해야 합니다.

### 3. 텔레그램 플러그인 설치

```bash
mkdir -p <USER_HOME>/.openclaw/extensions/hada-bookmarks-telegram
cp GeekNews_Bookmarks_skill/plugin/index.js <USER_HOME>/.openclaw/extensions/hada-bookmarks-telegram/
cp GeekNews_Bookmarks_skill/plugin/openclaw.plugin.json <USER_HOME>/.openclaw/extensions/hada-bookmarks-telegram/
cp GeekNews_Bookmarks_skill/plugin/package.json <USER_HOME>/.openclaw/extensions/hada-bookmarks-telegram/
```

### 4. 메모리 디렉토리 생성

```bash
mkdir -p <USER_HOME>/.openclaw/workspace/memory
touch <USER_HOME>/.openclaw/workspace/memory/hada-news-bookmarks.json
touch <USER_HOME>/.openclaw/workspace/memory/hada-news-state.json
```

초기 상태 (선택):

```json
// hada-news-bookmarks.json
[]
```

```json
// hada-news-state.json
{
  "lastChecked": null,
  "seen": [],
  "lastDelivered": []
}
```

### 5. OpenClaw 설정 등록

`<USER_HOME>/.openclaw/openclaw.json`에 플러그인을 enabled로 등록:

```json
{
  "plugins": {
    "entries": {
      "hada-bookmarks-telegram": {
        "enabled": true
      }
    }
  }
}
```

텔레그램 skill fallback과 충돌을 피하려면 (선택):

```json
{
  "channels": {
    "telegram": {
      "commands": {
        "nativeSkills": false
      }
    }
  }
}
```

### 6. 게이트웨이 재시작

```bash
openclaw gateway restart
openclaw gateway status
```

### 7. 검증

```bash
# 플러그인 상태 확인
openclaw plugins inspect hada-bookmarks-telegram --json
```

정상 예시:

```json
{
  "id": "hada-bookmarks-telegram",
  "status": "loaded",
  "enabled": true,
  "activated": true,
  "commands": ["hada_bookmarks"],
  "pluginCommands": ["hada_bookmarks"]
}
```

텔레그램 Bot API로 직접 확인:

```bash
python3 - <<'PY'
import json, urllib.request
from pathlib import Path
cfg = json.loads(Path('<USER_HOME>/.openclaw/openclaw.json').read_text())
token = cfg['channels']['telegram']['botToken']
with urllib.request.urlopen(f'https://api.telegram.org/bot{token}/getMyCommands') as r:
    resp = json.loads(r.read().decode())
for c in resp.get('result', []):
    if c.get('command') == 'hada_bookmarks':
        print(c)
PY
```

> ⚠️ **주의**: `openclaw.plugin.json`에 `commandAliases`와 `activation.onCommands`가 누락되면 재시작 후 `/hada_bookmarks`가 skill fallback으로 빠집니다.

## 🦅 Hermes Agent 설치

Hermes는 설치된 skill 이름으로 동적 슬래시 명령을 제공합니다. 이식판은 `/hada-bookmarks`로 호출되며, Discord에서는 Hermes 메시지 명령으로 동작합니다. 별도 Telegram 플러그인이나 native Discord application command는 필요하지 않습니다.

### 1. 스킬 설치

```bash
hermes skills install https://raw.githubusercontent.com/Geronimolt/GeekNews_Bookmarks_skill/main/skills/hada-bookmarks/SKILL.md --yes
```

Hermes가 스킬과 참조된 helper 스크립트를 설치합니다. 북마크와 감시 상태는 `$HERMES_HOME/data/hada-bookmarks/`에 저장됩니다 (`HERMES_HOME` 미설정 시 `~/.hermes/data/hada-bookmarks/`).

### 2. 크론 모니터 설치 및 기준선 생성

크론의 모니터 스크립트는 `$HERMES_HOME/scripts/` 아래에 있어야 합니다. 첫 실행은 현재 피드를 기준선으로 저장하고 알림을 보내지 않습니다.

```bash
HERMES_HOME="${HERMES_HOME:-$HOME/.hermes}"
mkdir -p "$HERMES_HOME/scripts"
cp "$HERMES_HOME/skills/hada-bookmarks/scripts/hada_bookmarks_monitor.py" \
  "$HERMES_HOME/scripts/hada_bookmarks_monitor.py"
python3 "$HERMES_HOME/skills/hada-bookmarks/scripts/hada_bookmark.py" monitor
```

### 3. Discord 크론 등록

`CHANNEL_ID`를 알림을 받을 Discord 채널 ID로 지정하고, 3시간마다 실행되는 monitor job을 만듭니다. 모니터 스크립트가 변화가 없을 때는 비어 있는 출력을 내므로 LLM 호출을 건너뜁니다.

```bash
CHANNEL_ID="<Discord channel ID>"
hermes cron create \
  --name "GeekNews 새 글 모니터" \
  --deliver "discord:${CHANNEL_ID}" \
  --skill hada-bookmarks \
  --monitor-script hada_bookmarks_monitor.py \
  '0 */3 * * *' \
  '새 글 데이터가 비어 있으면 [SILENT]만 반환하세요. 새 항목이 있으면 입력된 항목만 한국어로 제목, GeekNews 링크, 요약과 함께 전달하세요. 마지막에 저장 명령 /hada-bookmarks <번호>를 안내하세요.'
```

### 4. 확인

```bash
hermes chat -q '/hada-bookmarks'
# Run this from a clone of the repository:
python3 -m unittest discover -s skills/hada-bookmarks/tests -p 'test_*.py' -v
hermes cron list
```

`/hada-bookmarks`는 Hermes 동적 메시지 명령입니다. Discord 앱의 `/` 자동완성 메뉴에 노출되는 별도 native application command가 필요하면 별도 플러그인 구현이 필요합니다.

## ⚙️ Cron 설정

`cron.md`를 참조하여, OpenClaw 또는 Hermes Agent에서 GeekNews 모니터링을 위한 주기적 크론 작업을 설정할 수 있습니다.


## 🔧 종속성

- **Python 3** — 북마크 helper와 RSS 모니터 (표준 라이브러리만 사용)
- **Hermes Agent** — Hermes 스킬과 선택적 Discord cron 모니터
- **Node.js / OpenClaw** — 기존 Telegram 플러그인 사용 시에만 필요

## 📝 라이선스

MIT
