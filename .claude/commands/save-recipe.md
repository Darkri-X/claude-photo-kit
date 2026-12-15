---
description: Turn an approved pass into a named recipe in styles.md, and optionally a darktable style
argument-hint: <photo> <pass letter> <recipe name>
---

Save a recipe from: $ARGUMENTS

1. Read the photo's `passes.md`. The pass must be marked approved; if it is
   not, ask me first.
2. Take its stack from `get_history` for that image (entries past BASE,
   later entry of a module wins), not from memory.
3. Add it under "Approved recipes" in styles.md in the same format as the
   others: a heading with the name and what kind of photo it is for
   (raw or JPG), then one line per module with only the fields that differ
   from the defaults. Leave exposure and crop as photo-specific.
4. Show me the new section before writing it, and write it only when I say
   yes. Never change or remove an existing approved recipe.
5. If I ask, also save it in darktable with `save_style` under the same
   name, so it can be applied with `apply_style` or from the darktable app.
