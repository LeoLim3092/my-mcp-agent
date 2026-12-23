# UI style guide

The rules for every menu, HUD part and dialog in the game. It starts from the look
already built in `game/scripts/ui/ui_theme.gd`. If this guide and the code disagree,
fix one of them in the same change.

**Direction:** a quiet sci-fi terminal. Dark flat panels, thin lines, one orange
accent. The pixel-art characters are the brightest things on screen, and the UI
frames them.

## Colour

Use the token, never the hex value.

| Token | Hex | Use |
| --- | --- | --- |
| `BG` | `#0d1018` | Behind everything |
| `PANEL` | `#151a26` | Panels and cards |
| `PANEL_LIGHT` | `#1f2636` | Buttons and inputs |
| `LINE` | `#30384a` | Borders and dividers. Too dark for text or icons. |
| `ACCENT` | `#ff7a00` | Headings, focus, the current choice |
| `TEXT` | `#e6e9ef` | Body text |
| `MUTED` | `#8a93a6` | Hints and secondary text |

These colours are in use but still typed by hand. The next change that touches them
should turn them into tokens:

| Proposed token | Hex | Use |
| --- | --- | --- |
| `HP` | `#e5484d` | Health bar fill. Bars only: too dark for text on buttons. |
| `EN` | `#22d3ee` | Energy bar fill |
| `DANGER` | `#ff6b6b` | Error text and destructive actions |

- UI icons and pixel-art frames use the 32-colour master palette from
  `docs/art/sci-fi-character-sprites.md`. The panel tokens above are for flat
  surfaces and text.
- Class colours are orange (Warrior), cyan (Mage) and lime (Ranger). Orange is also
  the UI accent, so always show a class with its name or icon too.
- Text contrast is at least 4.5:1. Disabled text is exempt.

## Type

| Style | Size | Use |
| --- | --- | --- |
| `Title` | 44 | Game title. Screen titles use 30. |
| `Heading` | 22 | Section heading, in the accent colour |
| `BigButton` | 20 | Menu buttons |
| Body | 16 | Everything else |
| `Muted` | 14 | Hints. Nothing is smaller than this. |

Use sentence case for text, and title case for menu buttons ("Start Game"). Buttons
start with a verb where one fits. Say what went wrong and what to do about it, not
only "Error".

## Spacing and size

- Spacing steps are 4, 8, 12, 16, 24, 32 and 64 px.
- Screen margin is 64 px on the title screen, 20 px on full screens, and 16 px for
  the HUD.
- Buttons are at least 32 x 32 px. Menu buttons are 44 px tall.
- Corner radius is 3 on controls and 6 on panels. Borders are 1 px, or 2 px for
  focus.

## States

Every control must look different in each state, and focus must never be mistaken for
"selected".

| State | Look |
| --- | --- |
| Normal | `PANEL_LIGHT` fill, 1 px `LINE` border |
| Hover | Lighter fill, 1 px accent border |
| Focus | 2 px accent border, fill unchanged |
| Selected or on | Dark orange fill, accent text, plus a tick, switch or position that shows it without colour |
| Disabled | Faded, with a tooltip or a line of text that says why |

## Screens

- **HUD.** Player card top left, mode and FPS top right, control hints bottom centre.
  Keep the left edge below the player card free for 5 co-op party frames. Keep the
  middle of the view clear.
- **Bars.** Show the numbers with the bar ("HP 90 / 140"). Energy sits under health.
- **Overlays.** Dim the screen behind by 55%, centre one panel, and keep focus inside
  it. Do not stack a third layer.
- **Destructive actions** (delete a character, overwrite a save) ask once, name what
  will be lost, and focus the safe choice first.
- **Toasts** appear top centre for about 2 seconds, above any overlay. Never use one
  for something the player must act on.

## Input

- Every action works with a mouse, with a keyboard alone, and with a gamepad alone.
- Opening a screen focuses its most likely action. On the title screen that is
  Continue when a save exists, and Start Game otherwise.
- Cancel always goes back one level. Closing an overlay returns focus to the button
  that opened it.

## Motion

- Fades and slides take 0.1 to 0.2 seconds. Input is never blocked while they play.
- Nothing flashes more than 3 times a second.

## Window sizes

Check every screen at 1280x720, 1920x1080, 1024x768 (4:3) and 2560x1080 (ultrawide),
with the longest legal name (16 characters).

## Acceptance checklist

- [ ] The UI audit reports 0 errors on this screen at all four sizes.
- [ ] The game tests pass.
- [ ] The whole screen works with a keyboard alone and a gamepad alone.
- [ ] Focus starts in the right place, stays inside overlays, and returns on close.
- [ ] Focused, selected, disabled and normal controls are easy to tell apart.
- [ ] No information is carried by colour alone.
- [ ] Empty, full and error states and the longest text have been looked at.
- [ ] All colours and sizes come from `UITheme`.
- [ ] The screen is in the audit script.
- [ ] LEO has seen a screenshot of any new look.
