# Sharing and Instagram

How finished photos become share-ready copies. darktable makes the full-size
approved export; `tools/photo_out.py` makes everything smaller from it. That
keeps darktable's history untouched: an Instagram crop never ends up in the
approved edit.

Checked on 14 December 2026. Instagram changes these from time to time, so
look again if something looks off after upload.

## Instagram sizes

| Use | Ratio | Upload size | Preset |
|-----|-------|-------------|--------|
| Feed portrait (usual default) | 4:5 | 1080 x 1350 | `ig-4x5` |
| Feed tall, matches the profile grid | 3:4 | 1080 x 1440 | `ig-3x4` |
| Feed square | 1:1 | 1080 x 1080 | `ig-1x1` |
| Feed landscape | 1.91:1 | 1080 x 566 | `ig-landscape` |
| Story, reel cover | 9:16 | 1080 x 1920 | `ig-story` |

- **Width:** Instagram serves photos 1080 pixels wide, so upload at exactly
  1080 wide. Bigger files only get shrunk again by Instagram.
- **Feed range:** anything from 1.91:1 (wide) to 3:4 (tall) shows uncropped
  in the feed. Outside that, Instagram crops it.
- **Profile grid:** since January 2025 the grid shows every post as a 3:4
  thumbnail, centred. A 4:5 post loses a thin strip each side, a square post
  more, a landscape post a lot. Keep the bike inside the centre 3:4.
  `--grid-preview` shows the thumbnail.
- **Carousels:** up to 20 slides; the first slide's ratio is used for all of
  them, so give every slide the same preset.
- **Stories:** keep the subject and any text out of roughly the top 250 and
  bottom 340 pixels, where the name and reply bar sit. That is a common
  guide, not an Instagram number.
- **File size:** I found no published file-size limit for photo posts. The
  script still caps each preset (1.6 MB for feed, 2 MB for stories) so
  uploads are quick on mobile data, and keeps JPEG quality at 92 where it
  fits so Instagram's own compression has a clean file to work from.

Sources:
- Instagram Help Center, photo resolution (up to 1080 pixels):
  https://help.instagram.com/1631821640426723
- Buffer, Instagram image size guide (March 2026): sizes for feed, stories
  and reels, and the 3:4 grid: https://buffer.com/resources/instagram-image-size/
- Neal Schaffer, Instagram post size after the 3:4 grid change (October 2026):
  grid change dates, feed ratio range, carousel rule:
  https://nealschaffer.com/instagram-post-size/

## What the script does to every copy

1. **Colour:** converts to sRGB using the photo's own colour profile, and
   embeds an sRGB profile. Phones and Instagram expect sRGB; a wider profile
   left in place looks dull or oversaturated depending on the phone.
2. **Crop:** the largest box of the preset's ratio, centred on `--focus`
   (x,y as fractions, 0.5,0.5 is the middle), or an exact `--box`. Or
   `--fit pad` keeps the whole photo on a blurred, darkened copy of itself,
   for a landscape photo in a story.
3. **Resize:** Lanczos, the sharpest standard resampling.
4. **Sharpen for the new size:** a small unsharp mask, stronger the more the
   photo shrank (a 6000 pixel raw going to 1080 needs more than a 2048
   preview going to 1080). `--sharpen 0` turns it off, `1.5` makes it
   stronger. Check chrome edges for white halos.
5. **Metadata:** removes all of it, including GPS location and camera
   serial numbers. `--keep-credit` keeps only Artist and Copyright.
6. **Compress:** progressive JPEG at quality 92 with full colour detail,
   stepping down only if the file is over the preset's ceiling, never below
   quality 80.

It never overwrites without `--overwrite`, and never touches the input.

## Other presets

| Preset | Size | Ceiling | For |
|--------|------|---------|-----|
| `web` | long edge 2048 | 1 MB | forums, galleries, marketplace listings |
| `email` | long edge 1600 | 500 KB | email and messaging |
| `wallpaper-16x9` | 3840 x 2160 | 6 MB | 4K monitor wallpaper |
| `custom` | `--long-edge` and optional `--ratio 16:9` | `--max-kb` | anything else |

## Folders

Shared copies go next to the approved export they came from:

```
EXPORT_DIR\2026-12-14\IMG_1075_B-natural.jpg          approved, full size
EXPORT_DIR\2026-12-14\insta\IMG_1075_B-natural_ig-4x5.jpg
EXPORT_DIR\2026-12-14\insta\_grid-preview\...          grid thumbnails
EXPORT_DIR\2026-12-14\web\...
```
