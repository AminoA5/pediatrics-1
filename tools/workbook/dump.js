const fs=require('fs'),R=require('path').join(__dirname,'../../src/');
const L=JSON.parse(fs.readFileSync(R+'lectures.json','utf8'));const out=[];
for(const l of L){const ctx={};
 const code=fs.readFileSync(R+l.src,'utf8')+"\n"+"const mkm=()=>'',ar=()=>'',ch=()=>'',rnd=Math.round;\n"+fs.readFileSync(R+l.id+'.ext.js','utf8')+
 "\n;({D,AXM:typeof AXM!=='undefined'?AXM:null,CMP:typeof CMP!=='undefined'?CMP:null,tabs:X.tabs})";
 const r=eval(code.replace(/^const D=/,'var D='));out.push({...l,...r})}
fs.writeFileSync(process.argv[2],JSON.stringify(out));console.log(out.map(o=>o.id+" "+Object.keys(o.D).join(",")).join("\n"));
