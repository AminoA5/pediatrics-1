const $=s=>document.querySelector(s),A=$("#app"),KEY=(D.KEY||"ge")+":";
const S={g(k,d){try{const v=localStorage.getItem(KEY+k);return v?JSON.parse(v):d}catch(e){return d}},s(k,v){try{localStorage.setItem(KEY+k,JSON.stringify(v))}catch(e){}}};
let jy=0,jn=null,jdone=[],done=S.g("done",[]),known=S.g("known",[]),missed=S.g("missed",[]),best=S.g("best",0),tab="home",dg=X.tabs[0][0],pt=D.PTABS[0][0],pn=pt+"1",ptr=[],ci=0,fl=false,flt="all";
let Q={l:null,i:0,s:0,p:null,m:"all"};
const th=S.g("th",null);if(th)document.documentElement.dataset.theme=th;
const SEC=D.SEC,CARDS=D.CARDS,QZ=D.QZ,PATH=D.PATH,JY=D.JOURNEY;
const pr=()=>Math.round((done.length/SEC.length+known.length/CARDS.length+best/100)/3*100);
const upd=()=>{$("#pb").style.width=pr()+"%"};
const sh=a=>a.map(x=>[Math.random(),x]).sort((x,y)=>x[0]-y[0]).map(x=>x[1]);
const mkm=()=>`<defs><marker id="ah" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L8 4L0 8z" fill="context-stroke"/></marker></defs>`;
const ar=(x1,y1,x2,y2,c)=>`<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${c}" stroke-width="3" marker-end="url(#ah)"/>`;
const rnd=x=>Math.round(x);
const ch=(a,arr,cur)=>`<div class="chips">${arr.map(o=>`<button class="chip ${String(o[0])==String(cur)?"a":""}" data-a="${a}" data-v="${o[0]}">${o[1]}</button>`).join("")}</div>`;

function home(){const p=pr();return `<section class="c dash"><div class="ring" style="--p:${p}" role="img" aria-label="Overall mastery ${p} percent"><b>${p}<small>%</small></b></div><div class="dash-t"><div class="lbl">Overall mastery</div><h3>Your progress</h3><p>Study the sections, master the flashcards and score well on the quiz to fill the ring.</p><div class="row"><button class="btn p" data-a="tab" data-v="journey">Start the journey</button><button class="btn" data-a="tab" data-v="learn">Browse sections</button></div></div></section>
<div class="g3"><div class="c st"><b>${done.length}/${SEC.length}</b><span>Sections studied</span></div><div class="c st"><b>${known.length}/${CARDS.length}</b><span>Cards mastered</span></div><div class="c st"><b>${best}%</b><span>Best quiz score</span></div></div>
<div class="c"><div class="eyebrow">At a glance</div><h3>High-yield pearls</h3><ol class="pearl">${D.PEARLS.map(x=>`<li>${x}</li>`).join("")}</ol></div><div class="note">${D.NOTE}</div>
<div class="row go"><button class="btn" data-a="tab" data-v="diag">Explore diagrams</button><button class="btn" data-a="tab" data-v="cards">Flashcards</button><button class="btn" data-a="tab" data-v="quiz">Take the quiz</button></div>`}

function learn(){return `<div class="lg">`+SEC.map((s,i)=>`<details class="c ac" ${i==0?"open":""}><summary><span class="n">${i+1}</span><span class="tt">${s.t}</span><span class="tk" id="t-${s.id}">${done.includes(s.id)?"✓":""}</span></summary><div class="bd">${s.h}<button class="btn ${done.includes(s.id)?"on":""}" data-a="mark" data-v="${s.id}">${done.includes(s.id)?"Studied ✓":"Mark as studied"}</button></div></details>`).join("")+`</div>`}

function journey(){const s=JY[jy],ok=jn!==null;
const map=ch("jgo",JY.map((o,i)=>[i,(jdone.includes(i)?"✓ ":"")+(i+1)]),jy);
const prog=`<div class="pb q"><i style="width:${jdone.length/JY.length*100}%"></i></div><p class="lbl">Station ${jy+1} of ${JY.length} · ${jdone.length} completed</p>`;
const quiz=`<div class="c"><h3>Check yourself</h3><p>${s.q}</p>${s.o.map((o,j)=>`<button class="opt ${ok?(j===s.a?"ok":j===jn?"no":""):""}" data-a="jans" data-v="${j}" ${ok?"disabled":""}>${o}</button>`).join("")}${ok?`<div class="ex"><b>${jn===s.a?"Correct.":"Not quite."}</b> ${s.fb}</div>`:""}</div>`;
const nav=`<div class="row"><button class="btn" data-a="jprev" ${jy==0?"disabled":""}>◀ Previous</button>${jy<JY.length-1?`<button class="btn p" data-a="jnext">Next station ▶</button>`:`<button class="btn on" data-a="jfin">Finish</button>`}</div>`;
return map+prog+`<div class="c"><h3>${s.t}</h3>${s.ex.map(p=>`<p>${p}</p>`).join("")}</div><div class="c pn"><div class="lbl">Key idea</div><p>${s.key}</p></div>`+quiz+nav}

function path(){const n=PATH[pn];const trail=ptr.length?`<div class="trail">${ptr.map(x=>`<span class="chip">${x}</span>`).join("")}</div>`:"";
const body=n.o?`<h3>${n.q}</h3>${n.o.map(o=>`<button class="opt" data-a="pick2" data-v="${o[1]}" data-l="${o[0]}">${o[0]}</button>`).join("")}`:`<div class="res"><h3>${n.r}</h3><p>${n.d}</p></div>`;
return (D.PTABS.length>1?ch("pt",D.PTABS,pt):"")+trail+`<div class="c">${body}<button class="btn" data-a="rst">Start over</button></div>`}

const cl=()=>CARDS.map((c,i)=>i).filter(i=>flt==="all"||!known.includes(i));
function cards(){const L=cl();const top=`<div class="row"><div class="seg" style="margin:0"><button class="${flt=="all"?"a":""}" data-a="flt" data-v="all">All (${CARDS.length})</button><button class="${flt=="unk"?"a":""}" data-a="flt" data-v="unk">To review (${CARDS.length-known.length})</button></div><button class="btn" data-a="creset">Reset</button></div>`;
if(!L.length)return top+`<div class="c center"><h3>Every card mastered</h3><p>Move on to the quiz.</p></div>`;
ci=Math.min(ci,L.length-1);const k=L[ci],c=CARDS[k];
return top+`<p class="lbl">Card ${ci+1} of ${L.length}${known.includes(k)?" · mastered":""}</p><button class="fc ${fl?"b":""}" data-a="flip">${fl?c[1]:c[0]}<small>Tap to ${fl?"see the question":"reveal the answer"}</small></button><div class="row"><button class="btn" data-a="prv">Back</button>${fl?`<button class="btn" data-a="again">Still learning</button><button class="btn on" data-a="got">Got it</button>`:`<button class="btn p" data-a="nxt">Next</button>`}</div><p class="lbl hint">Keyboard: Space flips · ← → navigate</p>`}

function quiz(){if(!Q.l)return `<div class="c center"><h3>Test yourself</h3><p>${QZ.length} questions with explanations. Missed questions are saved for review.</p><div class="col"><button class="btn p" data-a="qs" data-v="all">Start full quiz</button>${missed.length?`<button class="btn g" data-a="qs" data-v="miss">Review missed (${missed.length})</button>`:""}</div></div>`;
if(Q.i>=Q.l.length){const pc=Math.round(Q.s/Q.l.length*100);return `<div class="c center"><div class="lbl">Your result</div><div class="big">${pc}%</div><p>${Q.s} of ${Q.l.length} correct.</p><div class="col"><button class="btn p" data-a="qs" data-v="all">Retake quiz</button>${missed.length?`<button class="btn g" data-a="qs" data-v="miss">Review missed (${missed.length})</button>`:""}<button class="btn" data-a="qx">Back</button></div></div>`}
const q=QZ[Q.l[Q.i]],a=Q.p!==null;
return `<div class="pb q"><i style="width:${Q.i/Q.l.length*100}%"></i></div><p class="lbl">Question ${Q.i+1} of ${Q.l.length}</p><div class="c"><h3>${q[0]}</h3>${q[1].map((o,j)=>`<button class="opt ${a?(j===q[2]?"ok":j===Q.p?"no":""):""}" data-a="pick" data-v="${j}" ${a?"disabled":""}>${o}</button>`).join("")}${a?`<div class="ex"><b>${Q.p===q[2]?"Correct.":"Not quite."}</b> ${q[3]}</div><button class="btn p" data-a="qn">${Q.i+1<Q.l.length?"Next question":"See result"}</button>`:""}</div><p class="lbl hint">Keyboard: 1–4 to answer · Enter for next</p>`}

function audio(){return `<section class="c"><h3>Audio lecture</h3><p>Press play on a recording. It keeps playing in the bar at the bottom while you open other tabs.</p></section>`+D.AUDIO.map((x,i)=>`<section class="c"><h3>${x.t}</h3><p class="lbl hint">${x.d}</p><button class="btn p" data-a="ap" data-v="${i}" style="margin-top:8px">▶ Play</button></section>`).join("")}

function render(){A.className="wrap t-"+tab;
const diag=()=>`<div class="seg">${X.tabs.map(x=>`<button class="${dg==x[0]?"a":""}" data-a="dg" data-v="${x[0]}">${x[1]}</button>`).join("")}</div>`+X.v[dg]();
A.innerHTML=({home,journey,learn,diag,path,cards,quiz,audio})[tab]();document.querySelectorAll("#nav button").forEach(b=>b.classList.toggle("a",b.dataset.v===tab));upd()}

const H={ap(v){const au=document.getElementById("au"),k=+v,a=D.AUDIO[k];if(au.dataset.k!==String(k)){au.dataset.k=String(k);au.src=a.src;document.getElementById("mpt").textContent=a.bar||a.t}au.play().catch(()=>{})},tab(v){tab=v;const y=scrollY;requestAnimationFrame(()=>{const top=document.querySelector(".hero").offsetHeight;scrollTo(0,Math.min(y,top))})},dg(v){dg=v},
pt(v){pt=v;pn=v+"1";ptr=[]},pick2(v,b){ptr.push(b.dataset.l);pn=v},rst(){pn=pt+"1";ptr=[]},
jgo(v){jy=+v;jn=null},jans(v){if(jn===null){jn=+v;if(+v===JY[jy].a&&!jdone.includes(jy))jdone.push(jy)}},jnext(){if(jy<JY.length-1){jy++;jn=null}},jprev(){if(jy>0){jy--;jn=null}},jfin(){jdone=[...new Set([...jdone,jy])];tab="home";jy=0;jn=null},
mark(v,b){const on=!done.includes(v);done=on?[...done,v]:done.filter(x=>x!==v);S.s("done",done);b.classList.toggle("on",on);b.textContent=on?"Studied ✓":"Mark as studied";$("#t-"+v).textContent=on?"✓":"";upd();return 1},
flip(){fl=!fl},nxt(){ci=(ci+1)%cl().length;fl=false},prv(){ci=(ci-1+cl().length)%cl().length;fl=false},
got(){const k=cl()[ci];if(!known.includes(k))known.push(k);S.s("known",known);fl=false;if(flt==="all")ci=(ci+1)%CARDS.length},
again(){const k=cl()[ci];known=known.filter(x=>x!==k);S.s("known",known);fl=false;ci=(ci+1)%cl().length},
flt(v){flt=v;ci=0;fl=false},creset(){known=[];S.s("known",known);ci=0;fl=false},
qs(v){Q={l:v==="miss"?sh(missed):sh(QZ.map((x,i)=>i)),i:0,s:0,p:null,m:v}},
pick(v){if(Q.p!==null)return;Q.p=+v;const id=Q.l[Q.i];if(Q.p===QZ[id][2]){Q.s++;missed=missed.filter(x=>x!==id)}else if(!missed.includes(id))missed.push(id);S.s("missed",missed)},
qn(){Q.i++;Q.p=null;if(Q.i>=Q.l.length&&Q.m==="all"){const pc=Math.round(Q.s/Q.l.length*100);if(pc>best){best=pc;S.s("best",best)}}},qx(){Q.l=null},
theme(){const d=document.documentElement,dk=d.dataset.theme?d.dataset.theme==="dark":matchMedia("(prefers-color-scheme:dark)").matches;d.dataset.theme=dk?"light":"dark";S.s("th",d.dataset.theme);return 1}};
Object.assign(H,X.H);
document.addEventListener("click",e=>{const b=e.target.closest("[data-a]");if(!b||!H[b.dataset.a])return;if(!H[b.dataset.a](b.dataset.v,b))render()});
document.addEventListener("keydown",e=>{if(e.target!==document.body)return;const k=e.key;
if(tab==="cards"&&cl().length){if(k===" "||k==="Enter"){e.preventDefault();H.flip();render()}else if(k==="ArrowRight"){H.nxt();render()}else if(k==="ArrowLeft"){H.prv();render()}}
else if(tab==="quiz"&&Q.l&&Q.i<Q.l.length){if(Q.p===null&&/^[1-4]$/.test(k)&&+k<=QZ[Q.l[Q.i]][1].length){H.pick(String(k-1));render()}else if(Q.p!==null&&k==="Enter"){e.preventDefault();H.qn();render()}}});
render();
