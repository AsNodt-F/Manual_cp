import sys; sys.path.insert(0, sys.argv[1]+'/pylib')
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
D=sys.argv[1]+'/fonts/'
for n,w in (('Regular',400),('Bold',700)):
    f=TTFont(D+'NotoSansThai-VF.ttf'); f=instancer.instantiateVariableFont(f,{'wght':w,'wdth':100},updateFontNames=False)
    if n=='Bold':
        for r in f['name'].names:
            v={1:'Noto Sans Thai',2:'Bold',3:'NotoSansThai-Bold',4:'Noto Sans Thai Bold',6:'NotoSansThai-Bold'}.get(r.nameID)
            if v: r.string=v
        o=f['OS/2']; o.usWeightClass=700; o.fsSelection=(o.fsSelection|0x20)&~0x40; f['head'].macStyle|=1
    f.save(D+f'GF-NotoSansThai-{n}.ttf'); print(n,'ok')
