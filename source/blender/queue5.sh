#!/bin/bash
# second pass on the LED light of the furniture: more samples, cleaner doors
cd /home/claude/work && . bpyenv/bin/activate
for x in onyx:60 arche:44 noyer:44 quartz:40 ligne:40 foret:40 clair:36 chene:36; do k=${x%%:*}; n=${x##*:}
  [ -f b3d/k3d/$k/hq ] && continue
  ONLY=Fl python b3d/k3d.py $k bake 1280 640 $n 2>&1 | grep -E "BAKE|rror" >> b3d/k3d/queue2.log && touch b3d/k3d/$k/hq
done
echo ALLDONE5 >> b3d/k3d/queue2.log
