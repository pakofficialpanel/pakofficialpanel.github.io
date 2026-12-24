#!/usr/bin/env python3
"""Validate page metadata, canonical URLs, sitemap and internal links before publication."""
from pathlib import Path
from html.parser import HTMLParser
import json
from urllib.parse import urlsplit, urljoin, unquote
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://pakofficialpanel.github.io"
class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title = ""
        self._title = False
        self.canon = []
        self.desc = []
        self.og = {}
        self.twitter = {}
        self.robots = ""
        self.h1 = 0
        self.links = []
        self.ids = set()
        self.ld = []
        self._json = None
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get("id"): self.ids.add(a["id"])
        if tag == "title": self._title = True
        if tag == "h1": self.h1 += 1
        if tag == "link" and "canonical" in a.get("rel","").split(): self.canon.append(a.get("href",""))
        if tag == "meta":
            name = a.get("name","").lower()
            prop = a.get("property","").lower()
            if name == "description": self.desc.append(a.get("content",""))
            if name == "robots": self.robots = a.get("content","")
            if prop.startswith("og:"): self.og[prop] = a.get("content","")
            if name.startswith("twitter:"): self.twitter[name] = a.get("content","")
        if tag in ("a","link") and a.get("href"): self.links.append(a["href"])
        if tag in ("img","script") and a.get("src"): self.links.append(a["src"])
        if tag == "script" and a.get("type") == "application/ld+json": self._json = ""
    def handle_data(self, data):
        if self._title: self.title += data
        if self._json is not None: self._json += data
    def handle_endtag(self, tag):
        if tag == "title": self._title = False
        if tag == "script" and self._json is not None:
            self.ld.append(json.loads(self._json)); self._json = None
def canonical(p):
    rel = p.relative_to(ROOT).as_posix()
    return BASE + "/" + (rel.removesuffix("index.html") if rel.endswith("index.html") else rel)
def localfile(path):
    v = ROOT / unquote(path).lstrip("/")
    if v.is_dir(): v = v / "index.html"
    return v
def main():
    pages = sorted(ROOT.rglob("*.html"))
    parsed = {}
    issues = []
    for p in pages:
        a = Page()
        try: a.feed(p.read_text(encoding="utf-8"))
        except Exception as exc: issues.append(f"{p}: HTML/schema: {exc}"); continue
        parsed[p] = a
    live = {canonical(p) for p in parsed if p.name != "404.html"}
    sitemap = [e.text for e in ET.parse(ROOT/"sitemap.xml").getroot().iter() if e.tag.endswith("}loc")]
    if set(sitemap) != live or len(sitemap) != len(live):
        issues.append("Sitemap must contain exactly one URL for each indexable page")
    titles, descriptions = {}, {}
    for p,a in parsed.items():
        u = canonical(p)
        rel = p.relative_to(ROOT)
        if a.canon != [u]: issues.append(f"{rel}: wrong or duplicate canonical")
        if a.h1 != 1: issues.append(f"{rel}: expected exactly one H1")
        if not a.title.strip() or len(a.desc) != 1 or not a.desc[0].strip(): issues.append(f"{rel}: missing title or description")
        elif p.name != "404.html":
            if a.title in titles: issues.append(f"{rel}: duplicate title")
            titles[a.title] = rel
            if a.desc[0] in descriptions: issues.append(f"{rel}: duplicate description")
            descriptions[a.desc[0]] = rel
            if "noindex" in a.robots.lower(): issues.append(f"{rel}: indexed page set noindex")
        if p.name == "404.html" and "noindex" not in a.robots.lower(): issues.append("404 must be noindex")
        if a.og.get("og:url") != u or a.og.get("og:title") != a.title or (a.desc and a.og.get("og:description") != a.desc[0]):
            issues.append(f"{rel}: inconsistent social metadata")
        if a.twitter.get("twitter:title") != a.title or (a.desc and a.twitter.get("twitter:description") != a.desc[0]):
            issues.append(f"{rel}: inconsistent Twitter metadata")
        for href in a.links:
            if href.startswith(("mailto:","tel:","javascript:","data:")): continue
            h = urlsplit(urljoin(u,href))
            if h.hostname != "pakofficialpanel.github.io": continue
            target = localfile(h.path)
            if not target.is_file(): issues.append(f"{rel}: broken local link {href}")
            elif h.fragment and target in parsed and unquote(h.fragment) not in parsed[target].ids: issues.append(f"{rel}: broken fragment {href}")
    guides = [canonical(p) for p in parsed if p.parent.parent.name=="guides" and p.name=="index.html"]
    index = parsed[ROOT/"guides/index.html"]
    links = {urljoin(BASE+"/guides/",h) for h in index.links}
    for g in guides:
        if g not in links: issues.append(f"Guide not linked in index: {g}")
    print(f"Checked {len(parsed)} HTML files; {len(live)} indexable URLs; {len(sitemap)} sitemap entries; {len(guides)} article pages.")
    for i in issues: print("ERROR:",i)
    if issues: raise SystemExit(1)
    print("PASS: canonical, unique titles/descriptions, OG/Twitter, JSON-LD syntax, sitemap, guide listing, internal paths and fragments.")
if __name__=="__main__":main()
