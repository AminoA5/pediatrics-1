import os, sys, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from embroider import embroider, place
from multiprocessing import Pool
def job(p):
    out = p.replace(".pkl", "_emb.png"); embroider(p, out)
    k = os.path.basename(p)[:-4]
    if k.endswith("N8"): place("ai/hoodie_blank.png", out, f"n6/hood_{k}.jpg", 1225, 960, 250)
    else: place("ai/hoodie_blank.png", out, f"n6/hood_{k}.jpg", 908, 1050, 540, max_h=470)
    return k
if __name__ == "__main__":
    with Pool(4) as pool:
        for k in pool.imap_unordered(job, sorted(glob.glob("n6/*_N?.pkl"))): print(k, flush=True)
