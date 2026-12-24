import sys,json;sys.argv=['x','0','0','info']
exec(open('/root/projetos/video3/sc/v3.py').read().split('if __name__')[0])
# motion variants: originals replicate the reference (fade+type); new cards vary
VAR={1200:("drop","bounce"),1578:("fade","type"),1788:("fade","type"),2127:("spin","words"),2826:("fade","type"),
     3128:("fade","type"),3936:("wipe","slide"),5031:("jump","bounce"),5316:("rise","words"),5668:("fade","type"),
     6108:("pop","type"),7064:("fade","type"),7620:("spin","bounce"),8006:("fade","type"),8244:("pop","words")}
NEW={1200,2127,3936,5031,5316,6108,7620,8244}
spec=[]
for n,c in enumerate(CARDS):
    s,e,ill,pl,lines=c; L=card_layout(c); F,A=asset("ill",ill)
    k=L["k"]; cx,cy=L["c"]; w,h=F.shape[1]*k,F.shape[0]*k
    glyphs=[]
    # recompute glyph positions (x left, baseline) from same fonts
    for li,(fn,txt,col) in enumerate(lines):
        pass
    gl=[]
    gi=0
    for li,(fn,txt,col) in enumerate(lines):
        line=[]
        for ch in txt:
            g=L["glyphs"][gi]; gi+=1
            line.append(ch)
        gl.append(line)
    # font sizes/positions: re-derive like card_layout
    out_lines=[]
    gi=0
    for li,(fn,txt,col) in enumerate(lines):
        gs=L["glyphs"][gi:gi+len(txt)]; gi+=len(txt)
        first=[g for g in gs if g[1] is not None][0]
        lm=L["lines"][li]
        out_lines.append(dict(font="Jost" if fn=="j" else "Sniglet",text=txt,color="rgb(%d,%d,%d)"%col,size=lm["size"],base=lm["base"],xs=lm["xs"],ws=lm["ws"]))
    spec.append(dict(id=s,dur=e-s,ill=ill,plate=pl,illBox=[cx-w/2,cy-h/2,w,h],band=L["band"],lines=out_lines,
                     illMotion=VAR[s][0],textMotion=VAR[s][1],isNew=s in NEW))
json.dump(spec,open('/root/projetos/video3/remotion/spec_base.json','w'),ensure_ascii=False,indent=1)
