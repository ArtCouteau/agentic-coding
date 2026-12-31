#!/bin/sh
# Git pre-push hook: refuse to update or delete the main branch of the remote.
while read -r _ _ branch _; do
  case "$branch" in
    refs/heads/main | refs/heads/master)
      echo "Blocked: this would update $branch. Push a branch and open a PR." >&2
      exit 1
      ;;
  esac
done
