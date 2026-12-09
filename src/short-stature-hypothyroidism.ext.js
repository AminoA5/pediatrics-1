/* Short Stature & Congenital Hypothyroidism: lecture-specific diagrams and calculators. Loaded before app.js. */
let ax=1,tv=45,dw=3.5,dd=12,mf=170,mm=158,ms=0,cq=0;
const AXM=[
 {n:"Normal",l:["TRH normal","TSH normal","T4, T3 normal"],c:["","",""],t:"Feedback is balanced: T4/T3 keep TRH and TSH in range.",lab:"TSH under 5 µU/mL, T4 normal."},
 {n:"Primary",l:["TRH ↑","TSH ↑↑","T4 ↓ (T3 kept normal longer)"],c:["up","up","dn"],t:"The gland itself fails (dysgenesis, dyshormonogenesis, TSH resistance, Hashimoto). Low T4 removes feedback, so the brain drives TSH up to whip the gland.",lab:"High TSH + low T4 / free T4. This is what the TSH screen catches."},
 {n:"Secondary",l:["TRH ↓ or pituitary fails","TSH low or normal","T4 ↓"],c:["dn","dn","dn"],t:"The centre fails (hypothalamus or pituitary): isolated TSH or TRH deficiency, multiple pituitary hormone deficiencies.",lab:"Low T4 with low or normal TSH. A TSH-only screen misses it; image the pituitary (MRI)."}];
function axis(){const m=AXM[ax],Y=[30,112,194],N=["Hypothalamus","Pituitary","Thyroid"],col=c=>c=="up"?"var(--gold)":c=="dn"?"var(--bad,#c0392b)":"var(--acc)";
let g=mkm();
N.forEach((n,i)=>{g+=`<rect class="nd ${m.c[i]?"cur":"v"}" x="70" y="${Y[i]}" width="220" height="56" rx="12"/><text x="180" y="${Y[i]+23}" text-anchor="middle" font-size="14" font-weight="700">${n}</text><text x="180" y="${Y[i]+43}" text-anchor="middle" font-size="12.5" style="fill:${col(m.c[i])}" font-weight="600">${m.l[i]}</text>`});
g+=ar(180,Y[0]+56,180,Y[1]-4,"var(--acc)")+ar(180,Y[1]+56,180,Y[2]-4,"var(--acc)");
g+=`<path d="M290 ${Y[2]+28} C345 ${Y[2]+28} 345 ${Y[0]+28} 294 ${Y[0]+28}" fill="none" stroke="var(--mut)" stroke-width="2" stroke-dasharray="5 4" marker-end="url(#ah)"/><text x="338" y="${Y[1]+32}" font-size="11" text-anchor="middle" style="fill:var(--mut)" transform="rotate(-90 338 ${Y[1]+28})">negative feedback</text>`;
g+=`<text x="56" y="${Y[1]-14}" font-size="11" text-anchor="end" style="fill:var(--mut)">TRH</text><text x="56" y="${Y[2]-14}" font-size="11" text-anchor="end" style="fill:var(--mut)">TSH</text>`;
return ch("ax",AXM.map((o,i)=>[i,o.n]),ax)+`<svg viewBox="0 0 360 262" role="img" aria-label="Hypothalamic–pituitary–thyroid axis">${g}</svg><div class="c pn"><h3>${m.n}${ax?" hypothyroidism":" axis"}</h3><p>${m.t}</p><p><b>Labs:</b> ${m.lab}</p></div><p class="lbl">Tap a pattern. Remember: we measure T4, because the body keeps T3 normal by converting T4.</p>`}

function tsh(){let r,a,c;
if(tv<20){r="Normal";a="No action. If the baby later looks hypothyroid, send serum TFTs at once: screens can miss cases.";c="ok"}
else if(tv<=40){r="Suspicious";a="Re-evaluate: repeat the sample (notes: 24 hours to 1 week later) and check serum TSH and free T4.";c="hl"}
else if(tv<=50){r="Congenital hypothyroidism";a="Draw serum TSH and free T4 within 24 hours and start L-thyroxine straight away, without waiting for the result.";c="no"}
else{r="Congenital hypothyroidism, likely permanent";a="Most infants with TSH over 50 have permanent disease. Confirm, start L-thyroxine now and plan imaging (ultrasound, scintigraphy while TSH is over 30).";c="no"}
const bar=[[0,20,"var(--ok)"],[20,40,"var(--gold)"],[40,50,"#d9822b"],[50,80,"var(--bad,#c0392b)"]].map(b=>`<rect x="${20+b[0]*4}" y="20" width="${(b[1]-b[0])*4}" height="22" fill="${b[2]}" opacity=".85"/>`).join("");
const x=20+Math.min(tv,80)*4;
const tk=[0,20,40,50,80].map(v=>`<text x="${20+v*4}" y="60" font-size="11" text-anchor="middle" style="fill:var(--mut)">${v}${v==80?"+":""}</text>`).join("");
return `<div class="lbl">Screening TSH (mU/L, heel prick on day 3–7)</div><div class="stp"><button class="btn" data-a="tvm">−5</button><div class="big">${tv}</div><button class="btn" data-a="tvp">+5</button></div>${ch("tvv",[[12,"12"],[30,"30"],[45,"45"],[70,"70"]],tv)}<svg viewBox="0 0 360 70" role="img" aria-label="TSH scale">${bar}<path d="M${x} 14 l-7 -10 h14z" fill="var(--ink,#222)"/>${tk}</svg><div class="c calc"><h3>${r}</h3><p>${a}</p></div><div class="tb"><table class="cmp"><tr><th>TSH</th><th>Meaning</th></tr><tr><td class="${tv<20?"hl":""}"><b>under 20</b></td><td class="${tv<20?"hl":""}">Normal</td></tr><tr><td class="${tv>=20&&tv<=40?"hl":""}"><b>20–40</b></td><td class="${tv>=20&&tv<=40?"hl":""}">Suspicious: repeat</td></tr><tr><td class="${tv>40?"hl":""}"><b>over 40</b></td><td class="${tv>40?"hl":""}">Congenital hypothyroidism</td></tr><tr><td class="${tv>50?"hl":""}"><b>over 50</b></td><td class="${tv>50?"hl":""}">Likely permanent</td></tr></table></div><p class="lbl">Screening by T4: under 6.6 is diagnostic. Not done in the first 48 hours because of the birth TSH surge.</p>`}

function dose(){const lo=Math.round(dw*10),hi=Math.round(dw*15),d=Math.round(dw*dd);
return `<div class="lbl">Baby’s weight</div><div class="stp"><button class="btn" data-a="dwm">−0.1 kg</button><div class="big">${dw.toFixed(1)} kg</div><button class="btn" data-a="dwp">+0.1 kg</button></div>${ch("dwv",[[2.5,"2.5"],[3,"3"],[3.5,"3.5"],[4,"4"],[5,"5"]],dw)}<div class="lbl">Dose per kg</div>${ch("dd",[[10,"10 mcg/kg"],[12,"12 mcg/kg"],[15,"15 mcg/kg"]],dd)}<div class="c calc"><h3>L-thyroxine (L-T4)</h3><div class="r"><span>Range 10–15 mcg/kg/day</span><b>${lo}–${hi} mcg/day</b></div><div class="r"><span>At ${dd} mcg/kg</span><b>${d} mcg once daily</b></div><div class="r"><span>T4 should normalise</span><b>within 1 week</b></div><div class="r"><span>TSH should normalise</span><b>within 2 weeks</b></div></div><div class="c pn"><h3>How to give it</h3><ul><li>Crush the tablet; give directly or in a little water, breast milk or non-soy formula.</li><li>Empty stomach (ideally 30–60 min before food).</li><li>Keep <b>calcium, iron, soy formula and fibre</b> at least <b>2 hours</b> away.</li><li>Target: TSH in range, T4 / free T4 in the upper half of the range.</li></ul></div><p class="lbl">Teaching calculator from the lecture slides. Check doses with your doctor’s protocol.</p>`}

const CMP=[["Growth velocity","Normal, parallel to the curve","Slow, then delayed spurt","Slow","Slow (stunted)"],
["Bone age","Normal","Delayed","Delayed","Delayed (absent knee epiphyses at birth)"],
["Puberty","Normal","Delayed","Delayed","Delayed"],
["Body","Proportionate","Proportionate","Proportionate; doll-like face","Raised U:L ratio; coarse face"],
["IQ","Normal","Normal","Normal","Low if treated late"],
["Family history","Short parents","Late puberty (father)","—","—"],
["Final height","Short, within target","Normal","Short without GH","Short if untreated"],
["Key test","Plot the curve","Bone age","Provocative GH test (over 10 excludes)","TSH, T4"]];
function cmp(){const H=["Familial","Constitutional","GH deficiency","Hypothyroidism"];
const rows=CMP.map(r=>`<tr><td><b>${r[0]}</b></td>${r.slice(1).map((x,i)=>`<td class="${cq==i?"hl":""}">${x}</td>`).join("")}</tr>`).join("");
return ch("cq",H.map((o,i)=>[i,o]),cq)+`<div class="tb"><table class="cmp"><tr><th></th>${H.map(h=>`<th>${h}</th>`).join("")}</tr>${rows}</table></div><p class="lbl">Tap a column to highlight it. Familial vs constitutional: the bone age decides.</p>`}

function mph(){const t=ms==0?(mf+mm+13)/2:(mf+mm-13)/2;
const st=(k,v)=>`<div class="stp"><button class="btn" data-a="${k}m">−1</button><div class="big">${v} cm</div><button class="btn" data-a="${k}p">+1</button></div>`;
return `<div class="lbl">Child’s sex</div>${ch("ms",[[0,"Boy"],[1,"Girl"]],ms)}<div class="lbl">Father’s height</div>${st("mf",mf)}<div class="lbl">Mother’s height</div>${st("mm",mm)}<div class="c calc"><h3>Mid-parental (target) height</h3><div class="r"><span>Formula</span><b>(father + mother ${ms==0?"+":"−"} 13) ÷ 2</b></div><div class="r"><span>Target height</span><b>${t.toFixed(1)} cm</b></div><div class="r"><span>Target range (± 8.5 cm)</span><b>${(t-8.5).toFixed(0)}–${(t+8.5).toFixed(0)} cm</b></div></div><p class="lbl">The slides name mid-parental height without a formula; this uses the standard textbook formula. A child with familial short stature ends within this range.</p>`}

const X={tabs:[["axis","HPT axis"],["tsh","TSH screen"],["dose","L-T4 dose"],["cmp","Short child: compare"],["mph","Target height"]],
v:{axis,tsh,dose,cmp,mph},
H:{ax(v){ax=+v},tvm(){tv=Math.max(0,tv-5)},tvp(){tv=Math.min(150,tv+5)},tvv(v){tv=+v},
dwm(){dw=Math.max(1,Math.round((dw-.1)*10)/10)},dwp(){dw=Math.min(10,Math.round((dw+.1)*10)/10)},dwv(v){dw=+v},dd(v){dd=+v},
cq(v){cq=+v},ms(v){ms=+v},mfm(){mf--},mfp(){mf++},mmm(){mm--},mmp(){mm++}}};
