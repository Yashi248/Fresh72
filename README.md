# Fresh72

**Jobs posted in the last 72 hours, an honest fit check, and your own resume tailored to one page. Every morning.**

A Claude skill that runs a daily job search for you: it sweeps company job boards for fresh postings, reads every job description in full, decides honestly whether you fit, tailors **your own Word resume** to each job (same template, exactly one page), drafts application answers and LinkedIn referral notes, and logs everything in a tracker.

**It prepares. You apply and send.** The skill never submits an application, creates an account, sends a message or types a password.

## What a daily run produces

```
Daily/2026-11-28/
  review.md                               # ranked jobs, fit reasoning, skipped jobs and why
  01_Acme_DataEngineer/
    Jane_Doe_Resume.docx                  # tailored, same template, one page
    Jane_Doe_Resume.pdf                   # the file you upload
    JD.txt                                # job text, link, posted date
  02_...
Job_Tracker.xlsx                          # Applications, Outreach, Skipped (appended)
```

For each job, review.md has: verdict (Apply / Stretch / Skip) with one or two lines of reasoning, a must-haves table (Meets / Partly / Missing, with the resume line that proves it), red flags, every resume edit as old to new, drafted answers, and people to contact with ready-to-paste notes.

## How it decides

- **Fresh only:** postings first published in the last 72 hours (configurable), using dates from the company's own ATS.
- **Reads the real JD** on the company's site, never an aggregator's summary or match score.
- **The deciding question:** can your real experience be honestly reframed to meet most must-haves? Gaps you actually lack (a skill, years, degree, clearance) mean Skip.
- **Never invents** a metric, tool or title. Missing numbers are marked `[?]` for you to fill.
- **Stretch jobs** (a bit more experience than you have, everything else strong) only fill the gap when there aren't enough regular matches.

## Sources

| Source | Needs |
| :- | :- |
| Company boards: Greenhouse, Ashby, Lever, SmartRecruiters (starter list of ~880 companies included) | A browser the assistant can drive |
| Workday boards | A browser the assistant can drive |
| SimplifyJobs new-grad list | Nothing extra |
| YC / startup boards, Hacker News "Who is hiring?" | Nothing extra |
| Aggregators such as Jobright (optional) | You signed in, in that browser |
| LinkedIn people search for referrals (optional) | You signed in, in that browser |
| E-Verify check for STEM OPT (optional visa module) | A browser the assistant can drive |

## What you need

1. **Claude with skills enabled** (for example the Claude desktop app with Cowork, or Claude Code).
2. **A browser Claude can control**: the browser built into the Claude desktop app, or Claude in Chrome. Job-board APIs are fetched from inside a browser tab, because many sandboxes block those hosts from the command line. Without a browser, you can still paste job descriptions and use triage, tailoring and drafting.
3. **A job folder on your computer connected to Claude**, containing:
   - your resume(s) as **.docx** (Word). Any clean, single-column template works; the skill edits text in place and never changes fonts or margins.
   - `profile.md` and `standard_answers.md` (templates included).
4. **Python** with `python-docx`, `openpyxl`, `pdfplumber`, plus **LibreOffice** and **poppler** (`pdfinfo`) where Claude runs code. These are usually preinstalled in Claude's workspace. Install the Carlito font if your template uses Calibri.
5. **Optional:** a scheduled task to run the pipeline every morning (sample prompt in `templates/scheduled_task_prompt.md`).

## Install

Download `fresh72-skill.zip` from the [Releases page](https://github.com/Yashi248/Fresh72/releases) (it is a zip of the `fresh72/` folder; you can also rename it to `fresh72.skill`). Then:

**Claude app (desktop or claude.ai, including Cowork)**
1. Open Settings and find the Skills section (under Capabilities). Make sure skills are turned on.
2. Choose to upload a skill and select `fresh72-skill.zip`. (If your app asks for a .skill, rename the file to `fresh72.skill`.)
3. Start a new conversation. The skill loads automatically when you ask for something it covers.

On Team or Enterprise plans, your admin may need to allow custom skills. Anthropic's help center has the current steps: https://support.claude.com (search "skills").

**Claude Code**
```bash
git clone https://github.com/Yashi248/Fresh72.git
mkdir -p ~/.claude/skills
cp -r Fresh72/fresh72 ~/.claude/skills/
```
Restart Claude Code. For a single project, copy it into `.claude/skills/` inside that project instead.

**Check it worked:** ask Claude "What does the fresh72 skill do?" It should describe the daily pipeline and resume tailoring.

## Setup (about 20 minutes)

1. Install the skill (above).
2. Create a job folder (for example `Documents/Job_Search/`) and put your base resume(s) in it.
3. Copy these from `fresh72/templates/` and `fresh72/data/` into your job folder and fill them in:
   - `profile.md`: target titles, locations, salary floor, years of experience, excluded employers, protected bullets, writing style, which sources to use.
   - `standard_answers.md`: your fixed form answers (contact, work authorization, salary expectation, start date).
   - `companies.csv`: the starter company list. Delete companies you don't want and add your own.
   - `Job_Tracker.xlsx`: an empty tracker.
4. Connect the folder in Claude and say: **"Build my bullet bank from my resumes."**
5. Try one job: **"Triage this job and tailor my resume"** with a job link or pasted description.
6. Run the pipeline: **"Run my daily job pipeline."** Then schedule it if you like.

## Things to ask Claude

| You say | It does |
| :- | :- |
| "Build my bullet bank from my resumes." | Collects every bullet from your resumes into `bullet_bank.md`, tagged by role and keyword |
| "Triage this job: <link or pasted JD>" | Keyword table, must-haves, red flags, verdict. Stops there |
| "Tailor my resume for this job." | Edits a copy of your .docx, fits one page, lists every edit as old to new, saves .docx + .pdf |
| "Draft answers for this application." | Form fields from `standard_answers.md`, short written answers in your voice |
| "Find people at <company> and draft LinkedIn notes." | Recruiter / team / alumni contacts with notes under 200 characters and referral follow-ups |
| "Run my daily job pipeline." | The full run: sweep, read, triage, tailor, outreach drafts, `review.md`, tracker |
| "I applied to #1 and #3 and sent the notes." | Updates the tracker (Applied, dates, Outreach rows) |

## Customizing

- **Everything personal lives in `profile.md`**; it overrides the skill's defaults (freshness window, daily target, stretch rule, salary floor, banned words and characters).
- **Grow the company list:** the pipeline appends companies it discovers. Tiers: A (sweepable board), B (manual or aggregator), W (Workday), C (cap-exempt), S (staffing agency), Y (YC).
- **Visa module** (F-1 OPT / STEM OPT): set `visa_module: on` in your profile for sponsorship-answer rules, E-Verify checks and cap-exempt employers. Not legal advice.

## Troubleshooting

- **"Board fetch failed" or every board errors:** the run needs a browser Claude can control; shell commands are often blocked from job-board hosts. Open the Claude desktop app's browser (or connect Claude in Chrome) and run again.
- **Workday boards return nothing:** Workday only answers requests from a tab on its own host. The skill opens `https://<tenant>.<wdN>.myworkdayjobs.com/robots.txt` first; check the URL in `companies.csv`.
- **Resume PDF looks slightly off:** PDFs are rendered with LibreOffice. Open the tailored .docx in Word and export to PDF yourself if spacing differs.
- **Resume spills to 2 pages:** the skill tightens wording first and never shrinks fonts or margins. If your template is very dense, give it a shorter base resume.
- **LinkedIn or Jobright skipped:** you are signed out in that browser. Sign in yourself; the skill never types passwords.

## Safety and etiquette

- Drafts only, always. You review every resume and message.
- LinkedIn: at most about 60 page loads per run, 10 to 15 connection requests per day, sent by you. The run stops at any warning or verification check.
- Respect each site's terms of use. The board sweep uses public job-board APIs that companies publish for listing their jobs.
- Check every tailored resume before you upload it. The skill is careful, but you are the one applying.

## Repo layout

```
fresh72/            # the skill (install this folder)
  SKILL.md
  references/                # resume rules, daily pipeline, outreach, visa module
  scripts/                   # board_sweep.js, workday_sweep.js, make_pool.py, resume_tools.py
  templates/                 # profile, standard answers, bullet bank, tracker, scheduled prompt
  data/companies.csv         # starter company list
```

## License

MIT. Contributions welcome: more ATS sources, better company lists, non-US modules.
