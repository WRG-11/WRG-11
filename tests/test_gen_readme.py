"""Offline tests: python -m unittest discover -s tests"""
import contextlib
import copy
import html
import io
import json
import re
import sys
import tarfile
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import gen_readme as g  # noqa: E402

PROFILE = json.loads((ROOT / "data/profile.json").read_text(encoding="utf-8"))
SNAP = json.loads((ROOT / "data/snapshot.json").read_text(encoding="utf-8"))
FILES = ("README.md", "RECORDS.md", "data/snapshot.json")
# These tests also run every night on fresh data, so no expected value may assume today's counts.
COUNT, CVES = len(SNAP["advisories"]), sum(bool(r["cve"]) for r in SNAP["advisories"])


def visible(page):
    """Text lines of every <pre> block, as a reader sees them."""
    blocks = re.findall(r"<pre>\n(.*?)\n</pre>", page, re.DOTALL)
    return [html.unescape(re.sub(r"<[^>]+>", "", b)).split("\n") for b in blocks]


def advisory(ghsa, **over):
    a = {"ghsa_id": ghsa, "state": "published", "withdrawn_at": None, "credits": [{"login": "WRG-11"}],
         "html_url": f"https://github.com/x/y/security/advisories/{ghsa}", "summary": "Summary from GitHub", "severity": "medium",
         "published_at": "2099-01-02T00:00:00Z", "cvss": {"score": 5.0}, "cwe_ids": ["CWE-862"], "cve_id": None,
         "vulnerabilities": [{"patched_versions": "2.0"}]}
    return {**a, **over}


def tarball(files):
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as tar:
        for name, text in files.items():
            info = tarfile.TarInfo("corpus-main/" + name)
            info.size = len(text.encode())
            tar.addfile(info, io.BytesIO(text.encode()))
    return buf.getvalue()


def corpus(rules=3, categories=2):
    return tarball({"README.md": f"<!-- METRIC:sigma_rule_count -->{rules}<!-- /x --><!-- METRIC:tactic_category_count -->{categories}<!-- /x -->",
                    "resources/examples/impact/a.yml": "status: test\n", "resources/examples/impact/b.yml": "status: experimental\n",
                    "resources/examples/discovery/c.yml": "status: test\n---\nstatus: experimental\n", "resources/other/d.yml": "x: 1\n"})


class Hub:
    """Answers like GitHub, from the recorded snapshot. Change the attributes to change the answers."""

    def __init__(self):
        self.advisories = {repo: [] for repo in PROFILE["watch"]}
        for r in SNAP["advisories"]:
            self.advisories[r["repo"]].append(advisory(
                r["id"], html_url=r["url"], summary=r["summary"], published_at=r["published"], severity=r["severity"].lower(),
                cvss={"score": r["score"]}, cwe_ids=r["cwe"], cve_id=r["cve"], vulnerabilities=[{"patched_versions": r["patched"] or None}]))
        self.items = [{"number": t["number"], "html_url": t["url"], "title": t["title"], "closed_at": t["merged"]} for t in SNAP["templates"]]
        self.search = {}
        self.repos = [{"name": p["name"], "html_url": p["url"], "description": p["description"], "fork": False, "archived": False, "private": False}
                      for p in SNAP["projects"]]
        self.tar = corpus()
        self.fail = None

    def __call__(self, url):
        if self.fail and self.fail in url:
            raise g.Unreachable(url)
        page = int(m.group(1)) if (m := re.search(r"[?&]page=(\d+)", url)) else 1
        cut = slice((page - 1) * 100, page * 100)
        if "/security-advisories" in url:
            return json.dumps(self.advisories[re.search(r"/repos/(.+)/security", url).group(1)][cut])
        if "/search/issues" in url:
            return json.dumps({"incomplete_results": False, "total_count": len(self.items), "items": self.items, **self.search})
        if "/users/" in url:
            return json.dumps(self.repos[cut])
        return self.tar


class Pages(unittest.TestCase):
    def test_committed_pages_match_the_data(self):
        self.assertEqual((ROOT / "README.md").read_text(encoding="utf-8"), g.readme(PROFILE, SNAP))
        self.assertEqual((ROOT / "RECORDS.md").read_text(encoding="utf-8"), g.records(PROFILE, SNAP))

    def test_hand_written_lines_are_not_cut(self):
        page = html.unescape(g.readme(PROFILE, SNAP))
        shown = {r["id"] for r in SNAP["advisories"][:g.LATEST]}
        for line in [a["line"] for i, a in PROFILE["advisories"].items() if i in shown] + [p["line"] for p in PROFILE["projects"].values()]:
            self.assertIn(line, page)

    def test_long_outside_text_stays_inside_the_panel_and_escaped(self):
        snap = copy.deepcopy(SNAP)
        snap["advisories"].insert(0, {**snap["advisories"][0], "id": "GHSA-new0-new0-new0", "summary": "<script>alert(1)</script> & " + "long words " * 30})
        snap["templates"].insert(0, {**snap["templates"][0], "title": "An unusual title " * 12})
        snap["projects"].append({"name": "brand-new", "url": "https://github.com/WRG-11/brand-new", "description": "Many words " * 20})
        snap["sigma"]["categories"]["initial_access"] = 900
        page = g.readme(PROFILE, snap)
        for line in sum(visible(page), []):
            self.assertLessEqual(len(line), g.WIDTH, line)
        self.assertNotIn("<script>", page + g.records(PROFILE, snap))
        self.assertIn("brand-new", page)

    def test_readme_does_not_grow_with_the_record(self):
        snap = copy.deepcopy(SNAP)
        for kind, key in (("advisories", "id"), ("templates", "number")):
            snap[kind] += [{**snap[kind][-1], key: f"extra-{i}"} for i in range(40)]
        now, later = visible(g.readme(PROFILE, SNAP)), visible(g.readme(PROFILE, snap))
        self.assertEqual(len(now[0]), len(later[0]))
        self.assertLessEqual(len(later[1]), len(now[1]))
        self.assertLessEqual(len(later[2]), 3 * g.LATEST)
        self.assertIn(f"{COUNT + 40} published", "\n".join(later[0]))
        self.assertEqual(g.records(PROFILE, snap).count("| [extra-"), 0)
        self.assertEqual(g.records(PROFILE, snap).count("extra-"), 80)

    def test_a_missing_patch_is_never_called_fixed(self):
        r = {**SNAP["advisories"][0], "id": "GHSA-new0-new0-new0", "patched": ""}
        self.assertEqual(g.words(r, PROFILE)["fixed"], "no patched version listed")

    def test_stable_rules_end_the_none_stable_claim(self):
        sigma = {"categories": {"impact": 3}, "status": {"stable": 1, "test": 2}}
        self.assertNotIn("none stable", g.sigma_lines(sigma)[0])
        self.assertIn("none stable", g.sigma_lines({**sigma, "status": {"test": 3}})[0])


class Run(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root, self.hub = Path(tmp.name), Hub()
        (self.root / "data").mkdir()
        for name in (*FILES, "data/profile.json"):
            (self.root / name).write_bytes((ROOT / name).read_bytes())

    def run_main(self):
        before = {n: (self.root / n).read_bytes() for n in FILES}
        err = io.StringIO()
        with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
            rc = g.main([], self.root, self.hub)
        return rc, err.getvalue(), before == {n: (self.root / n).read_bytes() for n in FILES}

    def refused(self, needle):
        rc, err, same = self.run_main()
        self.assertEqual((rc, same), (1, True), err)
        self.assertIn(needle, err)

    def page(self, name="README.md"):
        return (self.root / name).read_text(encoding="utf-8")

    def test_new_advisory_appears_with_github_wording(self):
        self.hub.advisories["Agenta-AI/agenta"].append(advisory("GHSA-new0-new0-new0", cve_id="CVE-2027-1"))
        self.assertEqual(self.run_main()[0], 0)
        self.assertIn(f"{COUNT + 1} published, {CVES + 1} with a CVE", self.page())
        self.assertRegex(self.page(), r"Jan 2099  <a href=[^>]+GHSA-new0-new0-new0\">Agenta</a> +Summary from GitHub")
        self.assertIn("GHSA-new0-new0-new0", self.page("RECORDS.md"))

    def test_advisory_on_a_second_page_is_found(self):
        others = [advisory(f"GHSA-other-{i}", credits=[]) for i in range(100)]
        self.hub.advisories["OneUptime/oneuptime"] = others + self.hub.advisories["OneUptime/oneuptime"]
        self.assertEqual(self.run_main()[0], 0)

    def test_unpublished_withdrawn_or_uncredited_advisories_stay_out(self):
        self.hub.advisories["Agenta-AI/agenta"] += [
            advisory("GHSA-aaaa-0000-0001", state="triage"), advisory("GHSA-aaaa-0000-0002", withdrawn_at="2027-01-03T00:00:00Z"),
            advisory("GHSA-aaaa-0000-0003", credits=[{"login": "someone"}]), advisory("GHSA-aaaa-0000-0004", credits=None)]
        self.assertEqual(self.run_main()[0], 0)
        self.assertIn(f"{COUNT} published", self.page())
        self.assertNotIn("GHSA-aaaa", self.page() + self.page("RECORDS.md") + self.page("data/snapshot.json"))

    def test_a_second_run_changes_nothing(self):
        self.assertEqual(self.run_main()[0], 0)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(g.main([], self.root, self.hub), 0)
        self.assertIn("Already up to date.", out.getvalue())

    def test_any_silent_source_leaves_every_file_alone(self):
        for part in ("pelican-dev", "/search/issues", "codeload", "/users/"):
            with self.subTest(part):
                self.hub = Hub()
                self.hub.fail = part
                self.refused("did not answer")

    def test_broken_or_partial_answers_count_as_silence(self):
        for change in ({"search": {"incomplete_results": True}}, {"search": {"total_count": 9}}, {"tar": corpus()[:200]}, {"tar": b"<html>"}):
            with self.subTest(str(change)[:40]):
                self.hub = Hub()
                vars(self.hub).update(change)
                self.refused("did not answer")

    def test_a_record_that_disappears_needs_a_person(self):
        self.hub.advisories["Agenta-AI/agenta"] = []
        self.refused("GHSA-rvr2-7mqv-j3g9")
        self.hub = Hub()
        number = self.hub.items.pop()["number"]
        self.refused(str(number))
        self.hub = Hub()
        self.hub.repos = [r for r in self.hub.repos if r["name"] != "devguard-scan"]
        self.refused("devguard-scan")

    def test_corpus_that_disagrees_with_its_own_readme_is_refused(self):
        for tar in (corpus(rules=4), corpus(categories=3), tarball({"README.md": "no markers"})):
            self.hub.tar = tar
            self.refused("wrg-sigma-rules states")

    def test_mixed_status_file_counts_once_as_experimental(self):
        self.assertEqual(g.read_sigma(self.hub), {"categories": {"discovery": 1, "impact": 2}, "status": {"experimental": 2, "test": 1}})

    def test_forks_archives_private_and_the_profile_repo_are_not_projects(self):
        base = self.hub.repos[0]
        self.hub.repos += [{**base, "name": "f", "fork": True}, {**base, "name": "a", "archived": True}, {**base, "name": "p", "private": True}, {**base, "name": "WRG-11"}]
        self.assertEqual(len(g.read_projects(self.hub)), len(SNAP["projects"]))


class Http(unittest.TestCase):
    def call(self, answers, url=g.API + "/x", token="t"):
        seen = []

        def opener(req, timeout):
            seen.append(req.get_header("Authorization"))
            a = answers[min(len(seen), len(answers)) - 1]
            if isinstance(a, int):
                raise urllib.error.HTTPError(req.full_url, a, "x", {}, None)
            if isinstance(a, Exception):
                raise a
            return io.BytesIO(a)

        with mock.patch.object(g.urllib.request, "urlopen", opener), mock.patch.object(g.time, "sleep"), \
                mock.patch.dict(g.os.environ, {"GH_TOKEN": token}):
            try:
                return g.http_get(url), seen
            except (g.Unreachable, g.Contradiction) as exc:
                return type(exc), seen

    def test_refused_token_falls_back_to_anonymous(self):
        self.assertEqual(self.call([403, b"ok"]), (b"ok", ["Bearer t", None]))

    def test_token_is_sent_to_the_api_only(self):
        self.assertEqual(self.call([b"ok"], g.SIGMA_TAR), (b"ok", [None]))

    def test_outage_is_retried_and_is_not_a_verdict(self):
        self.assertEqual(self.call([503, TimeoutError("slow"), b"ok"])[0], b"ok")
        for answer in (500, 429, TimeoutError("slow")):
            result, seen = self.call([answer])
            self.assertEqual((result, len(seen)), (g.Unreachable, 3))

    def test_not_found_is_a_verdict(self):
        self.assertEqual(self.call([404]), (g.Contradiction, ["Bearer t"]))


class CveCredit(unittest.TestCase):
    """A CVE record that names WRG-11 without a published advisory of ours behind it."""

    def test_credit_is_listed_and_kept_apart_from_the_advisory_count(self):
        page, table = g.readme(PROFILE, SNAP), g.records(PROFILE, SNAP)
        c = PROFILE["cve_credits"][0]
        panel, details = visible(page)[:2]
        self.assertIn(f"Advisories ...... {COUNT} published, {CVES} with a CVE", panel)
        self.assertIn(f"CVE credit ...... {len(PROFILE['cve_credits'])} more, {c['name']} {c['id']}", panel)
        self.assertTrue(any(x.startswith(f"{c['id']}  {c['name']}, {c['severity']}, ") for x in details))
        self.assertIn(f"## CVE credits ({len(PROFILE['cve_credits'])})", table)
        self.assertIn(f"[{c['id']}](https://www.cve.org/CVERecord?id={c['id']})", table)

    def test_no_credit_leaves_no_empty_line_or_table(self):
        bare = {**PROFILE, "cve_credits": []}
        self.assertNotIn("CVE credit", g.readme(bare, SNAP))
        self.assertNotIn("CVE credits", g.records(bare, SNAP))

    def test_credit_whose_cve_reached_an_advisory_is_counted_once(self):
        snap = copy.deepcopy(SNAP)
        snap["advisories"][0]["cve"] = PROFILE["cve_credits"][0]["id"]
        self.assertNotIn("CVE credit", g.readme(PROFILE, snap))
        self.assertNotIn("CVE credits", g.records(PROFILE, snap))


if __name__ == "__main__":
    unittest.main()
