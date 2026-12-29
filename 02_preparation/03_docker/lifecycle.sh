#!/bin/bash
# Все имена уникальны для запуска. Удаляются только собственные объекты.
set -eu
name="physical-ai-demo-$$"
image="hello-world:latest"
new_image=0
docker image inspect "$image" >/dev/null 2>&1 || new_image=1
docker run --rm "$image"
if [ "$new_image" = 1 ]; then docker image rm "$image"; fi
docker run -d --name "$name" -p 127.0.0.1::80 nginx:alpine
trap 'docker container rm -f "$name"' EXIT
docker port "$name"
docker exec "$name" touch /my-file
docker stop "$name"
docker start "$name"
docker exec "$name" test -f /my-file
echo "Файл доступен после stop/start"
