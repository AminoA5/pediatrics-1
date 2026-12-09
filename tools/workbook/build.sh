# Builds Pediatrics-1-Workbook.pdf from src/*.js. Needs node + playwright, python3 + pymupdf.
set -e
cd "$(dirname "$0")"; T=$(mktemp -d)
curl -s "https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@600" | grep -o 'https://[^)]*' | head -1 | xargs curl -s -o $T/jak.ttf
node dump.js $T/data.json >/dev/null
python3 gen.py $T/data.json $T/wb.html print.css
node render.js $T/wb.html $T/raw.pdf
${PY:-python3} -W ignore post.py $T/raw.pdf ../../Pediatrics-1-Workbook.pdf $T/jak.ttf $T/wb.html.titles.json
