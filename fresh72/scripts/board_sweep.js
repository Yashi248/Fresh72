// Company board sweep: run inside any browser tab (javascript tool).
// Greenhouse, Ashby, Lever and SmartRecruiters public APIs allow cross-origin fetch.
//
// 1. Set window.POOL to the list printed by scripts/make_pool.py, e.g.
//    window.POOL = "g:stripe,a:openai,l:palantir,s:Intuitive".split(",");
// 2. Optionally set window.CFG to override the defaults below.
// 3. Paste and run this file. It runs in the background (8 requests at a time).
// 4. Poll:  ({done:SW.done, total:POOL.length, hits:SW.hits.length, fin:SW.fin})
// 5. When SW.fin is true, read SW.hits (array of {c, t, loc, d, u, emp, comp}) and SW.errs.

(() => {
  const CFG = Object.assign({
    hours: 72,
    // target titles (edit to match profile.md)
    title: /(data scien|machine learning|\bml\b|\bai\b|artificial intel|applied scien|forward deployed|deployment engineer|solutions engineer|customer engineer|member of technical staff|software engineer|software developer|data engineer|analytics engineer|llm|genai|generative)/i,
    // excluded title words
    bad: /(staff|principal|\blead\b|manager|director|head of|\bvp\b|intern|architect|distinguished|fellow)/i,
    concurrency: 8,
  }, window.CFG || {});
  const CUT = Date.now() - CFG.hours * 3600e3;
  window.SW = { done: 0, errs: [], hits: [], total: 0, fin: false };

  async function one(entry) {
    const t = entry[0], s = entry.slice(2);
    let jobs = [];
    try {
      if (t === 'g') {
        const j = await (await fetch(`https://boards-api.greenhouse.io/v1/boards/${s}/jobs`)).json();
        jobs = (j.jobs || []).map(x => ({ t: x.title, loc: x.location?.name, d: x.first_published, u: x.absolute_url }));
      } else if (t === 'a') {
        const j = await (await fetch(`https://api.ashbyhq.com/posting-api/job-board/${s}?includeCompensation=true`)).json();
        jobs = (j.jobs || []).map(x => ({ t: x.title, loc: (x.location || '') + (x.isRemote ? ' Remote' : '') + ' ' + (x.address?.postalAddress?.addressCountry || ''), d: x.publishedAt, u: x.jobUrl, comp: x.compensation?.compensationTierSummary, emp: x.employmentType }));
      } else if (t === 'l') {
        const j = await (await fetch(`https://api.lever.co/v0/postings/${s}?mode=json`)).json();
        jobs = (j || []).map(x => ({ t: x.text, loc: (x.categories?.location || '') + ' ' + (x.country || ''), d: x.createdAt, u: x.hostedUrl, emp: x.categories?.commitment }));
      } else if (t === 's') {
        const j = await (await fetch(`https://api.smartrecruiters.com/v1/companies/${s}/postings?limit=100`)).json();
        jobs = (j.content || []).map(x => ({ t: x.name, loc: (x.location?.city || '') + ' ' + (x.location?.country || '') + (x.location?.remote ? ' Remote' : ''), d: x.releasedDate, u: `https://jobs.smartrecruiters.com/${s}/${x.id}` }));
      } else { throw new Error('unknown ATS prefix'); }
      SW.total += jobs.length;
      for (const x of jobs) {
        const d = new Date(x.d).getTime();
        if (d >= CUT && CFG.title.test(x.t) && !CFG.bad.test(x.t)) SW.hits.push({ c: s, ...x });
      }
    } catch (err) { SW.errs.push(s + ': ' + err); }
    SW.done++;
  }

  (async () => {
    const q = [...window.POOL];
    const worker = async () => { while (q.length) await one(q.shift()); };
    await Promise.all(Array.from({ length: CFG.concurrency }, worker));
    SW.fin = true;
  })();
  return 'started ' + window.POOL.length + ' boards';
})();

// Tip: filter non-US locations afterwards, e.g.
// SW.hits.filter(h => !/(london|united kingdom|canada|india|germany|...)/i.test(h.loc || ''))
