{
for(const t of document.querySelectorAll('.stack')){const h=[...t.rows[0].cells].map(c=>c.textContent);for(const r of t.tBodies[0].rows)[...r.cells].forEach((c,i)=>c.dataset.l=h[i])}
for(const b of document.querySelectorAll('[data-copy]'))b.addEventListener('click',async()=>{const e=document.getElementById(b.dataset.copy),t=e.closest('details').querySelector('summary b').textContent,s=t+'\n\n'+e.innerText.replace(/Copy this devotional|Copied/,'').trim();try{await navigator.clipboard.writeText(s);b.textContent='Copied'}catch{const r=document.createRange();r.selectNodeContents(e);const g=getSelection();g.removeAllRanges();g.addRange(r);b.textContent='Selected. Press copy'}setTimeout(()=>b.textContent='Copy this devotional',2500)});
}
