# Preview and validation

## Latest framework figures and profile update (2026-12-08)

The current main-site publication list contains 15 papers and 6 selected papers.
Submission/review-stage manuscripts and their corresponding main-site news are
removed at the owner's request. All remaining previews use original figures:
12 complete framework figures, 1 original analytical method diagram (SVC), and
2 survey development/roadmap diagrams. No typographic paper covers remain.

Duala and ALOFT now use their original Figure 3 frameworks. START++ uses Figure 2
from PDF page 53 (paper page 8) of the supplied proof bundle, including the matrix
regularization module. DCON uses the full embedded Figure 2 from page 3 of the
supplied published paper. MEDU's framework is rendered from its open-access PDF.
Only extracted figures are published; complete supplied PDFs are not uploaded.
The multimodal survey uses its authors' timeline, while the business survey uses
its original roadmap of challenges and future directions. Figure numbers, source
URLs/files, PDF checksums, and extraction details are in site/asset_sources.json.

Chinese position labels are 毓秀博士后; English remains Postdoctoral Researcher.
The contact icon and service contact use guojintao@nju.edu.cn.

The generator validates 15 paper figures, source hashes, local files, and anchors.
Browser checks passed all five main routes at 375, 768, and 1440px without overflow.
All 15 preview frames remain 176 × 118px. Phone navigation and updated filters
passed: All 15, Brain Decoding 1, Large Multimodal Models 4, Domain Generalization
12 (topics overlap). Browser error log was empty. Original NJU-BrainDecoding and
unrelated repository paths are preserved.

- [Desktop framework previews](frameworks-desktop.jpg)
- [Phone framework previews](frameworks-mobile.jpg)
- [Figure selections](figure-selection.json)
- [Layout and filter checks](framework-layout-checks.json)

Earlier validation records below refer to preceding revisions.

## Contact and profile icons

Email, Google Scholar, and GitHub are now three local SVG icon links. Each has
an accessible name, a native hover title, and a 44 × 44px hit area containing
a 26px icon. Original link destinations are preserved. Checks at 375, 390, and
1440px found all three icons on one row without horizontal overflow. Tab moves
from Email to Google Scholar correctly, and the browser error log was empty.

- [Desktop icons](contact-icons-desktop.jpg)
- [Phone layout](contact-icons-mobile.jpg)
- [Icon measurements and link targets](contact-icon-checks.json)

## Latest biography, news, and typography refinement

The postdoctoral title is shown without the named appointment program. Research
Interests now contains its introductory paragraph without the topic list.
The introduction is now a Short Bio covering current position, degrees,
visiting experience, and research internship, followed by Research Interests.
News uses plain bullets, bold bracketed dates, bold research names, and bold
italic venues. All 17 original records and their links are retained; unknown
months are not inferred. There are no congratulatory messages for the owner's papers.

Desktop prose is 17px. Normal supporting text, including paper authors, venues,
dates, awards, navigation, and footer text, is at least 16px, in dark #202124
or the existing deep blue links. Compact white venue badges are 14px. The former
light gray small-text styles are removed. All five routes passed overflow and
normal-text size checks at 375, 768, and 1440px; key views also passed at 390px.
The browser error log was empty after these checks.

- [Desktop biography](bio-desktop.jpg)
- [Phone biography](bio-mobile.jpg)
- [Desktop news](news-desktop.jpg)
- [Phone news](news-mobile.jpg)
- [Typography measurements](typography-checks.json)

The earlier validation record follows; its screenshots reflect the preceding revision.

This refinement is based on main commit ff7c2fd75591e5bff5dec2d7a23ad582808ceb92
and the owner's 2026-12-07 CV and follow-up instructions.

## Changes

- All 17 news items and 13 honors are directly visible; there are no Earlier disclosures.
- Compact university and school marks identify postdoctoral and degree affiliations.
  NJU uses its official Computer Science emblem; USTC uses its official school wordmark.
- The publication search input and keyword matching are removed; area filters remain.
- Projects now contains 3 talent/innovation programs and 9 funded research project
  participation entries, in plain text lists. No paper/code cards are shown there.
- CV-supplied project dates and student roles are retained. Stale ongoing/completed
  labels are omitted; no PI role is inferred for talent programs or participation.
- START++ is explicitly Accepted at TPAMI. BiTS and MagiCal are added as manuscripts
  Under review, with their CV-supplied target venues. StableMind retains its verified
  public title and links, with the owner-supplied TPAMI review status added.
- The paper led by Ze Peng about catastrophic forgetting is not included. The ICML
  work led by Yayuan Li, with Ze Peng as a coauthor, remains in the verified record.
- Public primary sources retain precedence for already verified paper titles,
  author order, years, and links where the CV has older metadata.
- Ph.D. graduation remains June 2026, followed by the NJU postdoctoral appointment. Education
  and reviewer years are supplemented from the supplied CV. Private phone/WeChat
  details are not added to the public website.
- Existing NJU-BrainDecoding and all unrelated repository paths are preserved.

## Desktop and phone layouts

All five main routes were inspected at 375, 768, and 1440 CSS pixels, and key
experience, projects, and publication views at 390 pixels. No horizontal overflow
was found. University marks are 24 × 28; NJU CS marks are 28 × 28; USTC's wide
school wordmark is 144 × 28. All paper image and placeholder frames remain 176 × 118.

- [Desktop experience](experience-desktop.jpg)
- [Phone experience](experience-mobile.jpg)
- [Desktop projects](projects-desktop.jpg)
- [Phone projects](projects-mobile.jpg)
- [Desktop publications](publications-desktop.jpg)
- [Desktop homepage](home-desktop.jpg)
- [Phone homepage](home-mobile.jpg)
- [Responsive measurements](responsive-checks.json)

## Navigation, filters, and links

Mobile navigation passed opening, Escape, and closing after following a link.
The Experience anchor is below the sticky header. An award-name link correctly
reaches /certificates/#national-scholarship-2024. Local pages, image assets, and
anchor links pass the generator's validation.

Research filters passed: All 18, Brain Decoding 2, Large Multimodal Models 6,
Domain Generalization 14 (topics overlap). URL topic restoration works. A legacy
q search parameter is cleared and cannot hide papers. New manuscripts without
verified public links have plain titles and covers, rather than empty links.

A browser test initially exposed a cached old JavaScript file. Content-hash
query versions now refresh CSS/JS when their contents change. After reloading
the versioned assets, the browser error log was empty and all filter/menu checks
passed. Python build validation and Node JavaScript syntax checks passed.

External research links were unchanged in this refinement; their previous check
results remain in [link-checks.json](link-checks.json). The two new manuscript
entries do not add external URLs. School logos were fetched from official sources.
