#!/bin/bash
set -eu
cd "$(dirname "$0")"
test ! -e upstream/logs/my_first_run
bash run.sh "$PWD/../../04_architecture/04_practice/train_local.py" --device cpu --seed 1 --max_iters 1001 --num_envs 256 --save_interval 50 --exp_name my_first_run > my_first_run.log 2>&1
