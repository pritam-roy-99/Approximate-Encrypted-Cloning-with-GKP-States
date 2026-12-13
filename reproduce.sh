#!/usr/bin/env bash
# Reproducibility entry point. Run from any directory.
set -euo pipefail
cd "$(dirname "$0")"
case "${1:---check}" in
  --check)
    python validation/check_additional.py
    python -m compileall -q code validation run_notebooks.py
    python verify_archive.py --manifest-only
    ;;
  --plots)
    python run_notebooks.py plots
    ;;
  --lossless)
    python run_notebooks.py gaussian-and-lossless
    ;;
  --direct-loss)
    python run_notebooks.py direct-loss
    ;;
  --full)
    python run_notebooks.py main
    ;;
  *) echo "Usage: bash reproduce.sh [--check|--plots|--lossless|--direct-loss|--full]" >&2; exit 2;;
esac
