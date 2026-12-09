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
    t = t.replace("</body>", counter + "</body>")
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
{counter}</body>
</html>
'''
open(os.path.join(HERE, "index.html"), "w", encoding="utf8").write(lib)
print("built", [L["file"] for L in lectures] + ["index.html"])
