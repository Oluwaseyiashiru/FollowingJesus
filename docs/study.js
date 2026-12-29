// The verses and words of a full study open in a sheet. Their text is in s/<name>.json, fetched on the first tap. A day keeps its words in d/words.json.
const sheet = document.getElementById('sheet'), told = document.getElementById('told'), back = document.getElementById('back');
let D, stack = [];
const esc = s => String(s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const LANG = {he:'Hebrew', gr:'Greek', ar:'Aramaic'};
const BOOKS = {Gen:'Genesis',Exod:'Exodus',Lev:'Leviticus',Num:'Numbers',Deut:'Deuteronomy',Josh:'Joshua',Judg:'Judges',Ruth:'Ruth','1Sam':'1 Samuel','2Sam':'2 Samuel','1Kgs':'1 Kings','2Kgs':'2 Kings','1Chr':'1 Chronicles','2Chr':'2 Chronicles',Ezra:'Ezra',Neh:'Nehemiah',Esth:'Esther',Job:'Job',Ps:'Psalm',Prov:'Proverbs',Eccl:'Ecclesiastes',Song:'Song of Solomon',Isa:'Isaiah',Jer:'Jeremiah',Lam:'Lamentations',Ezek:'Ezekiel',Dan:'Daniel',Hos:'Hosea',Joel:'Joel',Amos:'Amos',Obad:'Obadiah',Jonah:'Jonah',Mic:'Micah',Nah:'Nahum',Hab:'Habakkuk',Zeph:'Zephaniah',Hag:'Haggai',Zech:'Zechariah',Mal:'Malachi',Matt:'Matthew',Mark:'Mark',Luke:'Luke',John:'John',Acts:'Acts',Rom:'Romans','1Cor':'1 Corinthians','2Cor':'2 Corinthians',Gal:'Galatians',Eph:'Ephesians',Phil:'Philippians',Col:'Colossians','1Thess':'1 Thessalonians','2Thess':'2 Thessalonians','1Tim':'1 Timothy','2Tim':'2 Timothy',Titus:'Titus',Phlm:'Philemon',Heb:'Hebrews',Jas:'James','1Pet':'1 Peter','2Pet':'2 Peter','1John':'1 John','2John':'2 John','3John':'3 John',Jude:'Jude',Rev:'Revelation'};
const vname = k => { const [b,c,v] = k.split('.'); return `${BOOKS[b]||b} ${c}:${v}`; };

// One template for every scripture: the English to read, everything else closed under it.
const drop = (t, h) => h ? `<details><summary>${t}</summary>${h}</details>` : '';
function refHTML(i){
  const C = D.C?.[i], R = D.R[i];
  if (C) return `<h2 id="sh-h">${esc(C.q)}</h2><div class="vt c-en">${C.en.join(' ')}</div><div class="card">${drop(`${C.l}, and how to say it`, C.o.join(''))}${C.d.join('')}${drop('Footnotes', C.f && `<ol class="fn">${C.f}</ol>`)}</div>`;
  const chs = new Set(R.k.map(k => k.split('.').slice(0,2).join('.')));
  let txt = '', prev = null, fns = '', orig = '', lit = '', notes = '', lang = '';
  R.k.forEach(k => {
    const [b,c,v] = k.split('.'), V = D.V[k]; if (!V) return;
    if (prev && !(prev[0]===c && +prev[1]+1 === +v)) txt += '<span class="gap">…</span>';
    const lab = chs.size > 1 ? `${c}:${v}` : v;
    txt += `<sup>${lab}</sup>${V.h} `;
    V.n.forEach(n => fns += `<li><b>${lab}</b> ${esc(n)}</li>`);
    if (D.N[k]) notes += D.N[k];
    prev = [c, v];
    if (!V.o) return;
    const he = /[\u0590-\u05FF]/.test(V.o.map(x=>x[0]).join('')); lang = he ? 'Hebrew' : 'Greek';
    const tap = (x, t) => x[1] ? `<button class="wd" data-w="${x[1]}">${esc(t)}</button>` : esc(t);
    orig += `<p class="c-o ${he ? 'he' : 'gr'}" lang="${he ? 'he' : 'grc'}" ${he ? 'dir="rtl"' : ''}><sup>${lab}</sup>${V.o.map(x => tap(x, x[0])).join(' ')}</p><p class="c-x">${esc(V.o.map(x=>x[2]).join(' '))}</p>`;
    lit += `<p class="c-lit"><sup>${lab}</sup>${V.o.map(x => tap(x, x[3])).join(' ')}</p>`;
  });
  return `<h2 id="sh-h">${esc(R.q)}</h2><p class="vt">${txt}</p><div class="card">${drop(`${lang}, and how to say it`, orig)}${drop('Word for word', lit)}${drop('In the original', notes)}${drop('Footnotes', fns && `<ol class="fn">${fns}</ol>`)}</div>`;
}

function wordHTML(k, label){
  const W = D.W[k]; if (!W) return '<p>Not found.</p>';
  const L = LANG[W.lang] || '';
  let h = `<div class="lab" id="sh-h">${L}${label ? `, as in “${esc(label)}”` : ''}</div>`;
  if (W.i) {
    h += `<h2>${esc(vname(W.v))}, word by word</h2>`;
    h += `<ul class="il ${W.lang==='he'?'rtl':''}">` + W.i.map(r => `<li><span class="o ${W.lang}" lang="${W.lang==='he'?'he':'grc'}" ${W.lang==='he'?'dir="rtl"':''}>${esc(r.o)}</span><span class="n">${r.n && D.W[r.n] ? `<button class="wd" data-w="${r.n}">${r.n}</button>` : ''}</span><span class="t">${esc(r.t)}</span><span class="g">${esc(r.g)}</span></li>`).join('') + '</ul>';
    h += `<p class="go"><button class="ref" data-r="${W.vr}">Read ${esc(vname(W.v))}</button></p>`;
    return h;
  }
  if (W.o) h += `<p class="orig ${W.lang}" lang="${W.lang==='he'?'he':W.lang==='gr'?'grc':'syc'}" ${W.lang!=='gr'?'dir="rtl"':''}>${esc(W.o || W.l)}</p>`;
  else if (W.l) h += `<p class="orig ${W.lang}" lang="${W.lang==='he'?'he':'grc'}" ${W.lang==='he'?'dir="rtl"':''}>${esc(W.l)}</p>`;
  if (W.x) h += `<p class="xl">${esc(W.x)}</p>`;
  if (W.n) h += `<span class="pill">Strong’s ${esc(W.n)}</span>`;
  if (W.s) h += `<p class="def">${esc(W.s)}</p>`;
  if (W.k) h += `<p class="kjv">KJV renders it: ${esc(W.k)}</p>`;
  if (W.d) h += `<p class="extra">${esc(W.d)}</p>`;
  if (W.vr !== undefined) h += `<p class="go"><button class="ref" data-r="${W.vr}">Read ${esc(vname(W.v))}</button></p>`;
  if (W.c) h += `<p class="caution">${esc(W.c)}</p>`;
  return h;
}

async function show() {
  const it = stack.at(-1);
  back.hidden = stack.length < 2;
  if (!sheet.open) sheet.showModal();
  const wait = D?.need?.(it); // the archive brings its verses and words in pieces
  if (!D || wait || 'w' in it && !D.W) {
    told.innerHTML = '<p id="sh-h">Opening</p>';
    try {
      const get = async f => { const r = await fetch(`${f}.json`); if (!r.ok) throw r.status; return r.json(); };
      D ??= await get(document.body.dataset.study);
      if ('w' in it) D.W ??= await get('words'); // the days share one list of words
      await wait;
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
document.getElementById('all')?.addEventListener('click', e => {
  const open = e.target.getAttribute('aria-pressed') !== 'true';
  document.querySelectorAll('.card details').forEach(d => { d.open = open; });
  e.target.setAttribute('aria-pressed', open);
  e.target.textContent = open ? 'Close every layer' : 'Open every layer';
});
// A link to the appendix opens the part it points to, and that part leads back.
let from;
document.addEventListener('click', e => {
  const a = e.target.closest('.ap'); if (!a) return;
  e.preventDefault(); from = a;
  const d = document.querySelector(a.getAttribute('href')); d.open = true;
  d.querySelector('.bk')?.remove();
  d.insertAdjacentHTML('beforeend', '<button type="button" class="bk">Back to where you were reading</button>');
  d.scrollIntoView(); d.querySelector('summary').focus({preventScroll: true});
});
document.addEventListener('click', e => { if (e.target.closest('.bk')) { from.scrollIntoView({block: 'center'}); from.focus({preventScroll: true}); } });
