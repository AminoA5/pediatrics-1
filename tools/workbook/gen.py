import json, re, html, sys
from cover_art import cover_art
OUT = sys.argv[2]
LS = json.load(open(sys.argv[1]))
FID = [0]

MAP = {}
def mk(kind, tag):
    i = len(MAP) + 1
    MAP[i] = [kind, tag]
    return f'<span class="mk">ZZ{i}ZZ</span>'

def field(name, cls="nb", label="My notes", lines=6):
    FID[0] += 1
    t = f"{name}X{FID[0]}"
    return (f'<div class="{cls}" style="--ln:{lines}"><div class="nl">{label}</div>'
            f'<div class="ruled">{"<i></i>"*lines}{mk("S", t)}<span class="mke">{mk("E", t)}</span></div></div>')

def check(name):
    FID[0] += 1
    return f'<span class="cb">{mk("C", f"{name}X{FID[0]}")}</span>'

def ans(name):
    FID[0] += 1
    t = f"{name}X{FID[0]}"
    return f'<span class="ab">{mk("A", t)}<span class="mke">{mk("B", t)}</span></span>'

TITLES={}
def H(level, text, key):
    TITLES[key]=re.sub("<[^>]+>","",text)
    return f'<h{level}>{mk("H"+str(level), key)}{text}</h{level}>'

def tb(head, rows):
    h = '<div class="tb"><table><tr>' + "".join(f"<th>{x}</th>" for x in head) + "</tr>"
    for r in rows:
        h += "<tr>" + "".join(f'<td>{"<b>"+str(x)+"</b>" if i == 0 else x}</td>' for i, x in enumerate(r)) + "</tr>"
    return h + "</table></div>"

def reg(k,t):
    TITLES[k]=re.sub("<[^>]+>","",t); return ""

def esc(s): return html.escape(s, quote=False)

def path_html(P, ptabs):
    out = ""
    for pk, pl in ptabs:
        order, seen, q = [], set(), [pk + "1"]
        while q:
            k = q.pop(0)
            if k in seen: continue
            seen.add(k); order.append(k)
            for o in P[k].get("o", []): q.append(o[1])
        steps = [k for k in order if "o" in P[k]]
        res = [k for k in order if "o" not in P[k]]
        sn = {k: i + 1 for i, k in enumerate(steps)}
        rn = {k: chr(65 + i) for i, k in enumerate(res)}
        out += f'<div class="sub">{H(3, pl, "path"+pk)}<div class="steps">'
        for k in steps:
            n = P[k]
            opts = "".join(
                f'<li><span class="opt">{o[0]}</span><span class="go">→ {"Step "+str(sn[o[1]]) if o[1] in sn else "Result "+rn[o[1]]+": <b>"+P[o[1]]["r"]+"</b>"}</span></li>'
                for o in n["o"])
            out += f'<div class="step"><div class="sn">{sn[k]}</div><div><p class="q">{n["q"]}</p><ul class="opts">{opts}</ul></div></div>'
        out += '</div><div class="results">'
        for k in res:
            out += f'<div class="res"><div class="rl">Result {rn[k]}</div><h4>{P[k]["r"]}</h4><p>{P[k]["d"]}</p></div>'
        out += "</div></div>"
    return out

def ge_diagrams(D):
    M = D["MECHS"]
    s = H(3, "Mechanisms of diarrhea", "gmech") + tb(["Mechanism", "Defect", "Stool", "Fasting", "Examples"], [[m["n"], m["d"], m["s"], m["f"], m["ex"]] for m in M])
    s += H(3, "Severity of dehydration", "gsev") + tb(["Sign", "Mild", "Moderate", "Severe"], D["SEVROWS"])
    s += tb(["Severity", "Plan"], [[a, b] for a, b in zip(["Mild", "Moderate", "Severe"], D["SEVPLAN"])])
    T = D["DTYPES"]
    rows = [["Frequency"] + [t["pct"] for t in T], ["Serum Na"] + [t["na"] for t in T], ["Osmolality"] + [t["osm"] for t in T],
            ["Deficit"] + [t["def"] for t in T], ["Skin vs mucosa"] + [t["skin"] for t in T], ["Shock"] + [t["shock"] for t in T],
            ["CNS"] + [t["cns"] for t in T], ["Water shift"] + [t["mv"] for t in T]]
    s += H(3, "Types of dehydration (by sodium)", "gtypes") + tb([""] + [t["n"] for t in T], rows)
    s += H(3, "Management plans A, B, C", "gplans") + '<div class="g2">' + "".join(
        f'<div class="c pn"><h4>{p["n"]}</h4><p><b>For:</b> {p["who"]}</p><ul>{"".join("<li>"+x+"</li>" for x in p["do"])}</ul><p>{p["ret"]}</p></div>' for p in D["PLANS"]) + "</div>"
    s += H(3, "Fluid calculator: the formulas", "gcalc") + '<div class="c calc">' + "".join(f'<div class="r"><span>{a}</span><b>{b}</b></div>' for a, b in [
        ("ORS, mild (Plan B)", "50 mL/kg over 4 hours"), ("ORS, moderate (Plan B)", "100 mL/kg over 4 hours"),
        ("Ongoing losses", "10 mL/kg per stool"), ("Shock bolus", "NS or RL 20 mL/kg in 10–20 min"),
        ("Severe deficit", "100 mL/kg (slides) · 150 mL/kg (notes)"),
        ("Maintenance (Holliday–Segar)", "100 mL/kg first 10 kg + 50 mL/kg next 10 kg + 20 mL/kg above 20 kg"),
        ("Isonatremic: first 8 hours", "½ deficit + ⅓ maintenance"), ("Isonatremic: next 16 hours", "½ deficit + ⅔ maintenance"),
        ("Hypernatremic", "each day ½ deficit + maintenance; Na fall ≤ 12 mEq/L/day; no bicarbonate"),
        ("Bicarbonate (base deficit over 10)", "0.3 × weight × base deficit (mEq)")]) + "</div>"
    s += '<div class="c work"><h4>Practice: work out a plan</h4><div class="wg">' + "".join(
        f'<div class="wf"><span>{l}</span>{ans("gw"+str(i))}</div>' for i, l in enumerate(
            ["Weight (kg)", "Severity", "Bolus (mL)", "Deficit (mL)", "Maintenance (mL/day)", "First 8 hours (mL)", "Next 16 hours (mL)", "Bicarbonate (mEq)"])) + "</div></div>"
    return s

def ss_diagrams(L):
    A, C = L["AXM"], L["CMP"]
    s = H(3, "The HPT axis: normal, primary, secondary", "saxis")
    s += '<div class="axis">' + "".join(
        f'<div class="c ax"><h4>{m["n"]}</h4><div class="lv"><span>Hypothalamus</span><b class="{m["c"][0]}">{m["l"][0]}</b></div><div class="arw">↓ TRH</div><div class="lv"><span>Pituitary</span><b class="{m["c"][1]}">{m["l"][1]}</b></div><div class="arw">↓ TSH</div><div class="lv"><span>Thyroid</span><b class="{m["c"][2]}">{m["l"][2]}</b></div><p>{m["t"]}</p><p><b>Labs:</b> {m["lab"]}</p></div>' for m in A) + "</div>"
    s += H(3, "Newborn TSH screen", "stsh") + tb(["Screening TSH (mU/L)", "Meaning", "Action"], [
        ["under 20", "Normal", "None; test at once if signs appear later"],
        ["20–40", "Suspicious", "Repeat; serum TSH and free T4"],
        ["over 40", "Congenital hypothyroidism", "Serum TSH and free T4 within 24 hours, then start L-thyroxine without waiting"],
        ["over 50", "Likely permanent", "Treat; imaging while TSH is over 30"],
        ["T4 under 6.6", "Diagnostic", "Confirm and treat"]])
    rows = [[f"{w} kg", f"{round(w*10)}–{round(w*15)} mcg/day", f"{round(w*12)} mcg"] for w in (2.5, 3, 3.5, 4, 4.5, 5)]
    s += H(3, "L-thyroxine dose (10–15 mcg/kg/day)", "sdose") + tb(["Weight", "Range", "At 12 mcg/kg"], rows)
    s += '<div class="c pn"><ul><li>Crush; give directly or in a little water, breast milk or non-soy formula.</li><li>Empty stomach (ideally 30–60 min before food).</li><li>Keep calcium, iron, soy formula and fibre at least 2 hours away.</li><li>T4 normal within 1 week, TSH within 2 weeks. Target: TSH in range, T4 in the upper half.</li></ul></div>'
    s += H(3, "The short child: compare", "scmp") + tb(["", "Familial", "Constitutional", "GH deficiency", "Hypothyroidism"], C)
    s += H(3, "Mid-parental (target) height", "smph") + '<div class="c calc">' + "".join(f'<div class="r"><span>{a}</span><b>{b}</b></div>' for a, b in [
        ("Boy", "(father + mother + 13) ÷ 2"), ("Girl", "(father + mother − 13) ÷ 2"), ("Target range", "± 8.5 cm")]) + '<p class="lbl">Standard textbook formula (the slides name mid-parental height without one).</p></div>'
    s += '<div class="c work"><h4>Practice</h4><div class="wg">' + "".join(
        f'<div class="wf"><span>{l}</span>{ans("sw"+str(i))}</div>' for i, l in enumerate(
            ["Father (cm)", "Mother (cm)", "Sex", "Target height (cm)", "Baby weight (kg)", "L-T4 dose (mcg/day)"])) + "</div></div>"
    return s

body = ""
def build(i, L):
    global body
    body = ""
    D = L["D"]; k = D["KEY"]
    body += f'<section class="opener"><div class="sun"></div><div class="grid"></div><div class="cv-in"><div class="bignum">{i+1:02d}</div><div class="eyebrow">{esc(L["n"])} · Pediatrics 1</div><h1>{mk("H1", k)}{esc(L["t"])}</h1>{reg(k, L["t"])}<div class="by">Made by Amino</div></div>{cover_art(L["id"])}</section>'
    body += f'<section class="pg">{H(2, "About this lecture", k+"ab")}<div class="c pn"><div class="eyebrow">{esc(L["n"])} · Pediatrics 1</div><h3 style="margin:2mm 0 2mm">{esc(L["t"])}</h3><p>{esc(L["d"])}</p></div>'
    body += '<div class="c contents2"><div class="eyebrow">In this lecture</div><ol class="pearl">' + "".join(
        f"<li>{x}</li>" for x in ["Overview and pearls", f"Learn: {len(D['SEC'])} sections", "Diagrams", "Decision pathways", f"Journey: {len(D['JOURNEY'])} stations", f"Flashcards: {len(D['CARDS'])}", f"Quiz: {len(D['QZ'])} questions and answer key", "Notes pages"]) + "</ol></div>"
    body += '<div class="c"><div class="eyebrow">How to use this PDF</div><ul><li><b>Type</b> in the “My notes” boxes, answer fields and tick boxes in any PDF reader (Adobe Acrobat, Apple Books, Preview).</li><li><b>Write by hand</b> on the ruled lines in GoodNotes, Notability or on paper.</li><li>Use the <b>bookmarks</b> to jump to any section.</li>' + ('<li>Points the doctor stressed carry a <span class="dr">Dr’s focus</span> tag.</li>' if 'class="dr"' in json.dumps(D) else "") + '</ul></div></section>'
    # overview
    body += f'<section class="pg">{H(2, "Overview", k+"ov")}<div class="c"><div class="eyebrow">Must-know pearls</div><ol class="pearl">' + "".join(f"<li>{p}</li>" for p in D["PEARLS"]) + f'</ol></div><div class="note">{D["NOTE"]}</div>'
    body += field(k + "ov", lines=8) + "</section>"
    # learn
    body += f'<section class="pg">{H(2, "Learn", k+"learn")}'
    for j, s in enumerate(D["SEC"]):
        body += f'<div class="c sec{" keep" if len(s["h"]) < 2600 else " long"}"><div class="sh"><span class="n">{j+1}</span><span class="st">{mk("H3", k+s["id"])}{s["t"]}</span>{reg(k+s["id"], str(j+1)+". "+s["t"])}{check(k+"done"+s["id"])}<span class="sd">Studied</span></div><div class="bd">{s["h"]}</div></div>'
        body += field(k + s["id"], lines=5)
    body += "</section>"
    # diagrams
    body += f'<section class="pg">{H(2, "Diagrams", k+"diag")}'
    body += ge_diagrams(D) if "MECHS" in D else ss_diagrams(L)
    body += field(k + "dg", lines=6) + "</section>"
    # pathways
    body += f'<section class="pg">{H(2, "Decision pathways", k+"path")}<p class="lbl">Start at Step 1 and follow the arrow that fits your patient.</p>{path_html(D["PATH"], D["PTABS"])}' + field(k + "pa", lines=5) + "</section>"
    # journey
    body += f'<section class="pg">{H(2, "Journey", k+"jy")}'
    for j, s in enumerate(D["JOURNEY"]):
        opts = "".join(f'<li>{chr(65+m)}. {o}</li>' for m, o in enumerate(s["o"]))
        body += f'<div class="c jy"><h3>{s["t"]}</h3>{"".join("<p>"+p+"</p>" for p in s["ex"])}<div class="kid"><div class="lbl">Key idea</div><p>{s["key"]}</p></div><div class="chk"><p class="q"><b>Check yourself:</b> {s["q"]}</p><ul class="mc">{opts}</ul><div class="wf"><span>Your answer</span>{ans(k+"j"+str(j))}</div><p class="sol">Answer: <b>{chr(65+s["a"])}</b>. {s["fb"]}</p></div></div>'
    body += "</section>"
    # flashcards
    body += f'<section class="pg">{H(2, "Flashcards", k+"fc")}<p class="lbl">Cover the answer column, test yourself, then tick the cards you know.</p><div class="tb fc"><table><tr><th>#</th><th>Question</th><th>Answer</th><th>Know it</th></tr>'
    body += "".join(f'<tr><td>{j+1}</td><td><b>{c[0]}</b></td><td>{c[1]}</td><td class="ck">{check(k+"fc"+str(j))}</td></tr>' for j, c in enumerate(D["CARDS"]))
    body += "</table></div></section>"
    # quiz
    body += f'<section class="pg">{H(2, "Quiz", k+"qz")}<p class="lbl">Write your letter in the box. The answer key is on the next page.</p><div class="quiz">'
    body += "".join(f'<div class="qi"><p class="q"><b>{j+1}.</b> {q[0]}</p><ul class="mc">{"".join("<li>"+chr(65+m)+". "+o+"</li>" for m, o in enumerate(q[1]))}</ul><div class="wf"><span>Answer</span>{ans(k+"q"+str(j))}</div></div>' for j, q in enumerate(D["QZ"]))
    body += f'</div></section><section class="pg">{H(3, "Answer key", k+"key")}<div class="tb key"><table><tr><th>#</th><th>Answer</th><th>Why</th></tr>'
    body += "".join(f'<tr><td>{j+1}</td><td><b>{chr(65+q[2])}</b> · {q[1][q[2]]}</td><td>{q[3]}</td></tr>' for j, q in enumerate(D["QZ"]))
    body += "</table></div></section>"
    # notes pages
    body += f'<section class="pg">{H(2, "Notes", k+"nt")}' + field(k + "np1", cls="nb full", label=esc(L["t"]) + " · notes", lines=30) + "</section>"

CSS = open(sys.argv[3]).read()
import os
for i, L in enumerate(LS):
    build(i, L)
    doc = f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>{esc(L["t"])} · Pediatrics 1</title>
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&family=Fraunces:ital,opsz,wght@0,9..144,600;0,9..144,700;1,9..144,500&family=Cormorant+Garamond:ital,wght@1,600&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body>{body}</body></html>'''
    p = os.path.join(OUT, L["id"] + ".html")
    open(p, "w").write(doc)
    json.dump({"titles": TITLES, "map": MAP, "title": L["t"], "n": L["n"]}, open(p + ".titles.json", "w"))
    print(L["id"], "fields so far", FID[0])
