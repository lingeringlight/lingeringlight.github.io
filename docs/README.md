# Preview and validation

This revision applies the 2026-12-07 handoff to main commit
5df8f9324061fca2559a2a68c72b696437f2ded6 and the user's subsequent confirmations.

- Ph.D. graduation: June 2026; subsequent Yuxiu postdoctoral appointment at Nanjing University.
- Shared data generates 16 publications and 7 selected papers; the two preprints remain labelled.
- Uniform 176 × 118 paper frames and top-left venue labels on the homepage and publication page.
- Compact 24 × 28 university emblems; text-only Honors at the bottom of the homepage.
- Five certificate images are on the separate /certificates/ page, linked by award names.
- NJU-BrainDecoding and all unmodified repository paths are preserved.

## Browser checks

- Homepage and publications: no horizontal overflow at 375, 390, 768 and 1440 CSS pixels.
- All five main routes checked at phone width; projects and service navigation checked on desktop.
- Mobile menu: open, Escape, close after navigating.
- Experience anchor remains below the sticky header.
- Publication filters: Brain Decoding 2, Large Multimodal Models 4, Domain Generalization 13; topics overlap.
- Search by title, author and year, empty state, clearing and URL restoration passed.
- Award-name navigation reaches the corresponding certificate anchor.
- No browser JavaScript errors were recorded.

## Build and links

The generator check validates source data, image source hashes, local files,
anchors and generated HTML. Node syntax checking passed.

The external HEAD check initially found one 404 code repository
(RubyHoho/DGeneralization). Its Code button was removed while preserving the
paper and its sources. The first pass returned 29 successes; two Nanjing
University pages reject automated HEAD requests but their content was
independently read through the web browser service. A repeat pass hit transient
GitHub transport errors, so those 13 repository links were checked separately
through the connected GitHub API. The official university links are retained.

- [Desktop homepage](home-desktop.jpg)
- [Phone homepage](home-mobile.jpg)
- [Desktop publications](publications-desktop.jpg)
- [External link results](link-checks.json)
