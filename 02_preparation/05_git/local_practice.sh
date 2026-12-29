#!/bin/bash
set -eu
base=$(mktemp -d)
echo "Временная площадка: $base"
git init -q --bare -b main "$base/origin.git"
git clone -q "$base/origin.git" "$base/work"
cd "$base/work"
mkdir venv
printf 'venv/\n' > .gitignore
printf 'print(1)\n' > new.py
git add .gitignore new.py
printf 'print(2)\n' > new.py
git status --short
git diff --staged
git diff
git -c user.name='Local exercise' -c user.email='local@example.invalid' commit -qm 'First version'
git push -q origin main
git --git-dir="$base/origin.git" show main:new.py
git check-ignore venv/
test "$(git --git-dir="$base/origin.git" show main:new.py)" = 'print(1)'
