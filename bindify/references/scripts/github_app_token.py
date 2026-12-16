#!/usr/bin/env python3
"""Mint a short-lived GitHub App installation token for agent PR authorship.

Agents call this before `gh pr create` so the PR author is `<app-slug>[bot]`
and a human can review/approve.

Required env (BINDIFY_* preferred; BLANCHE_* accepted as legacy aliases):
  BINDIFY_GITHUB_APP_ID / BLANCHE_GITHUB_APP_ID
  BINDIFY_GITHUB_APP_PRIVATE_KEY or _PATH
    (or BLANCHE_GITHUB_APP_PRIVATE_KEY / _PATH)

Optional env:
  BINDIFY_GITHUB_APP_INSTALLATION_ID / BLANCHE_GITHUB_APP_INSTALLATION_ID

Usage:
  python3 github_app_token.py
  python3 github_app_token.py --repo owner/name
  GH_TOKEN="$(python3 github_app_token.py)" gh pr create ...

Prints the token to stdout only. Expires in ~1 hour.
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path


API = "https://api.github.com"
API_VERSION = "2022-11-28"
PROG = "github_app_token"


def die(msg: str, code: int = 1) -> None:
    print(f"{PROG}: {msg}", file=sys.stderr)
    raise SystemExit(code)


def env_first(*names: str) -> str:
    for name in names:
        value = os.environ.get(name, "").strip()
        if value:
            return value
    return ""


def b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def load_private_key() -> Path:
    path = env_first(
        "BINDIFY_GITHUB_APP_PRIVATE_KEY_PATH",
        "BLANCHE_GITHUB_APP_PRIVATE_KEY_PATH",
    )
    pem = env_first(
        "BINDIFY_GITHUB_APP_PRIVATE_KEY",
        "BLANCHE_GITHUB_APP_PRIVATE_KEY",
    )
    if path:
        p = Path(path).expanduser()
        if not p.is_file():
            die(f"private key file not found: {p}")
        return p
    if pem:
        # Normalize escaped newlines from secret stores
        text = pem.replace("\\n", "\n")
        if "BEGIN" not in text:
            die(
                "BINDIFY_GITHUB_APP_PRIVATE_KEY / BLANCHE_GITHUB_APP_PRIVATE_KEY "
                "does not look like a PEM"
            )
        tmp = Path(os.environ.get("TMPDIR", "/tmp")) / f"bindify-app-key-{os.getpid()}.pem"
        tmp.write_text(text if text.endswith("\n") else text + "\n", encoding="utf-8")
        tmp.chmod(0o600)
        return tmp
    die(
        "set BINDIFY_GITHUB_APP_PRIVATE_KEY or BINDIFY_GITHUB_APP_PRIVATE_KEY_PATH "
        "(BLANCHE_* aliases still work)"
    )


def make_jwt(app_id: str, key_path: Path) -> str:
    now = int(time.time())
    header = b64url(json.dumps({"alg": "RS256", "typ": "JWT"}, separators=(",", ":")).encode())
    payload = b64url(
        json.dumps(
            {"iat": now - 60, "exp": now + 540, "iss": app_id},
            separators=(",", ":"),
        ).encode()
    )
    signing_input = f"{header}.{payload}".encode()
    try:
        signature = subprocess.check_output(
            ["openssl", "dgst", "-sha256", "-sign", str(key_path)],
            input=signing_input,
            stderr=subprocess.PIPE,
        )
    except FileNotFoundError:
        die("openssl not found on PATH (needed to sign the App JWT)")
    except subprocess.CalledProcessError as e:
        err = e.stderr.decode("utf-8", errors="replace").strip()
        die(f"openssl sign failed: {err or e}")
    return f"{header}.{payload}.{b64url(signature)}"


def api_request(url: str, token: str, method: str = "GET", body: dict | None = None) -> dict:
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(
        url,
        data=data,
        method=method,
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "X-GitHub-Api-Version": API_VERSION,
            "User-Agent": "bindify-github-app-token",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = resp.read().decode()
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", errors="replace")
        die(f"GitHub API {method} {url} failed ({e.code}): {detail}")
    except urllib.error.URLError as e:
        die(f"GitHub API network error: {e}")


def git_remote_repo() -> str | None:
    try:
        url = subprocess.check_output(
            ["git", "remote", "get-url", "origin"],
            stderr=subprocess.DEVNULL,
            text=True,
        ).strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return None
    # git@github.com:owner/repo.git  or  https://github.com/owner/repo.git
    if url.endswith(".git"):
        url = url[:-4]
    if "github.com" not in url:
        return None
    if url.startswith("git@"):
        path = url.split(":", 1)[-1]
    else:
        path = url.split("github.com/", 1)[-1]
    parts = path.strip("/").split("/")
    if len(parts) < 2:
        return None
    return f"{parts[0]}/{parts[1]}"


def resolve_installation_id(jwt: str, repo: str | None) -> int:
    cached = env_first(
        "BINDIFY_GITHUB_APP_INSTALLATION_ID",
        "BLANCHE_GITHUB_APP_INSTALLATION_ID",
    )
    if cached:
        try:
            return int(cached)
        except ValueError:
            die(
                "BINDIFY_GITHUB_APP_INSTALLATION_ID / "
                "BLANCHE_GITHUB_APP_INSTALLATION_ID must be an integer"
            )

    if repo:
        owner, _, name = repo.partition("/")
        if not owner or not name:
            die(f"invalid --repo value: {repo!r} (expected owner/name)")
        data = api_request(f"{API}/repos/{owner}/{name}/installation", jwt)
        return int(data["id"])

    installations = api_request(f"{API}/app/installations", jwt)
    if not isinstance(installations, list) or not installations:
        die("app has no installations — install it on your account/org first")
    if len(installations) > 1:
        accounts = ", ".join(
            f"{i.get('account', {}).get('login', '?')}({i['id']})" for i in installations
        )
        die(
            "multiple installations found; set BINDIFY_GITHUB_APP_INSTALLATION_ID "
            f"(or BLANCHE_*) or pass --repo owner/name. Installations: {accounts}"
        )
    return int(installations[0]["id"])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--repo",
        help="owner/name used to resolve the installation (default: git origin)",
    )
    args = parser.parse_args()

    app_id = env_first("BINDIFY_GITHUB_APP_ID", "BLANCHE_GITHUB_APP_ID")
    if not app_id:
        die("BINDIFY_GITHUB_APP_ID is required (BLANCHE_GITHUB_APP_ID still works)")

    key_path = load_private_key()
    tmp_key = key_path.name.startswith("bindify-app-key-")
    try:
        jwt = make_jwt(app_id, key_path)
        repo = args.repo or git_remote_repo()
        installation_id = resolve_installation_id(jwt, repo)
        token_resp = api_request(
            f"{API}/app/installations/{installation_id}/access_tokens",
            jwt,
            method="POST",
            body={},
        )
        token = token_resp.get("token")
        if not token:
            die(f"no token in response: {token_resp}")
        print(token)
    finally:
        if tmp_key:
            try:
                key_path.unlink(missing_ok=True)
            except OSError:
                pass


if __name__ == "__main__":
    main()
