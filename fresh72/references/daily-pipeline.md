# Daily pipeline

Finds fresh postings from several sources, reads every job description, prepares tailored resumes for the best matches, drafts outreach, and logs everything. **No submitting, no sending, no accounts.**

All numbers below (freshness window, daily target, limits) are defaults; `profile.md` overrides them.

## Setup checks

1. Read `profile.md`, `standard_answers.md`, `bullet_bank.md` (build it if missing), `companies.csv`, `Job_Tracker.xlsx`.
2. Open the browser. If a signed-in source (LinkedIn, Jobright) is signed out, skip that source and say so in the final message.
3. Tracker saving: edit with openpyxl (never `data_only=True`), append rows only, never touch the Summary sheet, headers or formatting. If the file is locked (open in Excel), write `Daily/<date>/tracker_rows_pending.csv` instead and say so.

## Part 0: Follow-ups from earlier days

- Outreach sheet rows with a Date Sent and no Accepted On: check LinkedIn (My Network, connections sorted by recently added). For each newly accepted person, draft a follow-up (see `outreach.md`). Don't edit the Outreach sheet; the user confirms acceptances.
- Applications rows still "Prepared": check whether each posting is still open. Closed ones get Status "Closed", Last Update today, a short note. (This is the only allowed edit to existing rows.)
- Companies with 2+ rejections that arrived within 24 hours of applying are likely auto-screens: rank their future jobs lower.

## Part 1: Sources

Keep postings with a target title (from the profile), an allowed location, and a **first-posted date inside the freshness window (default 72 hours)**. Dates from company APIs are authoritative.

**A. Company board sweep (daily).** For every `companies.csv` row with Daily Check = "Yes", fetch the public API:
- Greenhouse: `https://boards-api.greenhouse.io/v1/boards/<slug>/jobs` (date: `first_published`)
- Ashby: `https://api.ashbyhq.com/posting-api/job-board/<slug>?includeCompensation=true` (`publishedAt`)
- Lever: `https://api.lever.co/v0/postings/<slug>?mode=json` (`createdAt`, epoch ms)
- SmartRecruiters: `https://api.smartrecruiters.com/v1/companies/<slug>/postings?limit=100` (`releasedDate`)

Run it with `scripts/board_sweep.js` inside any browser tab (these APIs allow cross-origin requests). Build its input with `scripts/make_pool.py`. A browser call usually times out after about 45 seconds, so the script runs in the background and stores results on `window.SW`; poll until `SW.fin` is true. If a board errors, set that row's Notes to "board error <date>".

**B. Aggregator (optional, e.g. Jobright).** Use only as a source of listings; never use its match score or summary to decide. Always confirm the date on the original posting. Skip anything already in the aggregator's Applied list. Note the aggregator link so the user can mark it applied. Collect employers whose apply link is on `myworkdayjobs.com` to grow the Workday pool.

**C. New-grad lists (optional).** SimplifyJobs: `https://raw.githubusercontent.com/SimplifyJobs/New-Grad-Positions/dev/.github/scripts/listings.json` (fields `active`, `date_posted` in Unix seconds). Confirm each on the company's own posting.

**D. Startup boards (optional, e.g. YC Work at a Startup).** Pages carry a `data-page` JSON attribute with postings and relative dates. Prefer the company's own ATS link when one exists.

**E. Hacker News "Who is hiring?" (optional, monthly).** Add fitting companies to `companies.csv`.

**F. Workday boards (daily).** For rows with ATS "workday" (URL form `https://<tenant>.<wdN>.myworkdayjobs.com/<site>`), open any page on that host (for example `/robots.txt`), then run `scripts/workday_sweep.js`, which POSTs to `/wday/cxs/<tenant>/<site>/jobs` for a few search terms and keeps "Posted Today / Yesterday / 2 Days Ago / 3 Days Ago". Cross-origin calls to Workday fail, so the tab must be on the same host. Batch several hosts per browser call if the browser tool supports batching. Each Workday employer needs its own applicant account: flag that in review.md.

**G. Cap-exempt employers (optional, visa module).** Universities, academic medical centers and nonprofit research institutes (Tier "C"). See `visa-us-students.md`.

**H. Staffing agencies (optional).** Tier "S". Read employment type, duration and pay (hourly x 2,080 for the salary floor). Skip C2C/1099 if the profile requires W2. Rank after direct employers of similar fit.

## Merge and de-duplicate

Remove duplicates (same posting link, or same company + role). Skip anything already on the Applications or Skipped sheet, and companies over the per-company limit (default 2 applications in 30 days).

## Read and triage every remaining job

Open the original posting and read it in full (responsibilities, required and preferred qualifications, years, stack, location, graduation window, salary, employment type, sponsorship or citizenship language). If it's gone, skip it. Then run the triage in `resume-rules.md`, section 1, and record the one-to-two-line reasoning for every job, kept or skipped.

## Rank

Regular jobs first, by fit (must-haves met, how much tailoring is needed, proof strength). Tie-breakers from the profile (for example E-Verify enrolled, fewer applicants, smaller companies). Keep the best N (default 15 to 20). If fewer pass, say so; never lower the bar or the freshness rule. Stretch jobs only fill the gap up to N (default max 10); otherwise list them as "Stretch candidates not prepared".

## Prepare each kept job

Folder `Daily/<date>/<NN>_<Company>_<Role>[_Stretch]/` with the tailored resume (.docx + .pdf), JD.txt, and a cover letter only if required. Note the application system (Greenhouse, Lever, Ashby, Workday, LinkedIn Easy Apply, company site, other). Draft answers for likely questions.

## People (optional, LinkedIn)

For the top 10 jobs, up to 2 people each (recruiter, hiring manager or team member, alumni of the user's school, former colleagues). Draft notes per `outreach.md`. Rank everyone and mark the best 10 to 15 "send today".

## Company pool upkeep

Edit `companies.csv` only by appending rows or updating Last Relevant Posting and Notes. New company with a target-title job today: try Greenhouse, Ashby and Lever slugs; if one returns jobs, add it as Tier "A" with Daily Check "Yes". Workday employers: Tier "W". Otherwise Tier "B" with Daily Check set to the source that found it.

## Before saving

Scan every drafted text and resume for the banned characters in the profile and fix them.

## Output

**`Daily/<date>/review.md`:**
1. Follow-ups (accepted connections + drafted follow-ups).
2. Jobs, in rank order: folder, company, role, location, posted date, source, employment type, salary, flags (Workday, staffing, visa notes), posting and apply links, system, verdict + reasoning, must-haves table, red flags, the edit list, `[?]` items, drafted answers, form fields not covered by standard_answers.md, people + drafted notes. Then "Stretch candidates not prepared".
3. Skipped: every job read but not kept, with the specific must-have that ruled it out.
4. Sources: counts per source, errors, companies added, earlier jobs now closed.

**Tracker:** one Applications row per kept job (Date Prepared, Company, Role, Location, Work Type, Posted Date, Posting Link, Apply Link, Application System, Resume Used, Base Variant, Why It Fits, Salary Range, Status = "Prepared", notes); one Skipped row per skipped job. Use the same fonts and date formats as the existing rows.

**Final message:** jobs read by source, jobs kept (regular and Stretch), top 5, follow-ups ready, people found, companies added, closed jobs, anything needing the user's input, the folder path. Short.

## After the user applies (live session)

Give each job as a compact block: apply link, resume PDF path, form answers, written answers, people with notes. The user fills and submits the form and sends the notes. Fill a form in the browser only when asked, and stop before Submit. Then update the tracker in one save: Status "Applied", Date Applied, Last Update, Referral Contact(s), and one Outreach row per person sent.
