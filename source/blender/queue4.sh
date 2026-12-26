#!/bin/bash
cd /home/claude/work && . bpyenv/bin/activate
bake() { [ -f b3d/k3d/$1/bakedone ] || { python b3d/k3d.py $1 bake 1280 640 14 2>&1 | grep -E "BAKE|rror" >> b3d/k3d/queue2.log && touch b3d/k3d/$1/bakedone; }; }
hero() { [ -f b3d/hero/$1_wide/done ] || { python b3d/hero.py $1 1920 1080 26 wide 2>&1 | grep -E "HERO|rror" >> b3d/hero/queue1.log; touch b3d/hero/$1_wide/done; }; }
bake chene; bake clair; hero clair
echo ALLDONE4 >> b3d/hero/queue1.log
