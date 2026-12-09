"""Cover illustrations for each lecture PDF, drawn in the site's outlined poster style."""
INK, SUN, ORA, SOFT, BLUE, PEACH, WHITE = "#1c1b3a", "#ffc83d", "#ff7a3d", "#e8ecff", "#8fa6ff", "#ffe7d6", "#ffffff"
SW = 4  # outline width


def tube(d, color, w=26):
    """A thick coloured tube with an ink outline."""
    return (f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{w + 2*SW}" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')


def shadow(el, dx=8, dy=8):
    return f'<g transform="translate({dx} {dy})" opacity="1">{el.replace("FILL", INK).replace("STROKE", INK)}</g>'


def card(x, y, w, h, fill=WHITE, r=22):
    return (f'<rect x="{x+9}" y="{y+9}" width="{w}" height="{h}" rx="{r}" fill="{INK}"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{INK}" stroke-width="{SW}"/>')


def drop(x, y, s=1, fill=BLUE):
    return (f'<path transform="translate({x} {y}) scale({s})" d="M0 -26 C10 -10 18 0 18 10 A18 18 0 0 1 -18 10 C-18 0 -10 -10 0 -26Z" '
            f'fill="{fill}" stroke="{INK}" stroke-width="{SW/s}"/>')


def child(x, base, h, fill):
    """Simple child figure standing on `base`, total height h."""
    hr = h * 0.13
    body_h = h * 0.42
    leg_h = h - 2 * hr - body_h
    bw = h * 0.26
    y_head = base - h + hr
    return (f'<rect x="{x - bw/2 + 6}" y="{y_head + hr + 6}" width="{bw}" height="{body_h}" rx="{bw*0.4}" fill="{INK}"/>'
            f'<rect x="{x - bw*0.32}" y="{base - leg_h - 4}" width="{bw*0.26}" height="{leg_h + 4}" rx="6" fill="{INK}"/>'
            f'<rect x="{x + bw*0.06}" y="{base - leg_h - 4}" width="{bw*0.26}" height="{leg_h + 4}" rx="6" fill="{INK}"/>'
            f'<rect x="{x - bw/2}" y="{y_head + hr}" width="{bw}" height="{body_h}" rx="{bw*0.4}" fill="{fill}" stroke="{INK}" stroke-width="{SW}"/>'
            f'<circle cx="{x}" cy="{y_head}" r="{hr}" fill="{PEACH}" stroke="{INK}" stroke-width="{SW}"/>'
            f'<circle cx="{x - hr*0.35}" cy="{y_head - hr*0.05}" r="{max(2.2, hr*0.1)}" fill="{INK}"/>'
            f'<circle cx="{x + hr*0.35}" cy="{y_head - hr*0.05}" r="{max(2.2, hr*0.1)}" fill="{INK}"/>')


def gastro():
    s = ""
    # big panel
    s += '<rect x="20" y="20" width="560" height="440" rx="34" fill="rgba(255,255,255,.08)" stroke="rgba(255,255,255,.35)" stroke-width="2" stroke-dasharray="8 8"/>'
    # intestine: large-bowel frame + small-bowel coil
    frame = "M120 360 L120 120 Q120 92 148 92 L332 92 Q360 92 360 120 L360 330 Q360 360 330 362 L250 366"
    s += tube(frame, ORA, 34)
    coil = ("M168 150 C210 120 250 175 290 150 C320 132 322 190 282 200 C240 212 210 182 176 205 "
            "C146 226 160 262 200 252 C240 242 262 278 300 262 C330 250 330 300 296 306 C262 312 230 300 200 318")
    s += tube(coil, "#ffb497", 20)
    # ORS sachet
    s += f'<g transform="rotate(-10 470 190)">{card(400, 110, 140, 170, fill=SUN, r=14)}' \
         f'<rect x="400" y="110" width="140" height="26" rx="12" fill="{WHITE}" stroke="{INK}" stroke-width="{SW}"/>' \
         f'<path d="M412 123 h116" stroke="{INK}" stroke-width="3" stroke-dasharray="7 6"/>' \
         f'<text x="470" y="205" text-anchor="middle" font-family="Fraunces,Georgia,serif" font-weight="700" font-size="44" fill="{INK}">ORS</text>' \
         f'<text x="470" y="236" text-anchor="middle" font-family="Plus Jakarta Sans,sans-serif" font-weight="700" font-size="10.5" fill="{INK}" letter-spacing="1.2">LOW OSMOLARITY</text>' \
         f'<circle cx="470" cy="258" r="7" fill="{ORA}" stroke="{INK}" stroke-width="3"/></g>'
    # glass of water
    gx, gy = 430, 300
    s += f'<path d="M{gx+8} {gy+8} L{gx+128} {gy+8} L{gx+114} {gy+148} L{gx+22} {gy+148} Z" fill="{INK}"/>'
    s += f'<path d="M{gx} {gy} L{gx+120} {gy} L{gx+106} {gy+140} L{gx+14} {gy+140} Z" fill="{WHITE}" stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round"/>'
    s += f'<path d="M{gx+7} {gy+46} L{gx+113} {gy+46} L{gx+106} {gy+137} L{gx+14} {gy+137} Z" fill="{BLUE}"/>'
    s += f'<path d="M{gx+7} {gy+46} Q{gx+35} {gy+36} {gx+60} {gy+46} T{gx+113} {gy+46}" fill="none" stroke="{INK}" stroke-width="3"/>'
    s += f'<path d="M{gx+84} {gy-40} L{gx+72} {gy+120}" stroke="{INK}" stroke-width="{SW+6}" stroke-linecap="round"/><path d="M{gx+84} {gy-40} L{gx+72} {gy+120}" stroke="{ORA}" stroke-width="6" stroke-linecap="round"/>'
    # drops
    s += drop(90, 430, 1.1) + drop(150, 418, 0.8, SOFT) + drop(560, 300, 0.9) + drop(395, 410, 0.7, SOFT)
    # sparkle stars
    for (x, y, r) in ((60, 70, 12), (560, 70, 9), (300, 430, 10)):
        s += f'<path d="M{x} {y-r} L{x+r*0.3} {y-r*0.3} L{x+r} {y} L{x+r*0.3} {y+r*0.3} L{x} {y+r} L{x-r*0.3} {y+r*0.3} L{x-r} {y} L{x-r*0.3} {y-r*0.3}Z" fill="{SUN}" stroke="{INK}" stroke-width="2.5"/>'
    return f'<svg class="art" viewBox="0 0 600 480" xmlns="http://www.w3.org/2000/svg">{s}</svg>'


def stature():
    s = ""
    # growth chart card
    x0, y0, w, h = 20, 30, 330, 250
    s += card(x0, y0, w, h)
    s += f'<text x="{x0+22}" y="{y0+36}" font-family="Plus Jakarta Sans,sans-serif" font-weight="700" font-size="15" letter-spacing="2" fill="{ORA}">GROWTH CHART</text>'
    for i in range(1, 6):
        yy = y0 + 50 + i * 32
        s += f'<line x1="{x0+22}" y1="{yy}" x2="{x0+w-20}" y2="{yy}" stroke="#d9d6e6" stroke-width="1.5"/>'
    for i in range(1, 8):
        xx = x0 + 22 + i * 40
        s += f'<line x1="{xx}" y1="{y0+52}" x2="{xx}" y2="{y0+h-18}" stroke="#eceaf4" stroke-width="1.5"/>'
    px0, px1, base = x0 + 26, x0 + w - 24, y0 + h - 22
    for lab, off, col, wd in (("97th", 150, BLUE, 4), ("50th", 110, "#2d4fe0", 5), ("3rd", 70, BLUE, 4)):
        d = f"M{px0} {base-10} C{px0+90} {base-off*0.55} {px0+180} {base-off*0.95} {px1} {base-off}"
        s += f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{wd}" stroke-linecap="round"/>'
        s += f'<text x="{px1-4}" y="{base-off-8}" text-anchor="end" font-family="Plus Jakarta Sans,sans-serif" font-weight="700" font-size="12" fill="{INK}">{lab}</text>'
    for (dx, dy) in ((60, 22), (120, 36), (180, 44), (240, 50)):
        s += f'<circle cx="{px0+dx}" cy="{base-dy}" r="7" fill="{ORA}" stroke="{INK}" stroke-width="3"/>'
    # height ruler with children
    rx, ry, rh = 400, 40, 400
    s += f'<rect x="{rx+8}" y="{ry+8}" width="44" height="{rh}" rx="10" fill="{INK}"/>'
    s += f'<rect x="{rx}" y="{ry}" width="44" height="{rh}" rx="10" fill="{SUN}" stroke="{INK}" stroke-width="{SW}"/>'
    for i in range(0, 21):
        yy = ry + 14 + i * 18.6
        ln = 20 if i % 5 == 0 else 11
        s += f'<line x1="{rx}" y1="{yy}" x2="{rx+ln}" y2="{yy}" stroke="{INK}" stroke-width="3"/>'
    ground = ry + rh - 4
    s += f'<line x1="300" y1="{ground}" x2="590" y2="{ground}" stroke="{INK}" stroke-width="{SW}" stroke-linecap="round"/>'
    s += child(490, ground, 250, BLUE) + child(552, ground, 190, ORA)
    s += f'<path d="M{rx+44} {ground-250} h70" stroke="{INK}" stroke-width="3" stroke-dasharray="6 6"/>'
    s += f'<path d="M{rx+44} {ground-190} h128" stroke="{INK}" stroke-width="3" stroke-dasharray="6 6"/>'
    # thyroid butterfly card
    tx, ty = 40, 310
    s += card(tx, ty, 300, 150, fill=PEACH)
    cx, cy = tx + 150, ty + 82
    s += f'<rect x="{cx-14}" y="{ty+14}" width="28" height="124" rx="12" fill="{SOFT}" stroke="{INK}" stroke-width="{SW}"/>'
    for i in range(5):
        s += f'<line x1="{cx-14}" y1="{ty+34+i*22}" x2="{cx+14}" y2="{ty+34+i*22}" stroke="{INK}" stroke-width="2.5"/>'
    lobe = "M0 -10 C-20 -52 -78 -50 -84 -8 C-90 34 -52 58 -14 40 C-4 34 0 20 0 10Z"
    for sx in (1, -1):
        s += f'<path transform="translate({cx} {cy}) scale({-sx*0.78} 0.78)" d="{lobe}" fill="{ORA}" stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round"/>'
    s += f'<rect x="{cx-18}" y="{cy-6}" width="36" height="20" rx="10" fill="{ORA}" stroke="{INK}" stroke-width="{SW}"/>'
    s += f'<text x="{tx+20}" y="{ty+32}" font-family="Plus Jakarta Sans,sans-serif" font-weight="700" font-size="14" letter-spacing="2" fill="{INK}">THYROID</text>'
    s += f'<text x="{tx+280}" y="{ty+36}" text-anchor="end" font-family="Fraunces,Georgia,serif" font-weight="700" font-size="22" fill="{INK}">T4 · TSH</text>'
    for (x, y, r) in ((372, 22, 10), (360, 300, 8)):
        s += f'<path d="M{x} {y-r} L{x+r*0.3} {y-r*0.3} L{x+r} {y} L{x+r*0.3} {y+r*0.3} L{x} {y+r} L{x-r*0.3} {y+r*0.3} L{x-r} {y} L{x-r*0.3} {y-r*0.3}Z" fill="{SUN}" stroke="{INK}" stroke-width="2.5"/>'
    return f'<svg class="art" viewBox="0 0 600 480" xmlns="http://www.w3.org/2000/svg">{s}</svg>'


ART = {"gastroenteritis": gastro, "short-stature-hypothyroidism": stature}


def cover_art(lecture_id):
    f = ART.get(lecture_id)
    return f() if f else ""
