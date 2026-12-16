#!/usr/bin/env bash
# Adds descriptions + topics to your repos. Skips any repo that doesn't exist (no more aborting halfway).
# Needs: gh auth login
set -uo pipefail
O=$(gh api user -q .login)

edit() {  # edit <repo> <description> <topic...>
  local repo=$1 desc=$2; shift 2
  if ! gh repo view "$O/$repo" >/dev/null 2>&1; then echo "skip   $repo (not found or no access)"; return; fi
  local args=(--description "$desc")
  for t in "$@"; do args+=(--add-topic "$t"); done
  gh repo edit "$O/$repo" "${args[@]}" && echo "ok     $repo"
}

edit aether      "Linux-kernel-based OS with its own desktop environment, .aether package manager and ELF compatibility" operating-system linux kernel desktop-environment package-manager
edit hawkeye-soc "Security operations platform: real-time detection, playbook approvals, ML scoring and AI-assisted incident reports" soc cybersecurity python docker machine-learning
edit saveup      "Savings application with a FastAPI + MySQL backend" fastapi mysql python fintech
# private repo: only edited if it exists under this name
edit aether-project-manager "Local-first dev command center (Tauri 2, React, Rust) with a multi-agent workflow" tauri rust react ai-agents

echo
echo "Still blank: godavri_freights, mazhai-cover. Add one with:"
echo "  gh repo edit $O/<repo> --description \"...\""

# profile bio (shows under your name)
gh api -X PATCH user -f bio="CS @ VIT Chennai · building Aether OS, security tooling & local-first dev tools" >/dev/null && echo "ok     profile bio"
