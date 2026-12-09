/* Gastroenteritis & Dehydration: lecture-specific diagrams and fluid calculator. Loaded before app.js. */
const MECHS=D.MECHS,SEVROWS=D.SEVROWS,SEVPLAN=D.SEVPLAN,DTY=D.DTYPES,PLANS=D.PLANS;
let mi=0,sv=1,dt=1,pl=0,cw=9,cs=2,cdr=100,cna=0,cbd=10;
function mech(){const m=MECHS[mi];return ch("mi",MECHS.map((o,i)=>[i,o.n]),mi)+`<div class="c pn"><h3>${m.n} diarrhea</h3><p><b>Defect:</b> ${m.d}</p><p><b>Stool:</b> ${m.s}</p><p><b>Fasting:</b> ${m.f}</p><p><b>Examples:</b> ${m.ex}</p></div><p class="lbl">Tap a mechanism. Compare osmotic and secretory in the Learn tab.</p>`}

function sev(){const t=["Mild","Moderate","Severe"];
const rows=SEVROWS.map(r=>`<tr><td><b>${r[0]}</b></td><td class="${sv==0?"hl":""}">${r[1]}</td><td class="${sv==1?"hl":""}">${r[2]}</td><td class="${sv==2?"hl":""}">${r[3]}</td></tr>`).join("");
return ch("sv",t.map((o,i)=>[i,o]),sv)+`<div class="c pn"><h3>${t[sv]} dehydration</h3><p><b>Plan:</b> ${SEVPLAN[sv]}</p></div><div class="tb"><table class="cmp"><tr><th>Sign</th><th>Mild</th><th>Moderate</th><th>Severe</th></tr>${rows}</table></div><p class="lbl">The selected column is highlighted.</p>`}

function types(){const d=DTY[dt],R=[38,52,26][dt],G="var(--gold)";
let g=mkm()+`<rect x="14" y="14" width="332" height="150" rx="14" fill="var(--soft)" stroke="var(--line)"/><text x="26" y="34" font-size="12" font-weight="600">Extracellular fluid (ECF)</text><circle cx="180" cy="98" r="${R}" fill="var(--card)" stroke="var(--acc)" stroke-width="3"/><text x="180" y="102" text-anchor="middle" font-size="11" font-weight="600">Cell</text>`;
if(d.move==1)g+=ar(90,98,180-R-4,98,G)+ar(270,98,180+R+4,98,G);
if(d.move==-1)g+=ar(180-R+4,98,96,98,G)+ar(180+R-4,98,264,98,G);
g+=`<text x="180" y="184" text-anchor="middle" font-size="12" font-weight="600" style="fill:var(--mut)">${d.mv}</text>`;
return ch("dt",DTY.map((o,i)=>[i,o.n]),dt)+`<svg viewBox="0 0 360 196" role="img" aria-label="Water shift between ECF and cells">${g}</svg><div class="c pn"><h3>${d.n} dehydration (${d.pct})</h3><p><b>Serum Na:</b> ${d.na} · <b>Osmolality:</b> ${d.osm}</p><p><b>Deficit:</b> ${d.def}</p><p><b>Skin vs mucosa:</b> ${d.skin}</p><p><b>Shock:</b> ${d.shock}</p><p><b>CNS:</b> ${d.cns}</p></div>`}

function plans(){const p=PLANS[pl];return ch("pl",PLANS.map((o,i)=>[i,o.n]),pl)+`<div class="c pn"><h3>${p.n}</h3><p><b>For:</b> ${p.who}</p><ul>${p.do.map(x=>`<li>${x}</li>`).join("")}</ul><p>${p.ret}</p></div>`}

function calc(){const w=cw,mt=w<=10?w*100:w<=20?1000+(w-10)*50:1500+(w-20)*20;
let out="";
if(cs<2){const per=cs==0?50:100;out=`<div class="r"><span>ORS (${per} mL/kg over 4 hours)</span><b>${per*w} mL</b></div><div class="r"><span>About per hour</span><b>${rnd(per*w/4)} mL/h</b></div><div class="r"><span>Ongoing losses (10 mL/kg per stool)</span><b>${10*w} mL each</b></div><div class="r"><span>Afterwards maintenance ORS (100 mL/kg/24 h)</span><b>${100*w} mL/24 h</b></div>`}
else{const def=cdr*w;out=`<div class="r"><span>Shock bolus NS (20 mL/kg)</span><b>${20*w} mL in 10–20 min</b></div><div class="r"><span>Deficit (${cdr} mL/kg)</span><b>${def} mL</b></div><div class="r"><span>Maintenance (Holliday–Segar)</span><b>${mt} mL/day</b></div>`;
if(cna==0)out+=`<div class="r"><span>First 8 hours (½ deficit + ⅓ maintenance)</span><b>${rnd(def/2+mt/3)} mL</b></div><div class="r"><span>Next 16 hours (½ deficit + ⅔ maintenance)</span><b>${rnd(def/2+2*mt/3)} mL</b></div><div class="r"><span>Total over 24 hours</span><b>${def+mt} mL</b></div>`+(cbd>10?`<div class="r"><span>Bicarbonate (0.3 × ${w} × ${cbd})</span><b>${(0.3*w*cbd).toFixed(1)} mEq</b></div>`:`<div class="r"><span>Bicarbonate</span><b>not needed (base deficit 10 or less)</b></div>`);
else out+=`<div class="r"><span>Day 1 (½ deficit + maintenance)</span><b>${rnd(def/2+mt)} mL</b></div><div class="r"><span>Day 2 (½ deficit + maintenance)</span><b>${rnd(def/2+mt)} mL</b></div><div class="r"><span>Bicarbonate</span><b>do not give</b></div>`}
const mtext=cs<2?"":(cna==0?"Isonatremic: give the deficit as ½ NS over 24 hours.":"Hypernatremic: correct over about 2 days; Na should fall about 12 mEq/L/day at most.");
return `<div class="lbl">Weight</div><div class="stp"><button class="btn" data-a="cwm">−1 kg</button><div class="big">${w} kg</div><button class="btn" data-a="cwp">+1 kg</button></div>${ch("cwv",[[6,"6"],[9,"9"],[12,"12"],[18,"18"],[25,"25"]],w)}<div class="lbl">Severity</div>${ch("cs",[[0,"Mild"],[1,"Moderate"],[2,"Severe"]],cs)}${cs==2?`<div class="lbl">Severe deficit rate</div>${ch("cdr",[[100,"100 mL/kg (slides)"],[150,"150 mL/kg (notes)"]],cdr)}<div class="lbl">Sodium</div>${ch("cna",[[0,"Isonatremic"],[1,"Hypernatremic"]],cna)}<div class="lbl">Base deficit</div>${ch("cbd",[[6,"6"],[10,"10"],[12,"12"],[16,"16"]],cbd)}`:""}<div class="c calc"><h3>Fluid plan</h3>${out}<p class="lbl">${mtext}</p></div><p class="lbl">Teaching calculator based on the lecture formulas. Check doses with your doctor’s protocol.</p>`}

const X={tabs:[["mech","Mechanisms"],["sev","Severity"],["types","Types"],["plans","Plans A/B/C"],["calc","Fluid calculator"]],
v:{mech,sev,types,plans,calc},
H:{mi(v){mi=+v},sv(v){sv=+v},dt(v){dt=+v},pl(v){pl=+v},
cwm(){cw=Math.max(1,cw-1)},cwp(){cw=Math.min(60,cw+1)},cwv(v){cw=+v},cs(v){cs=+v},cdr(v){cdr=+v},cna(v){cna=+v},cbd(v){cbd=+v}}};
