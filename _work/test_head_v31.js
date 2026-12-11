const { chromium } = require('C:/Users/mtyf2/Desktop/SMC 開発ソフト/smc-pad-selector/node_modules/playwright-core');
(async () => {
  const b = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe' });
  const pg = await b.newPage({ viewport: { width: 400, height: 900 } });
  const errs = [];
  pg.on('pageerror', e => errs.push(String(e)));
  pg.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await pg.goto('file:///C:/Users/mtyf2/Desktop/SMC 開発ソフト/KQ2-Series-selection/smc_kq2_v31.html');
  const t0 = Date.now();
  const n = await pg.evaluate(() => buildRevIdx().length);
  console.log('index', n, 'ms', Date.now() - t0);
  const state = () => pg.evaluate(() => ({ push: S.push, sm: S.sm, st: S.st, type: S.type, model: S.model, tube: S.tube, conn: S.conn, mat: S.mat, sc: S.sc, pn: document.getElementById('pn-disp').textContent.trim() }));
  for (const q of ['KQ2H06', 'KQ2L08-02', 'KQ2H0601AS', 'kq2h06 01 as', 'KQ2', 'KQ2ZZ99', 'KQ2H06-01AS', 'KQ2P']) {
    await pg.fill('#rev-in', q);
    const info = await pg.evaluate(() => ({ groups: REVG.length, first: (document.querySelector('#rev-out .hit')||{}).innerText || document.getElementById('rev-out').innerText }));
    await pg.click('#rev-out .hit button').catch(() => {});
    console.log(JSON.stringify(q), info.groups, info.first.replace(/\n/g, ' / ').slice(0, 110));
    if (info.groups) console.log('   ->', JSON.stringify(await state()));
  }
  const w = await pg.evaluate(() => document.documentElement.scrollWidth);
  console.log('scrollWidth@400', w);
  // 総当たり
  const res = await pg.evaluate(() => {
    const idx = buildRevIdx(); let tot = 0, miss = []; const inp = document.getElementById('rev-in');
    const seen = new Set();
    for (const r of idx) {
      const lens = new Set([3, 4, 5, 6, 7, 8, r.pn.length]);
      for (const L of lens) {
        const q = r.pn.slice(0, L), key = q + '#' + [r.pu, r.sm, r.st, r.type, r.model].join('|');
        if (seen.has(key)) continue; seen.add(key);
        inp.value = q; doRev();
        const gi = REVG.findIndex(g => g.includes(idx.find(x => x === r) ));
        tot++;
        if (gi < 0) { // LIM 超えは対象外扱いで記録
          const inAll = REVG.some(g => g.includes(r));
          if (!inAll) miss.push(['nogroup', q, r.pn]); continue;
        }
        openHead(gi);
        const ok = S.push === r.pu && S.sm === r.sm && S.st === r.st && S.type === r.type && S.model === r.model &&
          (!S.tube || S.tube === r.t) && (S.conn == null || S.conn === r.c) && (S.mat === null || S.mat === r.m) && (S.sc === null || r.s === null || S.sc === r.s) &&
          es(S.type, S.model).some(e => e.pn === r.pn);
        if (!ok) miss.push(['state', q, r.pn]);
        else if (L === r.pn.length && REVG[gi].every(x=>x.pn===r.pn)) { // 完全品番は品番バーに出るはず
          if (!buildPN().done || buildPN().pn !== r.pn) miss.push(['full', q, r.pn, buildPN().pn]);
        }
      }
    }
    return { tot, miss: miss.slice(0, 15), nmiss: miss.length };
  });
  console.log('brute', res.tot, 'miss', res.nmiss, JSON.stringify(res.miss));
  console.log('errors', errs.length, errs.slice(0, 3));
  await b.close();
})();
