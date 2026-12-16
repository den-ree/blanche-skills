#!/usr/bin/env python3
"""Legacy entry point for github_app_token.py.

Prefers BINDIFY_* env vars; BLANCHE_* aliases still work.
Kept so existing runbooks and secrets keep functioning.
"""

from __future__ import annotations

import runpy
from pathlib import Path


if __name__ == "__main__":
    target = Path(__file__).with_name("github_app_token.py")
    runpy.run_path(str(target), run_name="__main__")
