// Builds script-trainer/script-trainer.pdf from the data inside index.html
const fs=require('fs'),path=require('path');
const {chromium}=require('playwright');
const dir=__dirname;
const src=fs.readFileSync(path.join(dir,'index.html'),'utf8');
const data=src.match(/const SL=\[[\s\S]*?\n\];\nconst FACTS=\[[\s\S]*?\n\];/)[0];
const {SL,FACTS}=new Function(data+';return {SL,FACTS}')();
const NAMES={A:'Ahmed',L:'Liqaa'};
const esc=s=>s.replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));
const plain=t=>t.replace(/\{\{|\}\}/g,'');
const bold=t=>esc(t).replace(/\{\{(.+?)\}\}/g,'<b class="k">$1</b>');
const blank=t=>esc(t).replace(/\{\{(.+?)\}\}/g,(m,w)=>`<span class="bl">${'&nbsp;'.repeat(Math.max(4,Math.round(w.length*.9)))}</span>`);
const head=s=>`<h2><span class="t">${s.e} ${esc(s.t)}</span><span class="n">${s.n}</span></h2>`;
const lines=(s,f)=>s.L.map(([sp,t])=>`<div class="line ${sp}"><div class="who">${NAMES[sp]}</div><div>${f(t)}</div></div>`).join('');
let answers=[];
const html=`<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@page{size:A4;margin:14mm 12mm}
*{box-sizing:border-box}
body{margin:0;font:11.5pt/1.45 "Fredoka","Segoe UI",Arial,sans-serif;color:#231942;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.cover{height:255mm;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;page-break-after:always;background:#fff7e6;border:3px solid #231942;border-radius:24px}
.cover .drop{font-size:80pt}
.cover h1{font-size:30pt;margin:6mm 0 2mm;line-height:1.1}
.cover h1 span{background:#ffd23f;border:3px solid #231942;border-radius:14px;padding:0 10px;display:inline-block;box-shadow:4px 4px 0 #231942}
.cover p{font-size:13pt;margin:3mm 0}
.how{text-align:left;background:#fff;border:3px dashed #231942;border-radius:16px;padding:5mm 7mm;margin-top:8mm;font-size:11pt}
h3.sec{font-size:18pt;margin:0 0 4mm;background:#8e6bff;color:#fff;display:inline-block;padding:1mm 5mm;border:3px solid #231942;border-radius:14px;box-shadow:3px 3px 0 #231942}
.sec-wrap{page-break-before:always}
.slide{border:2.5px solid #231942;border-radius:16px;padding:4mm 4mm 2mm;margin:0 0 4mm;break-inside:avoid;background:#fffdf8}
.slide h2{margin:0 0 2mm;font-size:12.5pt;display:flex;gap:6px;align-items:center}
.slide h2 .t{background:#d9f7e8;border:2.5px solid #231942;border-radius:10px;padding:0 8px}
.slide h2 .n{background:#231942;color:#fff;border-radius:99px;padding:0 8px;font-size:9pt}
.hook{background:#fff0b8;border:2px solid #231942;border-radius:10px;padding:2mm 3mm;margin:0 0 2mm;font-size:10.5pt}
.hook b{text-decoration:underline;text-decoration-color:#ff8ac4}
.line{display:flex;gap:3mm;border:2px solid #231942;border-radius:12px;padding:1.5mm 3mm;margin:1.8mm 0;break-inside:avoid}
.line.A{background:#d6f0ff;margin-right:8mm}.line.L{background:#ffe0f0;margin-left:8mm}
.who{flex:none;width:15mm;font-size:8pt;font-weight:700;text-transform:uppercase;padding-top:1mm}
.A .who{color:#0b5fa5}.L .who{color:#b0155f}
.k{background:linear-gradient(transparent 55%,rgba(255,210,63,.9) 55%)}
.bl{display:inline-block;border-bottom:2px solid #231942;background:#fff3b0;margin:0 1px;height:1em;vertical-align:baseline}
.facts{width:100%;border-collapse:separate;border-spacing:0 2mm}
.facts td{border:2px solid #231942;padding:2mm 3mm;vertical-align:top}
.facts td:first-child{width:50%;background:#e9ddff;border-radius:10px 0 0 10px;font-weight:600}
.facts td:last-child{background:#d9f7e8;border-radius:0 10px 10px 0;border-left:0}
.key{page-break-before:always}
.small{font-size:9.5pt;opacity:.8}
</style></head><body>
<div class="cover"><div class="drop">🩸</div>
<h1><span>β-Thalassemia</span><br>Script Trainer</h1>
<p><b>Beyond Conventional Treatment of β-Thalassemia</b><br>Stem Cell Therapy · Genome Editing · Nanomedicine</p>
<p>Ahmed &amp; Liqaa</p>
<div class="how"><b>How to use this booklet</b><ol style="margin:2mm 0 0 5mm;padding:0">
<li><b>Map</b> – learn the memory hook for each slide.</li>
<li><b>Script</b> – read it aloud; the highlighted words are the ones to nail.</li>
<li><b>Practice sheet</b> – cover the answers and fill the blanks out loud (or on paper).</li>
<li><b>Key facts</b> – fold the page, quiz each other.</li>
<li><b>Answer key</b> – check yourself.</li></ol></div></div>

<div><h3 class="sec">🗺️ 1 · Map &amp; memory hooks</h3>
${SL.map(s=>`<div class="slide">${head(s)}<div class="hook" style="margin:0">💡 ${s.hook}</div></div>`).join('')}
<div class="slide"><h2><span class="t">🎬 Whole talk in one breath</span></h2><div class="hook" style="margin:0"><b>Disease</b> (gene → anemia → iron) ➜ <b>old care</b> (transfuse + chelate) ➜ <b>method</b> ➜ <b>HSCT</b> (88 → 91 → 92.3 → above 96) ➜ <b>beti-cel</b> (adds gene, 37/41) ➜ <b>exa-cel</b> (edits BCL11A, 32/35) ➜ <b>reni-cel</b> (6, stopped) ➜ <b>safety</b> ➜ <b>nano</b> (preclinical) ➜ <b>compare</b> (4 levels) ➜ <b>conclusion</b> (Safety · Cost · Proof) ➜ <b>safe, affordable, durable, accessible</b>.</div></div></div>

<div class="sec-wrap"><h3 class="sec">📖 2 · Full script</h3>
${SL.map(s=>`<div class="slide">${head(s)}${lines(s,bold)}</div>`).join('')}</div>

<div class="sec-wrap"><h3 class="sec">🕳️ 3 · Practice sheet (fill the blanks)</h3>
<p class="small">Say the full line aloud, then check the answer key. Each blank is a key term or number.</p>
${SL.map((s,si)=>`<div class="slide">${head(s)}${s.L.map(([sp,t],li)=>{
  const ks=[...t.matchAll(/\{\{(.+?)\}\}/g)].map(m=>m[1]);
  if(ks.length)answers.push([s,ks]);
  return `<div class="line ${sp}"><div class="who">${NAMES[sp]}</div><div>${blank(t)}</div></div>`}).join('')}</div>`).join('')}</div>

<div class="key"><h3 class="sec">🔢 4 · Key facts quiz</h3>
<p class="small">Cover the right column and answer from memory.</p>
<table class="facts">${FACTS.map(f=>`<tr><td>${esc(f[0])}</td><td>${esc(f[1])}</td></tr>`).join('')}</table></div>

<div class="sec-wrap"><h3 class="sec">✅ 5 · Answer key for the practice sheet</h3>
${SL.map(s=>{const rows=s.L.map(([sp,t],i)=>{const ks=[...t.matchAll(/\{\{(.+?)\}\}/g)].map(m=>m[1]);return ks.length?`<div class="line ${sp}"><div class="who">${NAMES[sp]} · ${i+1}</div><div>${ks.map(esc).join(' · ')}</div></div>`:''}).join('');
 return rows?`<div class="slide">${head(s)}${rows}</div>`:''}).join('')}</div>
</body></html>`;
(async()=>{
  fs.writeFileSync(path.join(dir,'script-trainer.html'),html);
  const b=await chromium.launch();const p=await b.newPage();
  await p.goto('file://'+path.join(dir,'script-trainer.html'));
  await p.waitForTimeout(500);
  await p.pdf({path:path.join(dir,'script-trainer.pdf'),format:'A4',printBackground:true,margin:{top:'14mm',bottom:'14mm',left:'12mm',right:'12mm'},displayHeaderFooter:true,
    headerTemplate:'<div></div>',footerTemplate:'<div style="font-size:8px;width:100%;text-align:center;color:#666"><span class="pageNumber"></span> / <span class="totalPages"></span></div>'});
  await b.close();
  fs.unlinkSync(path.join(dir,'script-trainer.html'));
})();
