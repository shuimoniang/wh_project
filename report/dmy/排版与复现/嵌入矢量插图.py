"""将本目录生成的 Word PDF 内的 6 个位图绘图区替换为同尺寸矢量图。
需 pypdf 6.21、Pillow、pypdfium2、NumPy。只对自身生成的稿件执行。
保留导出时的分页、脚注、公式、图题、标签和超链接。校验通过后才写入。
"""
import io,hashlib
from pathlib import Path
from pypdf import PdfReader,PdfWriter
from pypdf.generic import DecodedStreamObject,ArrayObject,NameObject,FloatObject,NumberObject
import pypdfium2 as pdfium
import numpy as np
from PIL import Image,ImageOps
R=Path(__file__).resolve().parents[1]
P=R/'通用机器学习势在固态电解质锂离子扩散模拟中的基准评测.pdf'
assert P.is_file() and not P.is_symlink()
original=P.read_bytes()
doc=PdfReader(io.BytesIO(original))
assert len(doc.pages)==5
def urls(pdf):
    return {str(v.get_object()['/A']['/URI']) for pg in pdf.pages for v in pg.get('/Annots',[]) if '/A'in v.get_object()and '/URI'in v.get_object()['/A']}
def tone(im,shape):
    return np.array(im.convert('L').resize(shape,Image.Resampling.LANCZOS),dtype=float)
def signed_stats(a,b):
    return round(float(np.corrcoef(a.ravel(),b.ravel())[0,1]),6),round(float(np.abs(a-b).mean()),6)
def array(items):
    return ArrayObject(FloatObject(float(v)) for v in items)
img=R/'论文插图'
if sum(len(p.images) for p in doc.pages)==0:
    print('该报告已经含有矢量图，未改写。')
    raise SystemExit(0)
w=PdfWriter(clone_from=doc)
srcs=[];k=0
for j,pg in enumerate(w.pages):
    seq=[x[0] for x,op in pg.get_contents().operations if op==b'Do']
    assert len(seq)==(0,2,2,2,0)[j]
    for ident in seq:
        k+=1
        key=pg['/Resources']['/XObject'].raw_get(ident)
        old=key.get_object()
        assert old['/Subtype']=='/Image'
        png=next(img.glob('图'+str(k)+'_*.png'))
        other=next(x.image for x in doc.pages[j].images if x.name.split('.')[0]==ident[1:])
        with Image.open(png) as im:match=signed_stats(tone(im,(128,91)),tone(other,(128,91)))
        print('图',k,'缩略图相关系数和平均灰度差',match)
        assert match[0]>.955 and match[1]<5
        src=PdfReader(img/'PDF'/png.with_suffix('.pdf').name);srcs.append(src)
        v=src.pages[0]
        assert len(src.pages)==1 and not v.images
        width,height=map(float,(v.mediabox.width,v.mediabox.height))
        assert abs(width/height-float(old['/Width'])/float(old['/Height']))<.008
        form=DecodedStreamObject()
        form.set_data(v.get_contents().get_data())
        form[NameObject('/Type')]=NameObject('/XObject')
        form[NameObject('/Subtype')]=NameObject('/Form')
        form[NameObject('/FormType')]=NumberObject(1)
        form[NameObject('/BBox')]=array([0,0,width,height])
        form[NameObject('/Matrix')]=array([1/width,0,0,1/height,0,0])
        form[NameObject('/Resources')]=v['/Resources'].clone(w)
        if '/StructParent'in old:form[NameObject('/StructParent')]=old['/StructParent']
        w._replace_object(key,form.flate_encode())
assert k==6
out=io.BytesIO();w.write(out);data=out.getvalue()
new=PdfReader(io.BytesIO(data))
assert len(new.pages)==5 and urls(new)==urls(doc) and len(urls(new))>=18
assert not any(len(p.images) for p in new.pages)
a=pdfium.PdfDocument(original);b=pdfium.PdfDocument(data)
for j in range(5):
    l=tone(a[j].render(scale=4).to_pil(),(790,1118))
    r=tone(b[j].render(scale=4).to_pil(),(790,1118))
    corr,err=signed_stats(l,r)
    print('第',j+1,'页相关系数',corr,'灰度差',err)
    assert corr>.985 and err<1.9
assert P.read_bytes()==original
P.write_bytes(data)
print('页数',len(new.pages),'矢量图',k,'外部链接',len(urls(new)),'文件大小',len(data))
