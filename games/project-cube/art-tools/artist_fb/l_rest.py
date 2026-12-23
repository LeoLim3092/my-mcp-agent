import re
used={x[:-3] if x.endswith("_uh") else x for s in "mf" for x in need(s)}
REST=[os.path.basename(f)[5:-6] for f in sorted(glob.glob(FB+"part_*.blend"))]; REST=[r for r in REST if r not in used and not r.startswith("face")]
SEXES="mf"; DSEL=["s","sw"]; GOBODY=[]; LIST=[(r,0) for r in REST]
