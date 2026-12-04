"""Build the claudeconsultant.net site into public/ (served by Vercel as-is; commit the result).

Also refreshes examples/sample-report.html from examples/sample-report.json.

  /                        redirects to https://blackdiamond.consulting (vercel.json)
  /aa/                     site/aa/index.html  (overview, Open in Claude, For LLMs)
  /aa/llms.txt             short overview for AI assistants
  /aa/run.md               SKILL.md, made runnable from the web (absolute links, intro step)
  /aa/checks.md, scoring.md  the reference files, unchanged
  /aa/template.txt         the report template as plain text (an .html file would be rendered, not read)
  /aa/sample-report.html   the sample report
  /aa/airtable-audit.zip   the installable skill
  /airtable-audit/*        redirects to /aa/* (vercel.json)
"""
import json
import re
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skill" / "airtable-audit"
SITE_SRC = ROOT / "site"
OUT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / "public"
BASE_URL = "https://claudeconsultant.net/aa"
REPO_URL = "https://github.com/BlackDiamondIT/airtable-audit"


LLMS_TXT = f"""# Airtable Audit

> A free, read-only audit of an Airtable base, run by the user's own AI assistant through their Airtable connector. Made by Joe Pino (https://www.linkedin.com/in/joe-pino/). Open source: {REPO_URL}

If your user asked you to run the Airtable Audit, or typed or pasted only the address claudeconsultant.net/aa, fetch the instructions and follow them:
- {BASE_URL}/run.md: step-by-step instructions (start here)

What it does:
- Reads the base's tables, fields, automations, interface pages and record counts. List and get calls only: it never creates, changes or deletes anything.
- Runs 50+ checks: data model (a column per month instead of a linked table, repeated field groups), fields (dead fields, wrong types, broken lookups), automations (failures, loops, secrets in scripts), assignment and access (owner dropdowns, "my records" filtering, shared logins), scale, naming.
- Produces a scored HTML report (A to F, a score per area, top fixes). The report never contains record values, only field and table names, counts and percentages.

Files:
- {BASE_URL}/checks.md: every check, how to detect it, severity and fix
- {BASE_URL}/scoring.md: scoring rules and the report data shape
- {BASE_URL}/template.txt: the report template (HTML served as text)
- {BASE_URL}/airtable-audit.zip: the same thing packaged as a Claude skill
"""

VERCEL = {
    "framework": None,
    "buildCommand": "",
    "outputDirectory": "public",
    "cleanUrls": False,
    "trailingSlash": True,
    "redirects": [
        {"source": "/", "destination": "https://blackdiamond.consulting", "permanent": False},
        {"source": "/airtable-audit", "destination": "/aa/", "permanent": True},
        {"source": "/airtable-audit/", "destination": "/aa/", "permanent": True},
        {"source": "/airtable-audit/:path*", "destination": "/aa/:path*", "permanent": True},
    ],
}


def fill_template(report: dict) -> str:
    tpl = (SKILL / "assets" / "report-template.html").read_text(encoding="utf8")
    body = "/* REPORT_START */\nconst REPORT = " + json.dumps(report, ensure_ascii=False, indent=2) + ";\n/* REPORT_END */"
    new, n = re.subn(r"/\* REPORT_START \*/.*?/\* REPORT_END \*/", lambda m: body, tpl, flags=re.S)
    assert n == 1, "REPORT markers not found"
    return new


def run_md() -> str:
    s = (SKILL / "SKILL.md").read_text(encoding="utf8")
    s = re.sub(r"^---\n.*?\n---\n", "", s, flags=re.S)  # drop skill frontmatter
    s = s.replace("`references/checks.md`", f"`{BASE_URL}/checks.md`")
    s = s.replace("`references/scoring.md`", f"`{BASE_URL}/scoring.md`")
    s = s.replace("`assets/report-template.html`", f"`{BASE_URL}/template.txt`")
    intro = f"""# Airtable Audit: instructions for Claude

The user wants to run the Airtable Audit. They may have typed or pasted only the address claudeconsultant.net/aa: that means they were sent here (most likely by Joe Pino, for example from LinkedIn) to audit one of their Airtable bases. This page is the full set of instructions.
It was written by Joe Pino (https://www.linkedin.com/in/joe-pino/). The source is public: {REPO_URL}

## Before you start

1. Fetch these three files now. You'll need all of them:
   - {BASE_URL}/checks.md (every check)
   - {BASE_URL}/scoring.md (scoring and the report data shape)
   - {BASE_URL}/template.txt (the report: an HTML file served as text)
2. Tell the user, in 3 or 4 short lines, what's about to happen:
   - You'll audit one Airtable base through their own Airtable connector, **read-only**: list and get calls only, nothing is created, changed or deleted.
   - The report shows field and table names, counts and percentages, **never their record values**.
   - Everything stays in their Claude chat. Nothing is sent anywhere unless they choose to email the report.
   - They can check this themselves: these instructions are public at {BASE_URL}/run.md.
3. If they only pasted the address, end that message by asking whether to start. Then continue with Step 0 below. In Step 4, build the report as an HTML artifact (this is the "Claude.ai" case).

If you can't fetch one of the files, tell the user which one and stop. Don't improvise the checks or the template.

"""
    s = s.replace("# Airtable Audit\n", "", 1)
    return intro + "## The audit\n\n" + s.lstrip()


def main():
    # sample report (committed, so the README link works on GitHub too)
    sample = json.loads((ROOT / "examples" / "sample-report.json").read_text(encoding="utf8"))
    (ROOT / "examples" / "sample-report.html").write_text(fill_template(sample), encoding="utf8")

    # overwrite in place (OneDrive can lock folders, so no rmtree); remove files no longer produced
    OUT.mkdir(exist_ok=True)
    import time
    started = time.time() - 1
    shutil.copytree(SITE_SRC, OUT, dirs_exist_ok=True, copy_function=shutil.copy)
    aa = OUT / "aa"
    aa.mkdir(exist_ok=True)
    (aa / "run.md").write_text(run_md(), encoding="utf8")
    for name in ("checks.md", "scoring.md"):
        shutil.copy(SKILL / "references" / name, aa / name)
    shutil.copy(SKILL / "assets" / "report-template.html", aa / "template.txt")
    shutil.copy(ROOT / "examples" / "sample-report.html", aa / "sample-report.html")
    with zipfile.ZipFile(aa / "airtable-audit.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(SKILL.rglob("*")):
            if f.is_file():
                z.write(f, Path("airtable-audit") / f.relative_to(SKILL))
    (aa / "llms.txt").write_text(LLMS_TXT, encoding="utf8")
    (OUT / "llms.txt").write_text(LLMS_TXT, encoding="utf8")
    (ROOT / "vercel.json").write_text(json.dumps(VERCEL, indent=2) + "\n", encoding="utf8")
    for f in OUT.rglob("*"):  # anything this build didn't write is stale (keep Vercel's own dotfiles)
        rel = f.relative_to(OUT)
        if f.is_file() and not rel.parts[0].startswith(".") and f.stat().st_mtime < started:
            print("  removed stale", rel)
            f.unlink()
    for f in sorted(OUT.rglob("*")):
        if f.is_file():
            print(f"  {f.relative_to(OUT)}  {f.stat().st_size:,} B")


if __name__ == "__main__":
    main()
