# Hermes Agent 크론 설정

## 📰 GeekNews 새 글 모니터

README의 설치 단계대로 스킬을 설치하고, 피드 모니터를 `$HERMES_HOME/scripts/hada_bookmarks_monitor.py`에 배치한 뒤 기준선을 한 번 생성합니다. 기준선 생성은 기존 글을 저장하고 알림을 보내지 않습니다.

```bash
HERMES_HOME="${HERMES_HOME:-$HOME/.hermes}"
mkdir -p "$HERMES_HOME/scripts"
cp "$HERMES_HOME/skills/hada-bookmarks/scripts/hada_bookmarks_monitor.py" \
  "$HERMES_HOME/scripts/hada_bookmarks_monitor.py"
python3 "$HERMES_HOME/skills/hada-bookmarks/scripts/hada_bookmark.py" monitor
```

Discord 채널 ID를 지정하고 3시간 주기의 크론을 등록합니다.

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

모니터는 `https://feeds.feedburner.com/geeknews-feed` Atom 피드를 사용합니다. 변경된 신규 항목이 있을 때만 안정된 JSON을 출력하며, 변화가 없으면 Hermes가 에이전트 실행을 건너뜁니다. 상태 파일은 `$HERMES_HOME/data/hada-bookmarks/hada-news-state.json`에 저장됩니다.
