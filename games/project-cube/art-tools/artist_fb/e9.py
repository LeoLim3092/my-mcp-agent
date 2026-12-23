s=open('sidemaps.py').read()
i=s.index('"scarred":f('); j=s.index('"grinning":f(')
s=s[:i]+'''"scarred":f(".......SS",".BB....SSSBBB",".BB.....SSSBB",".KK......SS",".KK....KKSSS",".KK....KK.SSS","...........SS","...MMMMM...SS","...MMMMM"),
'''+s[j:]
open('sidemaps.py','w').write(s)
s=open('pix.py').read()
s=s.replace('|{9,30,31})]','|({9,31} if base=="outfit_mage" else {9,30,31}))]'); open('pix.py','w').write(s)
