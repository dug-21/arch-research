#!/bin/sh
# The ENTIRE manual enrollment of a third checkout onto an existing slug (testplatform), per-repo config only.
# Step 1 (owner/server side, NOT scripted, attested): obtain the slug's client bundle at ~/.unimatrix/<slug>/host.bundle.
# Step 2: write <repo>/opencode.json from the template, setting UNIMATRIX_PROJECT_ROOT to the checkout's absolute path.
# usage: enroll_c.sh <repo_dir> <template opencode.json> <template_root_path>
set -eu
REPO=$1; TPL=$2; TROOT=$3
ROOT=$(cd "$REPO" && pwd -P)
sed "s#$TROOT#$ROOT#" "$TPL" > "$REPO/opencode.json"
