# GitHub App for agent PRs

Agent PRs must be authored by a **GitHub App bot** (`<slug>[bot]`) so a human can review and approve them. Bindify uses **one GitHub App you own**, installed on your user or org (ideally all repos). Agents mint a short-lived installation token before every `gh pr create`.

This is not a machine-user PAT. Commit `--author` is optional cosmetic identity from tracking `project/profile.md`; **GitHub PR author** comes from the App token.

Record the App slug under **Agents** in `project/profile.md` via `configure-project`.

---

## One-time setup

### 1. Register the app

1. GitHub → **Settings → Developer settings → GitHub Apps → New GitHub App**  
   (or **Organization settings → Developer settings → GitHub Apps** if the org owns it)
2. **GitHub App name:** pick a unique slug (login becomes `<slug>[bot]`)
3. **Homepage URL:** anything you control (e.g. your org or Bindify repo URL)
4. **Webhook:** uncheck **Active** (not required for PR create)
5. **Repository permissions:**
   - **Contents:** Read and write
   - **Pull requests:** Read and write
   - **Metadata:** Read-only (default)
6. **Where can this GitHub App be installed?**  
   - **Only on this account** — fine for a single owner  
   - **Any account** — optional; still only *you* hold the private key
7. Create the app. Copy the **App ID** (number at the top of the app settings page).

### 2. Private key

On the app settings page → **Private keys → Generate a private key**.  
Download the `.pem`. Store it in a secret manager / agent secrets — never commit it.

### 3. Install on your account or org

App settings → **Install App** → choose the account/org →  
prefer **All repositories** so new repos work without another click.  
After install, the URL ends with `/installations/<id>` — that number is the **Installation ID** (optional to save; the helper can resolve it from a repo).

### 4. Put secrets where agents run

| Env | Required | Value |
|---|---|---|
| `BINDIFY_GITHUB_APP_ID` | yes | App ID |
| `BINDIFY_GITHUB_APP_PRIVATE_KEY_PATH` | one of | Absolute path to the `.pem` |
| `BINDIFY_GITHUB_APP_PRIVATE_KEY` | one of | PEM text (use `\n` for newlines if the store is single-line) |
| `BINDIFY_GITHUB_APP_INSTALLATION_ID` | no | Installation ID (needed only if the app is installed on multiple accounts) |

**Legacy aliases:** `BLANCHE_GITHUB_APP_ID`, `BLANCHE_GITHUB_APP_PRIVATE_KEY`, `BLANCHE_GITHUB_APP_PRIVATE_KEY_PATH`, `BLANCHE_GITHUB_APP_INSTALLATION_ID` still work. Prefer `BINDIFY_*` for new setups.

Places that work:

- Cursor / agent secrets (user or team)
- Shell profile / direnv (local only)
- Org secret vault shared with your machines

You do **not** need per-repo secrets when the app is installed with “All repositories”.

### 5. Smoke test

From any cloned repo the app can access:

```bash
python3 <bindify-skill>/references/scripts/github_app_token.py --repo <owner>/<repo>
# prints a token (ghs_...) — do not paste it into chat logs

GH_TOKEN="$(python3 <bindify-skill>/references/scripts/github_app_token.py)" \
  gh api user --jq .login
# expect: <your-app-slug>[bot]
```

Legacy script path `blanche_gh_token.py` still forwards to the same helper.

---

## Adding another repo

| Install mode | What you do |
|---|---|
| **All repositories** | Nothing. New repos under that account/org already work. |
| **Only select repositories** | App install settings → add the repo (one click). |

No new secrets. Same App ID + key everywhere.

---

## How agents open PRs

Canonical pattern (used by `publish-plan`, `review-plan`, `publish-bindify-pr`):

```bash
# Resolve SCRIPT to this skill's references/scripts/github_app_token.py
AGENT_TOKEN="$(python3 "$SCRIPT")"
GH_TOKEN="$AGENT_TOKEN" gh pr create ...
GH_TOKEN="$AGENT_TOKEN" gh pr view <n> --json author --jq .author.login
# must end with [bot] for your app slug
```

If App credentials are missing, **stop** — do not fall back to the human's `gh` login.

Token lifetime is about **one hour**. Mint a fresh one per PR-create (or per agent turn that creates a PR).

`gh pr ready`, comments, and merges can use the human's `gh` auth; only **create** must be the app so the author is `<slug>[bot]`.

Optional commit `--author` comes from `project/profile.md` **Agents → Commit author override**. When blank, use the existing git identity without running `git config`.

---

## Related

- Skill hard rule: configured App owns agent PRs (`SKILL.md`)
- Helper: `references/scripts/github_app_token.py` (legacy: `blanche_gh_token.py`)
- Compat note: `references/docs/blanche-github-app.md`
- Commands: `publish-plan`, `review-plan`, `publish-bindify-pr`, `abandon-plan`
- Roles: `references/docs/roles-triggers-and-handoffs.md`
