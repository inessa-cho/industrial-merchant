#!/bin/sh
# Rebuild all content data from the git-ignored raw cache (data/raw/) and validate it.
# Collection itself (network) is separate: python3 scripts/corpus/collect_rss.py
set -e
cd "$(dirname "$0")/.."
python3 -I scripts/corpus/build_corpus.py
python3 -I scripts/economy/rank_commodities.py > /dev/null
python3 -I scripts/economy/build_economy.py
python3 -I scripts/news/build_episodes.py
python3 -I scripts/prompts/build_midjourney_prompts.py
python3 -I scripts/flip/prepare_flip_jobs.py
python3 -I scripts/validate/validate_data.py | tail -1
python3 -I scripts/reports/render_reports.py
