"""Build the claudeconsultant.net site into _site/ (deployed by .github/workflows/pages.yml).

Also refreshes examples/sample-report.html from examples/sample-report.json.

  /                         site/index.html
  /airtable-audit/                      site/airtable-audit/index.html   (people land here; Claude is pointed to run.md)
  /airtable-audit/run.md                SKILL.md, made runnable from the web (absolute links, intro step)
  /airtable-audit/checks.md, scoring.md the reference files, unchanged
  /airtable-audit/template.txt          the report template as plain text (an .html file would be rendered, not read)
  /airtable-audit/sample-report.html    the sample report
  /airtable-audit/airtable-audit.zip  the installable skill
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
OUT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / "_site"
BASE_URL = "https://claudeconsultant.net/airtable-audit"
REPO_URL = "https://github.com/BlackDiamondIT/airtable-audit"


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

The user asked you to run the Airtable Audit from claudeconsultant.net/airtable-audit. This page is the full set of instructions.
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
3. Then continue with Step 0 below. In Step 4, build the report as an HTML artifact (this is the "Claude.ai" case).

If you can't fetch one of the files, tell the user which one and stop. Don't improvise the checks or the template.

"""
    s = s.replace("# Airtable Audit\n", "", 1)
    return intro + "## The audit\n\n" + s.lstrip()


def main():
    # sample report (committed, so the README link works on GitHub too)
    sample = json.loads((ROOT / "examples" / "sample-report.json").read_text(encoding="utf8"))
    (ROOT / "examples" / "sample-report.html").write_text(fill_template(sample), encoding="utf8")

    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(SITE_SRC, OUT)
    aa = OUT / "airtable-audit"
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
    (OUT / ".nojekyll").write_text("")
    for f in sorted(OUT.rglob("*")):
        if f.is_file():
            print(f"  {f.relative_to(OUT)}  {f.stat().st_size:,} B")


if __name__ == "__main__":
    main()
