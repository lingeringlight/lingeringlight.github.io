# Jintao Guo · 郭金涛

Personal academic homepage: https://lingeringlight.github.io/

A lightweight, responsive academic site inspired by Minimal Light, with top
navigation, a persistent profile, selected research, and a full publication list
with research-area filters.

## Update the website

1. Edit **site/profile.json** for affiliation, news, experience, honors, service,
   research projects, and talent development programs.
2. Edit **site/publications.json** for papers. The homepage and full publication
   page use the same source. Each entry records its primary sources.
3. Edit the short biography and section templates in **scripts/build_site.py**
   when changing prose or page structure.
4. Run the build command below, then commit the source data **and** generated
   HTML. Python 3.10 or later is recommended; no packages are needed.

       python scripts/build_site.py

Run the check command to detect generated pages that have not been rebuilt.
This check does not fetch external links.

    python scripts/build_site.py --check

## Preview locally

Run the following command from the repository root, then open http://localhost:8000/.

    python -m http.server 8000

Routes:

- / — biography, interests, news, selected papers, experience, and honors
- /publications/ — all papers, with research-area filters
- /projects/ — research projects and talent/innovation programs in text lists
- /service/ — reviewing and contact information
- /certificates/ — award certificate gallery, reached through the text-only Honors list
- /NJU-BrainDecoding/ — preserved research subsite

CSS lives in **assets/css/academic.css**; the mobile menu and publication filters
live in **assets/js/academic.js**. Pages remain readable without JavaScript.
Fonts and paper images are hosted locally.

The homepage has a short biography, a separate research-interest section, and
plain News bullets. Dates use bold brackets such as [Mar, 2026]; year-only
records keep the year. Research names are bold and venues are bold italic.
Normal supporting text is at least 16px in dark #202124, with 17px desktop prose.
Compact white venue badges remain 14px.

The confirmed Ph.D. graduation date is June 2026. The subsequent
postdoctoral appointment is recorded as 2026–Present without inventing an
appointment month. Honors remain at the bottom of the homepage. University
and school logos are compact. News and awards are displayed in full without
disclosure switches. All paper previews and text covers share a 176 × 118
pixel frame with a venue badge in the upper left.

## GitHub Pages

The generated HTML is committed, so Pages can publish directly from the
repository root. The .nojekyll marker bypasses Jekyll processing, including
underscore filtering, and preserves the existing NJU-BrainDecoding/ static
subsite. No backend, package installation, or new hosting account is required.

The earlier Jekyll layouts and assets remain in the repository for historical
compatibility but are not loaded by the redesigned pages. The old index.md
and publications.md have been replaced by generated HTML.

## Content and attribution

Publication status, author ordering, and links are based on public paper,
publisher, conference, and university records, retained in
**site/publications.json**, supplemented by the owner's CV, acceptance
confirmation, and follow-up instructions. Manuscripts in submission or under
review have been removed from the current publication list. The public survey
is labelled explicitly as a preprint. START++ links to
its university publication record until a primary paper URL is verified.

All 15 listed papers have original research figures. Frameworks are preferred;
surveys use a development timeline or research roadmap. Source provenance,
image checksums, and supplied-PDF figure locations are recorded in
**site/asset_sources.json** and **docs/figure-selection.json**. Full private
proof PDFs are not included in the website repository.
School logo provenance is recorded in **site/affiliation_sources.json**.
CSS and JavaScript URLs include content hashes to refresh stale browser caches.
See **THIRD_PARTY_NOTICES.md** for design, font, and image attribution.
