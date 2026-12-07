#!/usr/bin/env python3
"""Regenerate the addon snapshot from the requested Raider.IO Retail season."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import sys
import time
import tempfile
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

API = "https://raider.io/api/v1/mythic-plus/"
REGION = "world"
OUTPUT = Path(__file__).resolve().parents[1] / "Data" / "RankingsSnapshot.lua"


def fetch(endpoint, **params):
    url = API + endpoint + "?" + urlencode(params)
    request = Request(url, headers={"User-Agent": "MrMythicalLeaderboard/1"})
    for attempt in range(3):
        try:
            with urlopen(request, timeout=30) as response:
                return json.load(response)
        except (URLError, TimeoutError) as error:
            if attempt == 2 or (isinstance(error, HTTPError) and error.code not in (429, 500, 502, 503, 504)):
                raise
            time.sleep(2 ** attempt)


def timestamp(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def read_rankings(season, dungeon, now):
    slug = dungeon["slug"]
    rankings = fetch("runs", season=season["slug"], region=REGION, dungeon=slug, page=0)["rankings"]
    if not rankings:
        return []
    ranking = rankings[0]
    run = ranking["run"]
    completed = timestamp(run["completed_at"])
    earliest = min(timestamp(start) for start in season["starts"].values() if start)
    if (ranking["rank"] != 1 or run["season"] != season["slug"]
            or run["dungeon"]["slug"] != slug
            or run["dungeon"]["map_challenge_mode_id"] != dungeon["challenge_mode_id"]
            or run["status"] != "finished" or not earliest <= completed <= now):
        raise ValueError(f"{slug}: Raider.IO returned an inconsistent or out-of-season run")
    return [{
        "rank": ranking["rank"], "score": ranking["score"], "level": run["mythic_level"],
        "time": run["clear_time_ms"], "keystoneTime": run["keystone_time_ms"],
        "chests": run["num_chests"], "completedAt": run["completed_at"],
        "roster": [
            {"name": char["name"], "class": char["class"]["name"],
             "spec": char["spec"]["name"], "realm": char["realm"]["name"],
             "level": char["level"]}
            for char in (member["character"] for member in run["roster"])
        ],
    }]


def lua(value, level=0):
    if isinstance(value, str):
        # Lua 5.1 accepts double-quoted UTF-8 bytes and decimal control escapes.
        escapes = {'"': '\\"', '\\': '\\\\', '\n': '\\n', '\r': '\\r', '\t': '\\t'}
        return '"' + "".join(escapes.get(c, f"\\{ord(c):03d}" if ord(c) < 32 or ord(c) == 127 else c)
                             for c in value) + '"'
    if isinstance(value, (int, float)):
        return json.dumps(value, allow_nan=False)
    if isinstance(value, dict):
        if not value:
            return "{}"
        indent = "  " * (level + 1)
        return "{\n" + "".join(
            f"{indent}[{lua(k)}] = {lua(v, level + 1)},\n" for k, v in value.items()
        ) + "  " * level + "}"
    if isinstance(value, list):
        if not value:
            return "{}"
        indent = "  " * (level + 1)
        return "{\n" + "".join(f"{indent}{lua(v, level + 1)},\n" for v in value) + "  " * level + "}"
    raise TypeError(f"Unsupported Lua value: {type(value)}")


def make_snapshot(expansion, season_slug, now):
    seasons = fetch("static-data", expansion_id=expansion)["seasons"]
    main_seasons = [s for s in seasons if s["is_main_season"]]
    if season_slug:
        season = next((s for s in main_seasons if s["slug"] == season_slug), None)
    else:
        # The world ranking spans regions, whose seasons usually start a day apart.
        def first_start(s):
            return min(timestamp(start) for start in s["starts"].values() if start)

        active = [
            s for s in main_seasons
            if first_start(s) <= now
            and any(timestamp(end) > now for end in s["ends"].values() if end)
        ]
        season = max(active, key=first_start, default=None)
    if season is None:
        raise ValueError(f"No matching main season ({season_slug or 'active'}) in expansion {expansion}")
    season_slug = season["slug"]
    dungeons = season["dungeons"]
    ids = {d["challenge_mode_id"] for d in dungeons}
    slugs = {d["slug"] for d in dungeons}
    if (not dungeons or len(ids) != len(dungeons) or len(slugs) != len(dungeons)
            or any(not isinstance(i, int) or i <= 0 for i in ids)
            or any(not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", s) for s in slugs)):
        raise ValueError("Invalid or duplicate dungeon mappings")
    data = {}
    for dungeon in sorted(dungeons, key=lambda d: d["challenge_mode_id"]):
        data[dungeon["challenge_mode_id"]] = {
            "slug": dungeon["slug"], "name": dungeon["name"],
            "runs": read_rankings(season, dungeon, now),
        }
    if not any(d["runs"] for d in data.values()):
        raise ValueError("Refusing to overwrite the addon snapshot: no current-season runs")
    return {"season": season_slug, "lastUpdated": int(now.timestamp()), "dungeons": data}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expansion", type=int, required=True, help="Raider.IO expansion ID")
    parser.add_argument("--season", help="Raider.IO main-season slug; default: latest active season")
    args = parser.parse_args()
    try:
        snapshot = make_snapshot(args.expansion, args.season, datetime.now(timezone.utc))
        contents = ("-- Generated by scripts/refresh_leaderboard.py; do not edit.\n"
                    "MrMythicalLeaderboard = MrMythicalLeaderboard or {}\n"
                    f"MrMythicalLeaderboard.Data = {lua(snapshot)}\n")
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="\n",
                                         dir=OUTPUT.parent, delete=False) as handle:
            temp = Path(handle.name)
            handle.write(contents)
        try:
            temp.replace(OUTPUT)
        finally:
            temp.unlink(missing_ok=True)
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"Leaderboard refresh failed: {error}", file=sys.stderr)
        return 1
    count = sum(bool(d["runs"]) for d in snapshot["dungeons"].values())
    print(f"{snapshot['season']}: {count}/{len(snapshot['dungeons'])} dungeons have a ranked run")
    return 0


if __name__ == "__main__":
    sys.exit(main())
