E0=["."*14]
def f(*r): return [x.ljust(14,".") for x in r]
SW={"determined":f(".........BBBB",".BB....BBBBBB",".BB....BBBB",".KK....KKWW",".KK....KKWW",".KK....KK","...MMMMM","...MMMMM"),
"calm":f(".bb...bbbbb",".bb...bbbbb","","",".KK....KKWW",".KK....KKWW",".......MM","...MMMMMM","...MMMMM"),
"scarred":f(".......SS",".BB....SSSBBB",".BB.....SSSBB",".KK......SS",".KK....KKSSS",".KK....KK.SSS","...........SS","...MMMMM...SS","...MMMMM"),
"grinning":f(".bb....bbbb",".bb....bbbb","",".KK...KKKKKK",".KK...KKKKKK",".......KK..KK","..TTTTTT","..TTTTTT","...LLLL","...LLLL"),
"visor_eye":f("......GGGGGGGG",".BB...GGGGGGGG",".BB...GGCCCCGG",".KK...GGCCCCGG",".KK...GGCCCCGG",".KK...GGGGGGGG","..MMMMGGGGGGGG","..MMMM"),
"bright":f(".bb....bbb",".bb....bbb",".KK...KKKKKK",".KK...KKKKKK",".WW....WWIIKK",".WW....WWIIKK",".......IIII","....LLLIIII","....LLL"),
"cool":f(".BB....BBBBB",".BB....BBBBB","",".KK...KKKKKKK",".KK...KKKKKKK",".VV....VVWW",".VV....VVWW","....LLL","....LLL"),
"freckled":f(".yy....yyyy",".yy....yyyy","",".KK....KKWW",".KK....KKWW",".KK....KK","..FF....FF.FF","..FFLLL.FF.FF","....LLL"),
"fierce":f(".........BBBBB",".BB....BBBBBBB",".BB....BBBB",".KK....KKWWSS",".KK....KKWWSS",".SS....SSSSSS",".SS....SSSSSS","....LLL","....LLL"),
"cyber_tattoo":f(".kk....kkkk",".kk....kkkk","",".KK....KKWWCC",".KK....KKWWCC",".KK....VVVVCC",".......VVVVCC","....LLLCCCCCC","....LLLCCCCCC")}
def wmap(n):
    g=[[c if c not in "MTL" else "." for c in l[6:]]+["."]*2 for l in SW[n]]; g+=[["."]*10 for _ in range(10-len(g))]
    if n=="grinning": blk=[(6,"TTTT"),(7,"TTTT"),(8,"LLL"),(9,"LLL")]
    elif n in FACES["f"]: blk=[(7,"LL"),(8,"LL")]
    else: blk=[(7,"MMM"),(8,"MMM")]
    for r,t in blk:
        for i,c in enumerate(t): g[r][1+i]=c
    return ["".join(l) for l in g]
for n,rows in FACES["m"].items():          # male mouths up 1 px in S
    g=[list(r) for r in rows]
    for r in range(1,11):
        for c in range(22):
            if g[r][c] in "MTL" and r>5:
                ch=g[r][c]; g[r][c]="."
                if g[r-1][c]==".": g[r-1][c]=ch
    FACES["m"][n]=["".join(l) for l in g]
