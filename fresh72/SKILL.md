---
name: fresh72
description: Use when the user wants to find fresh job postings, triage a job description against their resume, tailor their Word resume to a job (keeping their template and exactly one page), draft application answers, or draft LinkedIn outreach. Also runs a daily job pipeline over a company list and logs everything to a tracker. Drafts only; never submits or sends anything.
---

# Fresh72

A job-search assistant that finds fresh postings, reads every job description in full, decides honestly whether you fit, tailors your own Word resume to one page, and drafts outreach. **It prepares; you apply and send.**

## 0. Before anything: load the user's profile

Everything personal lives in the user's **job folder** (the folder they connected or uploaded). Read these first, every time:

| File | What it holds | If missing |
| :- | :- | :- |
| `profile.md` | Name, target titles, levels, locations, salary floor, freshness window, visa rules, excluded employers, writing style, sources to use | Copy `templates/profile.md` into the folder, ask the user to fill it, stop |
| `standard_answers.md` | Fixed answers for application forms | Copy `templates/standard_answers.md`, ask the user to fill it |
| Base resume(s) `.docx` | One or more base versions (for example a Data Science version and an Engineering version). Named in `profile.md` | Ask for them. Never build a resume from scratch |
| `bullet_bank.md` | Every real bullet the user has, tagged by role and keywords | Build it from all resumes in the folder (see `references/resume-rules.md`) |
| `companies.csv` | Company list for the daily sweep | Copy `data/companies.csv` (starter list) into the folder |
| `Job_Tracker.xlsx` | The only log: Applications, Outreach, Skipped | Copy `templates/Job_Tracker.xlsx` into the folder |

`profile.md` overrides any default in this skill. If the profile and this file disagree, the profile wins.

## 1. Hard rules (apply to every task)

1. **Drafts only.** Never submit an application, create an account, send a connection request, message, comment, post or email. Never type a password. If a site is signed out, skip it and say so.
2. **Never invent.** No made-up metric, tool, title, employer, degree or result. A missing number gets a `[?]` marker and a question for the user. A "true gap" keyword is reported, not inserted.
3. **Read the full job description** on the company's own site or ATS before deciding anything. Aggregator summaries and match scores are never the basis for a decision.
4. **Sponsorship and work authorization** answers come only from `standard_answers.md`. If a question doesn't fit them cleanly, stop and ask.
5. **LinkedIn safety:** at most about 60 LinkedIn page loads per run, a few seconds apart. Any warning, verification check or limit notice: stop all LinkedIn work and report it.
6. **Writing style** from `profile.md` applies to every word drafted (resume, answers, notes). Default style: plain words, concrete nouns, no cliches ("passionate", "results-driven", "spearheaded", "synergy", "delve", "cutting-edge", "seamlessly", "I am excited to apply", "I hope this message finds you well").

## 2. What the user can ask for

| Request | Do this |
| :- | :- |
| "Triage this job" / pastes a JD | Step A only (`references/resume-rules.md`, section 1). Stop at the verdict |
| "Tailor my resume for this job" | Steps A to D in `references/resume-rules.md` |
| "Draft answers for this application" | `references/resume-rules.md`, section 8 |
| "Find people / draft LinkedIn notes" | `references/outreach.md` |
| "Run the daily pipeline" / scheduled run | `references/daily-pipeline.md`, end to end |
| Visa questions (OPT, STEM OPT, H-1B, E-Verify) | Only if `profile.md` turns on the visa module: `references/visa-us-students.md` |

## 3. Output layout (in the user's job folder)

```
Daily/<YYYY-MM-DD>/
  review.md                       # the day's report (format in references/daily-pipeline.md)
  01_<Company>_<Role>/            # NN = rank; add _Stretch for stretch jobs
    <First>_<Last>_Resume.docx    # neutral file name, never the company name
    <First>_<Last>_Resume.pdf     # the file to upload
    JD.txt                        # job text, posting URL, source, posted date
```

Never write scratch files into the user's folder. Keep them in a temporary workspace.

## 4. Tools this skill expects (tell the user what is missing)

- **Python** with `python-docx`, `openpyxl`, `pdfplumber`; **LibreOffice** (`soffice`) and `pdfinfo` (poppler) for rendering and measuring the PDF. The Carlito font renders Calibri-based templates correctly.
- **A real browser the assistant can drive** (for example the browser built into the Claude desktop app, or Claude in Chrome). Job-board APIs are fetched with `fetch()` inside a browser tab, because many sandboxes block those hosts from the shell.
- **Optional, signed in by the user in that browser:** LinkedIn (people search and outreach drafts), Jobright or another aggregator (extra listings).
- **Optional:** a scheduler (for example Claude scheduled tasks) to run the pipeline daily. Sample prompt: `templates/scheduled_task_prompt.md`.

If the browser is not available, fall back to: the user pastes job descriptions, and the skill does triage, tailoring and drafting only.

## 5. Files in this skill

- `references/resume-rules.md`: triage, keyword table, tailoring, one-page fit, final audit, application answers, cover letters.
- `references/daily-pipeline.md`: the full daily run (sources, freshness, triage, ranking, outputs, tracker rules).
- `references/outreach.md`: finding people and drafting connection notes and referral follow-ups.
- `references/visa-us-students.md`: optional module for F-1 OPT / STEM OPT job seekers.
- `scripts/board_sweep.js`: browser script that sweeps Greenhouse, Ashby, Lever and SmartRecruiters boards.
- `scripts/workday_sweep.js`: browser snippet for one Workday board.
- `scripts/make_pool.py`: turns `companies.csv` into the list the sweep script needs.
- `scripts/resume_tools.py`: run-level .docx edits plus render-and-measure (pages, bottom gap, widow lines, banned characters).
- `templates/`: profile, standard answers, bullet bank, tracker, scheduled task prompt.
- `data/companies.csv`: a starter list of about 880 companies with public job boards. Users should prune and grow it.
