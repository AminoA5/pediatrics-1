import json, html, os
HERE = os.path.dirname(os.path.abspath(__file__))
S = lambda p: open(os.path.join(HERE, p), encoding="utf8").read()
lectures = json.load(open(os.path.join(HERE, "src/lectures.json"), encoding="utf8"))
tpl = S("src/lecture-template.html")
app = S("src/app.js")
head_css = '<link rel="stylesheet" href="style.css">'

def page_head(title):
    return tpl.split("<body>")[0].replace("<title>Pediatrics 1</title>", f"<title>{html.escape(title)}</title>")

for L in lectures:
    data = S("src/" + L["src"])
    t = tpl
    t = t.replace('<script src="data.js"></script>', "<script>\n" + data + "\n</script>")
    t = t.replace('<script src="app.js"></script>', "<script>\n" + app + "\n</script>")
    t = t.replace("<title>Pediatrics 1</title>", f"<title>{html.escape(L['t'])} · Pediatrics 1</title>")
    t = t.replace('<div class="eyebrow">Pediatrics 1 · Study portal</div>',
                  f'<a class="back" href="index.html">← All lectures</a><div class="eyebrow">{html.escape(L["n"])} · Pediatrics 1</div>')
    t = t.replace("<h1>Pediatrics <span>1</span></h1>", f"<h1>{html.escape(L['t'])}</h1>")
    t = t.replace("<p>One section per lecture, with guided sections, diagrams, calculators, flashcards, a quiz and audio.</p>",
                  f"<p>{html.escape(L['d'])}</p>")
    t = t.replace('<span class="by">Made by Amino</span>', '<span class="by">Pediatrics 1 · Made by Amino</span>')
    open(os.path.join(HERE, L["file"]), "w", encoding="utf8").write(t)

cards = "".join(
    f'<a class="c lec lc" href="{html.escape(L["file"])}"><div><div class="lbl">{html.escape(L["n"])}</div>'
    f'<h3>{html.escape(L["t"])}</h3><p>{html.escape(L["d"])}</p></div><span class="btn p">Open lecture</span></a>'
    for L in lectures)
lib = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Pediatrics 1</title>
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Source+Sans+3:wght@400;500;600;700&family=Playfair+Display:wght@600;700&family=Cormorant+Garamond:ital,wght@1,500;1,600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="style.css">
<style>.lc{{text-decoration:none;color:inherit;transition:border-color .15s,box-shadow .15s}}.lc:hover{{border-color:var(--acc);box-shadow:var(--sh-up)}}.lc .btn{{pointer-events:none}}.wrap .eyebrow{{margin-bottom:6px}}.back{{display:inline-block;margin-bottom:10px;color:#e2b762;font:600 14px var(--sans);text-decoration:none}}.back:hover{{text-decoration:underline}}</style>
</head>
<body>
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
  {cards}
  <p class="lbl">More lectures will be added here as they are uploaded.</p>
</main>
<footer class="ft"><span class="by">Made by Amino</span></footer>
</body>
</html>
'''
open(os.path.join(HERE, "index.html"), "w", encoding="utf8").write(lib)
print("built", [L["file"] for L in lectures] + ["index.html"])
