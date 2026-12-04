"""Build dist/airtable-audit.zip (the file people upload to Claude)."""
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skill" / "airtable-audit"
OUT = ROOT / "dist" / "airtable-audit.zip"

OUT.parent.mkdir(exist_ok=True)
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
    for f in sorted(SKILL.rglob("*")):
        if f.is_file():
            z.write(f, Path("airtable-audit") / f.relative_to(SKILL))
print(f"Built {OUT} ({OUT.stat().st_size:,} bytes)")
for n in zipfile.ZipFile(OUT).namelist():
    print("  ", n)
