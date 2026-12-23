# UI review: first playable build (2026-12-23)

Verdict: APPROVED WITH FIXES

Checked: `da70945` (PR 2). Game tests: 9 passed, 0 failed. UI audit: 8 screens at
4 window sizes, 4 errors and 2 warnings, the same at every size. No text is clipped
or off screen, even with a 16-letter name.

| # | Severity | Screen | Rule | Finding | Fix |
| --- | --- | --- | --- | --- | --- |
| 1 | Major | Settings from the title screen | Overlays: keep focus inside | With a keyboard or gamepad, focus can move from Settings to the Start Game, Continue, Settings and Exit buttons behind it. Pressing confirm there could start or quit the game. | In `main_menu.gd` `_on_settings()`, hide the menu that is showing while the overlay is open, and show it again on close. |
| 2 | Major | HUD | Bars: show the numbers | Health and energy have no numbers or labels, so only colour and order tell them apart. | In `hud.gd`, add "HP 140 / 140" and "EN 40 / 40" labels to the bars. |
| 3 | Major | Settings | States: focus is not "selected" | A switched-on row has the same 2 px orange border as a focused button. In the screenshot, V-Sync, Show player names and Back all look focused. | In `ui_theme.gd`, give `CheckButton` its own `pressed` style box with a 1 px `LINE` border. |
| 4 | Minor | Title screen with a save | Input: focus the most likely action | Start Game is focused even when Continue is available. | In `main_menu.gd`, focus Continue when a save exists. |
| 5 | Minor | HUD | Screens: hints bottom centre | The control hint sits 38 px left of centre. Its box is measured with the 16 px font before the 14 px style applies. | In `hud.gd`, set `horizontal_alignment` to centre on the hint. |
| 6 | Minor | Pause menu | Toasts: above any overlay | "Game saved." is drawn under the 55% dim layer, so it looks faded just when it matters. | In `hud.gd` `open_pause()`, move the toast above `_pause`. |
| 7 | Minor | Character creator | Size: at least 32 x 32 px | The left and right arrows beside each part are 29 px wide. | Set `custom_minimum_size.x = 32` on both. |
| 8 | Minor | HUD, creator | Colour: use tokens | Three colours are typed by hand: the two bars and the name error. | Add `HP`, `EN` and `DANGER` to `UITheme`. |

**What works:** one clear look across all screens, readable text contrast on every
panel, a sensible first focus on nearly every screen, and layouts that hold from 4:3
to ultrawide.

**Not checked:** a physical gamepad, sound, the co-op HUD (not built yet), and the
open dropdown lists in the creator.
