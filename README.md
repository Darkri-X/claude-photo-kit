# Claude photo kit: set up once

This kit turns a folder on your PC into a photo-editing desk: you talk to
Claude Code in the folder, it looks at the photo through darktable's MCP
server, makes a before and numbered passes in that photo's own folder under
`work`, and exports only the pass you approve.

## 1. Set up a PC

You need, before this: the darktable nightly (5.7, installs as
darktable-dev), Claude Code signed in, and Python from python.org.

Put the kit in a folder (for example `D:\PhotoDesk`, by `git clone` or by
copying it, including the hidden `.claude` folder), then in PowerShell:

```powershell
cd D:\PhotoDesk
powershell -ExecutionPolicy Bypass -File .\setup.ps1
```

`-ExecutionPolicy Bypass` applies to this one run only. The script checks
darktable's MCP program, registers it with Claude Code, asks before
installing Pillow, asks for this PC's export folder (saved in
`CLAUDE.local.md`), and ends with a summary of anything left to do. Running
it again is safe: it skips what is already done.

Options: `-ExportDir "Z:\Photos\Edits"` to skip the question, `-Yes` to say
yes to every question, `-DarktableMcp <path>` if darktable is installed
somewhere else.

## 2. Keep it in git

The kit is a git repo. Photos, edits, sidecars and `CLAUDE.local.md` are
listed in `.gitignore`, so only the kit itself is committed: commands,
rules, recipes, the script and the McKinnon style.

First time, in your kit folder:

```powershell
git init -b main
git add .
git commit -m "Photo kit"
```

Then make a **private** repo on GitHub and push to it. With the GitHub CLI:

```powershell
gh repo create claude-photo-kit --private --source . --push
```

Or make an empty private repo on github.com, then:

```powershell
git remote add origin https://github.com/YOURNAME/claude-photo-kit.git
git push -u origin main
```

After that:

- **When Claude adds an approved recipe** to `styles.md` (`/save-recipe`)
  or you change a rule, commit it: `git add . ; git commit -m "Recipe: coast golden hour" ; git push`.
  The history shows every recipe and rule change.
- **New PC:** `git clone <your repo> D:\PhotoDesk`, then run `setup.ps1`.
- **Before committing**, `git status` should show no photos. If one shows,
  its file type is missing from `.gitignore`.

## 3. Doing it by hand instead

The script only runs these, so you can do them yourself:

```powershell
New-Item -ItemType Directory -Force "$env:LOCALAPPDATA\darktable-mcp\cache"
claude mcp add darktable -s user -- "C:\Program Files\darktable-dev\bin\darktable-mcp.exe" --core --configdir "$env:LOCALAPPDATA\darktable-mcp" --cachedir "$env:LOCALAPPDATA\darktable-mcp\cache"
py -m pip install --user pillow
Copy-Item CLAUDE.local.md.example CLAUDE.local.md   # then set EXPORT_DIR in it
```

Check with `claude mcp list` (darktable should show as connected) and
`py tools\photo_out.py presets`.

## 4. Optional: load the McKinnon style

The style file `matte-teal-orange-mckinnon.dtstyle` is already in the kit. In step 5, ask:
"import the style file in this folder".

## 5. Edit

```powershell
cd D:\PhotoDesk
claude
```

Drop copies of photos into `inbox`, then type:

- `/edit-photo DSC_0412.CR3` : it looks, asks what you want, then makes a
  before and pass A in `work\DSC_0412\`. Ask for changes to get B, C and so
  on. Say "approve B" and it exports B to the export folder.
- `/edit-photo DSC_0412.CR3 punchy 16:9` : skips the questions.
- `/match-look IMG_1075 B IMG_1076 IMG_1077` : gives a set the same look,
  for a series or a carousel.
- `/save-recipe IMG_1075 B "Coast golden hour"` : keeps an approved pass
  as a named recipe.
- `/insta-prep 2026-12-14 carousel 4:5` : Instagram copies of that day's
  approved photos, cropped, sharpened, sRGB, no location data.
- `/compress IMG_1075 email` : a small copy for email (or `web`,
  `wallpaper-16x9`, or a size you name).
- `/photo-status` : what is waiting for you and what is done.
- `/darktable-tools` : lists what the server can do.
- `/darktable-tools colorbalancergb` : explains one module's sliders.

Plain sentences work too, for example "do a moody version of the three
night shots in inbox, matching each other".

## 6. Drive it from your phone (optional)

In the same folder run `claude remote-control` instead of `claude`, and leave
the PC on with that window open. You can then pick up the session from
Claude on your phone, ask for edits, and open the exports straight from the
NAS. If a slash command doesn't come through from the phone, type the same
request in plain words.

## After editing

The darktable app can open the `work` folder afterwards: it reads the
`.xmp` files, so the version you picked is there to fine-tune by hand.
