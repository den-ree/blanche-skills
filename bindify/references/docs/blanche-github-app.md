# Blanche GitHub App (compatibility)

Bindify agent PR authorship is documented in **`github-app.md`**.

This file remains so older links and runbooks keep working:

- Prefer env vars `BINDIFY_GITHUB_APP_*`
- Legacy `BLANCHE_GITHUB_APP_*` names are still accepted by `github_app_token.py`
- Script entry `blanche_gh_token.py` forwards to `github_app_token.py`
- If your App slug is still `blanche`, record that slug in tracking `project/profile.md` **Agents** and keep using your existing secrets

Canonical setup: `[[github-app.md]]`.
