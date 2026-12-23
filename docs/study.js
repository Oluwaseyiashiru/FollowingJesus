// The verses and words of a full study open in a sheet. Their text is in s/<name>.json, fetched on the first tap.
const sheet = document.getElementById('sheet'), told = document.getElementById('told'), back = document.getElementById('back');
let D, stack = [];
const esc = s => String(s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const LANG = {he:'Hebrew', gr:'Greek', ar:'Aramaic'};
const BOOKS = {Gen:'Genesis',Exod:'Exodus',Lev:'Leviticus',Num:'Numbers',Deut:'Deuteronomy',Josh:'Joshua',Judg:'Judges',Ruth:'Ruth','1Sam':'1 Samuel','2Sam':'2 Samuel','1Kgs':'1 Kings','2Kgs':'2 Kings','1Chr':'1 Chronicles','2Chr':'2 Chronicles',Ezra:'Ezra',Neh:'Nehemiah',Esth:'Esther',Job:'Job',Ps:'Psalm',Prov:'Proverbs',Eccl:'Ecclesiastes',Song:'Song of Solomon',Isa:'Isaiah',Jer:'Jeremiah',Lam:'Lamentations',Ezek:'Ezekiel',Dan:'Daniel',Hos:'Hosea',Joel:'Joel',Amos:'Amos',Obad:'Obadiah',Jonah:'Jonah',Mic:'Micah',Nah:'Nahum',Hab:'Habakkuk',Zeph:'Zephaniah',Hag:'Haggai',Zech:'Zechariah',Mal:'Malachi',Matt:'Matthew',Mark:'Mark',Luke:'Luke',John:'John',Acts:'Acts',Rom:'Romans','1Cor':'1 Corinthians','2Cor':'2 Corinthians',Gal:'Galatians',Eph:'Ephesians',Phil:'Philippians',Col:'Colossians','1Thess':'1 Thessalonians','2Thess':'2 Thessalonians','1Tim':'1 Timothy','2Tim':'2 Timothy',Titus:'Titus',Phlm:'Philemon',Heb:'Hebrews',Jas:'James','1Pet':'1 Peter','2Pet':'2 Peter','1John':'1 John','2John':'2 John','3John':'3 John',Jude:'Jude',Rev:'Revelation'};
const vname = k => { const [b,c,v] = k.split('.'); return `${BOOKS[b]||b} ${c}:${v}`; };

function refHTML(i){
  const R = D.R[i];
  const chs = new Set(R.k.map(k => k.split('.').slice(0,2).join('.')));
  let h = `<h2 id="sh-h">${esc(R.q)}</h2><div class="lab">NASB 1995</div>`;
  if (R.w.length) h += `<p class="whole">This points to the whole chapter. A few of its verses are shown here.</p>`;
  let txt = '', prev = null, fns = [], notes = [];
  R.k.forEach(k => {
    const [b,c,v] = k.split('.'); const V = D.V[k]; if (!V) return;
    if (prev && !(prev[0]===c && +prev[1]+1 === +v)) txt += '<span class="gap">…</span>';
    if (V.t) txt += `<span class="ptitle" style="display:block">${V.t}</span>`;
    const lab = chs.size > 1 ? `${c}:${v}` : v;
    txt += `<sup>${lab}</sup>${V.h} `;
    V.n.forEach(n => fns.push(`<li><b>${lab}</b> ${esc(n)}</li>`));
    if (D.N[k]) notes.push([k, D.N[k]]);
    prev = [c, v];
  });
  h += `<p class="vt">${txt}</p>`;
  R.k.forEach(k => {
    const V = D.V[k]; if (!V || !V.o) return;
    const [b,c,v] = k.split('.'); const lab = chs.size > 1 ? `${c}:${v}` : v;
    const he = /[\u0590-\u05FF]/.test(V.o.map(x=>x[0]).join(''));
    const o = V.o.map(x => x[1] ? `<button class="wd" data-w="${x[1]}">${esc(x[0])}</button>` : esc(x[0])).join(' ');
    h += `<div class="po"><div class="lab">${he ? 'Hebrew' : 'Greek'}, ${esc(lab)}</div><p class="c-o ${he ? 'he' : 'gr'}" lang="${he ? 'he' : 'grc'}" ${he ? 'dir="rtl"' : ''}>${o}</p><p class="c-x">${esc(V.o.map(x=>x[2]).join(' '))}</p><p class="lit">${esc(V.o.map(x=>x[3]).join(' '))}</p></div>`;
  });
  if (fns.length) h += `<ol class="fn">${fns.join('')}</ol>`;
  notes.forEach(([k, n]) => { h += `<div class="note"><div class="lab">In the original, ${esc(vname(k))}</div>${n}</div>`; });
  return h;
}

function wordHTML(k, label){
  const W = D.W[k]; if (!W) return '<p>Not found.</p>';
  const L = LANG[W.lang] || '';
  let h = `<div class="lab" id="sh-h">${L}${label ? `, as in “${esc(label)}”` : ''}</div>`;
  if (W.i) {
    h += `<h2>${esc(vname(W.v))}, word by word</h2>`;
    h += `<ul class="il ${W.lang==='he'?'rtl':''}">` + W.i.map(r => `<li><span class="o ${W.lang}" lang="${W.lang==='he'?'he':'grc'}" ${W.lang==='he'?'dir="rtl"':''}>${esc(r.o)}</span><span class="n">${r.n && D.W[r.n] ? `<button class="wd" data-w="${r.n}">${r.n}</button>` : ''}</span><span class="t">${esc(r.t)}</span><span class="g">${esc(r.g)}</span></li>`).join('') + '</ul>';
    h += `<p class="go"><button class="ref" data-r="${W.vr}">Read ${esc(vname(W.v))} in the NASB 1995</button></p>`;
    return h;
  }
  if (W.o) h += `<p class="orig ${W.lang}" lang="${W.lang==='he'?'he':W.lang==='gr'?'grc':'syc'}" ${W.lang!=='gr'?'dir="rtl"':''}>${esc(W.o || W.l)}</p>`;
  else if (W.l) h += `<p class="orig ${W.lang}" lang="${W.lang==='he'?'he':'grc'}" ${W.lang==='he'?'dir="rtl"':''}>${esc(W.l)}</p>`;
  if (W.x) h += `<p class="xl">${esc(W.x)}</p>`;
  if (W.n) h += `<span class="pill">Strong’s ${esc(W.n)}</span>`;
  if (W.s) h += `<p class="def">${esc(W.s)}</p>`;
  if (W.k) h += `<p class="kjv">KJV renders it: ${esc(W.k)}</p>`;
  if (W.d) h += `<p class="extra">${esc(W.d)}</p>`;
  if (W.vr !== undefined) h += `<p class="go"><button class="ref" data-r="${W.vr}">Read ${esc(vname(W.v))} in the NASB 1995</button></p>`;
  if (W.c) h += `<p class="caution">${esc(W.c)}</p>`;
  return h;
}

async function show() {
  const it = stack.at(-1);
  back.hidden = stack.length < 2;
  if (!sheet.open) sheet.showModal();
  if (!D) {
    told.innerHTML = '<p id="sh-h">Opening</p>';
    try {
      const r = await fetch(`${document.body.dataset.study}.json`);
      if (!r.ok) throw r.status;
      D = await r.json();
    } catch {
      told.innerHTML = '<p id="sh-h">This could not be opened. Check your connection, close this and try again.</p>';
      return;
    }
    if (it !== stack.at(-1)) return; // closed, or another was chosen, while it loaded
  }
  told.innerHTML = 'r' in it ? refHTML(it.r) : wordHTML(it.w, it.label);
  told.scrollTop = 0;
  told.focus({preventScroll: true});
}
document.addEventListener('click', e => {
  const b = e.target.closest('.ref,.wd');
  if (!b) return;
  stack.push(b.dataset.r ? {r: +b.dataset.r} : {w: b.dataset.w, label: b.closest('.il') ? '' : b.textContent.trim()});
  show();
});
back.addEventListener('click', () => { stack.pop(); show(); });
document.getElementById('shut').addEventListener('click', () => sheet.close());
sheet.addEventListener('close', () => { stack = []; });
sheet.addEventListener('click', e => { if (e.target === sheet) sheet.close(); });
document.getElementById('all').addEventListener('click', e => {
  const open = e.target.getAttribute('aria-pressed') !== 'true';
  document.querySelectorAll('.card details').forEach(d => { d.open = open; });
  e.target.setAttribute('aria-pressed', open);
  e.target.textContent = open ? 'Close every layer' : 'Open every layer';
});
