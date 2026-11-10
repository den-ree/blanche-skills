# Blanche GitHub App (model 1 — your org)

Agent PRs must be authored by `blanche[bot]` so you can review and approve them. Bindify uses **one GitHub App you own**, installed on your user or org (ideally all repos). Agents mint a short-lived installation token before every `gh pr create`.

This is not a machine-user PAT. Commit `--author` stays cosmetic; **GitHub PR author** comes from the App token.

---

## One-time setup

### 1. Register the app

1. GitHub → **Settings → Developer settings → GitHub Apps → New GitHub App**  
   (or **Organization settings → Developer settings → GitHub Apps** if the org owns it)
2. **GitHub App name:** `blanche` (must be globally unique; slug becomes `blanche[bot]`)
3. **Homepage URL:** anything you control (e.g. your org or Bindify repo URL)
4. **Webhook:** uncheck **Active** (not required for PR create)
5. **Repository permissions:**
   - **Contents:** Read and write
   - **Pull requests:** Read and write
   - **Metadata:** Read-only (default)
6. **Where can this GitHub App be installed?**  
   - **Only on this account** — fine for model 1  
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
| `BLANCHE_GITHUB_APP_ID` | yes | App ID |
| `BLANCHE_GITHUB_APP_PRIVATE_KEY_PATH` | one of | Absolute path to the `.pem` |
| `BLANCHE_GITHUB_APP_PRIVATE_KEY` | one of | PEM text (use `\n` for newlines if the store is single-line) |
| `BLANCHE_GITHUB_APP_INSTALLATION_ID` | no | Installation ID (needed only if the app is installed on multiple accounts) |

Places that work for model 1:

- Cursor / agent secrets (user or team)
- Shell profile / direnv (local only)
- Org secret vault shared with your machines

You do **not** need per-repo secrets when the app is installed with “All repositories”.

### 5. Smoke test

From any cloned repo the app can access:

```bash
python3 <bindify-skill>/references/scripts/blanche_gh_token.py --repo <owner>/<repo>
# prints a token (ghs_...) — do not paste it into chat logs

GH_TOKEN="$(python3 <bindify-skill>/references/scripts/blanche_gh_token.py)" \
  gh api user --jq .login
# expect: blanche[bot]  (or <your-app-slug>[bot])
```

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
# Resolve SCRIPT to this skill's references/scripts/blanche_gh_token.py
BLANCHE_TOKEN="$(python3 "$SCRIPT")"
GH_TOKEN="$BLANCHE_TOKEN" gh pr create ...
GH_TOKEN="$BLANCHE_TOKEN" gh pr view <n> --json author --jq .author.login
# must end with [bot] for your app slug (e.g. blanche[bot])
```

If App credentials are missing, **stop** — do not fall back to the human's `gh` login.

Token lifetime is about **one hour**. Mint a fresh one per PR-create (or per agent turn that creates a PR).

`gh pr ready`, comments, and merges can use the human's `gh` auth; only **create** must be the app so the author is `blanche[bot]`.

---

## Related

- Skill hard rule: Blanche owns agent PRs (`SKILL.md`)
- Helper: `references/scripts/blanche_gh_token.py`
- Commands: `publish-plan`, `review-plan`, `publish-bindify-pr`
