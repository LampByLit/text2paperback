import re
import urllib.request

html = urllib.request.urlopen("https://lampbylit.com/magazine/", timeout=15).read().decode(
    "utf-8", "replace"
)
for m in re.findall(r'href="([^"]+(?:icon|favicon|logo)[^"]*)"', html, re.I):
    print("link", m)
for m in re.findall(r"https://lampbylit\.com[^\s\"'>]+\.(?:png|ico|svg|webp)", html):
    print("asset", m)

urls = [
    "https://lampbylit.com/favicon.ico",
    "https://lampbylit.com/apple-touch-icon.png",
]
for u in urls:
    try:
        r = urllib.request.urlopen(u, timeout=10)
        print(u, getattr(r, "status", 200), r.headers.get("content-type"), r.headers.get("content-length"))
    except Exception as e:
        print(u, "ERR", e)