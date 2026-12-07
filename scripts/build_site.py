#!/usr/bin/env python3
"""Build the academic website from its shared JSON content (Python 3.10+).

Run ``python3 scripts/build_site.py`` after editing site/*.json.  The generated
HTML is committed and served directly by GitHub Pages.  ``--check`` validates
content, links to local assets, and that the committed output is up to date.
"""

from __future__ import annotations

import argparse
from collections import defaultdict
from datetime import date
import hashlib
from html import escape
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit
from xml.sax.saxutils import escape as xml_escape


ROOT = Path(__file__).resolve().parents[1]
SELECTED = (
    "stablemind", "duala", "start-plus-plus", "unified-multimodal-survey",
    "start", "seta", "aloft",
)
PROJECT_GROUPS = (
    ("Brain Decoding", ("stablemind", "duala")),
    ("Large Multimodal Models", ("unified-multimodal-survey",)),
    ("Domain Generalization", ("start", "seta", "domaindrop", "aloft")),
)
PROJECT_NAMES = {
    "stablemind": "StableMind", "duala": "Duala", "start": "START",
    "seta": "SETA", "aloft": "ALOFT", "domaindrop": "DomainDrop",
    "unified-multimodal-survey": "Unified Multimodal Models",
}
TOPICS = {"brain", "multimodal", "generalization"}
OUTPUT_PATHS = (
    "index.html", "publications/index.html", "projects/index.html",
    "service/index.html", "certificates/index.html", "sitemap.xml",
)


def h(value: object) -> str:
    return escape(str(value), quote=True)


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def text_field(obj: dict, key: str, context: str) -> str:
    value = obj.get(key)
    require(isinstance(value, str) and bool(value.strip()), f"{context}: missing {key}")
    return value


def check_url(value: str, context: str) -> None:
    parsed = urlsplit(value)
    require(parsed.scheme in {"https", "http"} and bool(parsed.netloc),
            f"{context}: expected an absolute HTTP(S) URL")
    require(not any(char.isspace() for char in value), f"{context}: whitespace in URL")


def local_file(value: str, context: str) -> Path:
    path = (ROOT / value).resolve()
    require(not Path(value).is_absolute() and path.is_relative_to(ROOT),
            f"{context}: local path must stay inside the site")
    require(path.is_file(), f"{context}: missing file {value}")
    return path


def load_content() -> tuple[dict, list[dict], dict]:
    profile = json.loads((ROOT / "site/profile.json").read_text(encoding="utf-8"))
    publications = json.loads((ROOT / "site/publications.json").read_text(encoding="utf-8"))
    assets = json.loads((ROOT / "site/asset_sources.json").read_text(encoding="utf-8"))
    require(isinstance(profile, dict), "profile.json must contain an object")
    require(isinstance(publications, list) and bool(publications),
            "publications.json must contain a nonempty array")
    require(isinstance(assets, dict), "asset_sources.json must contain an object")
    for field in ("name", "name_cn", "position", "position_cn", "department",
                  "affiliation", "email", "photo", "description", "updated"):
        text_field(profile, field, "profile")
    for field in ("url", "department_url", "affiliation_url", "scholar", "github"):
        check_url(text_field(profile, field, "profile"), f"profile.{field}")
    date.fromisoformat(profile["updated"])
    require(re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", profile["email"]) is not None,
            "profile.email is invalid")
    local_file(profile["photo"], "profile.photo")
    fields_by_list = {
        "interests": ("id", "title", "detail"),
        "experience": ("period", "role", "institution", "detail"),
        "news": ("date", "text"), "honors": ("year", "title", "detail"),
        "conference_service": ("name", "short", "years"),
        "journal_service": ("name", "short"),
    }
    for field, required in fields_by_list.items():
        require(isinstance(profile.get(field), list), f"profile.{field} must be an array")
        for index, entry in enumerate(profile[field]):
            require(isinstance(entry, dict), f"profile.{field}[{index}] must be an object")
            for key in required:
                text_field(entry, key, f"profile.{field}[{index}]")
            if "url" in entry:
                check_url(entry["url"], f"profile.{field}[{index}].url")
    require({item["id"] for item in profile["interests"]} == TOPICS,
            "profile.interests must define the three publication topics")
    seen = set()
    for pub in publications:
        require(isinstance(pub, dict), "each publication must be an object")
        for field in ("id", "title", "venue_short", "venue", "type", "summary"):
            text_field(pub, field, "publication")
        pid = pub["id"]
        require(re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", pid) is not None,
                f"{pid}: invalid publication id")
        require(pid not in seen, f"{pid}: duplicate publication id")
        seen.add(pid)
        require(isinstance(pub.get("year"), int) and not isinstance(pub["year"], bool)
                and 1900 <= pub["year"] <= 2100, f"{pid}: invalid year")
        require(pub["type"] in {"preprint", "conference", "journal"},
                f"{pid}: unknown publication type")
        require(isinstance(pub.get("selected"), bool), f"{pid}: selected must be boolean")
        require(isinstance(pub.get("topics"), list) and bool(pub["topics"])
                and set(pub["topics"]).issubset(TOPICS), f"{pid}: invalid topics")
        require(isinstance(pub.get("authors"), list) and bool(pub["authors"]),
                f"{pid}: authors are required")
        for author in pub["authors"]:
            require(isinstance(author, dict), f"{pid}: author must be an object")
            text_field(author, "name", pid)
            for marker in ("equal", "corresponding"):
                require(marker not in author or isinstance(author[marker], bool),
                        f"{pid}: {marker} marker must be boolean")
        require(isinstance(pub.get("links"), list) and bool(pub["links"]),
                f"{pid}: resource links are required")
        for link in pub["links"]:
            require(isinstance(link, dict), f"{pid}: resource link must be an object")
            text_field(link, "label", pid)
            check_url(text_field(link, "url", pid), f"{pid}.links")
        require(isinstance(pub.get("sources"), list) and bool(pub["sources"]),
                f"{pid}: verification sources are required")
        for source in pub["sources"]:
            check_url(source, f"{pid}.sources")
        if pub["type"] == "preprint":
            require("preprint" in pub["venue"].lower(),
                    f"{pid}: preprint must be labelled explicitly")
    require(set(SELECTED).issubset(seen), "a selected publication is missing")
    require(all(pub["selected"] for pub in publications if pub["id"] in SELECTED),
            "selected publication flags disagree with homepage selection")
    for pid, asset in assets.items():
        require(pid in seen and isinstance(asset, dict), f"invalid asset entry: {pid}")
        if asset.get("path") is None:
            continue
        path = local_file(asset["path"], f"{pid} image")
        text_field(asset, "alt", f"{pid} image")
        check_url(text_field(asset, "source_url", pid), f"{pid} image source")
        if "sha256" in asset:
            require(hashlib.sha256(path.read_bytes()).hexdigest() == asset["sha256"],
                    f"{pid}: image differs from the recorded source")
    for path in ("assets/css/academic.css", "assets/js/academic.js",
                 "assets/fonts/academic/CrimsonPro.ttf"):
        local_file(path, "site asset")
    return profile, publications, assets


def link(url: str, label: str, css: str = "") -> str:
    class_attr = f' class="{h(css)}"' if css else ""
    return f'<a href="{h(url)}"{class_attr}>{h(label)}</a>'


def heading(title: str, url: str = "", label: str = "") -> str:
    extra = link(url, label, "section-link") if url else ""
    return f'<div class="section-heading"><h2>{h(title)}</h2>{extra}</div>'


def author_html(pub: dict, profile: dict) -> str:
    parts = []
    for author in pub["authors"]:
        name = h(author["name"])
        if author["name"] in {profile["name"], profile["name_cn"]}:
            name = f"<strong>{name}</strong>"
        if author.get("equal"):
            name += '<sup aria-label="equal contribution">†</sup>'
        if author.get("corresponding"):
            name += '<sup aria-label="corresponding author">*</sup>'
        parts.append(name)
    return ", ".join(parts) + "."


def paper_links(pub: dict) -> str:
    return '<div class="paper-links">' + "".join(
        link(item["url"], item["label"]) for item in pub["links"]
    ) + "</div>"


def paper_html(pub: dict, profile: dict, assets: dict, prefix: str,
               selected: bool = False) -> str:
    main_url = pub["links"][0]["url"]
    classes = "publication selected" if selected else "publication compact"
    acronym = "START++" if pub["id"] == "start-plus-plus" else PROJECT_NAMES.get(pub["id"], "")
    terms = " ".join([pub["title"], pub["id"], acronym, pub["venue"], pub["venue_short"],
                      str(pub["year"]), pub["type"],
                      *(author["name"] for author in pub["authors"])])
    attrs = (f'id="{h(pub["id"])}" class="{classes}" '
             f'data-search="{h(terms)}" data-topics="{h(" ".join(pub["topics"]))}"')
    asset = assets.get(pub["id"], {})
    if asset.get("path"):
        image = (f'<img src="{h(prefix + asset["path"])}" '
                 f'alt="{h(asset["alt"])}" loading="lazy" decoding="async" '
                 f'width="{int(asset["width"])}" height="{int(asset["height"])}">')
    else:
        cover_title = "START++" if pub["id"] == "start-plus-plus" else pub["venue_short"]
        image = (f'<div class="paper-cover" aria-label="{h(cover_title)} publication">'
                 f'<b>{h(cover_title)}</b></div>')
    badge = "Preprint" if pub["type"] == "preprint" else pub["venue_short"]
    visual = (f'<a class="paper-visual" href="{h(main_url)}">{image}'
              f'<span class="paper-visual-label">{h(badge)} · {pub["year"]}</span></a>')
    if pub["type"] == "preprint":
        venue = f'<span class="preprint-label">{h(pub["venue"])}</span>, {pub["year"]}.'
    else:
        short = (f' ({h(pub["venue_short"])})'
                 if pub["venue_short"] != pub["venue"] else "")
        venue = f'<span class="venue-name">{h(pub["venue"])}{short}</span>, {pub["year"]}.'
    summary = f'<p class="paper-summary">{h(pub["summary"])}</p>' if selected else ""
    return (f'<article {attrs}>{visual}<div class="paper-content">'
            f'<h3 class="paper-title">{link(main_url, pub["title"])}</h3>'
            f'<p class="paper-authors">{author_html(pub, profile)}</p>'
            f'<p class="paper-venue">{venue}</p>{summary}{paper_links(pub)}'
            '</div></article>')


def contribution_note() -> str:
    return ('<p class="contribution-note"><sup>†</sup> Equal contribution · '
            '<sup>*</sup> Corresponding author</p>')


def news_html(items: list[dict]) -> str:
    rows = []
    for item in items:
        content = link(item["url"], item["text"]) if item.get("url") else h(item["text"])
        rows.append(f'<li><span class="news-date">{h(item["date"])}</span><span>{content}</span></li>')
    return '<ul class="news-list">' + "".join(rows) + "</ul>"


def honors_html(items: list[dict]) -> str:
    rows = []
    for item in items:
        title = (link("certificates/#" + item["certificate_id"], item["title"])
                 if item.get("certificate_id") else h(item["title"]))
        rows.append(f'<li><span class="honor-year">{h(item["year"])}</span>'
                    f'<span>{title}<small>{h(item["detail"])}</small></span></li>')
    return '<ul class="honor-list">' + ''.join(rows) + '</ul>'


def certificates_content(profile: dict) -> str:
    output = ('<h1 class="page-title">Award Certificates</h1>'
              '<p class="page-intro">' + link('../#honors', 'Back to Honors & Awards') + '</p>')
    for item in profile['honors']:
        if not item.get('certificate_id'):
            continue
        output += (f'<section class="certificate-entry" id="{h(item["certificate_id"])}">'
                   f'<h2>{h(item["title"])}</h2><p>{h(item["year"])} · {h(item["detail"])}</p>'
                   f'<a href="{h("../" + item["certificate_pdf"])}">'
                   f'<img src="{h("../" + item["certificate_image"])}" '
                   f'alt="{h(item["title"])} certificate" loading="lazy"></a>'
                   f'<p>{link("../" + item["certificate_pdf"], "View original PDF")}</p></section>')
    return output


def home_content(profile: dict, publications: list[dict], assets: dict) -> str:
    by_id = {pub["id"]: pub for pub in publications}
    graduation = date.fromisoformat(profile["phd_graduation"] + "-01").strftime("%B %Y")
    interests = '<ul class="research-list">' + "".join(
        f'<li>{link("publications/?topic=" + item["id"], item["title"])}'
        f'<span> — {h(item["detail"])}</span></li>' for item in profile["interests"]
    ) + "</ul>"
    about = (
        '<section class="content-section about" id="about">' + heading("About Me") +
        f'<p>I am a <strong>{h(profile["position"])}</strong> at the '
        f'{link(profile["department_url"], profile["department"])}, '
        f'{link(profile["affiliation_url"], profile["affiliation"])}.</p>'
        '<p>My research focuses on <strong>brain decoding</strong>, '
        '<strong>large multimodal models</strong>, and <strong>domain generalization</strong>. '
        'I study how to learn transferable representations across people, modalities, and domains.</p>'
        f'<p>I received my Ph.D. from Nanjing University in {h(graduation)} under the supervision of '
        '<a href="https://cs.nju.edu.cn/shiyh/">Prof. Yinghuan Shi</a>. '
        'I subsequently joined the School of Computer Science as a Yuxiu Postdoctoral Researcher. '
        'I received my B.Eng. from the '
        '<a href="https://www.ustc.edu.cn/">University of Science and Technology of China</a> in 2020.</p>'
        + interests + '</section>'
    )
    news = '<section class="content-section" id="news">' + heading("Recent News")
    news += news_html(profile["news"][:5])
    if len(profile["news"]) > 5:
        news += ('<details class="more-news"><summary>Earlier news</summary>' +
                 news_html(profile["news"][5:]) + '</details>')
    news += '</section>'
    papers = ('<section class="content-section" id="selected-publications">' +
              heading("Selected Publications", "publications/", "All publications") +
              contribution_note() + '<div class="publication-list">' +
              "\n".join(paper_html(by_id[pid], profile, assets, "", True) for pid in SELECTED) +
              '</div>' + link("publications/", "View the complete publication list", "section-end-link") +
              '</section>')
    experience = ('<section class="content-section" id="experience">' +
                  heading("Experience & Education") + '<ul class="experience-list">')
    for item in profile["experience"]:
        logo = (f'<img class="education-logo" src="{h(item["logo"])}" '
                f'alt="{h(item["institution"])} logo" width="24" height="28">'
                if item.get('logo') else '')
        experience += (f'<li><span class="period">{h(item["period"])}</span><span>'
                       + logo +
                       f'<strong>{h(item["role"])}</strong>'
                       f'<span class="institution">{h(item["institution"])}</span>'
                       f'<small>{h(item["detail"])}</small></span></li>')
    experience += '</ul></section>'
    honors = ('<section class="content-section" id="honors">' +
              heading("Honors & Awards", "certificates/", "View certificates") +
              honors_html(profile["honors"][:5]))
    if len(profile["honors"]) > 5:
        honors += ('<details class="earlier-honors"><summary>Earlier awards</summary>' +
                   honors_html(profile["honors"][5:]) + '</details>')
    honors += '</section>'
    return about + news + papers + experience + honors


def publications_content(profile: dict, publications: list[dict], assets: dict) -> str:
    intro = ('<h1 class="page-title">Publications</h1>'
             '<p class="page-intro">Research on brain decoding, large multimodal models, '
             'and domain generalization. Listed by year.</p>')
    filters = '<div class="publication-tools" data-publication-tools hidden>'
    filters += ('<label class="search-label" for="publication-search">Search publications</label>'
                '<input class="search-field" id="publication-search" type="search" '
                'placeholder="Title, author, venue, or year" autocomplete="off">'
                '<div class="filter-options" role="group" aria-label="Filter by research area">')
    for topic, name in [("all", "All research"), *((item["id"], item["title"]) for item in profile["interests"])]:
        pressed = "true" if topic == "all" else "false"
        filters += f'<button type="button" data-topic="{h(topic)}" aria-pressed="{pressed}">{h(name)}</button>'
    filters += '</div><p class="filter-status" role="status" aria-live="polite"></p></div>'
    years = defaultdict(list)
    for pub in publications:
        years[pub["year"]].append(pub)
    groups = []
    for year in sorted(years, reverse=True):
        groups.append(f'<section class="year-section" aria-labelledby="year-{year}">'
                      f'<h2 class="year-heading" id="year-{year}">{year}</h2>'
                      '<div class="compact-publications">' +
                      "\n".join(paper_html(pub, profile, assets, "../") for pub in years[year]) +
                      '</div></section>')
    return (intro + filters + contribution_note() + "\n".join(groups) +
            '<p class="empty-results" hidden>No publications match your search. '
            'Try a different keyword or research area.</p>')


def projects_content(publications: list[dict], assets: dict) -> str:
    by_id = {pub["id"]: pub for pub in publications}
    output = ('<h1 class="page-title">Projects & Code</h1>'
              '<p class="page-intro">Selected open-source implementations and research resources.</p>'
              '<p class="project-hub-link"><a href="../NJU-BrainDecoding/">NJU Brain Decoding research hub</a></p>')
    for group, ids in PROJECT_GROUPS:
        output += '<section class="project-section"><h2>' + h(group) + '</h2>'
        for pid in ids:
            pub = by_id[pid]
            require(any(item["label"] in {"Code", "Resources"} for item in pub["links"]),
                    f"{pid}: no verified repository link for the project")
            asset = assets.get(pid, {})
            image = ""
            classes = "project"
            if asset.get("path"):
                image = (f'<img class="project-image" src="{h("../" + asset["path"])}" '
                         f'alt="{h(asset["alt"])}" loading="lazy" decoding="async" '
                         f'width="{int(asset["width"])}" height="{int(asset["height"])}">')
            else:
                classes += " project-no-image"
            output += (f'<article class="{classes}" id="{h(pid)}">{image}<div>'
                       f'<h3>{h(PROJECT_NAMES[pid])}</h3><p>{h(pub["summary"])}</p>'
                       f'{paper_links(pub)}</div></article>')
        output += '</section>'
    return output


def service_content(profile: dict) -> str:
    output = ('<h1 class="page-title">Academic Service</h1>'
              '<p class="page-intro">Peer review for conferences and journals.</p>'
              '<section class="content-section">' + heading("Conference Reviewer") +
              '<ul class="service-list">')
    for item in profile["conference_service"]:
        output += (f'<li><strong>{h(item["short"])}</strong> — {h(item["name"])}'
                   f'<span>{h(item["years"])}</span></li>')
    output += '</ul></section><section class="content-section">' + heading("Journal Reviewer")
    output += '<ul class="service-list">'
    for item in profile["journal_service"]:
        output += f'<li>{h(item["name"])} <strong>({h(item["short"])})</strong></li>'
    output += '</ul></section>'
    output += ('<aside class="contact-note"><p>For research enquiries, please contact '
               + link("mailto:" + profile["email"], profile["email"]) + '.</p></aside>')
    return output


def layout(profile: dict, page: str, body: str) -> str:
    prefix = "" if page == "home" else "../"
    home = "./" if page == "home" else "../"
    route = "" if page == "home" else page + "/"
    label = {"home": "", "publications": "Publications", "projects": "Projects", "service": "Academic Service", "certificates": "Award Certificates"}[page]
    title = profile["name"] + (" | " + label if label else " | " + profile["affiliation"])
    canonical = profile["url"].rstrip("/") + "/" + route
    nav = []
    for key, name, url in (("home", "Home", home),
                           ("publications", "Publications", prefix + "publications/"),
                           ("projects", "Projects", prefix + "projects/"),
                           ("experience", "Experience", home + "#experience"),
                           ("service", "Service", prefix + "service/")):
        current = ' aria-current="page"' if key == page else ""
        nav.append(f'<li><a href="{h(url)}"{current}>{h(name)}</a></li>')
    person = {
        "@context": "https://schema.org", "@type": "Person",
        "name": profile["name"], "alternateName": profile["name_cn"],
        "url": profile["url"], "image": profile["url"].rstrip("/") + "/" + profile["photo"],
        "jobTitle": profile["position"],
        "affiliation": {"@type": "CollegeOrUniversity", "name": profile["affiliation"],
                        "url": profile["affiliation_url"]},
        "sameAs": [profile["scholar"], profile["github"]],
        "knowsAbout": [item["title"] for item in profile["interests"]],
    }
    schema = json.dumps(person, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    year = profile["updated"][:4]
    profile_heading = "h1" if page == "home" else "h2"
    verification = (f'<meta name="google-site-verification" content="{h(profile["google_verify"])}">'
                    if profile.get("google_verify") else '')
    return f'''<!doctype html>
<!-- Generated by scripts/build_site.py. Edit site/*.json and rebuild. -->
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{h(title)}</title>
  <meta name="description" content="{h(profile["description"])}">
  <meta name="author" content="{h(profile["name"])}">
  {verification}
  <link rel="canonical" href="{h(canonical)}">
  <meta property="og:type" content="website">
  <meta property="og:title" content="{h(title)}">
  <meta property="og:description" content="{h(profile["description"])}">
  <meta property="og:url" content="{h(canonical)}">
  <meta property="og:image" content="{h(profile["url"].rstrip('/') + '/' + profile["photo"])}">
  <meta name="twitter:card" content="summary">
  <meta name="theme-color" content="#183a54">
  <link rel="icon" href="{prefix}assets/images/favicon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="{prefix}assets/css/academic.css">
  <script>document.documentElement.classList.add('js');</script>
  <script type="application/ld+json">{schema}</script>
  <script src="{prefix}assets/js/academic.js" defer></script>
</head>
<body>
  <a class="skip-link" href="#main-content">Skip to content</a>
  <header class="masthead">
    <nav class="nav-inner" aria-label="Main navigation">
      <a class="site-name" href="{home}">{h(profile["name"])}</a>
      <button class="nav-toggle" type="button" aria-controls="primary-navigation" aria-expanded="false">
        <svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M2 5h16M2 10h16M2 15h16"/></svg>
        Menu
      </button>
      <ul class="nav-links" id="primary-navigation">{''.join(nav)}</ul>
    </nav>
  </header>
  <div class="page-shell">
    <aside class="profile" aria-label="About {h(profile["name"])}">
      <img class="portrait" src="{h(prefix + profile["photo"])}" alt="Portrait of {h(profile["name"])}" width="174" height="174" fetchpriority="high">
      <div class="profile-info">
        <{profile_heading} class="profile-name">{h(profile["name"])}</{profile_heading}>
        <p class="name-cn" lang="zh-CN">{h(profile["name_cn"])}</p>
        <p class="position">{h(profile["position"])}</p>
        <p class="position-cn" lang="zh-CN">{h(profile["position_cn"])}</p>
        <p class="affiliation">{link(profile["department_url"], profile["department"])}</p>
        <p class="affiliation university">{link(profile["affiliation_url"], profile["affiliation"])}</p>
        <hr class="profile-divider">
        {link('mailto:' + profile["email"], profile["email"], 'profile-email')}
        <div class="social-links">{link(profile["scholar"], 'Google Scholar')}{link(profile["github"], 'GitHub')}</div>
        <p class="location">Nanjing, China</p>
      </div>
    </aside>
    <main class="content" id="main-content" tabindex="-1">
      {body}
      <footer class="footer">
        <p>© {year} {h(profile["name"])} · Updated {h(profile["updated"])}</p>
        <p>Design inspired by <a href="https://github.com/yaoyao-liu/minimal-light">Minimal Light</a> · <a href="https://github.com/lingeringlight/lingeringlight.github.io">Source</a></p>
      </footer>
    </main>
  </div>
</body>
</html>
'''


class DocumentLinks(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.ids: set[str] = set()
        self.links: list[tuple[str, str]] = []
        self.duplicates: list[str] = []

    def handle_starttag(self, tag: str, attributes: list[tuple[str, str | None]]) -> None:
        attrs = dict(attributes)
        if attrs.get("id"):
            if attrs["id"] in self.ids:
                self.duplicates.append(attrs["id"])
            self.ids.add(attrs["id"])
        for attr in ("href", "src"):
            if attrs.get(attr):
                self.links.append((tag, attrs[attr]))


def validate_generated(outputs: dict[str, str]) -> None:
    documents = {}
    for path, content in outputs.items():
        if not path.endswith(".html"):
            continue
        parser = DocumentLinks()
        parser.feed(content)
        require(not parser.duplicates, f"{path}: duplicate HTML ids {parser.duplicates}")
        documents[(ROOT / path).resolve()] = parser
    for source_path, parser in documents.items():
        for tag, value in parser.links:
            parsed = urlsplit(value)
            if parsed.scheme or parsed.netloc:
                require(parsed.scheme in {"http", "https", "mailto"},
                        f"{source_path.name}: unsafe URL scheme in {value}")
                continue
            if not parsed.path:
                target = source_path
            else:
                target = ((ROOT if parsed.path.startswith("/") else source_path.parent)
                          / unquote(parsed.path).lstrip("/")).resolve()
                if parsed.path.endswith("/") or target.is_dir():
                    target /= "index.html"
            require(target.is_relative_to(ROOT), f"local reference escapes site: {value}")
            require(target in documents or target.is_file(),
                    f"{source_path.relative_to(ROOT)}: missing local reference {value}")
            if parsed.fragment and target in documents:
                require(unquote(parsed.fragment) in documents[target].ids,
                        f"{source_path.relative_to(ROOT)}: unknown anchor {value}")


def build(profile: dict, publications: list[dict], assets: dict) -> dict[str, str]:
    outputs = {
        "index.html": layout(profile, "home", home_content(profile, publications, assets)),
        "publications/index.html": layout(profile, "publications", publications_content(profile, publications, assets)),
        "projects/index.html": layout(profile, "projects", projects_content(publications, assets)),
        "service/index.html": layout(profile, "service", service_content(profile)),
        "certificates/index.html": layout(profile, "certificates", certificates_content(profile)),
    }
    urls = "\n".join(
        f'  <url><loc>{xml_escape(profile["url"].rstrip("/") + "/" + route)}</loc>'
        f'<lastmod>{xml_escape(profile["updated"])}</lastmod></url>'
        for route in ("", "publications/", "projects/", "service/", "certificates/")
    )
    outputs["sitemap.xml"] = ('<?xml version="1.0" encoding="UTF-8"?>\n'
                              '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                              + urls + '\n</urlset>\n')
    validate_generated(outputs)
    return outputs


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="validate without writing; fail on outdated HTML")
    args = parser.parse_args()
    try:
        profile, publications, assets = load_content()
        outputs = build(profile, publications, assets)
        if args.check:
            stale = [path for path, content in outputs.items()
                     if not (ROOT / path).exists()
                     or (ROOT / path).read_text(encoding="utf-8") != content]
            if stale:
                print("Generated files are missing or out of date: " + ", ".join(stale), file=sys.stderr)
                print("Run python3 scripts/build_site.py", file=sys.stderr)
                return 1
            print(f"Validated {len(publications)} publications, all local references, and {len(outputs)} generated files.")
        else:
            for path, content in outputs.items():
                destination = ROOT / path
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_text(content, encoding="utf-8")
            print(f"Built {len(outputs)} files from {len(publications)} publications.")
    except (ValueError, OSError, KeyError, TypeError) as error:
        print(f"Build failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
