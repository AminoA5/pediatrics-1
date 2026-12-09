# Builds one fillable PDF per lecture (pdf/<id>.pdf) from src/*.js. Needs node + playwright, python3 + pymupdf.
set -e
cd "$(dirname "$0")"; T=$(mktemp -d)
curl -s "https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@600" | grep -o 'https://[^)]*' | head -1 | xargs curl -s -o $T/jak.ttf
node dump.js $T/data.json >/dev/null
python3 gen.py $T/data.json $T print.css
mkdir -p ../../pdf
for h in $T/*.html; do id=$(basename $h .html)
  node render.js $h $T/$id.raw.pdf
  ${PY:-python3} -W ignore post.py $T/$id.raw.pdf ../../pdf/$id.pdf $T/jak.ttf $h.titles.json
done
