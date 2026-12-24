---
title: "{{ replace .Name "-" " " | title }}"
date: {{ .Date }}
draft: true

category: ""          # Menswear | Knitwear | Editorial | Womenswear | Process
summary: ""           # one-line description shown on the index + project header

cover: "cover.jpg"    # required — index card + default lede image
# lede: ""            # optional — wide image for the 16/9 project lede
featured: false        # surface on the home "Selected Work" grid
weight: 100            # lower = earlier

# Images Steven does not own, by file name or glob. The site leaves his
# copyright notice off them.
# imagesNotMine:
#   - "photo.jpg"

# Credits — rendered in order by the MetaList. Keep only rows that apply.
# See /HUGO.md in the design system for the full schema.
credits:
  - { label: "Date",        value: "" }
  - { label: "Role",        value: "" }
  - { label: "Photography", value: "" }

# Gallery — order, captions, frame ratio. Omit to fall back to filename sort.
# ratio: natural | 3/4 | 4/5 | 1/1 | 16/9
gallery:
  - { src: "", caption: "", alt: "", ratio: "4/5" }
---

Long-form project copy (serif prose). The first paragraph reads as the lede.
