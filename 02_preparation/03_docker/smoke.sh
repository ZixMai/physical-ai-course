#!/bin/bash
set -eu
for path in / /api/tasks/ /admin/login/ /static/admin/css/base.css; do
  curl -fsS -o /dev/null -w "%{http_code} %{content_type} $path\n" "http://127.0.0.1:18090$path"
done
