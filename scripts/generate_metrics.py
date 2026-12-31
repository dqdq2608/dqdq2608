#!/usr/bin/env python3
"""Render accessible, theme-matched SVGs from public repository metadata."""
import argparse
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from html import escape
import json
import os
from pathlib import Path
import urllib.request
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
THEMES = {
    "dark": dict(bg="#181825", panel="#1e1e2e", border="#45475a", text="#cdd6f4", muted="#a6adc8", green="#a6e3a1", blue="#89b4fa", purple="#cba6f7", track="#313244"),
    "light": dict(bg="#eff1f5", panel="#ffffff", border="#bcc0cc", text="#4c4f69", muted="#5c5f77", green="#287b45", blue="#1e66b5", purple="#8839b3", track="#dce0e8"),
}
FONT = "ui-monospace, SFMono-Regular, Consolas, Liberation Mono, monospace"


def fetch_repos(user):
    # Unauthenticated public API deliberately avoids private repository data and
    # makes local usage identical to CI. 100 repos per page; at most ~2 calls here.
    page, result = 1, []
    while True:
        url = f"https://api.github.com/users/{quote(user, safe='')}/repos?per_page=100&page={page}&type=owner"
        req = urllib.request.Request(url, headers={
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "dqdq2608-profile-metrics",
        })
        with urllib.request.urlopen(req, timeout=30) as response:
            batch = json.load(response)
        if not isinstance(batch, list):
            raise ValueError("Expected a repository array")
        result.extend(batch)
        if len(batch) < 100:
            return result
        page += 1


def summarize(repos, user, as_of):
    # Exclude forks, private repos and the profile repo itself; archived
    # projects remain in totals but are never classified as active.
    owned = [r for r in repos if not r.get("private") and not r.get("fork")
             and r.get("name", "").casefold() != user.casefold()]
    cutoff = as_of - timedelta(days=89)
    def recent(repo):
        pushed = repo.get("pushed_at")
        return (not repo.get("archived") and bool(pushed)
                and cutoff <= datetime.fromisoformat(pushed.replace("Z", "+00:00")).date() <= as_of)
    lang = Counter(r["language"] for r in owned if r.get("language"))
    return len(owned), sum(recent(r) for r in owned), sorted(lang.items(), key=lambda kv: (-kv[1], kv[0].lower()))


def render(summary, as_of, theme):
    count, recent, languages = summary
    c = THEMES[theme]
    # Native SVG only: no network resources, scripts, HTML or disguised metrics.
    title = "Public project telemetry"
    desc = f"{count} owned public repositories (excluding profile and forks); {recent} pushed in past 90 calendar days. " + ", ".join(f"{n}: {v} repositories" for n, v in languages)
    def txt(x, y, s, color="text", size=15, extra=""):
        return f'<text x="{x}" y="{y}" fill="{c[color]}" font-size="{size}" {extra}>{escape(str(s))}</text>'
    p = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="860" height="238" viewBox="0 0 860 238" role="img" aria-labelledby="t d">',
        f'<title id="t">{title}</title><desc id="d">{escape(desc)}</desc>',
        f'<rect x="1" y="1" width="858" height="236" rx="13" fill="{c["bg"]}" stroke="{c["border"]}"/>',
        f'<g font-family="{FONT}">',
        txt(26, 31, "$ git portfolio --public", "green", 16, 'font-weight="bold"'),
        txt(834, 31, f"UTC {as_of.isoformat()}", "muted", 12, 'text-anchor="end"'),
        f'<rect x="26" y="50" width="190" height="140" rx="8" fill="{c["panel"]}" stroke="{c["border"]}"/>',
        f'<rect x="230" y="50" width="190" height="140" rx="8" fill="{c["panel"]}" stroke="{c["border"]}"/>',
        txt(42, 76, "PUBLIC PROJECTS", "muted", 12),
        txt(42, 130, count, "blue", 44, 'font-weight="bold"'),
        txt(42, 163, "Owned, non-fork", "muted", 12),
        txt(246, 76, "PUSHED / 90D", "muted", 12),
        txt(246, 130, recent, "green", 44, 'font-weight="bold"'),
        txt(246, 163, "Non-archived", "muted", 12),
        txt(444, 67, "PRIMARY LANGUAGES", "muted", 12),
    ]
    # Keep up to four rows; explicitly group additional languages as Other.
    rows = languages[:3] + ([("Other", sum(v for _, v in languages[3:]))] if len(languages) > 3 else [])
    total = sum(v for _, v in languages)
    if not rows:
        p.append(txt(444, 106, "No detected primary languages", "muted", 13))
    for i, (name, value) in enumerate(rows):
        y = 87 + 26*i
        short = name if len(name) <= 15 else name[:12] + "..."
        width = 185 * value / total
        p.extend([txt(444, y+10, short, "text", 13),
                  f'<rect x="585" y="{y}" width="185" height="10" rx="5" fill="{c["track"]}"/>',
                  f'<rect x="585" y="{y}" width="{width:.1f}" height="10" rx="5" fill="{c[("purple", "blue", "green", "muted")[i]]}"/>',
                  txt(834, y+10, value, "text", 13, 'text-anchor="end"')])
    p += [txt(26, 216, "Profile repository excluded · Languages counted per repository, not lines of code.", "muted", 12), "</g></svg>"]
    return "\n".join(p) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--user", default="dqdq2608")
    parser.add_argument("--snapshot", type=Path, help="Optional local JSON array for offline testing")
    parser.add_argument("--as-of", type=date.fromisoformat, default=datetime.now(timezone.utc).date())
    parser.add_argument("--output", type=Path, default=ROOT / "assets")
    args = parser.parse_args()
    repos = json.loads(args.snapshot.read_text()) if args.snapshot else fetch_repos(args.user)
    summary = summarize(repos, args.user, args.as_of)
    args.output.mkdir(parents=True, exist_ok=True)
    for theme in THEMES:
        (args.output / f"metrics-{theme}.svg").write_text(render(summary, args.as_of, theme), encoding="utf-8")


if __name__ == "__main__":
    main()
