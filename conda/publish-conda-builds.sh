#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
# Avoid failures fetching sharded channel metadata; allow an explicit override.
export CONDA_REPODATA_USE_SHARDS="${CONDA_REPODATA_USE_SHARDS:-false}"
bash conda/conda.env.build
bash conda/conda.env.publish
