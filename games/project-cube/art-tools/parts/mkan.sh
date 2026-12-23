# an_<class>_<sex>.py: draw order + head offsets, from the exported JSON of the approved sets
J=${ART_REPO}/games/project-cube/art/test-output
for c in warrior mage ranger; do for s in m f; do { echo -n 'AJ=json.loads("""'; tr -d '\r\n ' < $J/anim_${c}_$s.json; echo '""")'; } > an_${c}_$s.py; done; done
