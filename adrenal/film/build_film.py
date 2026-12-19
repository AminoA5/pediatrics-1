"""The adrenal film (Cushing's hyperplasia), built the push-up way: every number is read off the generated clip.

    ADRENAL_CLIP=clip_raw.mp4 ADRENAL_UP=clip_up.mp4 ADRENAL_OUT=./out python build_film.py

Inputs : the 8 s clip (normal gland -> hyperplastic cortex), its 1080-wide upscale, track.npz (track.py).
Measured off the picture (never typed):
  * cortex thickness: the distance between a point on the capsule and a point on the edge of the medulla, tracked with
    Lucas-Kanade through the clip, at five places; the ratio to the first frame (median of the five)
  * local expansion: the Jacobian of the dense optical flow between each frame and the first one (DIS), i.e. how much
    the area around each pixel grew; sampled in the cortex, the kidney and the fat
The hormones, layers and causes in the text are textbook facts and the film says so.
Writes OUT/build/bg/NNNN.jpg (1080 x 1350), data.js, hud.html, timeline.json.
"""
import json
import math
import os
import pathlib
import subprocess
import sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
CLIP = os.environ["ADRENAL_CLIP"]
UP = os.environ["ADRENAL_UP"]
OUT = os.path.abspath(os.environ["ADRENAL_OUT"])
FONTS = os.environ.get("ANATOMY_FONTS", "")
CAIRO = os.environ.get("CAIRO_FONTS", "")
FF = os.environ.get("FFMPEG", "ffmpeg")
W, H, FPS, DUR = 1080, 1350, 30, 30.0
NF = int(DUR * FPS)
build = os.path.join(OUT, "build")
os.makedirs(os.path.join(build, "bg"), exist_ok=True)
UPDIR = os.path.join(OUT, "src_up")
os.makedirs(UPDIR, exist_ok=True)
if len(os.listdir(UPDIR)) < 190:
    subprocess.run([FF, "-y", "-v", "error", "-i", UP, "-q:v", "1", os.path.join(UPDIR, "u_%04d.jpg")], check=True)

# ------------------------------------------------------------------ the clip, the track, the expansion maps
cap = cv2.VideoCapture(CLIP)
raw = []
while True:
    ok, f = cap.read()
    if not ok:
        break
    raw.append(f)
N = len(raw)
SW, SH = raw[0].shape[1], raw[0].shape[0]
UPS = 1080 / SW  # upscale factor of the source frames
T = np.load(os.path.join(OUT, "track.npz"))
PTS, THICK, NAMES, LAND = T["pts"], T["thick"], list(T["names"]), list(T["land"])
PI = {k: i for i, k in enumerate(NAMES)}
GOOD = ["U1", "U2", "U3", "L1", "L2"]  # U4 slid along its edge (ratio 0.97), left out
LI = {k: 2 * len(NAMES) + i for i, k in enumerate(LAND)}

# thickness ratio per frame: median of the good pairs, smoothed, made monotone (the clip only swells)
ratio_raw = np.median(np.stack([THICK[:, PI[k]] / THICK[0, PI[k]] for k in GOOD], 1), 1)
ratio = np.maximum.accumulate(np.convolve(np.pad(ratio_raw, (4, 4), mode="edge"), np.ones(9) / 9, mode="valid"))
RMAX = float(ratio[-1])
swell = (ratio - ratio[0]) / (RMAX - ratio[0])  # 0 = normal, 1 = the clip's last frame
swell = np.maximum.accumulate(swell + np.linspace(0, 1e-4, N))
print(f"clip {SW}x{SH}, {N} frames; cortex thickness x{ratio[0]:.2f} -> x{RMAX:.2f} (median of {GOOD})")

gray = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in raw]
dis = cv2.DISOpticalFlow.create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
jpath = os.path.join(OUT, "jac.npy")
if os.path.exists(jpath):
    JAC = np.load(jpath)
else:
    JAC = np.ones((N, SH, SW), np.float16)
    for t in range(1, N):
        fl = cv2.GaussianBlur(dis.calc(gray[t], gray[0], None), (0, 0), 4)  # where each pixel of frame t sits in frame 0
        a = cv2.Sobel(fl[..., 0], cv2.CV_32F, 1, 0, ksize=3) / 8
        b = cv2.Sobel(fl[..., 0], cv2.CV_32F, 0, 1, ksize=3) / 8
        c = cv2.Sobel(fl[..., 1], cv2.CV_32F, 1, 0, ksize=3) / 8
        d = cv2.Sobel(fl[..., 1], cv2.CV_32F, 0, 1, ksize=3) / 8
        JAC[t] = 1 / np.clip((1 + a) * (1 + d) - b * c, 0.3, 3)  # area of frame t / area of frame 0
    np.save(jpath, JAC)


def lerp_idx(arr, j):
    i0 = int(min(max(math.floor(j), 0), N - 2))
    a = float(min(max(j - i0, 0), 1))
    return arr[i0] * (1 - a) + arr[i0 + 1] * a


def j_of_swell(s):
    return float(np.interp(s, swell, np.arange(N)))


# ------------------------------------------------------------------ the clock: swelling 0..1, divider, cursor
def smooth(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def kf(points, t):
    v = points[0][1]
    for (t0, v0), (t1, v1) in zip(points[:-1], points[1:]):
        if t >= t1:
            v = v1
        elif t >= t0:
            return v0 + (v1 - v0) * smooth((t - t0) / (t1 - t0))
    return v


S_KF = [(0, 0), (1.0, 0), (2.6, 1), (3.2, 1), (4.0, 0), (19.3, 0), (23.3, 1), (28.0, 1), (29.7, 0), (30, 0)]
D_KF = [(25.5, 0.975), (26.0, 0.975), (28.0, 0.06), (30, 0.06)]  # the divider, fraction of the width

CH_T0 = [0.0, 4.0, 9.0, 13.0, 17.5, 25.5]
CH_T0.append(DUR)
PILLS = ["نظرة عامة", "القشرة", "النخاع", "محور HPA", "كوشنج", "خريطة التمدد"]
SLX0, SLX1, SLY = 290, 730, 1276  # the slider on the control bar: 0 % at the right end, 100 % at the left


def pill_xy(i):
    return (1058 - 83 - i * 174, 1184)


def slider_xy(s):
    return (SLX1 - (SLX1 - SLX0) * s, SLY)


# cursor keyframes: (t, kind, arg); kind xy | pill | anchor | slider | divider
CUR = [(3.0, "xy", (760, 820)), (3.82, "pill", 1), (6.9, "anchor", "z2"), (8.65, "pill", 2), (11.4, "anchor", "med"), (12.65, "pill", 3),
       (14.6, "xy", (600, 900)), (16.0, "xy", (380, 880)), (17.15, "pill", 4), (19.1, "slider", None), (24.3, "slider", None),
       (25.15, "pill", 5), (25.95, "divider", None), (28.1, "divider", None), (29.2, "xy", (300, 760))]
PRESS = [(3.82, 3.94), (6.9, 7.02), (8.65, 8.77), (12.65, 12.77), (17.15, 17.27), (19.3, 24.3), (25.15, 25.27), (26.0, 28.1)]
INSPECT = [(6.95, 8.55, "z2", "fasc"), (24.35, 25.1, "cortexR", "hyper")]

# ------------------------------------------------------------------ anchors (clip px) off the tracks
def pt(j, name):
    return lerp_idx(PTS[:, LI[name]], j) if name in LI else None


def pair(j, k):
    return lerp_idx(PTS[:, 2 * PI[k]], j), lerp_idx(PTS[:, 2 * PI[k] + 1], j)


def anchors_at(j):
    o2, i2 = pair(j, "U2")
    o3, i3 = pair(j, "U3")
    l1o, l1i = pair(j, "L1")
    along = lambda o, i, f: o + f * (i - o)
    A = {"gland": along(o2, i2, 0.5), "z1": along(o2, i2, 0.12), "z2": along(o2, i2, 0.5), "z3": along(o2, i2, 0.88),
         "med": along(o2, i2, 1.3), "cap": o2, "cortexR": along(o3, i3, 0.5), "low": along(l1o, l1i, 0.5),
         "kid": pt(j, "kidney"), "fat": pt(j, "fatL"), "hil": pt(j, "hilum")}
    return A


# ------------------------------------------------------------------ chapters: camera (zoom, cx, cy in clip px), labels
# label: (anchor, text, dx, dy, delay s after the chapter starts); dx < 0 puts the box on the left of the anchor
CH = [
    dict(kick="الغدة الكظرية · Adrenal gland", title="الغدة الكظرية: طبيعية ثم كوشنج",
         text="غدة صغيرة فوق القطب العلوي للكلية. مقطوعة هنا: قشرة صفراء من الخارج ونخاع رمادي في الوسط. كل رقم في الفيلم مقاس من الصورة نفسها.",
         cam=(1.0, 240, 340), labels=[("gland", "الغدة الكظرية", -110, -140, 0.6), ("kid", "الكلية", 80, 40, 1.3), ("fat", "الدهن حول الكلية", 120, -30, 2.0)], view="نظرة عامة"),
    dict(kick="01 · القشرة", title="القشرة: ثلاث طبقات وثلاثة هرمونات",
         text="من الخارج للداخل: الكبيبية تفرز الألدوستيرون، الحزمية (الأسمك) تفرز الكورتيزول، والشبكية تفرز الأندروجينات. ملح، سكر، جنس. (من الكتاب)",
         cam=(2.1, 250, 275), labels=[("z1", "الكبيبية · ألدوستيرون", -90, -85, 0.5), ("z2", "الحزمية · كورتيزول", -100, 0, 1.2), ("z3", "الشبكية · أندروجينات", -90, 95, 1.9)], view="القشرة"),
    dict(kick="02 · النخاع", title="النخاع: إبينفرين ونورإبينفرين",
         text="خلايا كروماففينية تفرز الكاتيكولامينات بتنبيه من الجهاز العصبي السمبثاوي، مش من ACTH. ورمه المعروف: فيوكروموسيتوما. (من الكتاب)",
         cam=(2.6, 240, 285), labels=[("med", "النخاع", 110, 70, 0.5), ("z3", "القشرة الشبكية", -90, -75, 1.4)], view="النخاع"),
    dict(kick="03 · محور HPA", title="CRH ثم ACTH ثم الكورتيزول",
         text="تحت المهاد يفرز CRH، فالنخامية الأمامية تفرز ACTH، فالقشرة الكظرية تفرز الكورتيزول. والكورتيزول يكبح الاثنين (تغذية راجعة سلبية). (من الكتاب)",
         cam=(1.0, 240, 340), labels=[], view="محور HPA"),
    dict(kick="04 · كوشنج", title="كوشنج: لما القشرة تتضخم",
         text="زيادة الكورتيزول. لو ACTH مرتفع: ورم نخامي (Cushing's disease) أو ACTH خارج الرحم، فتتضخم القشرتان. لو منخفض: ورم في الغدة نفسها وتضمر الأخرى. وأشيعها الستيرويدات المأخوذة بالفم. (من الكتاب)",
         cam=(1.12, 240, 315), labels=[("cortexR", "القشرة المتضخمة", 60, -110, 5.2), ("med", "النخاع (لم يتغير)", 120, 90, 6.0)], view="كوشنج"),
    dict(kick="05 · خريطة التمدد", title="خريطة التمدد: القشرة هي اللي كبرت",
         text="لكل نقطة حسبنا كم زادت مساحتها مقارنة بالغدة الطبيعية، من حركة الصورة (optical flow). الألوان الساخنة = تمدد. الكلية والدهن بيفضلوا ×1.0.",
         cam=(1.12, 240, 315), labels=[], view="خريطة التمدد"),
]
for i, c in enumerate(CH):
    c["t0"], c["t1"] = CH_T0[i], CH_T0[i + 1]


def chap_at(t):
    return max(i for i, c in enumerate(CH) if c["t0"] <= t + 1e-9)


def ease5(x):
    x = min(1.0, max(0.0, x))
    return x * x * x * (x * (x * 6 - 15) + 10)


def cam_at(t):
    i = chap_at(t)
    c = CH[i]["cam"]
    if i == 0:
        return c
    p = CH[i - 1]["cam"]
    k = ease5((t - CH[i]["t0"]) / 1.3)
    return tuple(p[a] + (c[a] - p[a]) * k for a in range(3))


def crop_of(cam):
    z, cx, cy = cam
    cw = SW / z
    ch = cw * H / W
    x0 = min(max(cx - cw / 2, 0), SW - cw)
    y0 = min(max(cy - ch / 2, 0), SH - ch)
    return x0, y0, cw, ch


# ------------------------------------------------------------------ one frame
_cache = {}


def src_up(i):
    if i not in _cache:
        if len(_cache) > 6:
            _cache.clear()
        _cache[i] = cv2.imread(os.path.join(UPDIR, f"u_{i + 1:04d}.jpg"))
    return _cache[i]


def heat_up(j):
    Jm = lerp_idx(JAC, j).astype(np.float32) if False else (JAC[int(j)].astype(np.float32) * (1 - (j - int(j))) + JAC[min(N - 1, int(j) + 1)].astype(np.float32) * (j - int(j)))
    v = np.clip((Jm - 1.0) / 0.8, 0, 1)
    h = cv2.applyColorMap((v * 255).astype(np.uint8), cv2.COLORMAP_INFERNO)
    return cv2.resize(h, (1080, int(round(SH * UPS))), interpolation=cv2.INTER_CUBIC)


def cur_pos(t, anchors_scr, S_now, d_now):
    ks = CUR
    if t < ks[0][0]:
        return None

    def res(k, tt):
        kind, arg = k[1], k[2]
        if kind == "xy":
            return arg
        if kind == "pill":
            return pill_xy(arg)
        if kind == "anchor":
            return None  # resolved by the caller from the anchors
        if kind == "slider":
            return slider_xy(kf(S_KF, tt))
        if kind == "divider":
            return (kf(D_KF, tt) * 1080, 700)
        return None
    # find the segment
    for a, b in zip(ks[:-1], ks[1:]):
        if a[0] <= t <= b[0]:
            if a[1] == "slider" and b[1] == "slider":
                return slider_xy(S_now)
            if a[1] == "divider" and b[1] == "divider":
                return (d_now * 1080, 700)
            pa, pb = pos_of(a, anchors_scr), pos_of(b, anchors_scr)
            u = smooth((t - a[0]) / max(1e-6, b[0] - a[0]))
            return (pa[0] + (pb[0] - pa[0]) * u, pa[1] + (pb[1] - pa[1]) * u)
    return pos_of(ks[-1], anchors_scr)


ANCH_LOG = {}


def pos_of(k, anchors_scr):
    kind, arg = k[1], k[2]
    if kind == "xy":
        return arg
    if kind == "pill":
        return pill_xy(arg)
    if kind == "anchor":
        # the anchor's place at that keyframe's time (the camera there is that chapter's)
        t = k[0]
        j = j_of_swell(kf(S_KF, t))
        A = anchors_at(j)
        x0, y0, cw, ch = crop_of(cam_at(t))
        p = A[arg]
        return ((p[0] - x0) * W / cw, (p[1] - y0) * H / ch)
    if kind == "slider":
        return slider_xy(kf(S_KF, k[0]))
    if kind == "divider":
        return (kf(D_KF, k[0]) * 1080, 700)


frames = []
for fi in range(NF):
    t = fi / FPS
    S = kf(S_KF, t)
    j = j_of_swell(S)
    i0 = int(min(max(math.floor(j), 0), N - 2))
    a = j - i0
    img = cv2.addWeighted(src_up(i0), 1 - a, src_up(i0 + 1), a, 0) if a > 1e-3 else src_up(i0)
    cam = cam_at(t)
    x0, y0, cw, ch = crop_of(cam)
    ci = chap_at(t)
    div = None
    if ci == 5 and t >= CH[5]["t0"]:
        div = kf(D_KF, t)
        if div < 0.995:
            hm = heat_up(j)
            base = cv2.cvtColor(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
            mix = np.clip(base.astype(np.float32) * 0.5 + hm.astype(np.float32) * 0.95, 0, 255).astype(np.uint8)
            split = int((x0 + div * cw) * UPS)
            img = img.copy()
            img[:, split:] = mix[:, split:]
    cwu, chu, x0u, y0u = cw * UPS, ch * UPS, x0 * UPS, y0 * UPS
    M = np.array([[W / cwu, 0, -x0u * W / cwu], [0, H / chu, -y0u * H / chu]], np.float32)
    cv2.imwrite(os.path.join(build, "bg", f"{fi:04d}.jpg"), cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC), [cv2.IMWRITE_JPEG_QUALITY, 92])

    A = anchors_at(j)
    scr = lambda p: [round(float((p[0] - x0) * W / cw), 1), round(float((p[1] - y0) * H / ch), 1)]
    anchors = {}
    for k, p in A.items():
        x, y = scr(p)
        anchors[k] = [x, y] if (40 < x < W - 40 and 190 < y < 1150) else None
    Jm = (JAC[int(j)].astype(np.float32) * (1 - (j - int(j))) + JAC[min(N - 1, int(j) + 1)].astype(np.float32) * (j - int(j)))
    jc = float(np.mean([Jm[int(p[1]) - 5:int(p[1]) + 6, int(p[0]) - 5:int(p[0]) + 6].mean() for p in [(pair(j, k)[0] + pair(j, k)[1]) / 2 for k in GOOD]]))
    jk = float(Jm[430:600, 150:400].mean())
    pf = pt(j, "fatL")
    jf = float(Jm[int(pf[1]) - 10:int(pf[1]) + 11, int(pf[0]) - 10:int(pf[0]) + 11].mean())
    rj = float(np.interp(j, np.arange(N), ratio))
    th2 = float(lerp_idx(THICK[:, PI["U2"]], j) / THICK[0, PI["U2"]])
    cp = cur_pos(t, anchors, S, div if div is not None else kf(D_KF, t))
    down = any(p0 <= t <= p1 for p0, p1 in PRESS)
    vis = 0.0 if cp is None else min(1.0, (t - CUR[0][0]) / 0.5) * (1.0 - smooth((t - 29.3) / 0.5))
    frames.append(dict(bg=f"bg/{fi:04d}.jpg", S=round(S, 4), ratio=round(rj, 3), th2=round(th2, 3), area=round(jc, 3), jk=round(jk, 3), jf=round(jf, 3),
                       zoom=round(cam[0], 3), chap=ci, anchors=anchors, div=None if div is None or div >= 0.995 else round(div, 4),
                       cur=None if cp is None else [round(float(cp[0]), 1), round(float(cp[1]), 1), round(float(vis), 3), int(down)]))
    if fi % 150 == 0:
        print(f"frame {fi} t={t:.1f} S={S:.2f} src={j:.1f} cortex x{rj:.2f} area x{jc:.2f} kidney x{jk:.2f}")

chapters = [dict(t0=c["t0"], t1=c["t1"], kick=c["kick"], title=c["title"], text=c["text"], idx=i, view=c["view"],
                 labels=[dict(key=k, text=tx, dx=dx, dy=dy, delay=dl) for k, tx, dx, dy, dl in c["labels"]]) for i, c in enumerate(CH)]
data = dict(duration=DUR, fps=FPS, chapters=chapters, frames=frames, pills=PILLS, inspect=[dict(t0=a, t1=b, key=k, card=c) for a, b, k, c in INSPECT],
            slider=dict(x0=SLX0, x1=SLX1, y=SLY), rmax=round(RMAX, 3), press=PRESS)
open(os.path.join(build, "data.js"), "w", encoding="utf-8").write("window.DATA = " + json.dumps(data, ensure_ascii=False) + ";\n")
fonts = pathlib.Path(FONTS).resolve().as_uri() + "/" if FONTS else ""
cairo = pathlib.Path(CAIRO).resolve().as_uri() + "/" if CAIRO else ""
html = open(os.path.join(HERE, "hud.html"), encoding="utf-8").read().replace("FONTS/", fonts).replace("CAIRO/", cairo)
open(os.path.join(build, "hud.html"), "w", encoding="utf-8").write(html)
clicks = []
for p0, p1 in PRESS:
    clicks += [p0, p1]
TLS = dict(duration=DUR, chapters=[round(c["t0"], 3) for c in CH], flexes=[1.0, 19.3],
           labels=[dict(t=round(c["t0"] + dl, 3), n=len(tx)) for c in CH for _, tx, _, _, dl in c["labels"]],
           tissue=CH[5]["t0"], clicks=[round(x, 3) for x in clicks])
json.dump(TLS, open(os.path.join(build, "timeline.json"), "w"), indent=1)
print("wrote", build)
