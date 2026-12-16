import glob, json, os
from datetime import datetime, timezone
from email.utils import format_datetime
from xml.sax.saxutils import escape

GITHUB_USER = "chineseclassicsunfolded"
REPO_NAME = "ccu-podcast-rss"
BASE_PAGES_URL = f"https://{GITHUB_USER}.github.io/{REPO_NAME}"
OWNER_EMAIL = "chineseclassicsunfolded@gmail.com"  # <-- 請改為你的真實 Email（收 Spotify 驗證碼用）

COVER_URL = f"{BASE_PAGES_URL}/covers/show_cover.jpg"

SHOWS = {
    "en": {
        "title": "Chinese Classics Unfolded",
        "link": "https://www.youtube.com/@chineseclassicsunfolded",
        "desc": "Exploring how ancient Chinese philosophy responds to modern life.",
        "lang": "en-gb",
        "author": "Chinese Classics Unfolded",
        "cover": COVER_URL,
        "category": "Society &amp; Culture",
    },
    "zh-tw": {
        "title": "解讀中國經典｜國語",
        "link": "https://www.youtube.com/channel/UC1v5Blft7mdDegExFsPDv5A",
        "desc": "以中國經典古籍與歷史故事，回應現代人的生活煩惱。",
        "lang": "zh-tw",
        "author": "解讀中國經典",
        "cover": COVER_URL,
        "category": "Society &amp; Culture",
    },
    "zh-hk": {
        "title": "解讀中國經典｜粵語",
        "link": "https://www.youtube.com/channel/UC1v5Blft7mdDegExFsPDv5A",
        "desc": "以廣東話細說中國經典古籍，回應現代人嘅生活煩惱。",
        "lang": "zh-hk",
        "author": "解讀中國經典",
        "cover": COVER_URL,
        "category": "Society &amp; Culture",
    },
}

now = datetime.now(timezone.utc)
os.makedirs("docs", exist_ok=True)

for code, cfg in SHOWS.items():
    published = []
    for path in glob.glob(f"episodes/{code}/*.json"):
        with open(path, encoding="utf-8") as f:
            ep = json.load(f)
        pub_dt = datetime.fromisoformat(ep["publish_at"])
        if pub_dt.astimezone(timezone.utc) <= now:
            ep["_dt"] = pub_dt
            published.append(ep)

    published.sort(key=lambda x: x["_dt"], reverse=True)

    items_xml = []
    for ep in published:
        img_tag = f'<itunes:image href="{escape(ep["image_url"])}" />' if ep.get("image_url") else ""
        items_xml.append(f"""    <item>
      <title>{escape(ep["title"])}</title>
      <description><![CDATA[{ep["description"]}]]></description>
      <enclosure url="{escape(ep["audio_url"])}" length="{ep["file_size"]}" type="audio/mpeg" />
      <guid isPermaLink="false">{escape(ep["guid"])}</guid>
      <pubDate>{format_datetime(ep["_dt"])}</pubDate>
      <itunes:duration>{ep["duration"]}</itunes:duration>
      {img_tag}
    </item>""")

    feed_url = f"{BASE_PAGES_URL}/{code}.xml"
    rss = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"
     xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd"
     xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>{escape(cfg["title"])}</title>
    <link>{escape(cfg["link"])}</link>
    <atom:link href="{escape(feed_url)}" rel="self" type="application/rss+xml" />
    <description>{escape(cfg["desc"])}</description>
    <language>{cfg["lang"]}</language>
    <itunes:author>{escape(cfg["author"])}</itunes:author>
    <itunes:owner>
      <itunes:name>{escape(cfg["author"])}</itunes:name>
      <itunes:email>{escape(OWNER_EMAIL)}</itunes:email>
    </itunes:owner>
    <itunes:image href="{escape(cfg["cover"])}" />
    <itunes:category text="{cfg["category"]}" />
    <itunes:explicit>false</itunes:explicit>
{chr(10).join(items_xml)}
  </channel>
</rss>
"""
    out_path = f"docs/{code}.xml"
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(rss)
    print(f"[{code}] 已更新 {out_path}（{len(published)} 集）")
