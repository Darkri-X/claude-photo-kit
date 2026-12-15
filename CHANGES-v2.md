# Photo kit: your version compared with the new version

Your version (the files you sent on 14 December 2026) is the base. Nothing
of yours was removed: your passes workflow, folder layout, export folder,
taste notes, approved recipes and gotchas are all kept word for word. Four
of your lines were rewritten into longer versions, listed below.

Your two copies of `edit-photo.md` were identical, and so were your two
copies of `darktable-tools.md`, so the new kit has one of each.

## What the new version adds, in one line

Instagram and other share copies (crop, resize, sharpen, sRGB, metadata
removed, compressed), one-image reviews, matching a look across a set,
saving approved passes as recipes, and a status overview.

## File by file

| File | Status | What changed | Why |
|------|--------|--------------|-----|
| `CLAUDE.md` | changed | Share copies go in `insta\`, `web\`, `email\` under the date folder. Copying the approved sidecar to `approved-<letter>.xmp.bak` is now a standing step, not something only some folders have. Workflow step 6 shows one review image. New sections: Sharing and Instagram, Commands. | Share copies must come from the approved export so a crop never lands in the darktable history. The sidecar backup makes every approval restorable. |
| `styles.md` | added to | New sections: Order of work (fix, tone, colour, finish) and Editing with Instagram in mind. Two new example prompts. Your recipes, gotchas and earlier sections are unchanged. | A fixed order makes rejected passes easier to fix one stage at a time. Instagram's 1080 pixel width and recompression change what holds up (local contrast, grain against banding). |
| `README.md` | changed | New step 3 to install Python and Pillow for the share script; steps renumbered; the new commands listed with examples. | The share copies need the script, and the script needs Pillow. |
| `.claude/commands/edit-photo.md` | changed | Step 7 makes one review image of the before and passes. Step 8 backs up the approved sidecar and offers `/save-recipe` and `/insta-prep`. Batches show one review image; matching sets point to `/match-look`. | One image is easier to judge, and much easier on a phone over Remote Control. |
| `.claude/commands/darktable-tools.md` | added to | Also lists darktable styles, your approved recipes, and the limits from Gotchas. | So the list shows what needs the darktable app instead. |
| `.claude/settings.json` | changed | Allows the share script (`python` or `py tools/photo_out.py`) without asking each time. Still allows the darktable tools. | The Instagram and compress commands run it once per photo. Nothing else is allowed. |
| `.claude/commands/insta-prep.md` | new | Instagram copies of approved exports: picks ratio per photo (4:5, 3:4, 1:1, landscape, story), chooses the crop by looking, checks the grid thumbnail and story safe areas, runs the script, checks every result, and shows one review image. Carousel slides are numbered and share one ratio. | Your request: getting photos ready for Instagram. |
| `.claude/commands/compress.md` | new | Web (2048, 1 MB), email (1600, 500 KB), 4K wallpaper or custom size copies. | Your request: compressing images. |
| `.claude/commands/match-look.md` | new | Applies one approved pass or recipe to a set, changing only exposure, crop and levelling, so a series or carousel matches. | Carousels look wrong when slides drift. |
| `.claude/commands/save-recipe.md` | new | Turns an approved pass into a styles.md recipe (after showing you), and optionally a darktable style. Never edits existing recipes. | Your approved recipes so far were written by hand. |
| `.claude/commands/photo-status.md` | new | One line per photo: latest pass, status, exported, Instagram copies. Waiting ones first. | Useful once several photos are in progress. |
| `sharing.md` | new | Instagram sizes and rules with sources, what the script does and why, other presets, folder layout. | Reference for the two sharing commands, like styles.md is for editing. |
| `tools/photo_out.py` | new | Python script: `export` (presets, crop by focus point or box, pad for stories, sRGB conversion, output sharpening scaled to the size change, metadata removal with an option to keep Artist and Copyright, JPEG quality 92 stepping down to a size ceiling), `compare` (side-by-side review image), `presets`. Never overwrites without `--overwrite`. | darktable's export takes no stack, so adding crop and sharpening there would change the approved edit. Doing it after, from the export, keeps the edit clean. |
| `matte-teal-orange-mckinnon.dtstyle` | same | Unchanged. | |

## Your lines that were rewritten

1. CLAUDE.md, "Some folders also hold `approved-<letter>.xmp.bak`..." is now
   "When I approve a pass, copy the photo's sidecar to `approved-<letter>.xmp.bak`..."
2. CLAUDE.md workflow step 6 now says to show the before and new pass as one
   review image.
3. edit-photo.md step 7 now makes the review image before showing.
4. edit-photo.md step 8 and the batch paragraph gained the sidecar backup and
   the pointers to the new commands.

## What was tested

The script was run here on made-up 6000 x 4000 test photos with GPS and
camera data: every preset produced the right size, the right colour profile,
no location data (Artist and Copyright kept only with `--keep-credit`), and
it refused to overwrite. It has not been run on your PC or on your photos
yet, and the new commands have not been run with the darktable server.
