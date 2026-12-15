---
description: Make Instagram-ready copies of approved photos (crop, resize, sharpen, sRGB, strip metadata, compress)
argument-hint: [photos or date folder] [feed 4:5 | 3:4 | 1:1 | landscape | story | carousel]
---

Prepare these for Instagram: $ARGUMENTS

Follow CLAUDE.md and sharing.md. Steps:

1. Find the photos. Use only approved full-size exports in
   `EXPORT_DIR\YYYY-MM-DD\` (today's folder if none was named). If a photo
   has no approved export yet, say so and leave it out; do not prepare a
   pass preview.
2. Ask, if I did not say: a single post, a carousel, or a story, and for a
   feed post which ratio. Suggest one per photo with a one-line reason
   (4:5 is the default for portrait, 3:4 when the photo is already tall,
   landscape only when cropping would cut the bike). A carousel uses one
   ratio for every slide. Wait for my answer.
3. Look at each photo and choose the crop: say what stays in and what goes,
   and the `--focus` (or `--box`) you will use. Keep the bike inside the
   centre 3:4 for the grid, and for stories keep it out of the top 250 and
   bottom 340 pixels. If a crop would cut the bike, offer `--fit pad`.
4. Run the script, one call per photo (or one per folder when the focus is
   the same), writing to `EXPORT_DIR\YYYY-MM-DD\insta\`:
   `python tools/photo_out.py export <file> --preset <preset> --focus x,y --out <insta folder> --grid-preview`
5. Read the JSON lines back. Check the size, that colour says sRGB, that
   metadata says removed, and the KB. Open each result (and its grid
   preview for feed posts) and look at it: crop, edges of chrome for halos,
   banding in the sky.
6. Make one review sheet with
   `python tools/photo_out.py compare <the insta files> --out <insta folder>\_review.jpg`
   and show it to me with one line per photo: ratio, crop, KB.
7. If I want a change, rerun that photo with `--overwrite`.

For a carousel, number the files in posting order by adding
`--suffix 01-ig-4x5`, `02-ig-4x5` and so on.
