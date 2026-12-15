# Style recipes for darktable through Claude

This is your prompt library. Each recipe says what the look is for, which
darktable modules move, a starting stack, what the numbers from `image_stats`
should look like afterwards, and why each move is there.

Treat every starting value as a first guess. Claude should render, measure,
and nudge, not paste numbers blindly. Before the first use of a module in a
session, call `module_schema` for it, because field names and ranges can
change between nightly builds.

## How to read `image_stats`

`image_stats` returns, per channel, `p1`, `p50`, `p99` (on a 0 to 255 scale
for an 8-bit preview) and `clip_lo` / `clip_hi` (share of pixels clipped).

| Cue | Healthy range for most looks | What it means |
|-----|------------------------------|---------------|
| `p1` | 3 to 12 | darkest detail. Under 2 means crushed shadows. |
| `p50` | 90 to 130 | overall brightness of the frame. |
| `p99` | 235 to 250 | brightest detail. Over 252 means highlights are close to blowing. |
| `clip_hi` | under 0.5% | specular glints on chrome are fine; painted surfaces are not. |
| `clip_lo` | under 0.5% | except Moody, which may go to 1 to 2%. |
| R vs B `p50` | within 5 | a bigger gap means a colour cast (warm if R is higher). |

## Module cheat sheet (field names from darktable source)

- **exposure**: `exposure` in EV (-18 to 18). Move in steps of 0.1 to 0.3.
- **toneequal** (tone equalizer): one slider per brightness band, in EV
  (-2 to 2). The names are historical and misleading, so map them like this:
  `noise` = -8 EV (deepest blacks), `ultra_deep_blacks` = -7,
  `deep_blacks` = -6, `blacks` = -5, `shadows` = -4, `midtones` = -3,
  `highlights` = -2, `whites` = -1, `speculars` = 0 EV (brightest).
  Neighbouring bands should differ by 0.3 EV or less, or edges get halos.
- **colorbalancergb** (color balance rgb): `contrast`, `vibrance`,
  `saturation_global`, `chroma_global`, and per range `shadows_C` /
  `shadows_H`, `highlights_C` / `highlights_H`, `midtones_C` / `midtones_H`
  for split toning (C is strength 0 to 1, H is hue 0 to 360: about 60 is
  warm orange, about 210 is teal blue). Also `saturation_shadows`,
  `saturation_highlights`, `brilliance_shadows`, `brilliance_highlights`.
- **colorequal** (color equalizer): per hue `sat_<hue>` and `bright_<hue>`
  (1.0 means no change, 0 to 2) and `hue_<hue>` (-180 to 180), for red,
  orange, yellow, green, cyan, blue, lavender, magenta.
- **sigmoid** (the usual tone mapper): `middle_grey_contrast` (default 1.5),
  `contrast_skewness` (-1 to 1, negative keeps more shadow detail),
  `display_black_target` (percent of display white; 0.5 lifts the floor to
  about 15 of 255, 0.8 to about 22: that is the matte look).
- **vignette**: `brightness` (-1 to 1, negative darkens edges), `scale`,
  `falloff_scale`, `saturation`.
- **rgbcurve**: nested node arrays. Ask `module_schema` how they are named
  before using it. If it is awkward, get the same matte effect from
  `sigmoid.display_black_target` instead, or apply the saved
  "Matte teal and orange (McKinnon-inspired)" style with `apply_style`.
- **crop**: for 1:1 or 16:9. Check `module_schema crop` for the field names.
  Crop last, after the look is right.

## Natural

- **Intent:** looks like the scene did, only clean. For records, sale
  listings, and when the bike's real colour matters.
- **Starting stack:**
  - exposure: only if `p50` is outside 95 to 125; move 0.1 to 0.3 EV.
  - toneequal: `highlights` -0.3, `whites` -0.3 to hold sky and chrome;
    `blacks` +0.2, `shadows` +0.2 to open shade under the tank.
  - colorbalancergb: `vibrance` 0.1, `contrast` 0.05. No split toning.
- **Targets:** `p1` 5 to 10, `p99` 238 to 248, R and B `p50` within 4.
- **Why:** the tone equalizer protects the brightest and darkest parts
  without flattening the middle, and vibrance lifts dull colours more than
  already strong ones, so paint stays believable.

## Punchy

- **Intent:** bright, crisp, high energy. Track days, bright paint, sunny
  scenes, social posts.
- **Starting stack:**
  - toneequal: `highlights` -0.4, `whites` -0.4, `shadows` +0.3.
  - colorbalancergb: `contrast` 0.2, `vibrance` 0.25, `saturation_global`
    0.05, `brilliance_highlights` 0.05.
  - sigmoid: `middle_grey_contrast` 1.7.
  - vignette: `brightness` -0.15, `saturation` 0.
- **Targets:** `p1` 3 to 8, `p50` 110 to 135, `p99` 242 to 250,
  `clip_hi` under 0.3%.
- **Why:** contrast and vibrance make it pop, but the highlight pull keeps
  chrome and sky from blowing out once contrast is raised. A light vignette
  keeps the eye on the bike.

## Moody

- **Intent:** dark, heavy, cinematic. Night shots, garages, overcast days,
  black bikes.
- **Starting stack:**
  - exposure: -0.3 EV.
  - toneequal: `highlights` -0.6, `whites` -0.5, `midtones` -0.2,
    `shadows` -0.1, `blacks` 0.
  - colorbalancergb: `saturation_global` -0.2, `shadows_C` 0.05 at
    `shadows_H` 220, `contrast` 0.15.
  - colorequal: `sat_green` 0.7, `sat_yellow` 0.8 (quiet the background).
  - vignette: `brightness` -0.3.
- **Targets:** `p50` 70 to 95, `p1` 2 to 6, `clip_lo` up to 2% is fine,
  `p99` 220 to 240.
- **Why:** pulling the bright bands down and lowering saturation removes
  "daylight cheerfulness"; a touch of cool in the shadows reads as night;
  the vignette closes the frame in.

## Warm

- **Intent:** golden hour, nostalgic, relaxed. Coast rides, sunsets,
  rides with mates.
- **Starting stack:**
  - toneequal: `highlights` -0.3, `shadows` +0.3, `blacks` +0.2.
  - colorbalancergb: `highlights_C` 0.06 at `highlights_H` 55,
    `midtones_C` 0.03 at `midtones_H` 50, `vibrance` 0.1,
    `contrast` 0.05.
  - colorequal: `sat_blue` 0.85 (stop skies fighting the warmth).
  - sigmoid: `display_black_target` 0.5 for a soft floor.
- **Targets:** R `p50` 6 to 12 above B `p50`; `p1` 12 to 20; `p99` 235 to
  245.
- **Why:** warming the highlights and midtones rather than the whole frame
  keeps shadows clean; the lifted black floor softens it like film.

## McKinnon-style (matte teal and orange)

- **Intent:** the Peter McKinnon look: matte blacks, warm highlights,
  teal shadows, muted greens and yellows, highlights held back, attention
  pulled to the subject.
- **Fastest route:** `apply_style` with "Matte teal and orange
  (McKinnon-inspired)" if you imported the .dtstyle (`import_style`).
  Then fine-tune with the stack below.
- **Starting stack (if building it live):**
  - toneequal: `highlights` -0.35, `whites` -0.45, `midtones` -0.2,
    `shadows` +0.15, `blacks` +0.2.
  - colorbalancergb: `shadows_C` 0.07 at `shadows_H` 210,
    `highlights_C` 0.05 at `highlights_H` 60, `saturation_global` -0.1,
    `contrast` 0.1.
  - colorequal: `sat_green` 0.65, `sat_yellow` 0.8, `hue_green` -10
    (pushes greens toward olive).
  - sigmoid: `display_black_target` 0.8 for the matte floor.
  - vignette: `brightness` -0.2, `saturation` -0.1.
- **Targets:** `p1` 15 to 25 (matte, never true black), `p99` 230 to 245,
  B above R in `p1` (teal shadows), R above B in `p99` (warm highlights).
- **Why:** the matte floor and pulled highlights are the core of his look;
  split toning gives the colour contrast; muted greens stop foliage
  competing with skin and paint. His recent edits are more restrained, so
  keep chroma under 0.08.

## Approved recipes

These are looks I have approved, as they were applied. "Raw" ones assume a
Canon raw with sigmoid in BASE. Exposure and crop depend on the photo.
Anything not listed stays at its default.

### Natural alpenglow (raw: sunrise and sunset on mountains)

- exposure `exposure` 1.15
- toneequal `highlights` -0.3, `whites` -0.45, `speculars` -0.5,
  `shadows` 0.2, `blacks` 0.3, `deep_blacks` 0.2
- colorequal `sat_red` 0.92, `sat_orange` 0.9, `hue_orange` 3
- colorbalancergb `contrast` 0.1, `vibrance` 0.18, `shadows_C` 0.018,
  `shadows_H` 250
- sigmoid `middle_grey_contrast` 1.6, `contrast_skewness` -0.15

### Dawn skyline (raw: city, haze, high ISO)

- denoiseprofile `mode` MODE_NLMEANS, `a[0]` -1, `strength` 1.7, `radius` 1,
  `nbhood` 10, `scattering` 0.2, `central_pixel_weight` 0.25, `shadows` 1.1
- exposure 1.35; hazeremoval `strength` 0.15, `distance` 0.2
- graduatednd `density` 0.45, `hardness` 0, `offset` 60
- toneequal `highlights` -0.2, `whites` -0.3, `blacks` 0.05
- bilat `mode` s_mode_local_laplacian, `detail` 0.35
- colorbalancergb `contrast` 0.18, `vibrance` 0.25, `shadows_C` 0.028,
  `shadows_H` 245, `highlights_C` 0.035, `highlights_H` 60
- sigmoid 1.75, skew -0.1
- vignette `brightness` -0.25, `saturation` 0, `scale` 75, `falloff_scale` 80
- level by the verticals with ashift, then crop

### Classic car (raw: old cars in hard sun)

- exposure 0.85, `black` -0.001
- toneequal `highlights` -0.75, `whites` -1.05, `speculars` -1.25,
  `midtones` -0.15, `shadows` 0.35, `blacks` 0.5, `deep_blacks` 0.3
- colorequal `sat_blue` 0.95, `sat_cyan` 1.1, `sat_green` 0.7,
  `sat_yellow` 0.85, `hue_green` -10
- colorbalancergb `contrast` 0.08, `vibrance` 0.05, `saturation_global` -0.08,
  `shadows_C` 0.02 / `shadows_H` 220, `midtones_C` 0.012 / `midtones_H` 60,
  `highlights_C` 0.04 / `highlights_H` 65
- sigmoid 1.45, skew -0.25, `display_black_target` 0.6
- grain `strength` 14, `scale` 5, `midtones_bias` 100
- vignette `brightness` -0.45, `saturation` -0.15, `scale` 60,
  `falloff_scale` 85

### Cinematic bike portrait (raw)

- exposure 1.1
- graduatednd `density` 0.5, `hardness` 20, `offset` 62
- toneequal `highlights` -0.35, `whites` -0.45, `midtones` 0.1,
  `shadows` 0.45, `blacks` 0.55, `deep_blacks` 0.35
- colorbalancergb `contrast` 0.14, `vibrance` 0.25, `saturation_global` -0.03,
  `shadows_C` 0.045 / `shadows_H` 220, `highlights_C` 0.045 /
  `highlights_H` 60
- sigmoid 1.6, skew -0.15, `display_black_target` 0.3
- vignette `brightness` -0.75, `saturation` -0.2, `scale` 45,
  `falloff_scale` 85
- crop 9:16

### Lake with colourful boats, natural shadows (raw)

- exposure 0.95
- graduatednd `density` 0.5, `hardness` 30, `offset` 50
- hazeremoval `strength` 0.12, `distance` 0.4
- toneequal `highlights` -0.3, `whites` -0.45, `speculars` -0.5
- colorbalancergb `contrast` 0.08, `vibrance` 0.15

### Deep purple silhouette (raw)

- exposure 0.85; toneequal `highlights` -0.25, `whites` -0.35
- colorbalancergb `contrast` 0.1, `vibrance` 0.35, `saturation_global` 0.1,
  `shadows_C` 0.03 / `shadows_H` 295, `midtones_C` 0.022 / `midtones_H` 300
- sigmoid 1.65, skew 0

### Light wildlife (JPG)

- toneequal `highlights` -0.4, `whites` -0.45, `speculars` -0.4
- colorbalancergb `contrast` 0.14, `vibrance` 0.15
- vignette `brightness` -0.2, `saturation` 0, `scale` 75, `falloff_scale` 80

### Portal vignette (JPG: subject framed by branches)

Made for a mystical "looking through a portal" feel.

- toneequal `highlights` -0.6, `whites` -0.75, `speculars` -0.7,
  `shadows` 0.3, `blacks` 0.3
- exposure -0.15, `black` 0, `compensate_exposure_bias` false
- colorbalancergb `contrast` 0.18, `vibrance` 0.22, `shadows_C` 0.07 /
  `shadows_H` 215, `highlights_C` 0.035 / `highlights_H` 80
- bloom `size` 20, `threshold` 78, `strength` 18
- vignette: `brightness` -1, `saturation` -0.4, `scale` 10,
  `falloff_scale` 62, centred on the subject (see Gotchas)

## Gotchas

- **Moving a vignette off centre:** `x` and `y` are not accepted as fields.
  Pass `blob_hex`: 11 little-endian 4-byte values in this order: scale,
  falloff_scale, brightness, saturation, x, y (floats), autoratio (int),
  whratio, shape (floats), dithering, unbound (ints). Example (x 0.14,
  y 0.11, scale 10, falloff 62, brightness -1, saturation -0.4):
  `0000204100007842000080bfcdccccbe295c0f3eae47e13d000000000000803f0000803f0100000001000000`
- A second copy of a module (`multi_priority` 1) fails: "not found in pipe".
- **Noise:** check it on a close crop. Automatic denoise barely did anything;
  manual non-local means (`a[0]` -1, strength 1.7 to 2.5) worked. Haze
  removal adds noise.
- **Levelling:** check the direction on a render. A negative ashift
  `rotation` turned one photo clockwise. Level by verticals, and crop away
  any black corners yourself.
- There are no drawn masks here, so dust spots need retouching in the
  darktable app.

## Order of work

Build every pass in this order, because each stage changes what the next one
measures:

1. **Fix:** noise reduction for high ISO raws, levelling (ashift), and
   exposure until `p50` sits in the recipe's range.
2. **Tone:** tone equalizer bands, then the sigmoid contrast and skew.
3. **Colour:** color equalizer per hue first (quiet greens, true paint),
   then color balance rgb for overall contrast, vibrance and split toning.
4. **Finish:** local contrast, haze removal or graduated density if the
   recipe uses them, then vignette and grain, then crop.

When a pass is rejected, change one stage at a time, so it is clear which
change fixed it.

## Editing with Instagram in mind

- Instagram shows photos 1080 pixels wide and compresses them again. Fine
  texture is lost, so a little local contrast (bilat `detail` 0.2 to 0.35)
  holds more of the bike's detail than extra sharpening.
- Smooth skies and dark gradients can show bands after Instagram's
  compression. Light grain (strength 8 to 12) hides them; heavy vignettes
  on a plain sky make them worse.
- Phones show photos brighter and more saturated than most monitors. If a
  pass is only for Instagram, keep `vibrance` at the lower end of the
  recipe.
- If a photo is only for Instagram, decide the ratio before editing, so
  the vignette and graduated filter sit where the 4:5 or 9:16 crop will be.
  The crop itself is still made later, by `/insta-prep`, from the approved
  export.

## Seeding a prompt

"Make this good" works, but you get Claude's average idea of good. You get
better and more repeatable results by giving it three things:

1. **The look**, by name from this file, or two looks to compare.
2. **What matters in this frame**, for example "the bike is the subject,
   the chrome must not blow, the background is a busy car park".
3. **The output**, for example "16:9 crop". Nothing is exported until you
   approve a pass.

Examples:

- "Edit DSC_0412: Punchy vs McKinnon, bike is the subject, keep the
  red tank true to life, 16:9."
- "Moody version of the three night shots in inbox, same settings on all
  three so they match."
- "Describe this photo first, then tell me which two recipes you'd try and
  why, before you change anything."
- "Cinematic bike portrait on IMG_1075, it's for an Instagram carousel at
  4:5, then match IMG_1076 and IMG_1077 to it."
- "Instagram story of the approved IMG_1075, keep the whole bike, pad it
  if the crop cuts it."
