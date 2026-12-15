---
description: Edit a photo in passes (before, A, B, C) in its own work folder, and export only the pass I approve
argument-hint: <file in inbox or work> [look] [crop]
---

Edit this photo: $ARGUMENTS

Follow CLAUDE.md and styles.md. Steps:

1. Find the file. If it is in `inbox/`, create `work/<name>/` and move the
   file (and any sidecar) into it. If no file was named, list `inbox/` and ask
   which one. If `work/<name>/passes.md` exists, read it and carry on from the
   next letter instead of starting again.
2. `import_images` the file from its folder. Render it once with no stack at
   width 1024, call `get_history`, and note its length as BASE.
3. Run `image_stats` at width 512. Describe the photo in two or three
   sentences and list the problems you see.
4. If I did not say what I want, suggest the looks from styles.md that suit
   this photo, one line each on why, and ask which, and whether to crop. Wait.
5. Export the before with `history_end: BASE` to
   `work/<name>/<name>_0-before.jpg`.
6. For each pass:
   - build the full stack, checking `module_schema` for any module not yet
     used this session;
   - render with `history_end: BASE` and the stack, run `image_stats`, and
     nudge at most three rounds (each with the full stack);
   - export the preview (long edge 2048, quality 85) to
     `work/<name>_<letter>-<description>.jpg`, and move the previous pass
     from `work/` into `work/<name>/`;
   - add the pass to `work/<name>/passes.md`.
7. Make one review image of the before and the pass(es) with
   `python tools/photo_out.py compare <before> <passes> --labels "before,A,..." --out work/<name>/_review.jpg`
   (one image is easier to judge, and easier on a phone). Show it, one line
   each on what changed and your pick. Wait.
8. Only when I approve a pass: reapply its stack with `history_end: BASE`,
   export full size to `EXPORT_DIR\YYYY-MM-DD\`, and mark it approved in
   `passes.md`. Copy the photo's `.xmp` to `approved-<letter>.xmp.bak` in
   its folder. If I ask, save it as a recipe with `/save-recipe`, and offer
   `/insta-prep` if it is going on Instagram.

For a batch, run steps 1 to 6 for every photo (one pass each), then show them
all together in one review image. Export only the ones I approve. For a set
that should match, use `/match-look` instead.
