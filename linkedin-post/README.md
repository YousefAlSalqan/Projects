# LinkedIn summary card — Industry 5.0 research

Shareable 1200×1200 graphic summarising *Organisational Awareness and Adoption
of Industry 5.0 in Sustainable Supply Chains* (BSc Technology Management,
University of Limerick, 2026).

| File | Use |
| --- | --- |
| `industry5-linkedin-dark.png`  | dark variant, 2400×2400 (2× of 1200×1200) |
| `industry5-linkedin-light.png` | light variant, same size |

## Editing

All content and styling live in `card.html`. Change the copy there, then:

```bash
./render.sh
```

which rewrites both PNGs using the bundled Chromium. `inter.css` holds the
Inter webfont embedded as base64 so rendering works offline.
