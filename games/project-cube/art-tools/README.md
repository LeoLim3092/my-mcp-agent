# Character art scripts

The scripts that drew the character sprites, as used on LEO's PC in December 2026. They are working files, kept so that the art can be changed later. Start with `artist_anim/NOTES.md`: it explains the pipeline, and its "Parts" section shows how to add one new item.

| Folder | Content |
| --- | --- |
| top level | Driver that calls the studio MCP tool (`studio.sh`, `studio_call.py`, `server_shim.py`), image viewer, engine tables (`eng2.py`, `orb.py`), sprite check (`anv.py`) |
| `artist`, `artist_body`, `artist_head`, `hg` | First models: body, clothes, hair, headgear |
| `artist_fb` | Faces and bodies, shared helpers (`fb.py`, `pix.py`) |
| `artist_anim` | Rig, poses, effects and animation renders for all classes |
| `parts` | Swappable part sheets |
| `gif` | GIF maker without extra libraries |

Generated scripts (`r_*.py`, `run_*.py`, `cfg_*.py`) and logs are left out; `go.sh` and `pgo.sh` write them again.

## Settings

Personal paths were replaced with environment variables. Set them in Git Bash, and export the WSL ones to WSL with `WSLENV`.

| Variable | Meaning |
| --- | --- |
| `ART_WIN` / `ART_WSL` | This folder as a Git Bash path / as a WSL path |
| `ART_REPO` | Repository root (WSL path) |
| `ART_MAIN` | Checkout that holds `.venv` and `.runtime/blender` (WSL path) |
| `ART_PYTHON`, `ART_BLENDER` | Python with the project installed, and the Blender program (WSL paths) |
| `ART_MAX_FILES` | Optional. Raises the server's limit of 5,000 workspace files for this run only. The finished art workspace holds about 8,900 files. |

The models are in `games/project-cube/assets/source/blender/`. The scripts expect them in the workspace: `part_*.blend` and `base_body.blend` in `assets/generated/faces_bodies/` (the five `parts` remakes in `parts_src/`), and the `anim/` files in `assets/generated/anim_<class>_<sex>/`.
