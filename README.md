# Airtable Health Check: a Claude Skill

Give Claude your Airtable base and get back a scored health-check report: what's structurally wrong, what's quietly costing you time, and what to fix first.

**It checks 50+ things across six areas:**

| Area | Examples |
|---|---|
| **Data model** | A column for each month instead of a linked table · Contact 1 / Contact 2 fields · Clients 2024 vs Clients 2025 tables · notes piling up in one long-text field |
| **Fields** | Dead fields nobody fills in · text fields that should be dates or selects · formulas with hard-coded values · `#ERROR` formulas |
| **Automations** | Failing runs (from run history) · possible loops · triggers that break when someone edits a view · API keys pasted into scripts |
| **Assignment & access** | Owner as a dropdown instead of a linked Team table · setups that can't filter interfaces to "my records" · signs of a shared login |
| **Scale & performance** | Close to record or automation limits · 150+ field tables · heavy attachment storage |
| **Reporting & hygiene** | No snapshot table for trend reporting · interfaces organised by table instead of workflow · leftover "Copy of…" fields |

You get an **A–F grade**, a score per area, **the top fixes in plain business terms**, and every finding with how to fix it.
→ See a [sample report](https://claudeconsultant.net/aa/sample-report.html).

**Fastest way to run it:** connect Airtable in Claude, then tell Claude:
> Run the Airtable health check from claudeconsultant.net/aa

Full guide: **[claudeconsultant.net/aa](https://claudeconsultant.net/aa/)**

**Read-only and private.** The skill never changes your base. It reads the structure, the automations and record counts, using exact filtered counts to measure things like how full each field is, so it barely touches your actual data. The report never includes your record values, only field and table names, counts and percentages. Everything runs inside your own Claude account.

---

## Setup (about 3 minutes)

You need a paid Claude plan (Pro, Max, Team or Enterprise) and access to the Airtable base you want to check.

### 1. Connect Airtable to Claude
1. In Claude, go to **Settings → Connectors**.
2. Find **Airtable** and click **Connect**.
3. Sign in to Airtable and allow access to the workspace or base you want to audit.

### 2. Add the skill (optional: skip this and use the one-line prompt above)
1. Download **[airtable-health-check.zip](https://claudeconsultant.net/aa/airtable-health-check.zip)** (don't unzip it).
2. In Claude, go to **Settings → Capabilities**, and make sure **Code execution and file creation** is on.
3. Under **Skills**, click **Upload skill** and choose the zip.

### 3. Run it
1. Start a new chat. In the **+** menu, make sure the **Airtable** connector is on.
2. Type: **"Run an Airtable health check."**
3. Answer three quick questions (which base, which plan, whether everyone has their own login).

Claude reads the base for a few minutes, then opens the report. Save it, print it to PDF, or share it with your team.

<details>
<summary><b>Using Claude Code instead?</b></summary>

Copy the `skill/airtable-health-check` folder into `~/.claude/skills/` (or your project's `.claude/skills/`), make sure the Airtable MCP connector is available, and ask for an Airtable health check. The report is saved as an HTML file in your current folder.
</details>

---

## Want a second pair of eyes?

At the bottom of every report there's a button to **email me the results** for a review. I'm **Joe Pino**: I build and fix Airtable and Claude systems for operations teams.
- Email: pinoj297@gmail.com
- LinkedIn: [linkedin.com/in/joe-pino](https://www.linkedin.com/in/joe-pino/)

## Good to know
- **What it can't see:** views and their filters, extensions, sync setups, collaborator permissions, record history. So "unused" means unused anywhere the audit can see. The report says so.
- **Plan limits** (records per base, automations per base) are based on Airtable's published limits at the time of writing. Check Airtable's pricing page if you're close to one.
- **Time estimates** on serious findings are rough ranges, labelled as such.
- **Large bases** (dozens of tables, 100k+ records) take longer and use more of your Claude usage.

## What's in this repo
```
skill/airtable-health-check/
  SKILL.md                    how Claude runs the audit
  references/checks.md        every check: detection, severity, fix
  references/scoring.md       scoring rules, time estimates, report data shape
  assets/report-template.html the report
docs/CHECKLIST.md             the checklist with design notes
examples/                     sample report (JSON + rendered HTML)
site/                         claudeconsultant.net pages
scripts/build.py              builds dist/airtable-health-check.zip
scripts/build_site.py         builds the site into _site/ (deployed by GitHub Actions)
```

## License
MIT. Use it, fork it, adapt it for your clients.
