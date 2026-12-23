for sex,fs in FACES.items():
    for it,rows in fs.items(): o=make_face("face_"+it,(rows,SW[it],wmap(it))); wr(o,f"part_face_{it}.blend")
meta(faces="ok")
