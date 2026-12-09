import json, html, os
HERE = os.path.dirname(os.path.abspath(__file__))
S = lambda p: open(os.path.join(HERE, p), encoding="utf8").read()
lectures = json.load(open(os.path.join(HERE, "src/lectures.json"), encoding="utf8"))
tpl = S("src/lecture-template.html")
app = S("src/app.js")
head_css = '<link rel="stylesheet" href="style.css">'
GC = json.load(open(os.path.join(HERE, "src/analytics.json"), encoding="utf8")).get("goatcounter", "").strip()
# Visitor counting (GoatCounter). Runs only on the public site, never in the Claude viewer or a local copy.
counter = ("" if not GC else
    '<script>if(/\\.github\\.io$/.test(location.hostname)){var g=document.createElement("script");'
    f'g.async=1;g.src="https://gc.zgo.at/count.js";g.dataset.goatcounter="https://{GC}.goatcounter.com/count";'
    'document.head.appendChild(g)}</script>\n')
# No-account counter (Abacus): counts visits, unique visitors (once per browser) and PDF downloads.
# Numbers are shown on stats.html, which no page links to.
AB = json.load(open(os.path.join(HERE, "src/analytics.json"), encoding="utf8")).get("abacus", "").strip()
def abacus(page):
    if not AB: return ""
    return ('<script>(function(){if(!/\\.github\\.io$/.test(location.hostname))return;'
        f'var B="https://abacus.jasoncameron.dev/hit/{AB}/";function h(k){{try{{fetch(B+k,{{keepalive:true}}).catch(function(){{}})}}catch(e){{}}}}'
        f'h("views");h("page-{page}");'
        'try{if(!localStorage.getItem("p1v")){localStorage.setItem("p1v","1");h("visitors")}}catch(e){}'
        'document.querySelectorAll("a[href$=\'.pdf\']").forEach(function(a){a.addEventListener("click",function(){h("pdf-"+a.getAttribute("href").split("/").pop().replace(".pdf",""))})})'
        '})()</script>\n')

def page_head(title):
    return tpl.split("<body>")[0].replace("<title>Pediatrics 1</title>", f"<title>{html.escape(title)}</title>")

for L in lectures:
    data = S("src/" + L["src"])
    t = tpl
    t = t.replace('<script src="data.js"></script>', "<script>\n" + data + "\n</script>")
    ext = S("src/" + L.get("ext", L["id"] + ".ext.js"))
    t = t.replace('<script src="app.js"></script>', "<script>\n" + ext + "\n</script>\n<script>\n" + app + "\n</script>")
    t = t.replace("<title>Pediatrics 1</title>", f"<title>{html.escape(L['t'])} · Pediatrics 1</title>")
    t = t.replace('<div class="eyebrow">Pediatrics 1 · Study portal</div>',
                  f'<a class="back" href="index.html">← All lectures</a><div class="eyebrow">{html.escape(L["n"])} · Pediatrics 1</div>')
    t = t.replace("<h1>Pediatrics <span>1</span></h1>", f"<h1>{html.escape(L['t'])}</h1>")
    t = t.replace("<p>One section per lecture, with guided sections, diagrams, calculators, flashcards, a quiz and audio.</p>",
                  f"<p>{html.escape(L['d'])}</p>")
    t = t.replace('<span class="by">Made by Amino</span>', '<span class="by">Pediatrics 1 · Made by Amino</span>')
    t = t.replace("</body>", counter + abacus(L["id"]) + "</body>")
    open(os.path.join(HERE, L["file"]), "w", encoding="utf8").write(t)

cards = "".join(
    f'<a class="c lec lc" href="{html.escape(L["file"])}"><div class="lec-top"><div class="num">{i+1:02d}</div>'
    f'<div class="lbl" style="color:#fff">{html.escape(L["n"])}</div></div><div class="lec-body">'
    f'<h3>{html.escape(L["t"])}</h3><p>{html.escape(L["d"])}</p><span class="btn p">Open lecture →</span></div></a>'
    for i, L in enumerate(lectures))
dls = "".join(f'<a class="btn p wbdl" href="pdf/{html.escape(L["id"])}.pdf" data-goatcounter-click="pdf-{html.escape(L["id"])}" download>{html.escape(L["t"])} (PDF) ↓</a>' for L in lectures)
lib = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Pediatrics 1</title>
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&family=Fraunces:ital,opsz,wght@0,9..144,600;0,9..144,700;1,9..144,500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="style.css">
<style>.lc{{text-decoration:none;color:inherit}}.lc .btn{{pointer-events:none}}</style>
</head>
<body class="lib">
<header class="hero">
  <div class="hero-in">
    <div class="eyebrow">Pediatrics 1 · Study portal</div>
    <h1>Pediatrics <span>1</span></h1>
    <span class="by">Made by Amino</span>
    <p>One section per lecture. Choose a lecture to study it with guided sections, diagrams, calculators, flashcards, a quiz and audio.</p>
  </div>
</header>
<main class="wrap">
  <div class="eyebrow">Lectures</div>
  <h3>Choose a lecture</h3>
  <div class="lib-grid">{cards}</div>
  <p class="lbl">More lectures will be added here as they are uploaded.</p>
  <div class="c pn" style="margin-top:24px"><div class="eyebrow">Printable PDFs</div><h3 style="margin:6px 0">Each lecture as a PDF</h3><p>The same content in the same style, with note boxes, answer fields and tick boxes you can fill in any PDF reader, or write on by hand.</p><div class="row" style="flex-wrap:wrap;gap:10px">{dls}</div><p class="lbl" id="wbmsg" style="margin-top:10px"></p></div>
  <script>
  (function(){{var m=document.getElementById("wbmsg"),dl=null;
  if(window.claude&&window.claude.use){{window.claude.use("downloads").then(function(d){{dl=d}}).catch(function(){{}})}}
  document.querySelectorAll(".wbdl").forEach(function(a){{a.addEventListener("click",function(e){{if(!window.claude)return;e.preventDefault();
    if(!dl){{m.textContent="Preparing… tap again in a moment.";return}}
    m.textContent="Preparing the PDF…";
    fetch(a.getAttribute("href")).then(function(r){{if(!r.ok)throw 0;return r.blob()}}).then(function(b){{return dl.save({{filename:a.getAttribute("href").split("/").pop(),data:b}})}})
    .then(function(){{m.textContent="Saved."}}).catch(function(err){{m.textContent=err&&err.code==="declined"?"Download cancelled.":"Could not save here. Open the site in a browser to download it."}})}})}});
  }})();
  </script>
</main>
<footer class="ft"><span class="by">Made by Amino</span></footer>
{counter}{abacus("library")}</body>
</html>
'''
open(os.path.join(HERE, "index.html"), "w", encoding="utf8").write(lib)

if AB:
    keys = [("visitors", "Visitors (different people)"), ("views", "Page views (all visits)"), ("page-library", "Library page")]
    keys += [("page-" + L["id"], L["t"]) for L in lectures] + [("pdf-" + L["id"], L["t"] + " — PDF downloads") for L in lectures]
    rows = "".join(f'<tr><td>{html.escape(t)}</td><td class="v" data-k="{k}">…</td></tr>' for k, t in keys)
    stats = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Visitors · Pediatrics 1</title>
<meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex">
<link rel="stylesheet" href="style.css">
<style>td.v{{{{text-align:right;font-weight:700;font-size:1.2em}}}}table{{{{width:100%}}}}</style></head>
<body class="lib"><main class="wrap" style="padding-top:28px">
<div class="eyebrow">Pediatrics 1 · Private</div><h3>Visitor numbers</h3>
<div class="c"><table class="tbl"><tbody>{rows}</tbody></table></div>
<div class="row" style="margin-top:12px;gap:10px;align-items:center"><button class="btn p" id="rf">Refresh ↻</button><span class="lbl" id="st"></span></div>
<p class="lbl" style="margin-top:10px">Counted since counting was switched on. Visitors = different browsers/phones; Page views = every open. Opening this page does not count.</p>
</main><script>
function load(){{{{var m=document.getElementById("st");m.textContent="Loading…";var n=0,bad=0,all=document.querySelectorAll("td.v");
all.forEach(function(td){{{{td.textContent="…";fetch("https://abacus.jasoncameron.dev/get/{AB}/"+td.dataset.k+"?t="+Date.now(),{{{{cache:"no-store"}}}})
.then(function(r){{{{if(r.status===404)return {{{{value:0}}}};if(!r.ok)throw 0;return r.json()}}}}).then(function(j){{{{td.textContent=j.value}}}}).catch(function(){{{{td.textContent="?";bad++}}}})
.then(function(){{{{if(++n===all.length)m.textContent=bad?"Some numbers could not be loaded. Tap Refresh.":"Updated "+new Date().toLocaleTimeString()}}}})}}}})}}}}
document.getElementById("rf").onclick=load;load();
</script></body></html>
'''
    open(os.path.join(HERE, "stats.html"), "w", encoding="utf8").write(stats.replace("{{","{").replace("}}","}"))
print("built", [L["file"] for L in lectures] + ["index.html"])
