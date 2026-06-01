#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_ROOT"

if [[ -z "${VIRTUAL_ENV:-}" ]]; then
  echo "ERROR: Please activate your virtual environment first: source venv/bin/activate"
  exit 1
fi

rm -rf build/self_healer_package
mkdir -p build/self_healer_package
mkdir -p terraform/build

cp src/lambda/self_healer/app.py build/self_healer_package/
pip install -r src/lambda/self_healer/requirements.txt -t build/self_healer_package

echo "Lambda package built at build/self_healer_package"
