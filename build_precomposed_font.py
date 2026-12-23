import sys, json, re, time
sys.path.insert(0,'libs')
from fontTools.ttLib import TTFont
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen

src_path='dist/WanlonRegular.ttf'
out='dist/WanlonPrecomposed.ttf'
jsonl='_precomposed.jsonl'

def parse_draw(d):
    cs=[]
    for seg in re.split(r'(?=M\s)', d):
        seg=seg.strip()
        if not seg: continue
        nums=[float(x) for x in re.findall(r'-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?', seg)]
        pts=[(nums[i],nums[i+1]) for i in range(0,min(len(nums)-1, 2*len(nums)//2),2) if i+1<len(nums)]
        if len(pts)>=3: cs.append(pts)
    def area(c):
        return sum(c[i][0]*c[(i+1)%len(c)][1]-c[(i+1)%len(c)][0]*c[i][1] for i in range(len(c)))/2.0
    pen=TTGlyphPen(None)
    for c in cs:
        if area(c)>0: c=list(reversed(c))
        pen.moveTo(c[0])
        for p in c[1:]: pen.lineTo(p)
        pen.closePath()
    try:
        return pen.glyph()
    except Exception:
        return None

t=TTFont(src_path)
upm=t['head'].unitsPerEm
asc=t['hhea'].ascent; desc=t['hhea'].descent
# copy existing glyphs/outlines/advances/cmap
glyph_order=list(t.getGlyphOrder())
glyphs={g:t['glyf'][g] for g in glyph_order}
hmtx={g:t['hmtx'][g] for g in glyph_order}
cmap={}
for cp,g in t['cmap'].getBestCmap().items(): cmap[cp]=g
# add precomposed
mapping={}
cnt=0
for line in open(jsonl,encoding='utf-8'):
    o=json.loads(line)
    cp=o['cp']; key=o['key']; tone=o['tone']
    g='u%05X' % cp
    glyph=parse_draw(o['d'])
    if glyph is None: continue
    glyphs[g]=glyph
    # advance from bbox
    try:
        glyph.recalcBounds(None)  # may fail; compute below
    except Exception:
        pass
    # compute bounds via glyf recalc when building; use xMax from coords parser
    nums=[float(x) for x in re.findall(r'-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?', o['d'])]
    xs=nums[0::2]+[0]; ys=nums[1::2]+[0]
    xmax=max(xs) if xs else 0
    adv=round(xmax)+200
    hmtx[g]=(adv, 0)
    glyph_order.append(g)
    cmap[cp]=g
    mapping['%s|%d'%(key,tone)]=cp
    cnt+=1
    if cnt%2000==0: print('added',cnt,flush=True)
fb=FontBuilder(upm, isTTF=True)
fb.setupGlyphOrder(glyph_order)
fb.setupCharacterMap(cmap)
glyf=fb.setupGlyf(glyphs)
# recalc bounds all
for g in glyphs.values():
    try: g.recalcBounds(glyf)
    except Exception: pass
fb.setupHorizontalMetrics(hmtx)
fb.setupHorizontalHeader(ascent=asc, descent=desc, lineGap=0)
fb.setupNameTable({'familyName':'Wanlon Pre','styleName':'Regular','uniqueFontIdentifier':'WanlonPre-Regular;1.0','fullName':'Wanlon Pre Regular','version':'Version 1.0','psName':'WanlonPre-Regular'})
fb.setupOS2(sTypoAscender=asc, sTypoDescender=desc, sTypoLineGap=0, usWinAscent=asc, usWinDescent=-desc, sxHeight=500, sCapHeight=700, achVendID='NONE')
fb.setupPost()
fb.save(out)
json.dump(mapping, open('_precomposed_map.json','w',encoding='utf-8'), ensure_ascii=False)
print('saved',out,'glyphs',len(glyph_order),'new',cnt)
