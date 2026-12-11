const { chromium } = require('C:/Users/mtyf2/Desktop/SMC 開発ソフト/smc-pad-selector/node_modules/playwright-core');
(async () => {
  const b = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe' });
  const pg = await b.newPage({ viewport: { width: 1200, height: 900 } });
  const errs = []; pg.on('pageerror', e => errs.push(String(e))); pg.on('console', m => { if (m.type()==='error') errs.push(m.text()); });
  await pg.goto('file:///C:/Users/mtyf2/Desktop/SMC 開発ソフト/KQ2-Series-selection/smc_kq2_v31.html');
  const N = +process.argv[2] || 400, NA = +process.argv[3] || 150;
  const res = await pg.evaluate(({N,NA}) => {
    const idx = buildRevIdx();
    const bySet = {}; idx.forEach(r => { (bySet[r.pu+'|'+r.sm+'|'+r.st] ||= new Set()).add(r.pn); });
    // 決定的な抜き取り
    const pick = []; const step = idx.length / N; for (let i = 0; i < N; i++) pick.push(idx[Math.floor(i*step)]);
    let tot=0, bad=[], knobsN=0, applied=0, applyBad=[], stuck=[], ordSeen=0;
    const valid = (pn, after) => {
      let base = pn, bit = 0;
      if (base.startsWith('10-')) { base = base.slice(3); bit = 1; }
      if (/-X12$/.test(base)) { base = base.slice(0,-4); bit = 2; } else if (/-X35$/.test(base)) { base = base.slice(0,-4); bit = 4; }
      let qs = false;
      const set = bySet[after.push+'|'+after.sm+'|'+after.st];
      if (!set.has(base) && /QS$/.test(base)) { base = base.replace(/QS$/, 'S'); qs = true; }
      if (!set.has(base)) return 'nobase:'+base;
      if (bit && !((ORD_OK[base]||0) & bit)) return 'ordng:'+pn;
      return null;
    };
    pick.forEach((r, k) => {
      document.getElementById('rev-in').value = r.pn; doRev();
      const gi = REVG.findIndex(g => g.some(x => x.pn===r.pn && x.pu===r.pu && x.sm===r.sm && x.st===r.st && x.type===r.type && x.model===r.model));
      if (gi < 0) { stuck.push(['nogroup', r.pn]); return; }
      openHead(gi);
      // 全欄を実品番の値に
      S.tube=r.t; S.conn=r.c; S.mat=r.m; S.sc=r.s; ['ord-clean','ord-x12','ord-x35','ord-qs'].forEach(i=>document.getElementById(i).checked=false); updateAll();
      const cur = buildPN();
      if (!cur.done || cur.pn !== r.pn) { stuck.push(['setup', r.pn, cur.pn]); return; }
      // ord 状態もランダムに（適用可能なものがあれば）
      const ords = [['ord-clean',cleanApplicable],['ord-x12',x12Applicable],['ord-x35',x35Applicable]].filter(o=>o[1]());
      if (ords.length && k % 2 === 0) { const c = document.getElementById(ords[k % ords.length][0]); c.checked = true; ordExcl(c); ordSeen++; }
      const pn0 = buildPN().pn;
      const ks = kqKnobs(pn0); knobsN += ks.length;
      ks.forEach(kn => kn.alts.forEach(a => {
        if (a.on || a.dis) return;
        tot++;
        const why = valid(a.pn, a.res.after);
        if (why) bad.push([pn0, kn.key, a.val, a.pn, why]);
      }));
      // 適用テスト（先頭の一部）
      if (k < NA) {
        const snapS = JSON.stringify(S);
        ks.forEach(kn => kn.alts.forEach(a => {
          if (a.on || a.dis) return;
          // 毎回元の状態へ戻す
          document.getElementById('rev-in').value = r.pn; doRev(); const g2 = REVG.findIndex(g => g.some(x => x.pn===r.pn && x.pu===r.pu && x.sm===r.sm && x.st===r.st && x.type===r.type && x.model===r.model)); openHead(g2);
          S.tube=r.t; S.conn=r.c; S.mat=r.m; S.sc=r.s; ['ord-clean','ord-x12','ord-x35','ord-qs'].forEach(i=>document.getElementById(i).checked=false); updateAll();
                    if (pn0 === r.pn) {
            const ks2 = kqKnobs(r.pn); const kn2 = ks2.find(x=>x.key===kn.key); const a2 = kn2 && kn2.alts.find(x=>x.val===a.val);
            if (!a2 || a2.dis) { applyBad.push([r.pn,kn.key,a.val,'gone']); return; }
            kqPick(kn.key, a2.val, a2);
            const shown = document.getElementById('pn-seg') ? document.getElementById('pn-seg').textContent : null;
            applied++;
            if (shown !== a2.pn || buildPN().pn !== a2.pn) applyBad.push([r.pn,kn.key,a.val,a2.pn,shown]);
          }
        }));
      }
    });
    return {tot, bad: bad.slice(0,15), nbad: bad.length, knobsN, applied, applyBad: applyBad.slice(0,10), nApplyBad: applyBad.length, stuck: stuck.slice(0,10), nstuck: stuck.length, ordSeen, idx: idx.length};
  }, {N, NA});
  console.log(JSON.stringify(res, null, 1));
  console.log('errs', errs.slice(0,5));
  await b.close();
})();
