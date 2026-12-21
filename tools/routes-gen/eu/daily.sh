#!/bin/bash
# Dagelijkse uitbreiding: rekent de volgende N gebieden uit queue.txt die nog niet in sug/ staan, en zet ze in sug/.
# Gebruik vanuit de repo-root: tools/routes-gen/eu/daily.sh [N]
set -e
N=${1:-10};ROOT=$(pwd)
pip install -q pyarrow shapely scipy unidecode 2>/dev/null || true
mkdir -p /tmp/eu /tmp/reg /tmp/dem /tmp/eu/out
cp tools/routes-gen/eu/*.py tools/routes-gen/eu/*.sh /tmp/eu/
mv /tmp/eu/fetchdem.py /tmp/eu/fetchdem.py 2>/dev/null || true
done=0
grep -v '^#' tools/routes-gen/eu/queue.txt | while read -r n b s r rest; do
  [ -z "$n" ] && continue
  [ -f sug/$n.json ] && continue
  [ $done -ge $N ] && break
  echo "=== $n $(date +%H:%M)"
  if bash /tmp/eu/region.sh $n $b $s $r > /tmp/reg/$n.log 2>&1 && [ -s /tmp/eu/out/$n.json ] && [ "$(head -c 2 /tmp/eu/out/$n.json)" != "[]" ]; then
    cp /tmp/eu/out/$n.json sug/$n.json; echo "ok $n $(python3 -c "import json;print(len(json.load(open('sug/$n.json'))))")"
  else echo "FOUT $n"; tail -3 /tmp/reg/$n.log; fi
  rm -rf /tmp/reg/$n
  done=$((done+1))
done
python3 tools/routes-gen/eu/closures.py "$ROOT"
python3 tools/routes-gen/eu/mkindex_repo.py "$ROOT"
