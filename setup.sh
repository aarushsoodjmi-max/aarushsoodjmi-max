#!/usr/bin/env bash
# One-shot setup: builds real stats, creates <you>/<you>, pushes this profile, kicks off the workflows.
# Needs GitHub CLI (https://cli.github.com), python3 and a login:  gh auth login
set -euo pipefail

command -v gh >/dev/null || { echo "Install GitHub CLI first: https://cli.github.com"; exit 1; }
command -v python3 >/dev/null || { echo "python3 is required"; exit 1; }
gh auth status >/dev/null 2>&1 || gh auth login

USER_NAME=$(gh api user -q .login)
echo "→ setting up profile for $USER_NAME"

echo "→ generating stats (falls back to placeholders if it fails)"
python3 -m pip install -q --user fonttools brotli 2>/dev/null || python3 -m pip install -q --break-system-packages fonttools brotli || true
if ! PROFILE_USER="$USER_NAME" GH_TOKEN="$(gh auth token)" python3 scripts/generate_stats.py; then
  python3 scripts/generate_stats.py --placeholder || true
fi

rm -rf .git
git init -q -b main
git add -A
git commit -q -m "feat: profile readme"

if gh repo view "$USER_NAME/$USER_NAME" >/dev/null 2>&1; then
  echo "repo already exists, force-pushing over it (your old README will be replaced)"
  git remote add origin "https://github.com/$USER_NAME/$USER_NAME.git"
  git push -f -u origin main
else
  gh repo create "$USER_NAME/$USER_NAME" --public --source=. --remote=origin --push --description "✦ profile readme"
fi

# Org + private stats need a token the Actions runner can use.
read -r -p "Store your gh login token as the PROFILE_TOKEN secret so org/private stats refresh automatically? [y/N] " yn
if [[ "$yn" =~ ^[Yy]$ ]]; then
  gh auth token | gh secret set PROFILE_TOKEN -R "$USER_NAME/$USER_NAME"
  echo "  saved. (If org stats stay empty: gh auth refresh -s read:org, then re-run this step.)"
fi

echo "→ kicking off workflows"
sleep 3
gh workflow run snake.yml -R "$USER_NAME/$USER_NAME" || echo "run 'Generate snake' manually from the Actions tab"
gh workflow run stats.yml -R "$USER_NAME/$USER_NAME" || echo "run 'Update stats' manually from the Actions tab"
echo "done → https://github.com/$USER_NAME"
