# Airtable Base Health Check: audit checklist (DRAFT v0.3)

> **For Joe to mark up.** For each check, edit the wording, change the severity, or strike it.
> Notes in `[?]` were open questions; they are settled under Decisions at the end.
> Once this is agreed, it becomes `skill/references/checks.md`. Claude follows it check by check, and the report is built from it.

## What the skill can see (via Claude's Airtable connector)

| Source | Connector tool | What we get |
|---|---|---|
| Tables and fields | `list_tables_for_base`, `get_table_schema` | Every table, field type and field config (formula text, link targets, lookups, select options) |
| Records (sample) | `list_records_for_table` | Up to N records per table, used for how full each field is, duplicates and type misuse |
| Automations | `list_automations`, `get_automation` | Trigger, every action and its inputs, on/off state, draft vs live version |
| Automation health | `list_automation_runs` | Recent runs, failures, which step failed and why |
| Interfaces | `list_pages_for_base` | Interface pages (layout only) |

**What it can't see:** views, extensions, sync configs, collaborator permissions, record history.
So "unused" always means "not used anywhere the skill can see." The report must say that.

**Privacy:** it reads structure plus a record sample. The report never quotes cell values, only field names, counts and percentages.
Default sample: 200 records per table (the user can ask for more).

## Severity and scoring

| Severity | Meaning | Points off its area score |
|---|---|---|
| **Critical** | Breaks things or loses data now, or will soon | −15 |
| **High** | Costs real time or money every week, or blocks reporting | −8 |
| **Medium** | Debt that slows building and confuses users | −3 |
| **Low** | Tidiness and conventions | −1 |

- Each **area** starts at 100, with a floor of 0.
- **Overall score** = weighted average of the areas: Data model 30%, Fields 20%, Automations 25%, Assignment & access 10%, Scale & performance 10%, Reporting & interfaces + Hygiene 5%.
- **Two questions up front:** (1) Which Airtable plan? Free / Team / Business / Enterprise / Not sure. (2) Does everyone who works in the base have their own Airtable login? Yes / No, some share or use forms / Outside people use a portal / Not sure.
- **Grades:** A 90+, B 75–89, C 60–74, D 40–59, F under 40.
- Repeat findings count at most 3 times per check per table.

---

## 1. Data model (structure)

The highest-value area. This is where "columns for each month" lives.

| ID | Check | How it's detected | Default severity | Fix to recommend |
|---|---|---|---|---|
| DM-01 | **Repeated columns for time periods** (Jan, Feb, Mar… / Q1–Q4 / 2024, 2025 / Week 1…) | Field names in one table that share a pattern and differ by a month, quarter, year or week token. Flag 3 or more. | High | Make a linked table (e.g. Monthly Figures: Record ↔ Month ↔ Value). Use rollups for totals. |
| DM-02 | **Repeated groups of fields** (Contact 1 Name, Contact 1 Email, Contact 2 Name…) | Field names with a number or letter suffix that repeat as a group, 2+ sets | High | Make a child table (Contacts) linked to the parent. |
| DM-03 | **Lists typed into a text field** | A text field whose sample values are mostly comma- or newline-separated lists of the same kind of thing (names, SKUs) | Medium | Turn it into a linked field or multiple select. |
| DM-04 | **A select field doing a table's job** | A single/multi select with more than 25 options, or whose options look like entities (people, clients, products) rather than statuses | Medium | Promote it to its own table and link to it, so you can store details and report on it. |
| DM-05 | **Same data stored in two places** | Fields in two tables with the same or similar names and matching sample values, where one isn't a lookup | High | Keep the data in one table and lookup from the other. |
| DM-06 | **Orphan tables** | A table with no link fields to anything, and not used as a reference or log | Low | Link it, merge it, or archive it. |
| DM-07 | **Split tables of the same thing** (Clients 2024 / Clients 2025, Leads – US / Leads – UK) | Tables with near-identical field sets and names that differ by a year, region or status | High | Merge into one table with a Year/Region/Status field and use filtered views. |
| DM-08 | **Status kept in table names** (Active Projects / Completed Projects) | Table pairs whose names differ only by status and whose fields overlap | Medium | Merge and add a Status field. |
| DM-09 | **One-to-one tables that could merge** | Two tables linked 1:1 (every record has exactly one link each way in the sample) | Low | Merge them, unless permissions or sync are the reason they're split. |
| DM-10 | **Many-to-many with no junction table, where the link needs its own details** | A link field plus "note"/"qty"/"role" text fields that hold per-link details as lists | Medium | Add a junction table (e.g. Order Lines between Orders and Products). |
| DM-11 | **Calculated data typed in by hand** | Number/currency fields named Total, Sum, Count or Balance in a table that has links to the data they summarise, but no rollup | Medium | Replace with a rollup or count so it can't drift. |
| DM-12 | **Notes piling up in one long-text field** | Long text field named Notes, Updates, Log or History whose sample values hold several dated entries or separators | Medium | Make a Notes table (Note, Date, Author → linked to the parent), or use record comments, knowing that old ones expire. Otherwise you lose timestamps, authors and search. |

## 2. Fields

| ID | Check | How it's detected | Default severity | Fix to recommend |
|---|---|---|---|---|
| FD-01 | **Dead fields** | Under 2% filled (exact count on tables over 1,000 records) **and** not referenced by any formula, lookup, rollup, automation step, script or interface the skill can see. Not dead: fields an automation or script writes to (check update actions and script field names). Link fields: dead only if both sides are under 2% filled. | Medium (High if more than 15 in a table) | Archive them: hide, then delete after 30 days. List them all in the appendix. |
| FD-02 | **Primary field isn't a useful name** | Primary field is blank, auto-number only, or has duplicates in the sample | Medium | Use a formula primary field that combines readable parts (e.g. Client – Project – Date). |
| FD-03 | **Wrong field type** | Text field whose sample values are all dates, numbers, emails, URLs or phone numbers; "Yes/No" text instead of a checkbox | Medium | Convert to the right type so sorting, filtering and validation work. |
| FD-04 | **Values entered in different ways** | Text field with few distinct values but case or spelling variants ("NY", "New York", "ny") | Medium | Convert to a single select and clean up the values. |
| FD-05 | **Formulas that hard-code changing values** | Formula text contains literal record IDs, emails, tax/fee rates, or fixed dates that look like business rules | Medium | Move the value to a Settings table and look it up. |
| FD-06 | **Fragile or slow formulas** | Formulas nested more than 4 levels deep, very long, or using NOW()/TODAY() in large tables | Low (Medium in tables over 10k records) | Split into helper fields. Limit NOW() to where it's needed. |
| FD-07 | **Duplicate lookups and rollups** | Several lookups pulling the same source field through the same link | Low | Keep one. |
| FD-08 | **Formula, lookup or rollup errors** | Any computed field with `isValid: false` in the schema (usually a lookup or formula whose source was deleted), or `#ERROR` / NaN in sampled values. AI fields that return error objects for most records go in `notes` instead. | High | Fix the formula. Likely cause: a field was deleted or renamed. |
| FD-10 | **Attachments used as storage** | Attachment fields holding large files across many records (see SP-03) | — | Covered in Scale & performance. |

## 3. Automations

| ID | Check | How it's detected | Default severity | Fix to recommend |
|---|---|---|---|---|
| AU-01 | **Failing automations** | Failed runs from `list_automation_runs` (status `failure`). Report the number of failures, the latest failure date, and the failing step and error type where given. There are no run totals, so don't report a rate. | Critical if 10+ failures in the last 30 days; High if any in the last 30 days; Medium if failures only in the last 31–90 days; older failures go in `notes` | Fix the failing step. The report quotes the error type. |
| AU-02 | **Turned off, or draft out of sync** | Automation is off, or the draft differs from the live version | Low if off; Medium if the draft is out of sync | Delete it or publish it. "Turned off" with no note is debt. |
| AU-03 | **Hard-coded IDs or emails** | Action inputs contain literal record IDs, base/table IDs or personal email addresses | Medium | Use dynamic values, a Settings table, or a shared inbox. |
| AU-04 | **Two automations doing the same job** | Same trigger table and condition with similar actions in two or more automations | Medium | Combine them into one with conditional branches. |
| AU-05 | **Possible loops** | Automation triggers on "record updated" (or watches field X) and one of its actions updates field X in the same table | High | Narrow the trigger fields or add a guard condition. |
| AU-06 | **Scripts with no error handling** | Script actions with no try/catch and no failure notification | Low | Add a try/catch and email the owner on failure. |
| AU-07 | **Triggered by a view** | "When record enters view" triggers. Someone editing that view's filters silently breaks the automation. | Medium | Switch to a conditions trigger, or lock the view and name it `⚙ Automation – do not edit`. |
| AU-08 | **Unclear names, nothing organised** | Default names ("Untitled automation") or no sections in the automations panel when there are more than 10 automations | Low | Name as Trigger → Outcome and group them into sections. |
| AU-09 | **Close to the automation limit** | Automation count compared with the plan limit (50 per base) | Medium if over 40 | Combine them, or move heavy jobs to Make/n8n. |
| AU-10 | **Notifications sent to one person** | Email/Slack actions sent to a single hard-coded person | Low | Send to a role or group so nothing breaks when someone leaves. |
| AU-11 | **Secrets pasted into scripts** | Script bodies, script input variables or webhook action text containing API keys, bearer tokens or passwords (patterns like `sk-`, `Bearer `, `key=`, `pat`), or a hard-coded webhook URL (Make `hook.`, Zapier `hooks.zapier.com`, n8n `/webhook/`), which anyone holding it can trigger. Name the automation and step; never repeat the value or URL. | High | Rotate the key now. Use script input variables or a secured Settings field. Anyone with base access can read scripts. |

## 4. Assignment & access

How work is assigned to people, and whether that setup will work for "show me only my records" in interfaces.

**The Airtable behaviour this area is built on** (from Airtable's [Interface Designer permissions](https://support.airtable.com/docs/interface-designer-permissions) help page; re-check before each release):
- **"Viewer's records" (current-user filtering)** is set per interface page under *Filter by*, so it has to be repeated on every page. It can match:
  - a **user field** ("Assignee is current user"), or
  - an **email field**, or a **lookup of an email (or user) field through a link to a people table**, compared with the signed-in viewer's **Airtable account email**.
- **Linking each record to a named person and building a page per person doesn't scale.** Airtable notes that this kind of filter is static, so you need a separate page for each person.
- **It's a filter, not access control.** Anyone with access to the base itself can open every interface and see all the data. Real row-level restriction needs **interface-only collaborators**, which is a paid-plan feature.
- **External people without paid seats use Portals**, matched by email or collaborator fields. Read-only guests are free on Business; guests who can edit are billable.

| ID | Check | How it's detected | Default severity | Fix to recommend |
|---|---|---|---|---|
| AS-01 | **Owner/assignee is a dropdown or typed name** | Single or multi select, or text field, named Owner/Assignee/Assigned to/Rep/PM/Responsible, whose options or values are people's names | Medium (High if the base has interfaces) | Create a **Team/Users table** (Name, Email, User field if they have a seat, Role, Active) and replace the dropdown with a link to it. You can then record details per person, report on workload, and filter interfaces by current user through the email lookup. A dropdown can never drive "my records." |
| AS-02 | **People table can't identify the person who's logged in** | A Users/Team/Staff/Contacts table that has neither an email field nor a user field, or whose email field is mostly empty in the sample | Medium | Add an Email field (the address each person uses to log in to Airtable) and, for people with seats, a User field. |
| AS-03 | **Assigned tables can't be filtered to "my records"** | A table with a link to the people table but no lookup of that table's Email or User field, and no user field of its own | Medium (High if interface pages exist) | Add a lookup (e.g. `Assignee Email`) of the people table's email. Filter interface pages on it: "Assignee Email has any of current user's email." |
| AS-04 | **Different assignment methods across tables** | One table uses a user field, another a link, a third a dropdown, for the same idea of an "owner" | Medium | Use one pattern everywhere: a link to the people table plus an email lookup, and a user field only where notifications or @mentions need it. |
| AS-05 | **An interface page for each person** | Interface page names that match people's names or the people table's records ("Sarah's tasks", "Mike's view") | Medium | Replace them with one page filtered to the current user. New hires then need no new page. |
| AS-06 | **Several assignees, with no record of which filter rule to use** | Multi-user or multi-link assignee fields (any record with 2+ people in the sample) | Low | Note in the field's description which filter rule interfaces should use: "has any of" for shared ownership, "is" will miss shared records. |
| AS-07 | **Signs of a shared login** | User fields, and *Created by* / *Last modified by* fields, where one person is almost every value across tables while assignee or name fields show several people. Also: a creator account whose name or email looks like a role or mailbox (office@, admin, a team or room name), or a team-member role called something like "Shared mailbox". Check by counting with a filter on that collaborator, not by reading creator values. | High | Each person gets their own seat. Or, for occasional and outside people, use read-only Portal guests or forms. Shared logins mean no audit trail and no real "my records." |
| AS-08 | **Work-around for people without seats: check it's sound** | When the answer up front is "No, some share or use forms": look for a people table with emails, form-submission fields ("Submitted by" text), or portal-style filtering | Info (not scored) | If they type a name into a "Submitted by" text field, suggest a Users table plus email matching so it can move to Portals later. If it's already email-based, say so and mark it **portal-ready**. |
| AS-09 | **Mistaking interface filters for security** | Current-user filtering in use (AS-03 pattern present), but the up-front answers suggest restricted users also have access to the base | Info (not scored) | Make restricted users **interface-only collaborators**. Otherwise they can open the base and see everything. The audit can't see permissions, so this is advice to check, not a finding. |

## 5. Scale & performance

| ID | Check | How it's detected | Default severity | Fix to recommend |
|---|---|---|---|---|
| SP-01 | **Close to the record limit** | Record count per table and base compared with the plan limit (asked up front; if unknown, show the share of each tier's limit) | High if over 80% of the limit; Critical if over 95% | Pick by use case: daily/monthly **snapshot records** instead of keeping every line item; log full histories to a linked spreadsheet and keep only "last X" in Airtable; **archive by duplicating the base** each quarter or year; HyperDB on Enterprise. |
| SP-02 | **Log or history tables growing without limit** | Tables named Log, History, Events or Activity with fast-growing record counts | Medium | Set up a scheduled archive automation. |
| SP-03 | **Heavy attachment storage** | Attachment fields across many records (attachment space is limited per plan) | Medium | Move files to Drive or S3 and store links instead. |
| SP-04 | **Too many fields in one table** | Tables with more than 150 fields | Medium (High if over 250) | Split groups of fields into linked tables; this often reveals DM-01 or DM-02. |
| SP-05 | **Deep chains of lookups** | Lookups of lookups 3 or more hops deep | Low | Flatten them with a rollup or a direct link. |

## 6. Reporting & interfaces

New area, weighted inside Hygiene's share for now (see Decisions).

| ID | Check | How it's detected | Default severity | Fix to recommend |
|---|---|---|---|---|
| RI-01 | **No history for reporting** | Transaction-type tables (Sales, Orders, Deals, Invoices) exist, but there is no snapshot or period table (Monthly Snapshot, Periods, Weeks) linked to them | Medium | Build a Monthly Snapshot table, have automations link records to the current period, and put charts on the snapshot. That gives trends and "up 23% from last month." |
| RI-02 | **Interfaces organised by data type, not by workflow** | Interface page names map one-to-one to table names (a Clients page, a Campaigns page, a Recipients page…) | Low | Build one main page for the unit of work, with the related areas nested in it, so people follow the workflow instead of jumping between pages. |

## 7. Hygiene & naming

| ID | Check | How it's detected | Default severity | Fix to recommend |
|---|---|---|---|---|
| HY-01 | **Leftover default names** | Fields/tables called "Field 7", "Table 3", "Name 2", "Copy of…" | Low | Rename them. |
| HY-02 | **Inconsistent naming** | Mixed naming styles, and the same idea named differently across tables (Client / Customer / Account) | Low | Agree a naming convention and apply it. |
| HY-03 | **No field descriptions** | Share of fields with a description, especially formulas and automation-critical fields | Low | Add descriptions to formulas and to fields automations use. |
| HY-04 | **Test or temporary leftovers** | Tables/fields named test, temp, old, backup, delete, zz_ | Low | Archive them. |
| HY-05 | **Emoji or special characters breaking integrations** | Field names with characters that often break Make, Zapier or the API (leading emoji, slashes, quotes) | Low | Add plain-name copies for fields integrations use, or rename them. |

---

## Report layout (for the template build)

1. **Header:** base name, date, overall grade and score, a one-sentence verdict.
2. **Scorecard:** the five areas, each with its score and a bar.
3. **Top 5 fixes:** ranked by severity and effort, each with "why it matters" in business terms (hours, errors, reporting).
4. **Findings by area:** check ID, what was found (field and table names, counts), severity, fix.
5. **Appendix:** full dead-field list, automation run stats, what the audit couldn't see.
6. **Call to action:** "Want a second set of eyes on this?" with an **Email Joe for a review** button (mailto with the subject pre-filled) and a **Connect on LinkedIn** button.

## Decisions (v0.3)
1. **Checks added from Joe's own posts:** DM-12 (notes piling up in one field), AU-11 (secrets in scripts), RI-01 (no snapshot table for reporting), RI-02 (interfaces by data type instead of workflow). SP-01 now carries Joe's four record-limit tactics. FD-09 dropped.
2. **How this differs from the Base Analyzer extension:** that extension flags issues. This report explains each finding in business terms, says what to fix in what order, and reads automation run history.
3. **Severities:** kept as drafted. Repeat findings count at most **3 times per check per table**, so one messy table can't zero an area. Weights: Data model 30, Fields 20, Automations 25, Assignment & access 10, Scale 10, Reporting & interfaces + Hygiene 5 combined.
4. **Up-front questions:** the plan (Free / Team / Business / Enterprise / Not sure; "Not sure" shows the share of each tier's limits) and whether everyone has their own login (this drives AS-07 to AS-09).
5. **Time-lost estimates:** yes, but only on High and Critical findings, shown as a range and labelled "rough estimate". Use a fixed table of rules of thumb so the numbers are consistent, not invented per base.
6. **Sample size:** 200 records per table by default. The user can ask for more.
7. **Scope:** one base per run. Run it again for another base.
