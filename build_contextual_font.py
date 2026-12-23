import sys, json, re, io
sys.path.insert(0,'libs')
from fontTools.ttLib import TTFont
from fontTools.feaLib.builder import addOpenTypeFeatures
from fontTools.pens.ttGlyphPen import TTGlyphPen

D=json.load(open('_build_data.json',encoding='utf-8'))
base=TTFont('dist/WanlonRegular.ttf')
glyphOrder=list(base.getGlyphOrder())
base_name={}
for g,cp in [(g,None) for g in D['glyphs']]: pass
# map letter->font glyph name via base cmap PUA
cm={cp:g for cp,g in base['cmap'].getBestCmap().items()}
for l in __import__('csv').DictReader(open('alphabet.csv',encoding='utf-8-sig')):
    if l['glyph'] in D['glyphs']:
        base_name[l['glyph']]=cm[int(l['codepoint'],16)]
def gn1(g):
    if g=="qu'ap": return 'quu0027ap'
    if g=="qu'uiac": return 'quu0027uiac'
    return g
def gname(g): return base_name[g]
glyf=base['glyf']; hmtx=dict((n,base['hmtx'][n]) for n in glyphOrder)
# build forms: for each g, shape index 0 = existing base glyph name; idx>0 = g__v{idx}
forms={}  # g -> list of glyph names aligned with shapes index
allForms={} # base glyph name -> set(form names)
for g in D['glyphs']:
    bname=gname(g); clone='%s__v0'%gn1(g)
    glyf[clone]=__import__('copy').deepcopy(glyf[bname]); glyphOrder.append(clone); hmtx[clone]=hmtx[bname]
    lst=[clone]
    for i in range(1,len(D['shapes'][g])):
        lst.append('%s__v%d'%(gn1(g),i))
    forms[g]=lst
    allForms.setdefault(bname,set()).update([bname]+lst)
# special correction glyphs
specials={} # (R,c) -> name ; R,c original letters
base_forms_map={}
for g in D['glyphs']: base_forms_map[g]=forms[g]
for key in D['corr']:
    R,c=key.split('|')
    name='%s__x%s'%(gn1(R),gn1(c).replace('.','_'))
    specials[(R,c)]=name
    allForms[base_name[R]].add(name)

# polygonize strokes
def glyph_from_strokes(st):
    cs=[]
    for s in st:
        if not s: continue
        w=(s[0][2] if len(s[0])>2 else 70)/2.0
        pts=[(p[0],p[1]) for p in s]
        if len(pts)==1:
            c=pts[0]; cs.append([(c[0]+w*__import__('math').cos(k/16*2*__import__('math').pi),c[1]+w*__import__('math').sin(k/16*2*__import__('math').pi)) for k in range(16)]); continue
        for i in range(len(pts)-1):
            a,b=pts[i],pts[i+1]; dx=b[0]-a[0]; dy=b[1]-a[1]; L=__import__('math').hypot(dx,dy) or 1; nx=-dy/L*w; ny=dx/L*w
            cs.append([(a[0]+nx,a[1]+ny),(b[0]+nx,b[1]+ny),(b[0]-nx,b[1]-ny),(a[0]-nx,a[1]-ny)])
        for c in pts:
            cs.append([(c[0]+w*__import__('math').cos(k/16*2*__import__('math').pi),c[1]+w*__import__('math').sin(k/16*2*__import__('math').pi)) for k in range(16)])
    def area(c):
        return sum(c[i][0]*c[(i+1)%len(c)][1]-c[(i+1)%len(c)][0]*c[i][1] for i in range(len(c)))/2.0
    pen=TTGlyphPen(None)
    for c in cs:
        if len(c)<3: continue
        if area(c)>0: c=list(reversed(c))
        pen.moveTo(c[0])
        for p in c[1:]: pen.lineTo(p)
        pen.closePath()
    return pen.glyph()

# add variant glyphs
for g in D['glyphs']:
    for i in range(1,len(D['shapes'][g])):
        nm=forms[g][i]; glyf[nm]=glyph_from_strokes(D['shapes'][g][i]); glyphOrder.append(nm); hmtx[nm]=(hmtx[gname(g)][0],0)
for (R,c),nm in specials.items():
    shp=D['contextMap'][R]['|'+c]
    glyf[nm]=glyph_from_strokes(D['shapes'][R][shp]) if shp>0 else __import__('copy').deepcopy(glyf[gname(R)])
    glyphOrder.append(nm); hmtx[nm]=(hmtx[gname(R)][0],0)

# target function for context
def target(g,p,n):
    if g in D['cons'] and n is not None and (g+'|'+n) in D['corr']:
        return specials[(g,n)]
    idx=D['contextMap'][g][(p or '')+'|'+(n or '')]
    return forms[g][idx]

# GSUB calt rules
back={g:'@B_'+gn1(g) for g in D['glyphs']}
fwd={g:'@F_'+gn1(g) for g in D['glyphs']}
cls_lines=[]
for g in D['glyphs']:
    cls_lines.append('%s = [%s];'%(back[g],' '.join(str(x) for x in [])))
# we'll compute allForms sets after building all forms
cls_lines=[]
for g in D['glyphs']:
    cls_lines.append('%s = [%s];'%(back[g],' '.join(sorted(allForms[base_name[g]]))))
    cls_lines.append('@N_%s = [%s];'%(gn1(g),' '.join([base_name[g]]+forms[g])))
    cls_lines.append('%s = [%s];'%(fwd[g],' '.join(sorted(allForms[base_name[g]]))))
rules=[]
lookup_chunks=[]
cur=[]
# constants for all letters including null
allg=D['glyphs']
for gi,g in enumerate(allg):
    if gi>0:
        lookup_chunks.append(cur); cur=[]
    gb=gname(g)
    for n in allg+[None]:
        # partition prevs (non-null) by target
        groups={}
        for p in allg:
            t=target(g,p,n)
            groups.setdefault(t,[]).append(p)
        # specific backtrack rules first
        for t,ps in groups.items():
            plist='['+' '.join(back[x] for x in ps)+']' if len(ps)>1 else back[ps[0]]
            look=(' '+fwd[n]) if n is not None else ''
            cur.append('    sub %s %s\'%s by %s;'%(plist,gb,look,t))
        # catch-all for p null
        t0=target(g,None,n)
        if t0!=gb:
            look=(' '+fwd[n]) if n is not None else ''
            cur.append('    sub %s\'%s by %s;'%(gb,look,t0))
lookup_chunks.append(cur)
# GPOS pair rules
adv={g:hmtx[gname(g)][0] for g in allg}
pair_rules=[]
for L in allg:
    Lcls=back[L]
    for R in allg:
        adj=round(D['pairs'][L+'|'+R]-adv[L])
        Rcls='@N_%s'%gn1(R)
        pair_rules.append('    pos %s %s <0 0 %d 0>;'%(Lcls, Rcls, adj))
    for (R,c),sp in specials.items():
        if R != L and False: pass
    for (R,c),sp in specials.items():
        adj=round(D['pairs'][L+'|'+R]+D['corr'][R+'|'+c]-adv[L])
        pair_rules.append('    pos %s %s <0 0 %d 0>;'%(Lcls, sp, adj))
# mark feature: copy existing mark lines for base vowels, replicate for forms
fea0=open('features.fea',encoding='utf-8').read()
mark_class='\n'.join(re.findall(r'markClass\s+tone\d\s+<anchor\s+-?\d+\s+-?\d+>\s+@TONE\d+;',fea0))
mark_rules=[]
for g in D['vows']:
    bn=gname(g)
    for line in re.findall(r'pos\s+base\s+%s\s+<anchor[^>]+>\s+mark\s+@TONE\d+;'%re.escape(bn),fea0):
        for f in [bn]+forms[g]:
            mark_rules.append('    '+line.replace('base '+bn,'base '+f))
flat_rules=[r for ch in lookup_chunks for r in ch]
lookup_chunks=[flat_rules[i:i+60] for i in range(0,len(flat_rules),60)]
calt_lk=[]; calt_ref=[]
for i,ch in enumerate(lookup_chunks):
    if not ch: continue
    calt_lk.append('  lookup wc%d {\n%s\n  } wc%d;'%(i,'\n'.join(ch),i))
    calt_ref.append('  lookup wc%d;'%i)
calt_feature='\n'.join(calt_lk)+'\nfeature calt {\n'+'\n'.join(calt_ref)+'\n} calt;\nfeature ccmp {\n'+'\n'.join(calt_ref)+'\n} ccmp;'
kern_chunks=[pair_rules[i:i+200] for i in range(0,len(pair_rules),200)]
kern_lk=[]; kern_ref=[]
for i,ch in enumerate(kern_chunks):
    kern_ref.append('  lookup wk%d;'%i)
    kern_lk.append('  lookup wk%d {\n%s\n  } wk%d;'%(i,'\n'.join(ch),i))
kern_feature='\n'.join(kern_lk)+'\nfeature kern {\n'+'\n'.join(kern_ref)+'\n} kern;'
fea='''languagesystem DFLT dflt;
languagesystem latn dflt;
%s
%s
%s
%s
feature mark {
%s
} mark;
'''%('\n'.join(cls_lines),mark_class,calt_feature,kern_feature,'\n'.join(mark_rules))
open('_contextual.fea','w',encoding='utf-8').write(fea)
print('glyphs',len(glyphOrder),'calt rules',sum(len(c) for c in lookup_chunks),'kern rules',len(pair_rules),'mark rules',len(mark_rules))
# build new TTFont
from fontTools.fontBuilder import FontBuilder
fb=FontBuilder(base['head'].unitsPerEm,isTTF=True)
fb.setupGlyphOrder(glyphOrder)
cmap=base['cmap'].getBestCmap(); fb.setupCharacterMap(cmap)
gl={n:glyf[n] for n in glyphOrder}
g2=fb.setupGlyf(gl)
for g in gl.values():
    try: g.recalcBounds(g2)
    except Exception: pass
for n in glyphOrder:
    g=gl[n]
    hmtx[n]=(hmtx[n][0], getattr(g,'xMin',0) if getattr(g,'numberOfContours',0) else 0)
fb.setupHorizontalMetrics(hmtx)
fb.setupHorizontalHeader(ascent=base['hhea'].ascent,descent=base['hhea'].descent,lineGap=base['hhea'].lineGap)
fb.setupNameTable({'familyName':'Wanlon','styleName':'Regular','uniqueFontIdentifier':'Wanlon-Regular;1.0','fullName':'Wanlon Regular','version':'Version 1.0','psName':'Wanlon-Regular'})
fb.setupOS2(sTypoAscender=base['OS/2'].sTypoAscender,sTypoDescender=base['OS/2'].sTypoDescender,sTypoLineGap=base['OS/2'].sTypoLineGap,usWinAscent=base['OS/2'].usWinAscent,usWinDescent=base['OS/2'].usWinDescent,sxHeight=500,sCapHeight=700,achVendID='NONE')
fb.setupPost()
fb.setupGasp() if False else None
tmp=fb.font
addOpenTypeFeatures(tmp, io.StringIO(fea))
# legacy kern table from pair rules (base forms + variants)
from fontTools.ttLib.tables._k_e_r_n import KernTable_format_0
from fontTools.ttLib import newTable
kt=newTable('kern'); kt.version=0
pairs={}
for L in allg:
    for R in allg:
        adj=round(D['pairs'][L+'|'+R]-adv[L])
        for lf in [base_name[L]]+forms[L]:
            for rf in [base_name[R]]+forms[R]:
                pairs[(lf,rf)]=adj
    for (R,c),sp in specials.items():
        adj=round(D['pairs'][L+'|'+R]+D['corr'][R+'|'+c]-adv[L])
        for lf in [base_name[L]]+forms[L]: pairs[(lf,sp)]=adj
items=list(pairs.items()); kt.kernTables=[]
for i in range(0,len(items),8000):
    st=KernTable_format_0(apple=False); st.coverage=1; st.kernTable=dict(items[i:i+8000]); kt.kernTables.append(st)
tmp['kern']=kt
tmp.save('dist/WanlonContextual.ttf')
print('saved dist/WanlonContextual.ttf')
