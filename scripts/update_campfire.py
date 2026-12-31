"""Fetch @Hoangg06sv's last 84 days of GitHub contributions and regenerate assets/campfire.svg.
Zero external packages required (uses Python stdlib urllib + json).
"""

import json
import os
import sys
import urllib.request
from datetime import date, timedelta
from pathlib import Path

from render_campfire import render

USERNAME = os.environ.get("GITHUB_USERNAME", "Hoangg06sv")
GRAPHQL_URL = "https://api.github.com/graphql"
QUERY = """
query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) {
      contributionCalendar {
        weeks {
          contributionDays {
            date
            contributionCount
          }
        }
      }
    }
  }
}
"""


def fetch_last_84_days(token: str) -> list[tuple[str, int]]:
    today = date.today()
    start = today - timedelta(days=83)
    payload = json.dumps(
        {
            "query": QUERY,
            "variables": {
                "login": USERNAME,
                "from": f"{start.isoformat()}T00:00:00Z",
                "to": f"{today.isoformat()}T23:59:59Z",
            },
        }
    ).encode("utf-8")

    req = urllib.request.Request(
        GRAPHQL_URL,
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "Hoangg06sv-Campfire-Chronicles",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    if "errors" in data:
        raise RuntimeError(f"GitHub GraphQL errors: {data['errors']}")

    weeks = (
        data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    )
    by_date: dict[str, int] = {}
    for week in weeks:
        for day in week["contributionDays"]:
            by_date[day["date"]] = int(day["contributionCount"])

    return [
        ((start + timedelta(days=i)).isoformat(), by_date.get((start + timedelta(days=i)).isoformat(), 0))
        for i in range(84)
    ]


def main() -> None:
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not token:
        print("Missing GITHUB_TOKEN environment variable.", file=sys.stderr)
        sys.exit(1)

    days = fetch_last_84_days(token)
    svg = render(days)
    out_path = Path(__file__).resolve().parent.parent / "assets" / "campfire.svg"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(svg, encoding="utf-8")
    print(f"Updated {out_path} ({len(svg):,} bytes)")


if __name__ == "__main__":
    main()
