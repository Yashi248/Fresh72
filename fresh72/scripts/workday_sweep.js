// Workday board sweep for ONE employer.
// Workday blocks cross-origin requests, so the tab must be on the employer's Workday host.
//
// 1. Navigate the tab to  https://<tenant>.<wdN>.myworkdayjobs.com/robots.txt#<site>
//    (robots.txt loads fast; the site name rides in the URL hash).
//    Example: https://visa.wd5.myworkdayjobs.com/robots.txt#visa
// 2. Run this snippet. It returns "site: title|location|path ;; ..." for postings
//    posted Today / Yesterday / 2 or 3 Days Ago with a target-looking title.
// 3. Read a posting with:
//    await (await fetch(`/wday/cxs/<tenant>/<site>/job/<externalPath without /job/>`)).json()
//    -> .jobPostingInfo.jobDescription (HTML), .postedOn, .location
//
// If your browser tool can batch steps, alternate navigate + this snippet for ~12 hosts per call.

(async () => {
  const [tenant] = location.hostname.split('.');
  const site = location.hash.slice(1);
  const TERMS = ['data scientist', 'machine learning', 'AI engineer', 'software engineer', 'data engineer'];
  const FRESH = /^Posted (Today|Yes|[23] D)/;               // Today, Yesterday, 2 or 3 Days Ago
  const TITLE = /scien|learn|\bAI\b|\bML\b|engineer|developer/i;
  const BAD = /senior|sr\.|staff|princ|lead|manag|direct|intern|vice pres/i;
  const out = [];
  for (const q of TERMS) {
    try {
      const r = await fetch(`/wday/cxs/${tenant}/${site}/jobs`, {
        method: 'POST', headers: { 'content-type': 'application/json' },
        body: JSON.stringify({ appliedFacets: {}, limit: 20, offset: 0, searchText: q }),
      });
      const j = await r.json();
      for (const p of j.jobPostings || [])
        if (FRESH.test(p.postedOn) && TITLE.test(p.title) && !BAD.test(p.title))
          out.push(p.title + '|' + p.locationsText + '|' + p.externalPath);
    } catch (e) { out.push('ERROR ' + q); }
  }
  return site + ': ' + [...new Set(out)].join(' ;; ');
})();
