#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/../.."
python -m visionlab.cli monitor --interval 3
