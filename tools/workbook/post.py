import sys, re, fitz
src, dst, font = sys.argv[1:4]
doc = fitz.open(src)
import json
META = json.load(open(sys.argv[4]))
pat = re.compile(r"ZZ(\d+)ZZ")
starts, ends, checks, heads = {}, {}, [], []
for pno, page in enumerate(doc):
    for w in page.get_text("words"):
        for m in pat.finditer(w[4]):
            kind, tag = META["map"][m.group(1)]
            rs = page.search_for(m.group(0))
            r = rs[0] if rs else fitz.Rect(w[:4])
            if kind in ("S", "A"): starts[tag] = (pno, r, kind)
            elif kind in ("E", "B"): ends.setdefault(tag, []).append((pno, r))
            elif kind == "C": checks.append((pno, r, tag))
            elif kind.startswith("H"): heads.append((pno, r, int(kind[1]), tag))
print("starts", len(starts), "ends", len(ends), "checks", len(checks), "heads", len(heads))

# remove marker text
for pno, page in enumerate(doc):
    ms = set(m.group(0) for w in page.get_text("words") for m in pat.finditer(w[4]))
    hits = [r for m in ms for r in page.search_for(m)]
    for r in hits:
        page.add_redact_annot(r)
    if hits:
        page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE, graphics=fitz.PDF_REDACT_LINE_ART_NONE, text=fitz.PDF_REDACT_TEXT_REMOVE)

PAPER = (251/255, 246/255, 236/255)
for page in doc:
    page.draw_rect(page.rect, color=None, fill=PAPER, overlay=False)

for tag, (pno, r, kind) in starts.items():
    cand=[e for e in ends.get(tag,[]) if e[0]==pno]
    if not cand:
        print("missing/split", tag, pno, ends.get(tag)); continue
    page = doc[pno]; e = cand[0][1]
    w = fitz.Widget()
    w.field_type = fitz.PDF_WIDGET_TYPE_TEXT
    w.field_name = tag
    if kind == "S":
        w.rect = fitz.Rect(r.x0 - 1, r.y0 - 1, page.rect.x1 if False else e.x1 + 1, e.y1 + 3)
        w.field_flags |= fitz.PDF_TX_FIELD_IS_MULTILINE
        w.text_fontsize = 11
    else:
        w.rect = fitz.Rect(r.x0 - 2, r.y0 - 1.5, e.x1 + 2, e.y1 + 2)
        w.text_fontsize = 10
    w.text_font = "Helv"; w.text_color = (0.11, 0.106, 0.227)
    w.border_width = 0; w.fill_color = None; w.border_color = None
    page.add_widget(w)

for pno, r, tag in checks:
    page = doc[pno]
    c = fitz.Point(r.x0, r.y0)
    w = fitz.Widget()
    w.field_type = fitz.PDF_WIDGET_TYPE_CHECKBOX
    w.field_name = tag
    w.rect = fitz.Rect(c.x - 1.5, c.y - 1.5, c.x + 10.5, c.y + 10.5)
    w.border_width = 0; w.border_color = None; w.fill_color = None
    w.text_color = (0.176, 0.31, 0.878)
    page.add_widget(w)

# bookmarks
names = {}
toc = []
import json
for pno, r, lvl, tag in sorted(heads, key=lambda h: (h[0], h[1].y0)):
    toc.append([lvl, tag, pno + 1])
# titles: read heading text next to the marker
for t in toc:
    page = doc[t[2] - 1]
    t[1] = t[1]
TITLES = META["titles"]
toc = [[l, TITLES.get(tag, tag), p] for l, tag, p in toc]
# normalise levels: H1 lecture=1, H2=2, H3=3
doc.set_toc(toc)

# page numbers (skip cover pages = full-bleed pages, detected by blue at corner)
doc_font = fitz.Font(fontfile=font)
n = len(doc)
for i, page in enumerate(doc):
    pix = page.get_pixmap(clip=fitz.Rect(2, 2, 6, 6), dpi=36)
    rgb = pix.pixel(0, 0)
    if rgb[2] > 120 and rgb[0] < 120:  # blue cover/opener
        continue
    col=(0.365, 0.353, 0.47)
    page.wrap_contents()
    page.insert_text((page.rect.x0 + 40, page.rect.y1 - 22), "Pediatrics 1 · Made by Amino", fontname="jak", fontfile=font, fontsize=7.5, color=col)
    num = f"{i+1} / {n}"
    page.insert_text((page.rect.x1 - 40 - doc_font.text_length(num, 7.5), page.rect.y1 - 22), num, fontname="jak", fontfile=font, fontsize=7.5, color=col)
doc.set_metadata({"title": META["title"] + " · Pediatrics 1", "author": "Amino", "subject": META["n"] + " · Pediatrics 1 workbook"})
doc.save(dst, garbage=3, deflate=True)
print("pages", n, "widgets", sum(len(list(p.widgets())) for p in doc))
