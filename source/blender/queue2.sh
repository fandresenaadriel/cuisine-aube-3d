#!/bin/bash
cd /home/claude/work && . bpyenv/bin/activate
until grep -q ALLDONE b3d/hero/queue1.log; do sleep 10; done
for k in ligne arche noyer quartz onyx chene foret clair; do
  [ -f b3d/k3d/$k/bakedone ] && continue
  python b3d/k3d.py $k bake 1536 1024 20 2>&1 | grep -E "BAKE|rror" >> b3d/k3d/queue2.log && touch b3d/k3d/$k/bakedone
done
echo ALLBAKED >> b3d/k3d/queue2.log
