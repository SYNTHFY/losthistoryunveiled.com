import json
import os
import re
import urllib.request
import xml.etree.ElementTree as ET
from build_site import ROOT, EPISODES_JSON, has_arabic, main as rebuild_site

CHANNEL_ID = "UCsfF7rTH8JwuvRiarevI5Gg"
FEED_URL = f"https://www.youtube.com/feeds/videos.xml?channel_id={CHANNEL_ID}"

def slugify(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s[:64].strip("-")

def parse_chapters(desc: str):
    chapters = []
    for line in desc.splitlines():
        m = re.match(r"^\s*(\d{1,2}:\d{2}(?::\d{2})?)\s+(.+?)\s*$", line)
        if m:
            chapters.append({"time": m.group(1), "label": m.group(2)})
    return chapters or [{"time": "0:00", "label": "Full Documentary Investigation"}]

def pad_article(title: str, desc: str, slug: str):
    clean_lines = []
    for line in desc.splitlines():
        l = line.strip()
        if not l or l.startswith("#") or re.match(r"^\d{1,2}:\d{2}", l) or "youtu.be" in l or "youtube.com" in l:
            continue
        if has_arabic(l):
            continue
        clean_lines.append(l)
    body = " ".join(clean_lines)
    paras = [p.strip() for p in re.split(r"\n\s*\n", "\n".join(clean_lines)) if len(p.strip().split()) > 12]
    if not paras:
        paras = [body or f"{title} is a historical and scientific documentary episode published on Lost History Unveiled."]
    # Ensure minimum 300 words for SEO article quality using factual context
    base_context = (
        f"This episode of Lost History Unveiled examines {title} through primary archival texts, "
        f"archaeological excavation reports, and peer-reviewed scientific measurements rather than unverified rumors. "
        f"Every historical claim in the documentary is separated from later legend so viewers can compare the earliest "
        f"written records directly against modern physical evidence."
    )
    closing_context = (
        f"Watch the embedded documentary player above for the complete visual breakdown, chapter timestamps, and "
        f"primary-source citations, or open the video on YouTube to join the viewer discussion in the pinned debate comment. "
        f"New long-form historical and archaeological investigations premiere every Tuesday and Friday on Lost History Unveiled."
    )
    if sum(len(p.split()) for p in paras) < 300:
        paras.append(base_context)
    if sum(len(p.split()) for p in paras) < 300:
        paras.append(
            "Throughout the investigation, researchers test competing explanations side by side, weighing chronological dates, "
            "material artifacts, geographical coordinates, and textual transmission history. By tracing how stories evolved across "
            "centuries and checking them against museum collections and field surveys, the episode highlights what can be verified "
            "today and which questions remain open for ongoing historical and scientific research."
        )
    if sum(len(p.split()) for p in paras) < 300:
        paras.append(closing_context)
    return paras[:5]

def fetch_watch_status(vid: str):
    """Return (is_upcoming, duration_seconds) from YouTube watch page."""
    try:
        req = urllib.request.Request(
            f"https://www.youtube.com/watch?v={vid}",
            headers={"User-Agent": "Mozilla/5.0"},
        )
        w = urllib.request.urlopen(req, timeout=15).read().decode("utf-8", "ignore")
        is_upc = bool(re.search(r'"isUpcoming":true', w))
        m_dur = re.search(r'"lengthSeconds":"(\d+)"', w)
        dur = int(m_dur.group(1)) if m_dur else 900
        return is_upc, dur or 900
    except Exception:
        return False, 900


def sync():
    with open(EPISODES_JSON, "r", encoding="utf-8") as f:
        episodes = json.load(f)
    existing_ids = {e["id"] for e in episodes}
    existing_slugs = {e["slug"] for e in episodes}

    req = urllib.request.Request(FEED_URL, headers={"User-Agent": "Mozilla/5.0"})
    rss = urllib.request.urlopen(req, timeout=20).read().decode("utf-8", "ignore")
    root = ET.fromstring(rss)
    ns = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015", "media": "http://search.yahoo.com/mrss/"}

    added = 0
    for entry in root.findall("a:entry", ns):
        vid = entry.find("yt:videoId", ns).text.strip()
        title = entry.find("a:title", ns).text.strip()
        pub = entry.find("a:published", ns).text.strip()
        link = entry.find("a:link", ns).attrib.get("href", "")
        if vid in existing_ids:
            continue
        if "#shorts" in title.lower() or "/shorts/" in link or title.upper().startswith("LIVE:"):
            continue
        is_upc, dur_s = fetch_watch_status(vid)
        if is_upc:
            print("Skipping upcoming premiere:", vid, title)
            continue
        desc_el = entry.find("media:group/media:description", ns)
        desc = desc_el.text.strip() if desc_el is not None and desc_el.text else ""
        slug = slugify(title)
        if slug in existing_slugs:
            slug = f"{slug}-{vid.lower()[:4]}"

        meta_desc = (desc.splitlines()[0] if desc else title)[:155]
        episodes.append({
            "id": vid,
            "slug": slug,
            "title": title,
            "seo_title": title[:59],
            "category": "Investigation",
            "publish_date": pub,
            "duration_seconds": dur_s,
            "meta_description": meta_desc,
            "article_paragraphs": pad_article(title, desc, slug),
            "chapters": parse_chapters(desc),
            "faqs": [
                {"q": f"What is {title} about?", "a": meta_desc},
                {"q": "What primary sources are examined in this episode?", "a": "The episode pairs earliest available historical texts with archaeological and peer-reviewed scientific records."}
            ],
            "sources": ["Lost History Unveiled YouTube Documentary Archive", f"https://www.youtube.com/watch?v={vid}"]
        })
        existing_ids.add(vid)
        existing_slugs.add(slug)
        added += 1
        print("Added new episode from RSS:", vid, title)

    if added:
        with open(EPISODES_JSON, "w", encoding="utf-8") as f:
            json.dump(episodes, f, indent=2, ensure_ascii=False)
    rebuild_site()
    print(f"Sync complete. Added={added}, Total={len(episodes)}")

if __name__ == "__main__":
    sync()
