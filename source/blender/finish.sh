#!/bin/bash
# after a render: exact depth, packing ; after a bake: denoise, packing
cd /home/claude/work
for k in "$@"; do
  if [ -f b3d/hero/${k}_wide/done ] && [ ! -f b3d/hero/${k}_wide/packed ]; then
    bpyenv/bin/python b3d/exr2npy.py b3d/hero/${k}_wide 2>&1 | grep $k; bpyenv/bin/python b3d/zpass.py $k 2>&1 | grep -E "^Z|rror:"; python3 b3d/pack_hero.py $k | cut -c1-140 && touch b3d/hero/${k}_wide/packed
  fi
  if [ -f b3d/k3d/$k/bakedone ] && [ ! -f b3d/k3d/$k/packed ]; then
    python3 b3d/aux.py $k; bpyenv/bin/python b3d/denoise.py $k 2>&1 | grep -E "DN" | tail -1; python3 b3d/pack3d.py $k | cut -c1-150 && touch b3d/k3d/$k/packed
  fi
done
python3 src/kdata.py; python3 src/looks.py >/dev/null; cd src && python3 build.py | tail -1
