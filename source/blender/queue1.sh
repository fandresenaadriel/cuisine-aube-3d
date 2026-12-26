#!/bin/bash
cd /home/claude/work && . bpyenv/bin/activate
for k in ligne arche noyer onyx quartz foret chene clair; do
  [ -f b3d/hero/${k}_wide/done ] && continue
  python b3d/hero.py $k 1920 1080 40 wide 2>&1 | grep -E "GROUP|HERO|rror" >> b3d/hero/queue1.log
  touch b3d/hero/${k}_wide/done
done
echo ALLDONE >> b3d/hero/queue1.log
