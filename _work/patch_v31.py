import io, re, shutil
D = 'C:/Users/mtyf2/Desktop/SMC 開発ソフト/KQ2-Series-selection/'
SP = 'C:/Users/mtyf2/Desktop/SMC 開発ソフト/as-speedcon-selection/as_speedcon_v6.html'
shutil.copyfile(D + 'smc_kq2_v30.html', D + 'smc_kq2_v31.html')
P = D + 'smc_kq2_v31.html'
s = io.open(P, encoding='utf-8').read()
sp = io.open(SP, encoding='utf-8').read()

# ---- PNSeg 本体を速度コン v6 から写す ----
a = sp.index('const PNSeg = (() => {')
b = sp.index('/* 品番の記号ごとの代わり。')
pnseg = sp[a:b].rstrip() + '\n'

# ---- CSS ----
css = """
/* v31: 品番の記号を押して選び直す */
.pk-seg{font:inherit;color:inherit;letter-spacing:inherit;background:transparent;border:0;border-bottom:2px dotted var(--accent);padding:0 1px;margin:0 1px;cursor:pointer;border-radius:var(--radius-s) var(--radius-s) 0 0;}
.pk-seg:hover,.pk-seg.on{background:var(--sel);color:var(--sel-ink);border-bottom-style:solid;}
.pk-lit{white-space:pre;}
.pk-pop{flex-basis:100%;border:1px solid var(--accent);border-radius:var(--radius);background:var(--surface);padding:8px 12px;max-height:55vh;overflow:auto;font-family:var(--sans);}
.pk-head{display:flex;align-items:center;gap:8px;font-size:12px;font-weight:600;color:var(--head,var(--ink));margin-bottom:8px;}
.pk-x{margin-left:auto;border:1px solid var(--line-strong);background:transparent;color:var(--sub);border-radius:var(--radius);padding:2px 10px;font-size:12px;cursor:pointer;font-family:var(--sans);}
.pk-grp{margin-bottom:8px;}
.pk-name{font-size:12px;color:var(--sub);font-weight:600;margin-bottom:4px;}
.pk-chips{display:flex;flex-wrap:wrap;gap:6px;}
.pk-chip{border:1px solid var(--line-strong);background:var(--surface);color:var(--ink);border-radius:var(--radius);padding:4px 10px;font-size:13px;cursor:pointer;font-family:var(--sans);line-height:1.4;display:inline-flex;align-items:center;gap:6px;}
.pk-chip:hover{border-color:var(--ink);}
.pk-chip.on{border-color:var(--accent);background:var(--sel);color:var(--sel-ink);font-weight:600;}
.pk-chip.far{border-style:dashed;}
.pk-chip.dis{color:var(--faint);border-color:var(--line);cursor:default;}
.pk-n{font-size:11px;color:var(--sub);font-weight:400;}
.pk-note{font-size:11px;color:var(--sub);}
"""
s = s.replace('</style>', css + '</style>', 1)

# ---- HTML: ポップアップ ----
old = '    <button class="cbtn" id="copy-btn" onclick="doCopy()" disabled>コピー</button>\n'
assert old in s
s = s.replace(old, old + '    <div class="pk-pop" id="pn-pick" hidden></div>\n', 1)

# ---- ordFlags に上書き ----
old = "function ordFlags(){\n  return {"
assert old in s
s = s.replace(old, "let ORDOV=null;\nfunction ordFlags(){\n  if(ORDOV) return ORDOV;\n  return {", 1)

# ---- updatePN ----
old = "  de.innerHTML=preview+(done?webBtn(pn):''); de.className='pnval'+(done?' done':'');\n"
assert old in s
new = """  de.innerHTML=(done?'<span id="pn-seg"></span>'+webBtn(pn)+sibBtn(pn):preview); de.className='pnval'+(done?' done':'');
  if(done) PNSeg.render(document.getElementById('pn-seg'),document.getElementById('pn-pick'),pn,kqKnobs(pn),kqPick);
  else PNSeg.clear(document.getElementById('pn-pick'));
"""
s = s.replace(old, new, 1)

# ---- JS ----
js = """/* ══════════════════════════════════════════════════════
   v31: 品番の記号を押して選び直す／似た品番
   選択肢は既存の成立チェック（validModels/validTubes/validConns・resolveEntry・ORD_OK）で判定。
   状態を写して1か所だけ変え、自動選択（材質・シール）と buildPN で結果を確かめる
══════════════════════════════════════════════════════ */
function sibBtn(pn){
  if(!pn||!/^[A-Za-z0-9-]+$/.test(pn)) return '';
  return '<a class="wbtn sm" target="_blank" rel="noopener" onclick="event.stopPropagation()" href="https://kuatsu-tool.com/tools/pn-siblings#'+encodeURIComponent(pn)+'">似た品番 ↗</a>';
}
""" + pnseg + """
const KQ_DBC={};
function kqDB(){
  const k=S.push+'|'+S.sm+'|'+S.st;
  if(KQ_DBC[k]){ DB=KQ_DBC[k]; return; }
  buildRuntimeDB(); KQ_DBC[k]=DB;
}
/* 機種・径・接続・材質・シールを変えたあとの自動選択（updateAll と同じ順で syncMat→syncSeal を DOM なしで） */
function kqNorm(){
  if(S.type==='A'&&S.screwType&&S.model&&!screwAllowed('A',S.model)) S.screwType=null;
  if((S.type==='B'||S.type==='C')&&S.diamType&&S.conn&&!isDiam(S.conn,S.diamType)) S.diamType=null;
  const mo=(S.model&&S.tube)?matsFor():[];
  if(S.mat!==null&&mo.length&&!mo.includes(S.mat)) S.mat=null;
  if(mo.length===1) S.mat=mo[0];
  let scope=S.model?es(S.type,S.model).filter(e=>hit(e,S.tube,S.conn)):[];
  if(S.model&&!scope.length) scope=es(S.type,S.model);
  const show=sealField()&&S.model&&scope.some(e=>e.k==='thread');
  if(!show){ S.sc=null; return; }
  const so=(S.model&&S.tube)?sealsFor():[];
  if(S.sc!==null&&so.length&&!so.includes(S.sc)) S.sc=null;
  if(so.length===1) S.sc=so[0];
}
function kqEff(o){ return {clean:!!(o.clean&&cleanApplicable()),x12:!!(o.x12&&x12Applicable()),x35:!!(o.x35&&x35Applicable()),qs:!!(o.qs&&qsApplicable())}; }
function kqSim(mut){
  const keep=JSON.parse(JSON.stringify(S)), ov=ORDOV, db=DB, o0=ordFlags();
  ORDOV={clean:!!o0.clean,x12:!!o0.x12,x35:!!o0.x35,qs:!!o0.qs};
  mut(S,ORDOV);
  if(S.push!==keep.push) kqDB();
  kqNorm();
  const r=buildPN(), after=JSON.parse(JSON.stringify(S)), ord=kqEff(ORDOV);
  Object.keys(S).forEach(k=>delete S[k]); Object.assign(S,keep); ORDOV=ov; DB=db;
  return {pn:r.done?r.pn:null, after, ord};
}
const KQ_KEYS=['push','model','tube','conn','mat','sc','diamType','screwType'];
function kqKnobs(pn){
  const ks=[];
  if(!S.type||!S.model||!S.tube||S.mat===null) return ks;
  const o0=kqEff(ordFlags()), oj=JSON.stringify(o0);
  const mk=(key,name,own,opts)=>ks.push({key,name,alts:opts.map(([val,label,on,mut])=>{
    if(on) return {val,label,on:true,pn,mut};
    const r=kqSim(mut);
    const far=KQ_KEYS.filter(k=>!own.includes(k)).some(k=>JSON.stringify(r.after[k])!==JSON.stringify(S[k]))
      ||(!own.includes('ord')&&JSON.stringify(r.ord)!==oj);
    return {val,label,pn:r.pn,far,dis:!r.pn||r.pn===pn,res:r,mut};
  })});
  mk('push','ブッシュ形状',['push'],[['1','長円形',S.push==='1',s=>{s.push='1';}],['','真円形',S.push==='',s=>{s.push='';}]]);
  mk('model','機種',['model'],MODEL_ORDER.filter(k=>es(S.type,k).length>0).map(k=>[k,k+'（'+getBName(k,S.conn)+'）',S.model===k,s=>{s.model=k;}]));
  {const km=ks[ks.length-1], ip=pn.indexOf(S.model); if(ip>=0) km.span=[ip+3,ip+S.model.length];}
  mk('tube','チューブ外径',['tube'],allTubes(S.type).map(t=>[t,tubeLbl(t),S.tube===t,s=>{s.tube=t;}]));
  if(S.conn!=null){
    const dt=(S.type==='B')?S.diamType:null;
    mk('conn',S.type==='A'?'接続ねじ':'接続コード',['conn','diamType'],allConns(S.type).filter(c=>isDiam(c,dt)||c===S.conn).map(c=>[c,connLabel(c,connKind(S.type,c))+' ('+c+')',S.conn===c,s=>{s.conn=c;}]));
  }
  const mats=uniq(es(S.type,S.model).map(e=>e.m)).sort((a,b)=>MAT_ORDER.indexOf(a)-MAT_ORDER.indexOf(b));
  mk('mat','材質',['mat'],mats.map(m=>[m,ML[m]||m,S.mat===m,s=>{s.mat=m;}]));
  const e0=resolveEntry();
  if(sealField()&&e0&&e0.k==='thread')
    mk('seal','シール',['sc'],['','S'].map(v=>[v,v===''?'無記号（シール無し）':'S（シール剤付）',S.sc===v,s=>{s.sc=v;}]));
  const cur=o0.clean?'c':o0.x12?'12':o0.x35?'35':o0.qs?'q':'';
  const so=(c,x12,x35,q)=>(o)=>{ o.clean=c; o.x12=x12; o.x35=x35; o.qs=q; };
  mk('ord','オーダーメイド',['ord'],[['','なし'],['c','10- クリーン'],['12','-X12 白ワセリン・白'],['35','-X35 黒・ライトグレー'],['q','QS 従来品互換']].map(([v,l])=>
    [v,l,cur===v,(s,o)=>so(v==='c',v==='12',v==='35',v==='q')(o)]));
  return ks;
}
function kqLabels(){
  setCV('ch-push',S.push==='1'?'長円形':'真円形');
  document.querySelectorAll('#card-push .chip').forEach((c,j)=>c.classList.toggle('sel',(j===0)===(S.push==='1')));
  setCV('ch-model',S.model||'—',!S.model);
  setCV('ch-tube',S.tube?tubeLbl(S.tube):'—',!S.tube);
  setCV('ch-conn',S.conn?connLabel(S.conn,connKind(S.type,S.conn))+' ('+S.conn+')':'—',!S.conn);
  setCV('ch-mat',S.mat?(ML[S.mat]||S.mat):'—',!S.mat);
  setCV('ch-seal',S.sc!==null?SEAL_MAIN[S.sc]:'—',S.sc===null);
  const dl={'same':'同径','diff':'異径'};
  setCV('ch-diam',S.diamType?dl[S.diamType]:'全て',!S.diamType);
  document.querySelectorAll('#card-diam .chip').forEach(c=>c.classList.toggle('sel',c.dataset.dv===(S.diamType||'all')));
  const sl={'male':'おねじ（M/R）','female':'めねじ（Rc）','both':'両方（おねじ＋めねじ）'};
  setCV('ch-screw',S.screwType?sl[S.screwType]:'全て',!S.screwType);
  document.querySelectorAll('#card-screw .chip').forEach(c=>c.classList.toggle('sel',c.dataset.sv===(S.screwType||'all')));
}
function kqPick(key,val,a){
  const r=a.res||kqSim(a.mut);
  if(!r.pn) return;
  const pushCh=r.after.push!==S.push, diamCh=r.after.diamType!==S.diamType;
  Object.keys(S).forEach(k=>delete S[k]); Object.assign(S,r.after);
  if(pushCh) kqDB();
  if(pushCh||diamCh){ buildModelGrid(S.type); buildTubeChips(S.type); buildConnChips(S.type); }
  ['ord-clean','ord-x12','ord-x35','ord-qs'].forEach(id=>{ const c=document.getElementById(id); if(c) c.checked=!!r.ord[{'ord-clean':'clean','ord-x12':'x12','ord-x35':'x35','ord-qs':'qs'}[id]]; });
  clearResets();
  kqLabels();
  updateAll();
}

"""
marker2 = """/* ══════════════════════════════════════════════════════
   初期化：真円形"""
assert marker2 in s
s = s.replace(marker2, js + marker2, 1)
s = s.replace('<!-- v30: 品番・頭品番から開く欄を追加', '<!-- v31: 品番の記号を押して選び直す・似た品番リンク（選定ロジック・データは v30 と同じ） -->\n<!-- v30: 品番・頭品番から開く欄を追加', 1)
io.open(P, 'w', encoding='utf-8', newline='').write(s)
print('ok')
