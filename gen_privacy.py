#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成隐私政策三语页面（zh / en / ja）。

⚠️ 2026-12-09 之前：en/ 与 ja/ 的正文**根本没翻译**（还是中文）→ 本脚本统一生成。
正文文案在 privacy_text.py 里（含 iCloud 同步 / 公网 IP 查询的如实说明）。
"""
import io, os, re

ROOT = os.path.dirname(os.path.abspath(__file__))
import privacy_text as PT

# 复用现有页面的 <style>（不重写样式）
BASE = io.open(os.path.join(ROOT, "privacy.html"), encoding="utf-8").read()
STYLE = re.search(r"<style>(.*?)</style>", BASE, re.S).group(1)

META = {
    "zh": ("zh-CN", "privacy.html", "index.html", "← 返回首页"),
    "en": ("en", "en/privacy.html", "../index.html", "← Back to home"),
    "ja": ("ja", "ja/privacy.html", "../index.html", "← ホームに戻る"),
}
LANGS = {
    "zh": [("中文", "privacy.html"), ("EN", "en/privacy.html"), ("日本語", "ja/privacy.html")],
    "en": [("中文", "../privacy.html"), ("EN", "en/privacy.html"), ("日本語", "../ja/privacy.html")],
    "ja": [("中文", "../privacy.html"), ("EN", "../en/privacy.html"), ("日本語", "ja/privacy.html")],
}
TEXT = {"zh": PT.ZH, "en": PT.EN, "ja": PT.JA}


def build(tag):
    d = TEXT[tag]
    lang, path, home, back = META[tag]
    sw = "".join('<a href="%s"%s>%s</a>' % (href, ' class="on"' if name == cur else "", name)
                 for name, href in LANGS[tag]
                 for cur in [dict(LANGS[tag])[name]])
    secs = []
    for title, items in d["sections"]:
        lis = "".join("<li>%s</li>" % x for x in items)
        secs.append('<section><h2>%s</h2><b class="lead">%s</b><ul>%s</ul></section>'
                    % (title, items[0], "".join("<li>%s</li>" % x for x in items[1:])))
    html = """<!DOCTYPE html>
<html lang="%s">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>%s · PX Remote</title>
<meta name="description" content="PX Remote privacy policy — no developer servers, no tracking SDK, data stays on your device.">
<meta name="theme-color" content="#0a0d16">
<link rel="alternate" hreflang="zh-Hans" href="https://len0day.github.io/pxremote-site/privacy.html">
<link rel="alternate" hreflang="en" href="https://len0day.github.io/pxremote-site/en/privacy.html">
<link rel="alternate" hreflang="ja" href="https://len0day.github.io/pxremote-site/ja/privacy.html">
<link rel="canonical" href="https://len0day.github.io/pxremote-site/%s">
<style>%s</style>
</head>
<body>
<nav><div class="wrap">
  <a class="brand" href="%s">
    <svg viewBox="0 0 24 24" fill="none" stroke="#2e8fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="2.5" y="6.5" width="19" height="11" rx="5.5"/><path d="M8.5 10v4M6.5 12h4"/><circle cx="16" cy="11" r="1.1" fill="#2e8fff" stroke="none"/><circle cx="18.2" cy="13.2" r="1.1" fill="#2e8fff" stroke="none"/></svg>
    PX Remote
  </a>
  <div class="navright">
    <a class="home" href="%s">%s</a>
    <div class="langsw">%s</div>
  </div>
</div></nav>
<header class="wrap">
  <div class="kicker">PRIVACY POLICY</div>
  <h1>%s</h1>
  <div class="updated">%s</div>
</header>
<main class="wrap">
%s
<section><h2>Contact</h2><p>%s</p></section>
</main>
<footer><div class="wrap">© 2026 len0day · PX Remote</div></footer>
</body>
</html>
""" % (lang, d["h1"], path, STYLE, home, home, back, sw, d["h1"], d["date"],
       "\n".join(secs), d["contact"])
    out = os.path.join(ROOT, path)
    io.open(out, "w", encoding="utf-8").write(html)
    print("wrote", out, len(html))


for t in ("zh", "en", "ja"):
    build(t)
