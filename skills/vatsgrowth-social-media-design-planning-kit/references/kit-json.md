# kit.json, posts.json and grid.json: the files the scripts read

Vatsgrowth Social Media Design Planning Kit by Vaibhav Vats · CC BY 4.0

Keep everything for one brand in a run folder, for example `design-plan-<brand>/`. These files drive the backup scripts (`render_post.py`, `grid_preview.py`, `build_kit.py`); the takeaway PDF uses `takeaway-json.md`.

## kit.json
```json
{
  "brand": {"name": "brandname", "logo": "logo.png or null"},
  "colors": {"primary": "#0F5C4A", "secondary": "#E9DFC8", "accent": "#C8372D", "ink": "#13201C", "paper": "#F7F1E3"},
  "type": {
    "headline": {"font": "Fraunces", "weight": "Bold", "case": "as-is"},
    "body": {"font": "DM Sans", "weight": "Medium"},
    "accent": {"font": "Caveat", "weight": "Bold"}
  },
  "specimen": {"headline": "Brand line", "subhead": "Second line", "body": "One sentence of body text", "accent": "short phrase"},
  "layout": {"margin": 100, "logo": "bottom-left"},
  "kit": {
    "one_liner": "What this kit is for, in one line",
    "soul": "Soul and goal of the brand in the user's words",
    "personality": ["premium", "honest"],
    "industry": "Which style-library section(s) it draws from",
    "platforms": ["Instagram", "Facebook", "X (Twitter)", "YouTube", "LinkedIn"],
    "color_roles": {"primary": "…", "secondary": "…", "accent": "…", "ink": "…", "paper": "…"},
    "type_reason": "Why these fonts fit the logo or the brand's soul",
    "type_rules": [{"role": "Headline", "font": "Fraunces", "style": "Bold, sentence case", "size": "90–170 px", "rule": "Max 8 words"}],
    "layout_rules": ["…"],
    "post_styles": [{"name": "Big question", "use": "…", "how": "…"}],
    "plan": [{"n": 1, "when": "Week 1 Mon", "format": "Photo", "idea": "…", "style": "Product hero", "platforms": "IG, FB"}],
    "rhythm": "How rows are mixed",
    "dos": ["…"], "donts": ["…"]
  }
}
```

**Field notes:**
- `colors`: sample real hex codes from the logo or site with `scripts/colors.py`, never by guessing. `ink` = darkest text colour; `paper` = main light background.
- `weight`: a variable-font instance name (Thin … Black). `case`: `upper`, `lower` or `as-is`.
- Fonts must be names from `scripts/fonts.py --list`.

## posts.json (for render_post.py)
A list of posts:
```json
[{"id": "p02", "style": "big_question", "size": "ig_post", "headline": "…", "sub": "…", "bg": "primary"},
 {"id": "p06", "style": "reel_cover", "series": "Factory diaries", "headline": "…", "photo": "frames/reel6.jpg"},
 {"id": "p08", "style": "headline_on_photo", "headline": "…", "sub": "…", "photo": "photos/p08.png"}]
```

**Fields:**
- `style`: one of quote · big_question · big_stat · headline_on_photo · carousel_cover · offer · series_card · reel_cover.
- `bg`: a colour role or a hex code.
- `photo`: optional. When it's missing, a labelled placeholder is drawn using `photo_brief`.
- `stat`: for big_stat.
- `kicker`, `series`, `cta`: optional labels.

## grid.json (for grid_preview.py)
```json
{"profile": {"handle": "brand.handle", "bio": "One-line bio", "avatar": "logo.png"},
 "tiles": [{"image": "out/p12.png", "n": 12}, {"placeholder": "PHOTO: pack on ivory", "color": "secondary", "reel": true, "n": 11}],
 "show_numbers": true}
```
List the tiles **newest first** (post 12 first), up to 12.
