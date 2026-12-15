# Photo editing folder

This folder is where I edit photos with Claude Code and darktable's MCP
server (the `darktable` server, tools named `mcp__darktable__*`). The server
works in the background: it does not drive the darktable window, and
darktable does not need to be open.

## Folders

- `inbox/` : I drop COPIES of photos here. Never work on my originals.
- `work/<name>/` : one folder per photo, with the original, the before, the
  earlier passes and the notes.
- `work/` itself : only the **latest pass** of each photo, so I can open one
  and arrow through everything that has been worked on. When you make a new
  pass, move the previous one down into its folder. Move it, do not copy it.
  If I approve an earlier pass, that one goes up top instead.
- Export folder: `EXPORT_DIR` is set in `CLAUDE.local.md`, which is per PC
  and not in git (`setup.ps1` writes it). If it is missing, ask me for the
  folder before exporting anything.
  **Only approved edits go here**, in a subfolder named by date, `YYYY-MM-DD`.
  Share copies made from them go in subfolders of that date folder: `insta\`,
  `web\`, `email\` (see `sharing.md`).

```
work/IMG_1075_B-natural.jpg  the latest pass, up top
work/IMG_1075/
  IMG_1075.cr3, .xmp       the photo, moved from inbox BEFORE importing
  IMG_1075_0-before.jpg    made once, never re-made
  IMG_1075_A-dawn.jpg      earlier pass: letter, then a short description
  passes.md                what each pass did, and which one I approved
```

Create the folder first, move the file (and any sidecar) into it, then import
it from there. Moving a file after importing breaks darktable's library path.
When I approve a pass, copy the photo's sidecar to `approved-<letter>.xmp.bak`
in its folder, an exact copy of the approved edit, so it can be restored.

## Workflow

1. **Look first.** Render the photo, describe subject, light and problems in
   two or three sentences, and run `image_stats`.
2. **Ask me** what I want if I have not said. If I have already described each
   photo in a batch, do not stop to ask: make one pass each.
3. **Make the before**, once: `history_end: BASE`, saved in the photo's folder.
4. **Make a pass** (A, B, C, ...) as a preview in `work/`: JPEG, long edge
   2048, quality 85. Move the previous pass into the photo's folder. Never
   overwrite an earlier pass.
5. **Record it** in `passes.md` (see below).
6. **Show me** the before and the new pass together as one review image
   (`tools/photo_out.py compare`), and wait.
7. **Export only when I approve that pass.** Reapply its full stack from
   `passes.md` with `history_end: BASE`, then export to
   `EXPORT_DIR\YYYY-MM-DD\<name>_<letter>-<description>.jpg` (quality 92, long
   edge 3840, `high_quality: true`) and mark it approved in `passes.md`.

"Looks good" about some photos approves only those photos.

### passes.md

Start with `BASE: <number>`. For each pass: the letter and description, one
line on why, the full stack as JSON, the key `image_stats` numbers, and the
status (waiting, rejected with my reason, or approved). Take the stack from
`get_history` (the entries past BASE, later entry of a module wins), so it
records what was really applied.

## Sharing and Instagram

- Share copies are made with `tools/photo_out.py` from the approved
  full-size export, never from a pass preview and never by adding a crop or
  sharpening to the darktable history.
- Instagram: 1080 wide; 4:5 by default for feed, 3:4 for tall photos, 9:16
  for stories; keep the bike in the centre 3:4 for the profile grid. Full
  details, presets and sources are in `sharing.md`.
- Every share copy is sRGB with metadata removed (GPS included). Keep
  Artist and Copyright only when I ask (`--keep-credit`).
- Look at every share copy before telling me it is ready.

## Commands

- `/edit-photo` : passes, review, approve, export.
- `/match-look` : one approved look across a set (series, carousel).
- `/save-recipe` : approved pass into styles.md (and a darktable style).
- `/insta-prep` : Instagram copies of approved exports.
- `/compress` : web, email, wallpaper or custom copies.
- `/photo-status` : what is waiting, approved, exported, shared.
- `/darktable-tools` : what the server can do.

## My taste

- Natural colour. No pink, magenta or heavy orange unless I ask for it.
- Keep deep, clean shadows. Do not lift them until the photo looks flat, and
  do not push small coloured things until they shout.
- Depth over flatness, but it must not look fake.
- Crop only when I ask. When a portrait needs a wallpaper crop, use 9:16.
- When I reject a look, research how that kind of photo is usually edited
  before trying again.

## Rules for the darktable tools

- Before using a module for the first time in a session, call
  `module_schema` for it and use the field names it returns. `styles.md`
  lists the usual ones, but the nightly build is the authority.
- A `render` or `image_stats` on an **imgid with a `stack` writes to that
  image's history**, with no undo. A `path` that is not in the library is a
  scratch preview: nothing is kept.
- After importing, render once with no stack, then call `get_history` and
  remember its length as BASE (usually 11 for Canon raw, 4 for JPG).
- **Every stack goes with `history_end: BASE` and is complete.** Partial
  nudges pile onto the last pass and cannot be reproduced.
- Check which tone mapper BASE uses (sigmoid, agx or filmicrgb). The recipes
  are written for sigmoid; JPG bases have none.
- `export_images` takes no stack. Write the edit first, then export. It skips
  files that already exist.
- Never call `reset_history` or rewrite an image I already approved without
  asking me first.
- Ratings and colour labels are fine to set when I ask.
- Read the "Gotchas" section of `styles.md` before vignettes, noise reduction
  or levelling.

## Listing what the server can do

When I ask what you can do, call `list_modules` and the tool list, then
summarise in plain words: the tools grouped as look, measure, edit, library
and export, and the modules worth knowing for my kind of photos. Use each
module's `doc_url` when I ask what a module does.

## Style

Keep replies short. Show me renders rather than describing them. When you
give more than one version, say in one line each what is different and which
you would pick.

@CLAUDE.local.md
