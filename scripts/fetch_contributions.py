#!/usr/bin/env python3
"""Fetch a GitHub user's rolling 365-day contribution calendar via GraphQL into data/contributions.json.

Uses only the Python 3 standard library. Expects GITHUB_TOKEN and USERNAME env vars.
"""

from __future__ import annotations

import json
import os
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_FILE = ROOT / "data" / "contributions.json"

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            contributionCount
            contributionLevel
          }
        }
      }
    }
  }
}
"""


def main() -> None:
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    username = os.environ.get("USERNAME", "RioSudrajat").strip()
    if not token:
        print("Error: GITHUB_TOKEN environment variable is required.", file=sys.stderr)
        sys.exit(1)

    payload = json.dumps({"query": QUERY, "variables": {"login": username}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": f"{username}-profile-builder",
        },
        method="POST",
    )

    with urllib.request.urlopen(req, timeout=30) as resp:
        body = json.loads(resp.read().decode("utf-8"))

    if "errors" in body:
        print(f"GraphQL error: {body['errors']}", file=sys.stderr)
        sys.exit(1)

    cal = body["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    days = [
        {
            "date": day["date"],
            "count": day["contributionCount"],
            "level": day["contributionLevel"],
        }
        for week in cal["weeks"]
        for day in week["contributionDays"]
    ]

    result = {
        "total_contributions": cal["totalContributions"],
        "days": days,
    }
    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUT_FILE.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"Saved {OUT_FILE.relative_to(ROOT)} ({result['total_contributions']} contributions across {len(days)} days)")


if __name__ == "__main__":
    main()
