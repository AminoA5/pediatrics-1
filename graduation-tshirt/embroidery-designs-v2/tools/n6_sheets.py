import sys; sys.path.insert(0,'.')
from embroider import place
from PIL import Image, ImageDraw, ImageFont

F=ImageFont.truetype('fonts/CairoPlay[slnt,wght].ttf',34)
IDS=['N1','N2','N3','N4','N5','N6','N7','N8']
for k in ('gina','liqaa'):
    S=Image.new('RGB',(4*520,2*520),(5,12,36))
    for i,s in enumerate(IDS):
        e=Image.open(f'n6/{k}_{s}_emb.png'); sh=Image.open(f'n6/{k}_{s}_emb_shadow.png')
        bg=Image.new('RGBA',e.size,(12,26,61,255)); bg.alpha_composite(sh); bg.alpha_composite(e)
        S.paste(bg.convert('RGB').resize((510,510),Image.LANCZOS),((i%4)*520+5,(i//4)*520+5))
        ImageDraw.Draw(S).text(((i%4)*520+18,(i//4)*520+10),s,fill=(220,192,230),font=F)
    S.save(f'n6/sheet_emb_{k}.png')
    ims=[Image.open(f'n6/hood_{k}_{s}.jpg') for s in IDS]
    w,h=ims[0].size; t=480; r=t*h//w
    H=Image.new('RGB',(t*4,r*2),(235,235,235))
    for i,im in enumerate(ims):
        H.paste(im.resize((t,r),Image.LANCZOS),((i%4)*t,(i//4)*r)); ImageDraw.Draw(H).text(((i%4)*t+14,(i//4)*r+8),IDS[i],fill=(60,40,90),font=F)
    H.save(f'n6/sheet_hood_{k}.jpg',quality=92)
