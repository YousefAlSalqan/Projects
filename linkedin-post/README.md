# LinkedIn summary graphic — Industry 5.0 research

Shareable 1080×1350 (4:5 portrait) graphic summarising *Organisational Awareness
and Adoption of Industry 5.0 in Sustainable Supply Chains* (BSc Technology
Management, University of Limerick, 2026).

Portrait 4:5 is deliberate — it is the tallest aspect LinkedIn renders in the
feed, so the graphic occupies the most screen on a phone.

| File | Use |
| --- | --- |
| `industry5-linkedin-dark.png`  | dark variant (primary), 2160×2700 = 2× of 1080×1350 |
| `industry5-linkedin-light.png` | light variant, same size |

## Structure

Project title → method line → **SWOT 2×2 as the central diagram** → three
headline findings → closing take-home message → footer with a "learn more" cue.

Mint green marks the helpful half of the SWOT (Strengths, Opportunities) and
carries every headline figure; a soft amber marks the harmful half (Weaknesses,
Threats) so the quadrants separate at a glance on a small screen.

## Editing

All content and styling live in `card.html`; dark is the default palette and
`data-theme="light"` overrides it. After editing:

```bash
./render.sh     # rewrites both PNGs
./fit.sh        # renders, then reports the dead band above the footer (~40px)
./sections.sh   # per-section box positions, for debugging layout
```

`inter.css` holds the Inter webfont embedded as base64 so rendering works
offline.

### Rendering notes

Two traps cost real time here; both are handled in `render.sh`:

- Use the **`headless_shell`** binary, not `chromium`. Under `chromium` the
  `--window-size` height includes browser chrome, so a 1350px window gives a
  1263px viewport and everything below that silently fails to paint — the
  footer vanished from the PNG while the DOM insisted it was in place.
- Flex children need `flex:0 0 auto`. Without it an overflowing card squashes
  the footer to a few pixels instead of overflowing visibly, which hides the
  real problem.

Because layout measured via `--dump-dom` can disagree with what actually gets
painted, `fit.sh` measures the **rendered pixels**. Trust it over `sections.sh`.
