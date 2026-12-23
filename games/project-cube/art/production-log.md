# Art production log

Run: scope=style_test then scope=catalog_test, budget_tokens=1,500,000 (test run on LEO's PC, WSL Ubuntu-26.04, Blender 4.5.3 LTS).
Tokens: subagent totals from the Agent results; producer tokens are estimates.

| Time (UTC) | Stage | Round | Agent | Result | Tokens (this step) | Tokens (run total) |
| --- | --- | --- | --- | --- | --- | --- |
| 2026-12-10 09:45 | preflight | - | producer | PASS: MCP server lists 13 tools incl. run_blender_script; smoke_test.png 128x128, exit 0, no timeout, exported; assets/generated readable; spec + both agents present. Note: docs/blender-mcp-limitations.md missing. | ~60,000 (est.) | ~60,000 |
| 2026-12-10 09:53 | style_test | 1 | 2d-artist | Delivered test_warrior_m_v1.png + studio/base_body/outfit/weapon/palette; 7 Blender calls, 0 failures. Smoke check: files exist, last call exit 0. | 109,178 | ~200,000 |
| 2026-12-10 09:58 | style_test | 1 | art-director | APPROVED WITH FIXES: 0 Blockers, 2 Majors (part files carry stale camera 1.634/0.031 + duplicate body; weapon hand swaps when mirrored), 3 Minors. Review: games/project-cube/art/reviews/2026-12-10-style_test.md | 105,635 | ~335,000 |
| 2026-12-10 09:58 | style_test | 1 | producer | Decision: NEEDS_LEO. 80% rule met on items (8/10, 0 Blockers) but the measurable foot-row rule fails as written (rows 119-124 vs 116±1) because the spec conflicts with the 40 deg camera; director and artist both call it a spec gap, so no revision loop. Style test awaits LEO sign-off. Majors 1-2 carried as follow-ups (Major 1 worked around in catalog test). | ~5,000 | ~340,000 |
| 2026-12-10 10:12 | catalog_body | 1 | 2d-artist | 22 part files + 25 layers/sex, 19 Blender calls (4 own script errors, 0 timeouts). BLOCKER found: base_body.blend male/female shape keys are no-ops (producer verified: max delta 0.0), so f layers sit on the neutral body. Style-test review missed it. | 154,344 | ~500,000 |
| 2026-12-10 10:12 | catalog_body | 2 | producer | Revise: fix female key into base_body_v2.blend (keep male unchanged), re-render f set. | ~5,000 | ~505,000 |
| 2026-12-10 10:15 | catalog_body | 2 | 2d-artist | female key fixed in base_body_v2.blend (delta 0.0252, male unchanged), part_outfit_warrior_v2.blend with female key, all 25 f layers re-rendered; 3 calls, 0 failures. (Tokens: cumulative agent total 163,090 incl. round 1.) | 8,746 | ~515,000 |
| 2026-12-10 10:15 | catalog_head | 1 | 2d-artist | 36 part files (10 face, 20 hair w/ female+under_hat keys, 3 hat, 3 earrings), 62 layers; 23 calls (3 own script errors, 0 timeouts). | 173,105 | ~690,000 |
| 2026-12-10 10:15 | catalog_assemble | 1 | producer | catalog_m.png / catalog_f.png (1024x1008, 56 cells each: body 1, outfit 3, weapon 3, top/bottom/gloves/feet/belt/necklace 3 each, face 5, hair 20, hat 3, earrings 3). 1 call, exit 0. | ~30,000 | ~720,000 |
| 2026-12-10 10:24 | catalog_test | 1 | art-director | APPROVED WITH FIXES: 0 Blockers, 7 Majors, 9 Minors; 9/12 checklist items (75%), fails: palette/24-colour limit, height on 3/20 stacks, foot row. Review: games/project-cube/art/reviews/2026-12-10-catalog_test.md | 152,964 | ~900,000 |
| 2026-12-10 10:24 | catalog_test | 1 | producer | Decision: NEEDS_LEO, not a revision. Failing items rest on spec decisions only LEO can make (frozen palette lacks navy/olive/sand + 2nd skin set; 24-colour cap vs free mixing; foot-row wording; hair under helmets). Copied test_warrior_m_v1.png, catalog_m.png, catalog_f.png to games/project-cube/art/test-output/. Subagents 703,972 tokens; run total ~900,000 of 1,500,000 (60%). | ~10,000 | ~900,000 |

ORCHESTRATION_STATUS: NEEDS_LEO

## 2026-12-17: LEO's decisions and layer fixes

- LEO approved the test images ("the testing images look good"). Full production has not been started.
- Decisions: 32-color palette kept, feet anchored at the pivot, 12 colors per part, headgear drawn over hair, weapon on the back except when attacking.
- Test art in assets/generated/headgear_test/: warrior_helmet and ranger_hood split into hat items, high_ponytail under_hat key re-routed to the nape, greatsword back-carry pose, female Ranger with normal hair. Checked by the producer on the check_* sheets; not yet audited by the art director.

## 2026-12-17: faces and bodies (LEO: "Fix faces and bodies first")

Output: assets/generated/faces_bodies/. Budget 400,000 tokens. No animation started.

| Round | Agent | Result | Tokens |
| --- | --- | --- | --- |
| 1 | 2d-artist | 10 new faces, new base body with working male/female keys, 52 parts refitted | 227,139 |
| 1 | art-director | APPROVED WITH FIXES: 0 Blockers, 3 Majors, 6 Minors (reviews/2026-12-17-faces_bodies.md) | 99,046 |
| 2 | 2d-artist | Majors 1-3 and Minor 4 fixed | 24,271 |
| 2 | producer | Checked by the producer, not re-audited: 367 sprites pass alpha, palette, 12-color and edge rules; keys male 0.0783, female 0.043; sheets viewed | ~50,000 (est.) |

For the renderer: set face key profile_sw = 1 in SW and profile = 1 in W. Head anchors in S: male (64, 42.55), female (64, 47.55).
Open: pointed male chin/neck seen from W; male Warrior, male Mage and male mohawk are at the 104 px height limit; review Minors 5 to 9.

## 2026-12-17: male Warrior animations (LEO: "Approve, fix chin, then animate")

Output: assets/generated/anim_warrior_m/ (125 stacked frames). Budget 700,000 tokens, 3 rounds. Run in session, not through art_supervisor.py.

| Round | Agent | Result |
| --- | --- | --- |
| 1 | 2d-artist | Rounded male jaw, 6 actions in 5 directions |
| 1 | art-director | APPROVED WITH FIXES: 7 Majors, 4 Minors |
| 2 | 2d-artist | Pulse, flash, per-frame draw order, trail, follow-through, walk, dead |
| 3 | 2d-artist | dead_s laid diagonally |
| 3 | art-director | APPROVED WITH FIXES: 1 Major left (skill_w_01 to 03, sword over helmet) |
| 3 | producer | That Major fixed by drawing the sword first in those 3 frames; not re-audited |

Tokens: 2d-artist 237,056, art-director 147,501, producer about 70,000 (estimate). Total about 455,000.
Timing: render 0.08 s mean, 0.16 s max; pixel pass 0.015 s mean; full rebuild 94 s.
Open: attack_n_04 sword small; trail ends in a straight cut in attack_n_02 and attack_nw_02; idle_00 glow turns fully red; some frames 1 px from the cell edge; outfit_joints mesh lives only in anim_warrior_m.blend; hat hair masks not made; walk moves about 35 px per loop, so the game speed must match.

## 2026-12-18: female Warrior animations (LEO: "Approve, do female Warrior")

Output: assets/generated/anim_warrior_f/ (125 stacked frames, male poses on the female body; face bright, ponytail_high under the helmet). Limit 450,000 tokens (LEO's card), 3 rounds.

| Round | Agent | Result |
| --- | --- | --- |
| 1 | 2d-artist | Female set; idle glow centre kept orange for both sexes |
| 1 | art-director | APPROVED WITH FIXES: 2 Majors (red ponytail reads as armour; side views read male), 2 Minors |
| 2 | 2d-artist | Blonde ponytail tilted back; sword drawn first in skill_sw/w for both sexes; dead suit reduced |
| 2 | art-director | APPROVED WITH FIXES: 1 Major (ponytail reads as horn in SW, tusk in W), 1 Minor (frame 00 sword hidden) |
| 3 | 2d-artist | Ponytail hangs back and 25 degrees down with a tie and strand line; frame 00 sword drawn last |
| 3 | producer | 445 female and 470 male sprites pass alpha, palette, 12-colour and edge checks; walk strip viewed; not re-audited |

Tokens: 2d-artist about 53,000, art-director about 39,000, producer about 35,000 (estimate). Total about 127,000.
Timing: render 0.077 s mean, pixel pass 0.015 s, full female rebuild 87 s.
Open: ponytail is rigid (no swing); in SW the back sword covers most of it; stray anim_warrior_f/anim_warrior_m.blend (misnamed female build, not deleted).

## 2026-12-18: Mage animations, male and female (LEO: "Approve, start Mage")

Output: assets/generated/anim_mage_m/ and anim_mage_f/ (125 stacked frames each). New attack (bolt cast) and skill (psionic) poses; other poses reused.
Round 1 review: APPROVED WITH FIXES, 3 Majors (weak cast in S/W/N, orb popping in walk_nw, partial hurt flash), 4 Minors. Round 2 fixed the Majors; checked by the producer, not re-audited. 1,080 sprites pass alpha, palette, 12-colour and edge checks.
Open: the N bolt flies mostly sideways; her ponytail covers part of her face in S; orb partly hidden in her hurt_n_00.
The art driver (not the repo) now allows 40,000 workspace files, because the default limit of 5,000 was reached.

## Token correction (2026-12-18)

Earlier token figures in this log were too low: the agent counter they used is not a running total. Measured from the session logs (new input + output, cache reads excluded):

| Job | Measured | Logged before | Budget |
| --- | --- | --- | --- |
| Faces and bodies | 457,000 | about 400,000 | 400,000 |
| Male Warrior | 701,000 | 455,000 | 700,000 |
| Female Warrior | 777,000 | 127,000 | 450,000 |
| Mage, both sexes | 1,201,000 | - | 700,000 |

From the Ranger on: fresh agents that start from the pipeline notes, and usage measured from the logs after each round.

## 2026-12-18: Ranger animations, male and female

Output: assets/generated/anim_ranger_m/ and anim_ranger_f/ (125 stacked frames each). Round 1 review: APPROVED WITH FIXES, 1 Major (back rifle hidden in W), 6 Minors. Round 2 fixed the Major and the cheap Minors; checked by the producer, not re-audited. 890 sprites pass alpha, palette, 12-colour and edge checks.
Tokens, measured from the logs: 465,000 of the 700,000 hard limit (artist 327,000, art director 85,000, producer 53,000).
Open: the hand rifle is shorter than the back rifle so that it fits the cell; short tracer in W.

## 2026-12-18: customization parts and game export

Output: assets/generated/parts/ (464 sheets, 30 hair masks), exported to games/project-cube/assets/sprites/characters/ with games/project-cube/art/export/manifest.json.
Per class and sex: 18 clothing and accessory items, 5 faces, 20 hairstyles (normal and under-hat), 5 hats with masks, 3 earrings, body, outfit, weapon, and the Mage's orb.
Round 1 review: APPROVED WITH FIXES, 7 Majors, 6 Minors. Round 2 fixed the Majors and 2 Minors (weapon_ranger colors, space_buns edge); checked by the producer on the contact sheets, not re-audited.
Export check: 36 frames (6 per set) rebuilt from the manifest alone. Largest difference from the approved frames: 10 px, except the female Warrior, whose ponytail was remodeled afterwards (up to 500 px; with the old hair sheet, 34 px).
Tokens, measured from the logs: about 760,000 of the 2,000,000 hard limit.
The launcher's workspace file limit is back at 5,000. The workspace holds more files than that, so further Blender runs need the limit raised again or old raw files archived first.
Open: the female Warrior's GIFs and sheet still show the old ponytail; review Minors 9, 10, 12 and 13.
