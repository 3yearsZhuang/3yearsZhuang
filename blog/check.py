"""Check a static project site using only Python's standard library."""
from html.parser import HTMLParser
from pathlib import Path
import json
import sys
from urllib.parse import unquote, urljoin, urlsplit
from xml.etree import ElementTree

SITE = "https://3yearszhuang.github.io/3yearsZhuang/"


class Links(HTMLParser):
    def __init__(self, page):
        super().__init__()
        self.page = page

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if attributes.get("id") == "music-manager-config":
            self.music = json.loads(attributes["data-config"])
        for key, value in attrs:
            if value and key in ("href", "src", "poster") and not value.startswith(("#", "data:")):
                check_url(urljoin(self.page, value))


def check_url(url):
    parsed = urlsplit(url)
    site = urlsplit(SITE)
    if parsed.netloc != site.netloc:
        return
    path = unquote(parsed.path)
    if not path.startswith(site.path):
        raise ValueError(f"Link outside the project: {url}")
    file = (root / path.removeprefix(site.path)).resolve()
    if file.is_dir():
        file /= "index.html"
    if not file.is_relative_to(root) or not file.is_file():
        raise ValueError(f"Missing file: {url}")


def check_music(config):
    source = config["meting"]
    if (config["mode"] != "hybrid" or source["server"] != "netease"
            or source["type"] != "playlist" or not str(source["id"]).isdigit()
            or config["mizukicanfly"]["enabled"]):
        raise ValueError("Expected a public NetEase playlist with local fallback")
    tracks = config["localPlaylist"]
    if len(tracks) < 2:
        raise ValueError("Missing local backup tracks")
    for track in tracks:
        for key in ("url", "pic"):
            url = urljoin(SITE, track[key])
            if not url.startswith(SITE):
                raise ValueError(f"Expected local music asset: {url}")
            check_url(url)


if __name__ == "__main__":
    root = Path(sys.argv[1]).resolve()
    for name in ("index.html", "404.html", ".nojekyll", "pagefind/pagefind.js",
                 "about/", "acgn/", "albums/", "archive/", "booknav/", "categories/",
                 "devices/", "diary/", "dynamic/", "friends/", "gallery/", "guestbook/",
                 "music/", "projects/", "search/", "skills/", "tags/", "timeline/",
                 "rss/", "atom/", "rss.xml", "atom.xml", "sitemap-index.xml", "robots.txt", "llms.txt"):
        check_url(SITE + name)
    for name in ("api/allPostMeta.json", "api/calendar-data.json", "api/dynamic.json", "anime-list.json"):
        json.loads((root / name).read_text())
    for post in json.loads((root / "api/allPostMeta.json").read_text()):
        if post.get("password"):
            raise ValueError(f"Protected post in public export: {post['id']}")
        check_url(SITE + "posts/" + post["id"] + "/")
    check_url(SITE + "favicon/cat.png")
    search_page = (root / "search/index.html").read_text()
    if "data-site-search-page" not in search_page or "AdvancedSearch" in search_page:
        raise ValueError("The search page must use the shared search dialog")
    pages = list(root.rglob("*.html"))
    for page in pages:
        text = page.read_text()
        if 'id="copyright-year"' in text or '<span>Powered by</span>' in text:
            raise ValueError(f"Unexpected default theme footer in {page}")
        if "127.0.0.1:8000" in text or "://firefly.cuteleaf.cn" in text:
            raise ValueError(f"Development URL in {page.name}")
        if 'id="search-switch"' in text:
            if 'data-icon="cat"' not in text or '/favicon/cat.png' not in text:
                raise ValueError(f"Missing site logo or favicon in {page}")
            if text.count('<dialog id="site-search"') != 1 or 'id="search-options"' not in text:
                raise ValueError(f"Missing or duplicate site search in {page}")
        parser = Links(SITE + page.relative_to(root).as_posix())
        parser.feed(text)
        if page == root / "index.html":
            check_music(parser.music)
    for xml in root.glob("*.xml"):
        for node in ElementTree.parse(xml).iter():
            if node.tag.split("}")[-1] in ("loc", "link"):
                url = node.get("href") or node.text or ""
                if not url.startswith(SITE):
                    raise ValueError(f"Unexpected subscription or sitemap URL: {url}")
                check_url(url)
    print(f"Verified {len(pages)} pages, feeds, sitemap and local assets under {SITE}")
