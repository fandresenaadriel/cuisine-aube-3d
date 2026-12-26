#!/bin/bash
cd /home/claude/work && . bpyenv/bin/activate
while kill -0 25591 2>/dev/null; do sleep 4; done
[ -f b3d/hero/onyx_wide/onyx_0240.exr ] && touch b3d/hero/onyx_wide/done && echo "HERO onyx wide (file)" >> b3d/hero/queue1.log
bake() { [ -f b3d/k3d/$1/bakedone ] || { python b3d/k3d.py $1 bake 1280 640 14 2>&1 | grep -E "BAKE|rror" >> b3d/k3d/queue2.log && touch b3d/k3d/$1/bakedone; }; }
hero() { [ -f b3d/hero/$1_wide/done ] || { python b3d/hero.py $1 1920 1080 26 wide 2>&1 | grep -E "HERO|rror" >> b3d/hero/queue1.log; touch b3d/hero/$1_wide/done; }; }
bake ligne; bake arche; bake noyer; hero quartz; bake onyx; bake quartz; hero foret; bake foret; hero chene; hero clair; bake chene; bake clair
echo ALLDONE3 >> b3d/hero/queue1.log
