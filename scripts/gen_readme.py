#!/usr/bin/env python3
"""Build README.md and RECORDS.md for the WRG-11 profile.

Two inputs:
  data/profile.json   hand-written wording, and the repositories to watch
  data/snapshot.json  facts read from GitHub, rewritten by this script

A run reads every source first and writes only if all of them answered. When
one does not, or when GitHub contradicts something already on record (an
advisory withdrawn, a merged template gone), nothing is written and the exit
code is 1: the profile keeps its last good state and the workflow turns red.
Recorded advisories, templates and projects are never dropped quietly.

What this cannot do: find the first advisory in a repository that is not under
"watch". GitHub's API cannot list advisories by credited reporter.

  python scripts/gen_readme.py            read GitHub, then rewrite the files
  python scripts/gen_readme.py --offline  rewrite the files from the snapshot

Standard library only.
"""
from __future__ import annotations

import collections
import html
import io
import json
import os
import re
import sys
import tarfile
import textwrap
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
USER = "WRG-11"
API = "https://api.github.com"
SIGMA_TAR = f"https://codeload.github.com/{USER}/wrg-sigma-rules/tar.gz/refs/heads/main"
TEMPLATES = "projectdiscovery/nuclei-templates"
CONTACT = "winstonrgsocial@gmail.com"
WIDTH = 70  # columns that fit a GitHub profile without a scroll bar
LATEST = 6  # rows shown in the README; RECORDS.md always has all of them
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


class Unreachable(Exception):
    """A source did not answer. Says nothing about the facts."""


class Contradiction(Exception):
    """A source answered, and the answer conflicts with what is on record."""


# --- reading GitHub ---------------------------------------------------------

def http_get(url: str, attempts: int = 3) -> bytes:
    token = os.environ.get("GH_TOKEN") if url.startswith(API + "/") else None
    reason = ""
    for attempt in range(attempts):
        headers = {"User-Agent": "profile-readme", "Accept": "application/vnd.github+json"}
        if token:
            headers["Authorization"] = f"Bearer {token}"
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as resp:
                return resp.read()
        except urllib.error.HTTPError as exc:
            if exc.code in (404, 410):
                raise Contradiction(f"{url} answered {exc.code}") from exc
            reason = f"HTTP {exc.code}"
            if exc.code in (401, 403) and token:
                token = None  # a workflow token can be refused on another owner's public data
                continue
        except OSError as exc:  # URLError and timeouts included
            reason = str(exc)
        if attempt < attempts - 1:
            time.sleep(2 ** attempt)
    raise Unreachable(f"{url}: {reason}")


def get_json(get, url: str):
    try:
        return json.loads(get(url))
    except ValueError as exc:
        raise Unreachable(f"{url}: not JSON") from exc


def get_pages(get, url: str) -> list:
    out: list = []
    for page in range(1, 51):
        batch = get_json(get, f"{url}?per_page=100&page={page}")
        if not isinstance(batch, list):
            raise Unreachable(f"{url}: expected a list")
        out += batch
        if len(batch) < 100:
            return out
    raise Unreachable(f"{url}: more than 50 pages")


def read_advisories(get, watch: dict) -> list:
    found = {}
    for repo in watch:
        for a in get_pages(get, f"{API}/repos/{repo}/security-advisories"):
            if a["state"] != "published" or a.get("withdrawn_at"):
                continue
            if not any(c["login"] == USER for c in a.get("credits") or []):
                continue
            patched = [v["patched_versions"] for v in a.get("vulnerabilities") or [] if v.get("patched_versions")]
            found[a["ghsa_id"]] = {
                "id": a["ghsa_id"], "repo": repo, "url": a["html_url"], "summary": a["summary"],
                "published": a["published_at"], "severity": (a["severity"] or "unrated").capitalize(),
                "score": (a.get("cvss") or {}).get("score"), "cwe": a.get("cwe_ids") or [], "cve": a["cve_id"],
                "patched": ", ".join(dict.fromkeys(patched)),
            }
    return sorted(found.values(), key=lambda r: (r["published"], r["id"]), reverse=True)


def read_templates(get) -> list:
    url = f"{API}/search/issues?q=author:{USER}+is:pr+is:merged+repo:{TEMPLATES}&per_page=100"
    d = get_json(get, url)
    if d["incomplete_results"] or d["total_count"] != len(d["items"]):
        raise Unreachable(f"{url}: partial search result")
    rows = [{"number": i["number"], "url": i["html_url"], "title": i["title"], "merged": i["closed_at"]} for i in d["items"]]
    return sorted(rows, key=lambda r: (r["merged"], r["number"]), reverse=True)


def read_sigma(get) -> dict:
    """Count rule files, then check them against the numbers the corpus states."""
    cats: collections.Counter = collections.Counter()
    status: collections.Counter = collections.Counter()
    text = ""
    try:
        with tarfile.open(fileobj=io.BytesIO(get(SIGMA_TAR)), mode="r:gz") as tar:
            for m in tar:
                path = m.name.split("/", 1)[-1]
                if path == "README.md":
                    text = tar.extractfile(m).read().decode("utf-8")
                elif path.startswith("resources/examples/") and path.endswith(".yml"):
                    found = set(re.findall(r"(?m)^status:\s*(\S+)", tar.extractfile(m).read().decode("utf-8")))
                    if not found:
                        raise Contradiction(f"{path} has no status")
                    cats[path.split("/")[2]] += 1
                    # A file holding several rules counts once, as experimental if any of them is.
                    status["experimental" if "experimental" in found else min(found)] += 1
    except (tarfile.TarError, EOFError, OSError) as exc:
        raise Unreachable(f"{SIGMA_TAR}: {exc}") from exc
    for name, value in (("sigma_rule_count", sum(cats.values())), ("tactic_category_count", len(cats))):
        m = re.search(rf"METRIC:{name}\s*-->(\d+)<", text)
        if not m or int(m.group(1)) != value:
            raise Contradiction(f"wrg-sigma-rules states {name}={m.group(1) if m else 'nothing'}, its files give {value}")
    return {"categories": dict(sorted(cats.items())), "status": dict(sorted(status.items()))}


def read_projects(get) -> list:
    return sorted(({"name": r["name"], "url": r["html_url"], "description": r["description"] or ""}
                   for r in get_pages(get, f"{API}/users/{USER}/repos")
                   if not r["fork"] and not r["archived"] and not r["private"] and r["name"] != USER),
                  key=lambda r: r["name"])


def read_all(get, profile: dict, before: dict) -> dict:
    snap = {"advisories": read_advisories(get, profile["watch"]), "templates": read_templates(get),
            "sigma": read_sigma(get), "projects": read_projects(get)}
    for kind, key, hand in (("advisories", "id", profile["advisories"]), ("templates", "number", ()),
                            ("projects", "name", profile["projects"])):
        recorded = set(hand) | {r[key] for r in before.get(kind, [])}
        gone = recorded - {r[key] for r in snap[kind]}
        if gone:
            raise Contradiction(f"{kind} on record but no longer listed: {', '.join(map(str, sorted(gone)))}")
    return snap


# --- writing the pages ------------------------------------------------------

def esc(s) -> str:
    return html.escape(str(s))


def link(url: str, label) -> str:
    return f'<a href="{esc(url)}">{esc(label)}</a>'


def bold(s) -> str:
    return f"<b>{esc(s)}</b>"


def rule(title: str, width: int = WIDTH) -> str:
    return f"- {bold(title)} " + "-" * (width - len(title) - 3)


def dotted(key: str, value: str, column: int = 18) -> str:
    """One 'Key ..... value' line. The value is markup and must be escaped already."""
    return f"{key} " + "." * (column - len(key) - 2) + f" {value}"


def fit(s: str, width: int) -> str:
    return textwrap.shorten(s, width, placeholder="...")


def month(stamp: str) -> str:
    return f"{MONTHS[int(stamp[5:7]) - 1]} {stamp[:4]}"


def plural(n: int, word: str) -> str:
    return f"{n} {word}" + ("" if n == 1 else "s")


def paragraph(s: str) -> list:
    return ["  " + esc(x) for x in textwrap.wrap(s, WIDTH - 2)]


def panel(lines: list) -> str:
    return "<pre>\n" + "\n".join(lines).rstrip() + "\n</pre>"


def fold(name: str, hint: str, lines: list) -> str:
    return f"<details>\n<summary><code>{name}</code> {hint}</summary>\n\n{panel(lines)}\n\n</details>"


def words(r: dict, profile: dict) -> dict:
    """Hand-written wording for an advisory, or GitHub's own summary until there is some."""
    hand = profile["advisories"].get(r["id"], {})
    if r["patched"]:
        fixed = "fixed in " + r["patched"]
    elif "fixed" in hand:
        fixed = "fixed " + hand["fixed"]
    else:
        fixed = "no patched version listed"
    return {"name": profile["watch"][r["repo"]], "line": hand.get("line", r["summary"]), "text": hand.get("text", r["summary"]),
            "fixed": fixed, "severity": r["severity"] + (f" {r['score']}" if r["score"] else "")}


def cve_link(cve: str) -> str:
    return f"https://www.cve.org/CVERecord?id={cve}"


def cve_credits(profile: dict, snap: dict) -> list:
    """CVE records that name WRG-11, minus any that a published advisory already carries."""
    listed = {r["cve"] for r in snap["advisories"]}
    return [c for c in profile["cve_credits"] if c["id"] not in listed]


def template_parts(title: str) -> tuple:
    """(product, CVE, weakness) from 'CVE-X (Product <= 1.0 - Weakness)', else the raw title."""
    m = re.fullmatch(r"(CVE-[\d-]+) \((.+?) - (.+)\)", title)
    return (m.group(2).replace("<=", "≤"), m.group(1), m.group(3)) if m else (title, "", "")


LOGO = ("WW      WW  RRRRRR      GGGGGG", "WW      WW  RR    RR  GG      ", "WW  WW  WW  RRRRRR    GG  GGGG",
        "WWWW  WWWW  RR  RR    GG    GG", "WW      WW  RR    RR    GGGGGG")


def front_panel(profile: dict, snap: dict, shown: list) -> list:
    adv, cats, credits = snap["advisories"], snap["sigma"]["categories"], profile["vendor_credits"]
    extra = cve_credits(profile, snap)
    side = [rule(USER, 37), dotted("Role", "Solo security researcher", 13), dotted("Focus", "Missing authorization", 13),
            dotted("Detection", "Sigma, Semgrep, Nuclei", 13), dotted("Reports", "Private, coordinated", 13)]
    out = [f"{bold(a)}   {b}" for a, b in zip(LOGO, side)]
    out += ["", rule("Track record"),
            dotted("Advisories", f"{len(adv)} published, {sum(bool(r['cve']) for r in adv)} with a CVE"),
            *[dotted("CVE credit", f"{len(extra)} more, " + link(cve_link(c["id"]), f"{c['name']} {c['id']}")) for c in extra[:1]],
            dotted("Sigma rules", f"{sum(cats.values())} in {len(cats)} categories"),
            dotted("Nuclei", f"{plural(len(snap['templates']), 'template')} merged upstream"),
            dotted("Vendor credit", f"{len(credits)}, " + link(credits[0]["url"], f"{credits[0]['name']} {credits[0]['id']}")),
            "", rule("Latest advisories")]
    column = max(len(w["name"]) for _, w in shown) + 2
    for r, w in shown:
        gap = " " * (column - len(w["name"]))
        out.append(f"{month(r['published'])}  {link(r['url'], w['name'])}{gap}{esc(fit(w['line'], WIDTH - 10 - column))}")
    cursor = '<img src="assets/cursor.svg" alt="" height="14">'
    return out + ["", dotted("Full list", f'<a href="RECORDS.md">RECORDS.md {cursor}</a>')]


def advisory_lines(profile: dict, snap: dict, shown: list) -> list:
    out: list = []
    for r, w in shown:
        cve = [link(f"https://www.cve.org/CVERecord?id={r['cve']}", r["cve"])] if r["cve"] else []
        out += [f"{link(r['url'], r['id'])}  {bold(w['name'])}, {esc(w['severity'])}", *paragraph(w["text"]),
                "  " + ", ".join([*map(esc, r["cwe"]), *cve, esc(w["fixed"])]), ""]
    for c in [{**c, "url": cve_link(c["id"])} for c in cve_credits(profile, snap)] + profile["vendor_credits"]:
        out += [f"{link(c['url'], c['id'])}  {bold(c['name'])}, {esc(c['severity'])}, {month(c['published'])}", *paragraph(c["text"]), ""]
    return out


def template_lines(templates: list) -> list:
    out: list = []
    for t in templates[:LATEST]:
        product, cve, weakness = template_parts(t["title"])
        number, tail = f"#{t['number']}", ", ".join(x for x in (cve, month(t["merged"])) if x)
        out.append(f"{link(t['url'], number)}  {bold(fit(product, WIDTH - len(number) - len(tail) - 4))}, {tail}")
        if weakness:
            out.append("  " + esc(fit(weakness, WIDTH - 2)))
        out.append("")
    return out


def sigma_lines(sigma: dict) -> list:
    cats, status = sigma["categories"], sigma["status"]
    per = 2
    while max(cats.values()) / per > WIDTH - 28:
        per += 1
    state = [f"{n} {s}" for s, n in status.items()] + ([] if "stable" in status else ["none stable"])
    out = [f"█ = {per} rules. By status: {esc(', '.join(state))}.", ""]
    for name, n in sorted(cats.items(), key=lambda kv: (-kv[1], kv[0])):
        half = "▌" if n % per * 2 >= per or n < per else ""
        out.append(f"{esc(name.replace('_', ' ')):<22}{'█' * (n // per)}{half} {n}")
    return out


def project_lines(profile: dict, projects: list) -> list:
    order = list(profile["projects"])
    column = max(len(p["name"]) for p in projects) + 3
    out = []
    for p in sorted(projects, key=lambda p: (order.index(p["name"]) if p["name"] in order else len(order), p["name"])):
        hand = profile["projects"].get(p["name"], {})
        demo = f", {link(hand['demo'], 'demo')}" if "demo" in hand else ""
        text = fit(hand.get("line") or p["description"] or "No description", WIDTH - column - 1 - (6 if demo else 0))
        out.append(f"{link(p['url'], p['name'])} {'.' * (column - len(p['name']) - 1)} {esc(text)}{demo}")
    return out


def readme(profile: dict, snap: dict) -> str:
    shown = [(r, words(r, profile)) for r in snap["advisories"][:LATEST]]
    demos = sum("demo" in p for p in profile["projects"].values())
    return "\n\n".join([
        f"# WinstonRedGuard ({USER})",
        panel(front_panel(profile, snap, shown)),
        fold("advisories", "what was wrong, and what fixed it", advisory_lines(profile, snap, shown)),
        fold("templates", f"{len(snap['templates'])} merged into {TEMPLATES}", template_lines(snap["templates"])),
        fold("sigma", f"{sum(snap['sigma']['categories'].values())} rules by category", sigma_lines(snap["sigma"])),
        fold("projects", f"{len(snap['projects'])} public repositories, {plural(demos, 'live demo')}", project_lines(profile, snap["projects"])),
        f"Contact: {CONTACT}"]) + "\n"


def cell(s) -> str:
    return html.escape(str(s), quote=False).replace("|", "&#124;").replace("\n", " ")


def records(profile: dict, snap: dict) -> str:
    out = ["# Records", "", "Every published advisory, merged detection template, CVE credit and vendor credit. "
           "Reports still in coordinated disclosure are not listed or counted.", "",
           f"## Published advisories ({len(snap['advisories'])})", "",
           "| Published | Finding | Weakness | Severity | Fix |", "|---|---|---|---|---|"]
    for r in snap["advisories"]:
        w = words(r, profile)
        cve = f"<br>[{r['cve']}](https://www.cve.org/CVERecord?id={r['cve']})" if r["cve"] else ""
        out.append(f"| {month(r['published'])} | {cell(w['name'])}: {cell(w['text'])}<br>[{r['id']}]({r['url']}){cve} "
                   f"| {', '.join(r['cwe'])} | {w['severity']} | {cell(w['fixed'])} |")
    out += ["", f"## Merged detection templates ({len(snap['templates'])})", "", "| Merged | Template | Pull request |", "|---|---|---|"]
    for t in snap["templates"]:
        out.append(f"| {month(t['merged'])} | {cell(t['title'].replace('<=', '≤'))} | [nuclei-templates #{t['number']}]({t['url']}) |")
    extra = cve_credits(profile, snap)
    if extra:
        out += ["", f"## CVE credits ({len(extra)})", "", "| Published | Finding | Severity | Record |", "|---|---|---|---|"]
    for c in extra:
        out.append(f"| {month(c['published'])} | {cell(c['name'])}: {cell(c['text'])} | {c['severity']} | [{c['id']}]({cve_link(c['id'])}) |")
    out += ["", f"## Vendor credits ({len(profile['vendor_credits'])})", "", "| Published | Finding | Severity | Record |", "|---|---|---|---|"]
    for c in profile["vendor_credits"]:
        out.append(f"| {month(c['published'])} | {cell(c['name'])}: {cell(c['text'])} | {c['severity']} | [{c['id']}]({c['url']}) |")
    return "\n".join(out) + "\n"


def main(argv: list, root: Path = ROOT, get=http_get) -> int:
    profile = json.loads((root / "data/profile.json").read_text(encoding="utf-8"))
    store = root / "data/snapshot.json"
    before = json.loads(store.read_text(encoding="utf-8")) if store.exists() else {}
    try:
        snap = before if "--offline" in argv else read_all(get, profile, before)
    except Unreachable as exc:
        print(f"::error::A source did not answer, nothing written: {exc}", file=sys.stderr)
        return 1
    except Contradiction as exc:
        print(f"::error::GitHub disagrees with the record, nothing written: {exc}", file=sys.stderr)
        return 1
    pages = {"README.md": readme(profile, snap), "RECORDS.md": records(profile, snap),
             "data/snapshot.json": json.dumps(snap, indent=2, ensure_ascii=False) + "\n"}
    changed = []
    for name, text in pages.items():
        path = root / name
        if not path.exists() or path.read_text(encoding="utf-8") != text:
            path.write_text(text, encoding="utf-8", newline="\n")
            changed.append(name)
    print("Updated: " + ", ".join(changed) if changed else "Already up to date.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
