# Resume rules: triage, tailoring, one-page fit, audit, answers

The user's resume is a Word (.docx) file in their own template. Every tailored resume comes back as a .docx **in the same template, filling exactly one page**. Prefer precise find-and-replace edits over rewrites.

Run the steps in order. Stop after step 1 if the verdict is Skip.

## 1. Triage (before any editing)

Read the job description the way a technical recruiter at **this** company would.

**a. Keyword table: the 15 most important keywords and phrases.** For each: rank, why it matters, category (technical skill / competency / qualification / certification / responsibility), status in the resume (present / backed by real experience but missing / true gap), and where it belongs (Summary, Skills, Experience, Projects) with an example of natural wording.

**b. Must-haves:** each hard requirement: Meets / Partly / Missing, with the resume line that proves it.

**c. Three red flags** a hiring manager would spot in 10 seconds (seniority, years, clearance or citizenship, wrong stack, location rules, "no sponsorship now or in the future", graduation window, salary below the user's floor).

**d. The deciding question:** "Can the user's real experience be honestly reframed to meet most of the must-haves with a tailored resume?" Keep the job when the gaps are things they did but the resume doesn't say yet, or minor preferred items. Skip it when a must-have is something they genuinely lack (skill, years, degree, clearance, domain) that no honest rewording covers. Write the reasoning in one or two lines.

**e. Verdict:** Apply / Apply + outreach / Stretch / Skip. No made-up scores.

**Auto-skip** (adjust in `profile.md`): requires clearance or citizenship the user lacks; states no sponsorship now or in the future (if the user needs it); graduation window the user doesn't fit; not one of the user's target role families; title is Staff / Principal / Lead / Manager (unless the profile allows it); posted salary maximum below the user's floor; user already has 2 applications at this company in the last 30 days.

**Stretch:** a job asking for more years than the user has (default: up to their years + 2), or a "Senior" title asking for no more years than that, when every other must-have is met and the match is strong. Still skip when the years are tied to a specific skill the user lacks, the posting is a PERM/sponsorship-specific ad (fixed skills list with "Master's + N years in the job offered"), or the base range starts far above the user's level. Stretch jobs rank after all regular jobs. The resume never claims more years than the user really has.

**Evidence check:** before calling a keyword a true gap, check the user's public work listed in `profile.md` (GitHub, portfolio, Hugging Face) for real use of it. Code proves a tool was used, not a business result: never take metrics from a repo unless its README states them.

## 2. Pick the starting point

1. The most similar recent tailored resume in `Daily/` (it carries template fixes), if one exists.
2. Otherwise the matching base resume named in `profile.md`.

## 3. Section rules

**Summary:** 2 to 3 lines, never longer than the base version. Lead with the role identity that matches the job title ("Data engineer who...", "AI engineer building..."), then proof (shipped work and the strongest verified metric), then the job's top 2 or 3 skills.
- Early-career postings (0 to 2 years, "I" levels, "Associate"): do not state a year count; put the degree near the end.
- New-grad postings: it's fine to open with "Recent <degree> graduate (<school>, <month year>)".
- Postings that ask for years: state the user's real years ("3+ years").

**Skills:** keep the existing category labels and "Label: items" format. Reorder items so the job's terms come first. Add a keyword only if the user really has it. Drop low-relevance items if a line wraps.

**Tech Stack lines** (if the template has them): reorder so this job's tools come first. They are the first thing to remove if the page runs long; make sure their job-relevant tools then appear in Skills.

**Bullets:** "Accomplished X, measured by Y, by doing Z". Mirror the job's exact wording where true ("A/B testing" vs "experimentation"). The first 6 words of each bullet and the top third of the page carry the match. Don't start three bullets in a row with the same verb.

**Protected bullets:** the user lists their strongest bullets in `profile.md`; never cut those. **Minimum bullets** per role and project also come from the profile.

List every edit as `old` to `new` so the user can review.

## 4. Edit the .docx in place

- Work on a copy. Never change fonts, sizes, margins or spacing.
- Edit at the run level (`scripts/resume_tools.py`): put the new text in the paragraph's first run (keeping its formatting) and clear the other runs. Keep bold labels and hyperlinks intact.
- Skills lines: keep the bold label runs; replace only the plain item runs.

## 5. Fit exactly one page

Render and measure after every change (`scripts/resume_tools.py render`):
- 1 page.
- Bottom gap 0.25 to 0.40 in (measured from the page edge). More than 0.40 looks unfinished.
- No bullet ending with a widow line of 1 to 3 words.
- No Skills line running past the right edge.
- No banned characters found (see the audit).

**Too long, in this order (stop when it fits):** fix widow lines by rewording; tighten wording; move a Tech Stack line into Skills; merge related bullets; swap the least relevant bullet for a shorter, more relevant one from the bullet bank; cut only as a last resort, never a protected bullet.

**Too short:** restore a removed Tech Stack line; add the most relevant real bullet from the bullet bank; expand the most relevant bullet with a real detail the user already stated elsewhere. Never pad, never invent, never change fonts or spacing.

**Rendering note (LibreOffice):** some Word templates use a skills table wider than 100%, which Word caps and LibreOffice does not; long runs of spaces used to right-align dates can also wrap. `resume_tools.py render` applies render-only fixes (table at 100% width, trim long space runs on lines listed in `profile.md`) to a temporary copy. Never save those fixes into the delivered .docx. Ask the user to re-export from Word if anything looks off.

## 6. Final audit (every resume)

- Banned characters from `profile.md` (default: em dash, en dash, double hyphen used as punctuation, arrows like "->" glyphs, check marks, stars, emoji).
- Date format consistent everywhere ("Aug 2025 - Present"); no mixing full and short month names.
- Job titles written the same way everywhere.
- ATS-safe: no text boxes, images, or header/footer content.
- No photo, date of birth or marital status (US norms).
- No number contradicts the user's other resume versions.

## 7. Bullet bank

`bullet_bank.md` holds every real bullet from every resume version, grouped by role or project, each tagged with role families and keywords. Build it once from all resumes in the folder; append new bullets written for a job with their tags.

## 8. Application answers and cover letters

- Form fields come from `standard_answers.md` exactly. Anything not covered: leave blank and list it for the user.
- Written answers: one short paragraph, first person, from the user's real stories, in plain everyday words; one or two numbers at most; explain concepts with an everyday comparison rather than a definition. Contractions are fine.
- Cover letter only when required or strongly invited: under 250 words, three short paragraphs (why this role here, one or two proof points, a plain close).
