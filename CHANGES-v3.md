# Photo kit v3: repo and setup script

Everything from v2 is unchanged except where listed here.

| File | Status | What changed | Why |
|------|--------|--------------|-----|
| `setup.ps1` | new | Sets up a Windows PC from the kit: checks darktable's MCP program, makes its folders, registers it with Claude Code, checks Python, asks before installing Pillow, writes `CLAUDE.local.md` with this PC's export folder, makes inbox and work, then checks and summarises. Safe to run again. | One command for a new PC or after a reinstall. |
| `.gitignore` | new | Keeps photos (raw and JPEG), sidecars, inbox, work, `CLAUDE.local.md` and local Claude settings out of git. | The repo holds the kit, never your photos or personal paths. |
| `.gitattributes` | new | Consistent line endings (Windows endings for the PowerShell script). | Avoids noisy diffs between PCs. |
| `CLAUDE.local.md.example` | new | Template for the per-PC export folder. | For setting it up by hand. |
| `CLAUDE.md` | changed | The export folder line now points to `CLAUDE.local.md` (imported at the end of the file) and says to ask if it is missing. Your path is no longer in this file. | Your OneDrive path has your name in it, and it differs per PC, so it stays out of the repo. |
| `README.md` | changed | Steps 1 to 3 are now: set up a PC with `setup.ps1`, keep it in git (first commit, private GitHub repo, committing new recipes, new PC), and the same steps by hand. | |
| `CHANGES-v2.md` | renamed | Was `COMPARISON.md`. | Keeps a change log per version. |

## Moving your current folder to v3

1. If you changed any kit files since v2, keep your versions of those and
   copy across only the new files above, plus the export line change in
   `CLAUDE.md`.
2. Run `setup.ps1` once. It sees darktable is already registered and only
   writes `CLAUDE.local.md` (give it your current export folder).
3. Then `git init` as in the README.

## What was tested

The ignore rules were checked here with a test repo holding raw files,
sidecars, pass JPEGs and `CLAUDE.local.md`: only kit files were staged.
`setup.ps1` has not been run yet; PowerShell isn't available here, so its
first run on your PC is its test. It stops on nothing destructive: the only
things it creates are folders, `CLAUDE.local.md`, the Claude Code server
entry, and Pillow after you say yes.
