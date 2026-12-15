---
description: Make smaller share copies (web, email, wallpaper or custom) of approved photos
argument-hint: <photos or folder> [web | email | wallpaper-16x9 | long edge in px] [max KB]
---

Make share copies of: $ARGUMENTS

Follow sharing.md.

1. Use approved full-size exports only (from `EXPORT_DIR`), unless I name
   other files.
2. Pick the preset from what I said: `web` (long edge 2048, 1 MB),
   `email` (1600, 500 KB), `wallpaper-16x9` (3840 x 2160), or `custom` with
   `--long-edge` and `--max-kb` for anything else. Ask only if it is unclear.
3. Write next to the source, in a subfolder named after the preset:
   `python tools/photo_out.py export <files or folder> --preset <preset> --out <date folder>\<preset>`
   For wallpaper, look at each photo and set `--focus` so the crop keeps
   the subject.
4. Read the JSON back and give me one line per file: size, KB, quality.
   Mention any file that hit the quality floor of 80, because that one is
   too detailed for the size limit and may show blocks.
