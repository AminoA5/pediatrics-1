import json, glob, os, re, html
I = os.path.dirname(os.path.abspath(__file__)) + "/icons/"
KW = re.compile(r'butterfl|flower|floral|rose\b|tulip|blossom|daisy|lotus|sakura|cherry|hibiscus|bouquet|bow\b|bow-|ribbon|heart|sparkl|stars?\b|leaf|leaves|laurel|wreath|vine|cloud|rainbow|crown|tiara|wing|feather|dragonfly|bee\b|ladybug|swan|dove|bird|gem|diamond|lips|kiss|balloon|cupcake|candy|gift|graduat|diploma|scroll|fleur|filigree|flourish|swirl|ornament|lace|pearl|necklace|ring\b|unicorn|magic|wand|shine|glitter|twinkl|peacock|sunflower|clover|palm|sprout|plant|moon|sun\b|comet|planet|ice-cream|cake|lollipop|tea|coffee|mirror|perfume|nail|lipstick|dress|bag|shoe|sparkle|confetti|party|medal|trophy|award|book|pencil|pen\b|quill|camera|music|note|envelope|letter|flame|snowflake|feather|shell|fish|frog|bunny|rabbit|cat\b|paw|teddy|bear|owl')
items = []  # (set, license, name, svg)
def add(s, lic, n, svg): items.append((s, lic, n, svg))

def svgfile(path, fill_mode):
    t = open(path).read()
    return t

def iconify(pkgdir, setname, lic, pat=KW):
    d = json.load(open(glob.glob(I + pkgdir + "/x/package/icons.json")[0]))
    W = d.get("width", 16); H = d.get("height", 16)
    for n, ic in d["icons"].items():
        if pat.search(n):
            w = ic.get("width", W); h = ic.get("height", H)
            add(setname, lic, n, f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">{ic["body"]}</svg>')

iconify("_iconify-json_game-icons", "game-icons", "CC-BY-3.0")
for sub, nm in [("regular", "phosphor"), ("fill", "phosphor-fill")]:
    for f in sorted(glob.glob(I + f"_phosphor-icons_core/x/package/assets/{sub}/*.svg")):
        n = os.path.basename(f)[:-4]
        if KW.search(n): add(nm, "MIT", n, open(f).read())
for sub, nm in [("outline", "tabler"), ("filled", "tabler-filled")]:
    for f in sorted(glob.glob(I + f"_tabler_icons/x/package/icons/{sub}/*.svg")):
        n = os.path.basename(f)[:-4]
        if KW.search(n): add(nm, "MIT", n, open(f).read())
for f in sorted(glob.glob(I + "lucide-static/x/package/icons/*.svg")):
    n = os.path.basename(f)[:-4]
    if KW.search(n): add("lucide", "ISC", n, open(f).read())
for f in sorted(glob.glob(I + "bootstrap-icons/x/package/icons/*.svg")):
    n = os.path.basename(f)[:-4]
    if KW.search(n): add("bootstrap", "MIT", n, open(f).read())
for sub in ("solid", "regular"):
    for f in sorted(glob.glob(I + f"_fortawesome_fontawesome-free/x/package/svgs/{sub}/*.svg")):
        n = os.path.basename(f)[:-4]
        if KW.search(n): add("fa-" + sub, "CC-BY-4.0", n, open(f).read())
om = json.load(open(I + "openmoji/x/package/data/openmoji.json"))
for e in om:
    if e.get("group") in ("symbols-other", "animals-nature", "objects", "extras-openmoji", "activities", "food-drink") and KW.search(e["annotation"].replace(" ", "-")):
        p = I + f"openmoji/x/package/black/svg/{e['hexcode']}.svg"
        if os.path.exists(p): add("openmoji", "CC-BY-SA-4.0", e["annotation"].replace(" ", "-"), open(p).read())
print(len(items))
from collections import Counter
print(Counter(i[0] for i in items))
json.dump(items, open("catalog.json", "w"))
