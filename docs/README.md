# Redesign preview

Rendered from this branch in Chromium at desktop, tablet, and phone widths.

- [Desktop homepage](home-desktop.png)
- [Selected publications](home-research.png)
- [Complete homepage](home-full.png)
- [Publication list](publications-desktop.png)
- [Phone homepage](home-mobile-viewport.png)
- [Complete phone homepage](home-mobile.png)

## Design

The layout combines the profile column and illustrated publications of
[Minimal Light](https://minimal-light-theme.yliu.me/) with a clear top navigation
inspired by [Chuyu Wang](https://chuyunju.github.io/), and concise research areas
inspired by [Zequn Sun](https://sunzequn.github.io/).

The navigation is sticky, the phone menu collapses, and headings use locally
hosted Crimson Pro. Body text uses the operating system's sans-serif font.

## Verification

- Four routes returned HTTP 200; each has one main heading.
- No horizontal overflow at 1440, 768, 390, or 375 CSS pixels.
- Mobile menu open/close, Escape key, and navigation checked.
- Publication topic filtering, search, empty results, clearing, and URL presets checked.
- All 16 publications and navigation remain readable without JavaScript.
- No JavaScript page errors during these checks.
- Images decoded successfully; screenshots include the original paper figures.
- Experience navigation places the section below the sticky top bar.
- Build consistency, local files, anchors, and image hashes passed the generator check.

## Content

The homepage shows 7 selected papers, and the full list contains 16 papers.
Primary verification URLs are retained with each paper in site/publications.json.
StableMind and the multimodal survey are labelled as preprints. START++ uses
a text cover and a university publication-record link while its primary paper
URL is unverified. Existing contact details and reviewer years are retained.

These images are a review snapshot. Run the local preview instructions in the
root README to inspect interactions and subsequent changes.
