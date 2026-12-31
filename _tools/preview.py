"""MisoWorks サイトの「下見」用の道具(Claude Code 用。運用者は使わなくてよい)

この PC には Ruby / Jekyll が入っていないので、Jekyll の動きを Python でまねて、
サイトを組み立てて確かめるための道具。本番は GitHub Pages(本物の Jekyll)が組み立てる。
このサイトで使っている書き方だけに対応している(Jekyll の全部ではない)。

使い方(python-liquid・markdown・pyyaml が入った Python で):
  python _tools/preview.py build  <出力先>     … 組み立てる(出力先/misoworks-site/ にできる)
  python _tools/preview.py check  <出力先>     … 組み立てたサイトの中のリンク切れを調べる
  python _tools/preview.py serve  <出力先>     … http://localhost:8000/misoworks-site/ で見られるようにする

「_」で始まるフォルダは Jekyll がサイトに含めないので、この道具は公開されない。
"""
import datetime as dt
import http.server
import os
import re
import shutil
import sys
from html.parser import HTMLParser
from urllib.parse import urlparse, unquote

import markdown as md_lib
import yaml
from liquid import Environment

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JST = dt.timezone(dt.timedelta(hours=9))


# ---------- 読み込み ----------
def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def split_front_matter(text):
    if not text.startswith("---"):
        return None, text
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n?(.*)$", text, re.S)
    if not m:
        return None, text
    return (yaml.safe_load(m.group(1)) or {}), m.group(2)


def inline_includes(text, seen=()):
    """{% include 名前.html %} を、_includes の中身に置き換える(Jekyll の include は同じ変数を共有するので、これで同じ動きになる)"""
    def rep(m):
        name = m.group(1)
        if name in seen:
            raise RuntimeError("include がループしている: " + name)
        return inline_includes(read(os.path.join(ROOT, "_includes", name)), seen + (name,))
    return re.sub(r"{%-?\s*include\s+([\w.\-/]+)\s*-?%}", rep, text)


# ---------- Jekyll のフィルターのまね ----------
def make_env(config):
    env = Environment()
    baseurl = (config.get("baseurl") or "").rstrip("/")
    url = (config.get("url") or "").rstrip("/")

    def relative_url(v):
        v = "" if v is None else str(v)
        if re.match(r"^[a-z]+:", v):
            return v
        if not v.startswith("/"):
            v = "/" + v
        return baseurl + v

    def absolute_url(v):
        v = relative_url(v)
        return v if re.match(r"^[a-z]+:", v) else url + v

    def to_dt(v):
        if isinstance(v, dt.datetime):
            return v
        if isinstance(v, dt.date):
            return dt.datetime(v.year, v.month, v.day, tzinfo=JST)
        if v == "now":
            return dt.datetime.now(JST)
        return dt.datetime.fromisoformat(str(v))

    def date(v, fmt):
        d = to_dt(v)
        fmt = fmt.replace("%-m", str(d.month)).replace("%-d", str(d.day))
        return d.strftime(fmt)

    def date_to_xmlschema(v):
        return to_dt(v).isoformat()

    def where(seq, key, value):
        return [x for x in (seq or []) if isinstance(x, dict) and x.get(key) == value]

    def markdownify(v):
        return render_md(str(v or ""))

    # python-liquid 3 は、フィルターの最初の引数に「文脈」を渡してくるので、それを捨てて呼ぶ
    def wrap(f):
        return lambda _ctx, *args, **kwargs: f(*args, **kwargs)

    for name, f in [("relative_url", relative_url), ("absolute_url", absolute_url), ("date", date),
                    ("where", where), ("markdownify", markdownify),
                    ("date_to_xmlschema", date_to_xmlschema)]:
        env.filters[name] = wrap(f)
    return env


def render_md(text):
    return md_lib.markdown(text, extensions=["extra", "sane_lists"])


# ---------- 組み立て ----------
def build(out):
    config = yaml.safe_load(read(os.path.join(ROOT, "_config.yml")))
    baseurl = (config.get("baseurl") or "").strip("/")
    dest = os.path.join(out, baseurl)
    # 出力先の中身だけを消す(フォルダそのものは残す。serve で使っている最中でも組み立て直せるように)
    os.makedirs(out, exist_ok=True)
    for name in os.listdir(out):
        p = os.path.join(out, name)
        shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
    os.makedirs(dest)
    env = make_env(config)

    data = {}
    for name in os.listdir(os.path.join(ROOT, "_data")):
        if name.endswith(".yml"):
            data[name[:-4]] = yaml.safe_load(read(os.path.join(ROOT, "_data", name)))

    # 記事
    posts = []
    pdir = os.path.join(ROOT, "_posts")
    for name in sorted(os.listdir(pdir)):
        m = re.match(r"^(\d{4})-(\d{2})-(\d{2})-(.+)\.(md|markdown|html)$", name)
        if not m:
            print("[注意] 記事のファイル名の形が違うので無視:", name)
            continue
        fm, body = split_front_matter(read(os.path.join(pdir, name)))
        y, mo, d, slug, ext = m.groups()
        date = dt.datetime(int(y), int(mo), int(d), tzinfo=JST)
        url = config["permalink"].replace(":year", y).replace(":month", mo).replace(":day", d).replace(":title", slug)
        post = dict(fm or {}, date=date, url=url, path="_posts/" + name, _body=body, _ext=ext, _src=name)
        posts.append(post)
    posts.sort(key=lambda p: p["date"], reverse=True)
    for i, p in enumerate(posts):
        p["next"] = posts[i - 1] if i > 0 else None          # 新しい記事
        p["previous"] = posts[i + 1] if i + 1 < len(posts) else None  # 古い記事

    pages = []  # site.pages(下で集めてから組み立てる。sitemap.xml が使う)
    site = dict(config, data=data, posts=posts, pages=pages, time=dt.datetime.now(JST))
    excludes = set(config.get("exclude") or [])

    def render_page(page, body, ext):
        text = inline_includes(body)
        # 本物の Jekyll(Liquid 4)は comment の中の {% … %} も読んでしまい、for などがあると組み立てが失敗する
        # (2026-12-02 に一度失敗した)。python-liquid はここを読み飛ばすので、自分で調べて止める
        for m in re.finditer(r"{%-?\s*comment\s*-?%}(.*?){%-?\s*endcomment\s*-?%}", text, re.S):
            if "{%" in m.group(1) or "{{" in m.group(1):
                raise RuntimeError(f"comment の中に Liquid の書き方がある({page.get('url')}): " + m.group(1).strip()[:80])
        content = env.parse(text).render({"site": site, "page": page})
        if ext in ("md", "markdown"):
            content = render_md(content)
        layout = page.get("layout")
        while layout:
            fm, lbody = split_front_matter(read(os.path.join(ROOT, "_layouts", layout + ".html")))
            content = env.parse(inline_includes(lbody)).render({"site": site, "page": page, "content": content})
            layout = (fm or {}).get("layout")
        return content

    def write(url, html):
        rel = url.lstrip("/")
        if rel == "" or rel.endswith("/"):
            rel += "index.html"
        path = os.path.join(dest, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(html)

    for p in posts:
        page = dict(p, layout=p.get("layout", "post"))
        p["content"] = None
        write(p["url"], render_page(page, p["_body"], p["_ext"]))

    todo = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        rel_dir = os.path.relpath(dirpath, ROOT)
        dirnames[:] = [d for d in dirnames if not d.startswith(("_", "."))]
        for name in filenames:
            if name.startswith(("_", ".")) or (rel_dir == "." and name in excludes):
                continue
            src = os.path.join(dirpath, name)
            rel = os.path.normpath(os.path.join(rel_dir, name)).replace(os.sep, "/")
            ext = name.rsplit(".", 1)[-1].lower()
            fm = None
            if ext in ("html", "md", "markdown", "xml", "txt"):
                fm, body = split_front_matter(read(src))
            if fm is None:
                os.makedirs(os.path.dirname(os.path.join(dest, rel)), exist_ok=True)
                shutil.copy2(src, os.path.join(dest, rel))
                continue
            url = fm.get("permalink")
            if not url:
                url = "/" + rel
                if url.endswith("/index.html"):
                    url = url[: -len("index.html")]
                elif ext in ("md", "markdown"):
                    url = url.rsplit(".", 1)[0] + ".html"
            page = dict(fm, url=url, path=rel)
            pages.append(page)
            todo.append((page, body, ext))
    for page, body, ext in todo:
        write(page["url"], render_page(page, body, ext))
    print("組み立てた:", dest)


# ---------- リンク切れの確認 ----------
class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.found = []

    def handle_starttag(self, tag, attrs):
        for k, v in attrs:
            if k in ("href", "src") and v:
                self.found.append(v)


def check(out):
    config = yaml.safe_load(read(os.path.join(ROOT, "_config.yml")))
    base = "/" + (config.get("baseurl") or "").strip("/")
    bad, external = [], set()
    for dirpath, _, filenames in os.walk(out):
        for name in filenames:
            if not name.endswith(".html"):
                continue
            path = os.path.join(dirpath, name)
            p = Links()
            p.feed(read(path))
            page = os.path.relpath(path, out).replace(os.sep, "/")
            for link in p.found:
                u = urlparse(link)
                if u.scheme in ("http", "https"):
                    external.add(link)
                    continue
                if u.scheme == "mailto" or link.startswith("#"):
                    continue
                target = unquote(u.path)
                if not target.startswith(base + "/"):
                    bad.append((page, link, "baseurl で始まっていない"))
                    continue
                fs = os.path.join(out, target.lstrip("/"))
                if target.endswith("/"):
                    fs = os.path.join(fs, "index.html")
                if not os.path.exists(fs):
                    bad.append((page, link, "ファイルがない"))
    print("サイトの中のリンク:", "すべて OK" if not bad else f"{len(bad)} 件の問題")
    for b in bad:
        print("  ", *b)
    print("外へのリンク:")
    for e in sorted(external):
        print("  ", e)
    return not bad


def serve(out, port=8000):
    os.chdir(out)
    print(f"http://localhost:{port}/ で開けます(止めるときは Ctrl+C)")
    http.server.ThreadingHTTPServer(("127.0.0.1", port), http.server.SimpleHTTPRequestHandler).serve_forever()


if __name__ == "__main__":
    cmd, out = sys.argv[1], os.path.abspath(sys.argv[2])
    if cmd == "build":
        build(out)
    elif cmd == "check":
        sys.exit(0 if check(out) else 1)
    elif cmd == "serve":
        serve(out)
