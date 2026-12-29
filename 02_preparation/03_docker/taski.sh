#!/bin/bash
set -eu
cd "$(dirname "$0")"
if [ ! -e .env ]; then
  (umask 077; printf 'POSTGRES_PASSWORD=%s\nDJANGO_SECRET=%s\n' "$(openssl rand -hex 24)" "$(openssl rand -hex 32)" > .env)
fi
docker compose "$@"
