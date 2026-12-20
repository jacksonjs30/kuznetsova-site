#!/bin/sh
# IndexNow: сообщает Bing (и другим поисковикам IndexNow) об изменённых страницах.
# Запускает kuznetsova-update на сервере после git pull:  sh deploy/indexnow.sh <старый коммит> <новый коммит>
# Без аргументов отправляет все адреса из sitemap.xml.
set -e
cd "$(dirname "$0")/.."
SITE=https://psykate.com.ua
KEY=$(ls | grep -E '^[0-9a-f]{32}\.txt$' | head -1 | sed 's/\.txt$//')
[ -n "$KEY" ] || { echo "IndexNow: нет файла ключа"; exit 0; }
if [ $# -eq 2 ]; then
  [ "$1" = "$2" ] && exit 0
  URLS=$(git diff --name-only "$1" "$2" -- '*index.html' | sed -e 's#index\.html$##' -e "s#^#$SITE/#")
else
  URLS=$(grep -o '<loc>[^<]*' sitemap.xml | sed 's/<loc>//')
fi
[ -n "$URLS" ] || { echo "IndexNow: изменённых страниц нет"; exit 0; }
LIST=$(printf '%s\n' $URLS | sed 's/.*/"&"/' | paste -sd, -)
CODE=$(curl -s -o /dev/null -w '%{http_code}' -X POST https://api.indexnow.org/indexnow \
  -H 'Content-Type: application/json; charset=utf-8' \
  -d "{\"host\":\"psykate.com.ua\",\"key\":\"$KEY\",\"keyLocation\":\"$SITE/$KEY.txt\",\"urlList\":[$LIST]}")
echo "IndexNow: $(printf '%s\n' $URLS | wc -l | tr -d ' ') адресов, ответ $CODE"
