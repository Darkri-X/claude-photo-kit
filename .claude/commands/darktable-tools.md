---
description: List what the darktable MCP server can do, in plain words
argument-hint: [optional module name to explain]
---

$ARGUMENTS

If a module name was given, call `module_schema` for it and explain each
field in plain words, with its range and default, and fetch its `doc_url` if
I want more.

Otherwise, list the darktable tools you have, grouped as: look (render),
measure (image_stats, get_metadata), edit (render with a stack, apply_style,
encode_params), library (import, list, ratings, labels, styles) and export.
Then call `list_modules` and pick the ten or so modules that matter most for
motorcycle photos, with one line each on what they are for. Keep it short.

Also list the darktable styles available (`list_styles`) and the approved
recipes in styles.md by name. Mention the limits from the Gotchas section of
styles.md (off-centre vignette needs blob_hex, no second module copy, no
drawn masks) so I know what needs the darktable app instead.
