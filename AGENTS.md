Before doing any work in this repo, read README.md. It lists the current report version, the decisions already made, the working rules, and the open items still to check.

Never commit or push anything in `Journal-version/` to the shared repo (SP, 17 Dec 2026). It is in `.gitignore`, and local pre-commit and pre-push hooks block it. Its 29 files that were tracked earlier must be removed from the index with `git rm -r --cached Journal-version` (the local files stay).
