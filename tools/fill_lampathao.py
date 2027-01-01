import sys
from decimal import Decimal, ROUND_HALF_UP
B=sys.argv[1]; sys.path.insert(0,B+'/pylib')
import pymupdf
FD=B+'/fonts'; FONTS={'R':FD+'/GF-NotoSansThai-Regular.ttf','B':FD+'/GF-NotoSansThai-Bold.ttf'}
FACES="".join(f"@font-face {{font-family: f{k}; src: url({v.split('/')[-1]});}}" for k,v in FONTS.items()); ARCH=pymupdf.Archive(FD)
OLD="ต้นทางยังไม่มีข้อมูล"; NEW="ไม่นับรวมในยอดใช้การรวม 7 อ่าง"
rgb=lambda c: tuple(((c>>s)&255)/255 for s in (16,8,0))
q2=lambda x: Decimal(x).quantize(Decimal('0.01'),rounding=ROUND_HALF_UP)
text=lambda s:"".join(c['c'] for c in s['chars'])
def css(f,size,col=''): return FACES+f"* {{font-family:f{f};font-size:{size}px;{col}margin:0;padding:0;line-height:1.5;white-space:nowrap;}}"
def thai(page,t,f,size,color,x,base):
    tmp=pymupdf.open(); pg=tmp.new_page(width=800,height=400); pg.insert_htmlbox(pymupdf.Rect(100,100,700,200),"<span>กขค</span>",css=css(f,size),archive=ARCH,scale_low=1)
    sp=[s for b in pg.get_text('dict')['blocks'] for l in b.get('lines',[]) for s in l['spans']][0]; dx,dy=sp['origin'][0]-100,sp['origin'][1]-100
    r=pymupdf.Rect(x-dx,base-dy,x-dx+400,base-dy+3*size); c="color:rgb(%s);"%",".join(str(round(v*255)) for v in color)
    spare,scale=page.insert_htmlbox(r,f"<span>{t}</span>",css=css(f,size,c),archive=ARCH,scale_low=1); assert spare>=0 and scale==1
def num(page,t,f,size,color,right,base):
    w=pymupdf.Font(fontfile=FONTS[f]).text_length(t,size); page.insert_text((right-w,base),t,fontsize=size,fontname='nst'+f,fontfile=FONTS[f],color=color)
doc=pymupdf.open(sys.argv[2]); page=doc[0]
sp=[s for b in page.get_text('rawdict')['blocks'] for l in b.get('lines',[]) for s in l['spans']]
def right_of(lab): return sorted([s for s in sp if abs(s['origin'][1]-lab['origin'][1])<.5 and s['bbox'][0]>lab['bbox'][2]],key=lambda s:s['bbox'][0])[:3]
cr,_,pr=right_of(next(s for s in sp if text(s).endswith('จุฬาภรณ์')))
note=next(s for s in sp if OLD in text(s)); todo=[]
for label,cur in (('ปะทาวบน',Decimal(sys.argv[4])),('ปะทาวล่าง',Decimal(sys.argv[5]))):
    lab=next(s for s in sp if text(s).endswith(label) and s['bbox'][1]<note['bbox'][1]-5); a,b,c=right_of(lab)
    assert text(a)==text(c)=='-'; todo.append((a,c,lab['origin'][1],f"{q2(cur)}",f"{q2(cur/Decimal(text(b))*100)}%"))
nx=note['chars'][text(note).index(OLD)]['bbox'][0]
for a,c,*_ in todo:
    for s in (a,c): x=s['bbox']; page.add_redact_annot(pymupdf.Rect(x[0]-.25,x[1]+1.1,x[2]+.25,x[3]-1),fill=False)
page.add_redact_annot(pymupdf.Rect(nx+.05,note['bbox'][1]+.9,note['bbox'][2]+1.5,note['bbox'][3]-.8),fill=False)
page.apply_redactions(images=0,graphics=0,text=0)
for a,c,base,v,p in todo:
    num(page,v,'R',cr['size'],rgb(cr['color']),cr['bbox'][2],base); num(page,p,'B',pr['size'],rgb(pr['color']),pr['bbox'][2],base); print(v,p)
thai(page,NEW,'R',note['size'],rgb(note['color']),nx,note['origin'][1])
doc.subset_fonts(); doc.save(sys.argv[3],garbage=3,deflate=True)
