---
name: godot-ui-design
description: Build and check game UI in Godot 4. Covers a shared theme, layout containers, focus and gamepad support, overlays, HUD rules, and an automatic audit that screenshots every screen at several window sizes. Use when creating, changing or reviewing a menu, HUD or any other on-screen interface in a Godot game.
---

# Godot UI design

This skill is the method, and it works for any Godot 4 game. The look, sizes,
helpers and screens of one game come from its record and its UI style guide:

```bash
python3 scripts/game_meta.py show CODE --type decision --type ui --type code
```

"The `ui` folder" and "the `code` folder" below are the paths that the record gives
for those names. Set `GODOT` to the Godot version the record asks for if it is not on
your PATH.

## Before you build

Find these in the style guide and the code, and use them instead of new ones:

- the shared `Theme`, its colour tokens and any helper functions;
- the base size and stretch settings in `project.godot`. With aspect `expand`, the
  view gets taller or wider than the base size, so anchor to edges and never assume
  the base width;
- panels that several screens share. Change those once.

If the game has no theme yet, make one first: colour tokens, one `Theme` resource or
script, and type variations for title, heading, body and hint text.

## Building a screen

```gdscript
extends Control

func _ready() -> void:
	theme = SHARED_THEME  # the game's own theme
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var margin := MarginContainer.new()
	margin.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(margin)
	# ...containers inside, then:
	first_button.grab_focus.call_deferred()
```

- **Lay out with containers** (`VBoxContainer`, `HBoxContainer`, `GridContainer`,
  `MarginContainer`, `PanelContainer`). Use fixed positions only for HUD parts
  anchored to a corner.
- **Add a label to the tree before you anchor it,** or put it in a container. Until
  then it is measured with the default 16 px font, so a 14 px label keeps a box that
  is too wide and its text sits off centre. Centred text also needs
  `horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER`.
- **Handle long text on purpose.** Wrap it (`autowrap_mode`) or trim it
  (`text_overrun_behavior`), and give the control a width.
- **Style through type variations** (`theme_type_variation`). If you need a second
  override of the same kind, add a variation to the theme.
- **Pixel art in UI** uses whole-number scales (1x, 2x, 3x) and nearest filtering.
- **Give a control a `name`** if a test or another script must find it.

## Focus and input

- Focus one sensible control when a screen opens, and give focus back to the button
  that opened an overlay when it closes.
- **A dim layer blocks the mouse, not the keyboard or gamepad.** While an overlay is
  open, focus must not reach the screen behind it. Hide that screen's menu, or set
  its controls to `focus_mode = FOCUS_NONE` and restore them on close.
- `ui_cancel` goes back one level everywhere. Mark handled events with
  `set_input_as_handled()`, so one press does not close two layers.
- HUD controls that only show information use `MOUSE_FILTER_IGNORE`, or they swallow
  clicks meant for the world.
- UI that must work while the game is paused needs `PROCESS_MODE_ALWAYS`.
- In online play the world keeps running behind a menu. Pause the tree only when the
  game says it may.

## HUD

- Update from signals when the game offers them. If it does not, compare with the
  last value before you rebuild anything in `_process`.
- Draw order matters: a toast added before an overlay is dimmed by it.
- Text over the world needs a panel or an outline behind it. The floor can be any
  colour.

## Checking your work

Run the game's tests as its README says, then the audit:

```bash
"${GODOT:-godot}" --headless --path <code folder> --import       # first run only
.claude/skills/godot-ui-design/scripts/run_ui_audit.sh <code folder> <ui folder>
```

The audit needs bash, so on Windows run it in WSL. With no display it uses
`xvfb-run`. By default it runs at 1280x720, 1920x1080, 1024x768 and 2560x1080 side by
side. Set `UI_SIZES` if the style guide lists others. Screenshots land in the folder
it prints at the end.

The screens to check are in `ui_audit_screens.gd` in the `ui` folder. **When you add a
screen, add it there,** or it will not be checked. If the file is missing, write it.
The top of `scripts/ui_audit.gd` shows the format. In that file:
- open each screen with the longest legal text, then call `audit.shot(name, node)`;
- for an overlay, pass the overlay node, not the whole scene;
- point the game at a separate save folder, so the player's save is safe;
- set `audit.background`, and `min_font`, `min_target` or `min_contrast` if the style
  guide asks for other limits.

| Finding | Meaning |
| --- | --- |
| `offscreen` | A control is partly outside the view |
| `clipped_text` | The text is wider than its control |
| `small_font` | Text under the minimum size (default 14 px) |
| `low_contrast` | Text under the minimum contrast (default 4.5:1) against its panel (disabled text is exempt) |
| `no_initial_focus` | A keyboard or gamepad player has nowhere to start |
| `focus_behind`, `focus_escapes` | Focus is on, or can reach, the screen behind an overlay |
| `focus_unreachable` | A control that only the mouse can use |
| `small_target` (WARN) | A button under the minimum size (default 32 x 32 px) |

**Limits.** Contrast is measured against flat panels, not artwork or the game world,
so check HUD text over the world by eye. The audit does not detect overlapping
controls or measure text inside a text field.

Then open the screenshots and check what a script cannot:
- Squint at it. Is the first thing you notice the most important thing?
- Can you tell the focused, selected and disabled controls apart?
- Do left edges line up, and is the spacing from the scale in the style guide?
- Would a new player understand each label with no explanation?

Look for UI colours that skipped the theme:

```bash
grep -rnE 'Color\("#|Color8\(|Color\([0-9]' <code folder> --include=*.gd
```

## Review format

```
# UI review: <scope> (<date>)
Verdict: APPROVED | APPROVED WITH FIXES | REJECTED
Checked: <commit>, <tests passed/failed>, <audit errors/warnings per size>

| # | Severity | Screen | Rule | Finding | Fix |
```

- **Blocker:** the player gets stuck, loses data, or cannot read something they need.
- **Major:** breaks a style guide rule, or one input method works badly.
- **Minor:** polish.

Any Blocker means REJECTED. Majors with no Blocker mean APPROVED WITH FIXES. Give
one concrete fix per finding, naming the file and the value. Label a finding with no
style guide rule behind it as a suggestion.
