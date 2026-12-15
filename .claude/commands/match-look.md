---
description: Apply an approved pass or recipe to other photos so a set matches (series, carousel)
argument-hint: <source photo and pass, or recipe name> <photos to match>
---

Match the look: $ARGUMENTS

Follow CLAUDE.md and styles.md.

1. Get the source stack: from the source photo's `passes.md` (the approved
   pass) or from an approved recipe in styles.md. Say which one you used.
2. For each photo to match, set it up as `/edit-photo` steps 1 to 5 do
   (own folder, import, BASE, before).
3. Apply the same stack with `history_end: BASE`. Keep every colour and
   tone setting identical. Only exposure, crop and levelling may change per
   photo, and only to bring `image_stats` `p50` within about 5 of the
   source photo's. Say which photos needed an exposure change and by how
   much.
4. Export each as a pass preview, record it in `passes.md` with status
   waiting, and note "matched to <source>".
5. Make one review sheet of all of them with
   `python tools/photo_out.py compare ... --out work/<source name>/_match-review.jpg`
   and show it to me. Export full size only the ones I approve.
