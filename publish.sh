#!/bin/sh
set -eu
cd "$(dirname "$0")"
python3 source/build.py --project makerspace --output .
node --check docs/app.js
git add -- docs source README.md .gitignore publish.sh
if ! git diff --cached --quiet; then
    git commit -m "${1:-Обновить учебный портал}"
fi
git push origin main
printf '%s\n' 'Изменения отправлены. Статус публикации — в Actions репозитория.' 'https://www.irtuganov.pro/makerspace-2107/'
