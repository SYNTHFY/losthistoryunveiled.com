import json
import os
import re
from datetime import datetime, timezone
from html import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EPISODES_JSON = os.path.join(ROOT, "episodes.json")
SITE_URL = "https://losthistoryunveiled.com"
CHANNEL_URL = "https://www.youtube.com/@LostHistoryUnveil"
SHORTS_URL = "https://www.youtube.com/@LostHistoryUnveil/shorts"

GADS_SNIPPET = """<!-- Google tag (gtag.js — Google Ads 794-542-0452) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=AW-18506150680"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
  gtag('config', 'AW-18506150680');
  window.LHU_SEND_TO = 'AW-18506150680/eTFqCIHIzrgdEJjmtfhE';
</script>"""

CONVERSION_SCRIPT = """<script>
  document.querySelectorAll('a.watch').forEach(function(a){
    a.addEventListener('click',function(e){
      var url = a.href;
      if(!url || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey){
        if(window.LHU_SEND_TO){gtag('event','conversion',{send_to:window.LHU_SEND_TO,transport_type:'beacon'});}
        return;
      }
      e.preventDefault();
      var done = false;
      function go(){ if(!done){ done = true; window.location = url; } }
      setTimeout(go, 250);
      dataLayer.push({event:'watch_click',link_url:url});
      if(window.LHU_SEND_TO){
        gtag('event','conversion',{send_to:window.LHU_SEND_TO,transport_type:'beacon',event_callback:go});
      } else {
        go();
      }
    });
  });
</script>"""

SHARED_CSS = """
  :root{--bg:#0b0907;--panel:#15110c;--panel2:#1d1710;--border:#2b2218;--gold:#d4a24c;--gold2:#f0c878;--text:#efe6d6;--muted:#a89a84}
  *{box-sizing:border-box;margin:0;padding:0}
  body{background:var(--bg);color:var(--text);font-family:Georgia,"Times New Roman",serif;line-height:1.6}
  a{color:inherit}
  header{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px;padding:18px 20px;max-width:1160px;margin:0 auto;border-bottom:1px solid var(--border)}
  .brand{font-size:15px;letter-spacing:.22em;text-transform:uppercase;color:var(--gold);text-decoration:none;font-weight:700}
  nav{display:flex;flex-wrap:wrap;gap:16px;font-family:Arial,Helvetica,sans-serif;font-size:13px;color:var(--muted)}
  nav a{text-decoration:none}
  nav a:hover{color:var(--gold2)}
  main{max-width:1160px;margin:0 auto;padding:24px 20px 48px}
  .hero{position:relative;border-radius:14px;overflow:hidden;background:var(--panel);box-shadow:0 20px 60px rgba(0,0,0,.6);border:1px solid var(--border)}
  .hero img{display:block;width:100%;aspect-ratio:16/9;object-fit:cover}
  .hero a.play{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;text-decoration:none;background:linear-gradient(to top,rgba(11,9,7,.55),transparent 50%)}
  .hero .circle{width:88px;height:88px;border-radius:50%;background:rgba(0,0,0,.6);border:2px solid var(--gold);display:flex;align-items:center;justify-content:center}
  .hero .circle:before{content:"";border-left:28px solid var(--gold2);border-top:17px solid transparent;border-bottom:17px solid transparent;margin-left:7px}
  h1{font-size:clamp(26px,4.5vw,44px);line-height:1.15;margin:24px 0 12px;color:#fff}
  h2{font-size:24px;color:var(--gold2);margin:32px 0 14px}
  .lead{font-size:clamp(16px,2.2vw,20px);color:var(--text);max-width:820px}
  .btn-row{display:flex;flex-wrap:wrap;gap:12px;margin:22px 0 10px}
  .cta{display:inline-block;padding:15px 28px;background:var(--gold);color:#140f08;font-family:Arial,Helvetica,sans-serif;font-weight:700;font-size:16px;border-radius:9px;text-decoration:none;box-shadow:0 8px 24px rgba(212,162,76,.3)}
  .cta:hover{background:var(--gold2)}
  .cta.sec{background:var(--panel2);color:var(--gold2);border:1px solid var(--border);box-shadow:none}
  .cta.sec:hover{border-color:var(--gold)}
  .meta-line{font-family:Arial,Helvetica,sans-serif;font-size:13px;color:var(--muted);margin-top:6px}
  .filters{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0 20px}
  .fbtn{background:var(--panel);color:var(--muted);border:1px solid var(--border);padding:7px 14px;border-radius:999px;font-family:Arial,Helvetica,sans-serif;font-size:13px;cursor:pointer}
  .fbtn.active,.fbtn:hover{background:var(--gold);color:#140f08;border-color:var(--gold);font-weight:700}
  .grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:18px}
  .card{background:var(--panel);border:1px solid var(--border);border-radius:11px;overflow:hidden;display:flex;flex-direction:column;transition:border-color .15s}
  .card:hover{border-color:var(--gold)}
  .card a.thumb{display:block;position:relative}
  .card img{display:block;width:100%;aspect-ratio:16/9;object-fit:cover}
  .badge{position:absolute;bottom:8px;right:8px;background:rgba(11,9,7,.85);color:var(--gold2);font-family:Arial,Helvetica,sans-serif;font-size:11px;padding:3px 7px;border-radius:4px;border:1px solid var(--border)}
  .card-body{padding:14px;display:flex;flex-direction:column;gap:8px;flex:1}
  .card-cat{font-family:Arial,Helvetica,sans-serif;font-size:11px;letter-spacing:.12em;text-transform:uppercase;color:var(--gold)}
  .card-title{font-size:17px;line-height:1.3;color:#fff;text-decoration:none;font-weight:700}
  .card-title:hover{color:var(--gold2)}
  .card-desc{font-family:Arial,Helvetica,sans-serif;font-size:13px;color:var(--muted);line-height:1.45;flex:1}
  .card-links{display:flex;justify-content:space-between;align-items:center;padding-top:8px;border-top:1px solid var(--border);font-family:Arial,Helvetica,sans-serif;font-size:12px}
  .card-links a{text-decoration:none;color:var(--gold2)}
  .embed-wrap{position:relative;width:100%;aspect-ratio:16/9;background:#000;border-radius:12px;overflow:hidden;border:1px solid var(--border);box-shadow:0 16px 48px rgba(0,0,0,.6)}
  .embed-wrap iframe{position:absolute;inset:0;width:100%;height:100%;border:0}
  .article-box{background:var(--panel);border:1px solid var(--border);border-radius:12px;padding:24px;margin-top:24px}
  .article-box p{margin-bottom:14px;font-size:17px;color:var(--text)}
  .article-box p:last-child{margin-bottom:0}
  .two-col{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:20px;margin-top:24px}
  .panel{background:var(--panel);border:1px solid var(--border);border-radius:12px;padding:20px}
  .panel h3{font-size:19px;color:var(--gold2);margin-bottom:12px}
  .chapters{list-style:none;font-family:Arial,Helvetica,sans-serif;font-size:14px}
  .chapters li{padding:7px 0;border-bottom:1px solid var(--border);display:flex;gap:10px}
  .chapters li:last-child{border-bottom:0}
  .ch-time{color:var(--gold);font-weight:700;min-width:52px}
  .faq-item{padding:12px 0;border-bottom:1px solid var(--border)}
  .faq-item:last-child{border-bottom:0}
  .faq-q{font-weight:700;color:#fff;margin-bottom:5px;font-size:16px}
  .faq-a{font-family:Arial,Helvetica,sans-serif;font-size:14px;color:var(--muted);line-height:1.5}
  .sources{font-family:Arial,Helvetica,sans-serif;font-size:13px;color:var(--muted);padding-left:18px}
  .sources li{margin-bottom:6px}
  footer{max-width:1160px;margin:0 auto;padding:26px 20px 44px;border-top:1px solid var(--border);font-family:Arial,Helvetica,sans-serif;font-size:13px;color:var(--muted);display:flex;flex-wrap:wrap;justify-content:space-between;gap:12px}
"""

def has_arabic(text: str) -> bool:
    return bool(re.search(r"[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF]", text or ""))

def clamp_title(t: str, limit: int = 60) -> str:
    t = t.strip()
    if len(t) <= limit:
        return t
    cut = t[:limit-1].rsplit(" ", 1)[0]
    return (cut or t[:limit-1]) + "…"

def fmt_duration(sec: int) -> str:
    if not sec:
        return ""
    m, s = divmod(int(sec), 60)
    h, m = divmod(m, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"

def iso_duration(sec: int) -> str:
    if not sec:
        return "PT15M"
    m, s = divmod(int(sec), 60)
    h, m = divmod(m, 60)
    if h:
        return f"PT{h}H{m}M{s}S"
    return f"PT{m}M{s}S"

def render_header() -> str:
    return f"""<header>
  <a class="brand" href="/">Lost History Unveiled</a>
  <nav>
    <a href="/">All Episodes</a>
    <a href="{SHORTS_URL}" target="_blank" rel="noopener">Shorts</a>
    <a href="{CHANNEL_URL}?sub_confirmation=1" target="_blank" rel="noopener">YouTube</a>
    <a href="https://www.facebook.com/LostHistoryUnveil" target="_blank" rel="noopener">Facebook</a>
    <a href="https://www.instagram.com/losthistoryunveiled/" target="_blank" rel="noopener">Instagram</a>
    <a href="https://www.tiktok.com/@losthistoryunveil" target="_blank" rel="noopener">TikTok</a>
  </nav>
</header>"""

def render_footer() -> str:
    return """<footer>
  <div>© 2026 Lost History Unveiled · New documentaries every Tuesday &amp; Friday</div>
  <div><a href="/sitemap.xml">Sitemap</a> · <a href="https://www.youtube.com/@LostHistoryUnveil" rel="me">YouTube</a> · <a href="https://www.facebook.com/LostHistoryUnveil" rel="me">Facebook</a> · <a href="https://www.instagram.com/losthistoryunveiled/" rel="me">Instagram</a> · <a href="https://www.tiktok.com/@losthistoryunveil" rel="me">TikTok</a></div>
</footer>"""

def build_episode_page(ep: dict, related: list) -> str:
    vid = ep["id"]
    slug = ep["slug"]
    title = ep["title"]
    seo_title = clamp_title(ep.get("seo_title") or title, 60)
    meta_desc = ep["meta_description"][:160]
    thumb = f"https://i.ytimg.com/vi/{vid}/maxresdefault.jpg"
    page_url = f"{SITE_URL}/episodes/{slug}/"
    yt_url = f"https://www.youtube.com/watch?v={vid}"
    pub_iso = ep["publish_date"]
    if len(pub_iso) == 10:
        pub_iso = f"{pub_iso}T12:00:00-06:00"

    # Safety check: zero Arabic script on page
    for field in [title, seo_title, meta_desc] + ep.get("article_paragraphs", []):
        if has_arabic(field):
            raise ValueError(f"Arabic script detected in episode {slug}")

    word_count = sum(len(p.split()) for p in ep.get("article_paragraphs", []))
    if word_count < 300:
        raise ValueError(f"Article too short ({word_count} words) for {slug}")

    video_ld = {
        "@context": "https://schema.org",
        "@type": "VideoObject",
        "name": title,
        "description": meta_desc,
        "thumbnailUrl": [thumb, f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg"],
        "uploadDate": pub_iso,
        "duration": iso_duration(ep.get("duration_seconds", 0)),
        "embedUrl": f"https://www.youtube-nocookie.com/embed/{vid}",
        "contentUrl": yt_url,
        "publisher": {
            "@type": "Organization",
            "name": "Lost History Unveiled",
            "url": f"{SITE_URL}/"
        }
    }

    faq_ld = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": q["q"],
                "acceptedAnswer": {"@type": "Answer", "text": q["a"]}
            }
            for q in ep.get("faqs", [])
        ]
    }

    paras_html = "\n".join(f"    <p>{escape(p)}</p>" for p in ep.get("article_paragraphs", []))
    ch_html = "\n".join(
        f'        <li><span class="ch-time">{escape(c["time"])}</span><span>{escape(c["label"])}</span></li>'
        for c in ep.get("chapters", [])
    )
    faq_html = "\n".join(
        f'        <div class="faq-item"><div class="faq-q">{escape(q["q"])}</div><div class="faq-a">{escape(q["a"])}</div></div>'
        for q in ep.get("faqs", [])
    )
    src_html = "\n".join(f"        <li>{escape(s)}</li>" for s in ep.get("sources", []))
    rel_html = "\n".join(
        f'''      <div class="card">
        <a class="thumb" href="/episodes/{escape(r["slug"])}/"><img src="https://i.ytimg.com/vi/{escape(r["id"])}/hqdefault.jpg" alt="{escape(r["title"])}" loading="lazy"><span class="badge">{escape(fmt_duration(r.get("duration_seconds",0)))}</span></a>
        <div class="card-body">
          <div class="card-cat">{escape(r.get("category","Investigation"))}</div>
          <a class="card-title" href="/episodes/{escape(r["slug"])}/">{escape(r["title"])}</a>
        </div>
      </div>'''
        for r in related
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
{GADS_SNIPPET}
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(seo_title)}</title>
<meta name="description" content="{escape(meta_desc)}">
<link rel="canonical" href="{page_url}">
<meta property="og:type" content="video.other">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(meta_desc)}">
<meta property="og:image" content="{thumb}">
<meta property="og:url" content="{page_url}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{escape(seo_title)}">
<meta name="twitter:description" content="{escape(meta_desc)}">
<meta name="twitter:image" content="{thumb}">
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><text y='.9em' font-size='90'>⏳</text></svg>">
<style>{SHARED_CSS}</style>
<script type="application/ld+json">{json.dumps(video_ld, ensure_ascii=False)}</script>
<script type="application/ld+json">{json.dumps(faq_ld, ensure_ascii=False)}</script>
</head>
<body>
{render_header()}
<main>
  <div class="meta-line"><a href="/">All Episodes</a> / {escape(ep.get("category","Investigation"))} · Published {escape(ep["publish_date"][:10])}{(" · " + escape(fmt_duration(ep.get("duration_seconds",0)))) if ep.get("duration_seconds") else ""}</div>
  <h1>{escape(title)}</h1>
  <div class="embed-wrap">
    <iframe src="https://www.youtube-nocookie.com/embed/{escape(vid)}" title="{escape(title)}" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" allowfullscreen></iframe>
  </div>
  <div class="btn-row">
    <a class="cta watch" href="{yt_url}">▶ Watch on YouTube</a>
    <a class="cta sec" href="{SHORTS_URL}" target="_blank" rel="noopener">Watch Related Shorts</a>
    <a class="cta sec" href="{CHANNEL_URL}?sub_confirmation=1" target="_blank" rel="noopener">Subscribe</a>
  </div>

  <article class="article-box">
    <h2>Inside This Investigation</h2>
{paras_html}
  </article>

  <div class="two-col">
    <section class="panel">
      <h3>Episode Chapters</h3>
      <ul class="chapters">
{ch_html}
      </ul>
    </section>
    <section class="panel">
      <h3>Frequently Asked Questions</h3>
{faq_html}
    </section>
  </div>

  <section class="panel" style="margin-top:20px">
    <h3>Primary Sources &amp; References</h3>
    <ul class="sources">
{src_html}
    </ul>
  </section>

  <section style="margin-top:36px">
    <h2>More Investigations</h2>
    <div class="grid">
{rel_html}
    </div>
  </section>
</main>
{render_footer()}
{CONVERSION_SCRIPT}
</body>
</html>
"""

def build_home(episodes: list) -> str:
    hero = episodes[0]
    hero_vid = hero["id"]
    hero_slug = hero["slug"]
    hero_thumb = f"https://i.ytimg.com/vi/{hero_vid}/maxresdefault.jpg"
    hero_yt = f"https://www.youtube.com/watch?v={hero_vid}"
    cats = sorted(set(e.get("category", "Investigation") for e in episodes))

    filter_btns = ['<button class="fbtn active" data-cat="all">All Episodes (' + str(len(episodes)) + ')</button>']
    for c in cats:
        filter_btns.append(f'<button class="fbtn" data-cat="{escape(c)}">{escape(c)}</button>')

    cards = []
    for e in episodes:
        vid = e["id"]
        slug = e["slug"]
        cat = e.get("category", "Investigation")
        dur = fmt_duration(e.get("duration_seconds", 0))
        cards.append(f'''    <article class="card" data-cat="{escape(cat)}">
      <a class="thumb" href="/episodes/{escape(slug)}/">
        <img src="https://i.ytimg.com/vi/{escape(vid)}/hqdefault.jpg" alt="{escape(e["title"])}" loading="lazy">
        {f'<span class="badge">{escape(dur)}</span>' if dur else ''}
      </a>
      <div class="card-body">
        <div class="card-cat">{escape(cat)} · {escape(e["publish_date"][:10])}</div>
        <a class="card-title" href="/episodes/{escape(slug)}/">{escape(e["title"])}</a>
        <p class="card-desc">{escape(e["meta_description"])}</p>
        <div class="card-links">
          <a href="/episodes/{escape(slug)}/">Read &amp; Chapters →</a>
          <a class="watch" href="https://www.youtube.com/watch?v={escape(vid)}">YouTube ▶</a>
        </div>
      </div>
    </article>''')

    org_ld = {
        "@context": "https://schema.org",
        "@type": "Organization",
        "name": "Lost History Unveiled",
        "url": f"{SITE_URL}/",
        "logo": hero_thumb,
        "sameAs": [
            "https://www.youtube.com/@LostHistoryUnveil",
            "https://www.facebook.com/LostHistoryUnveil",
            "https://www.instagram.com/losthistoryunveiled/",
            "https://www.tiktok.com/@losthistoryunveil"
        ]
    }

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
{GADS_SNIPPET}
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Lost History Unveiled — Ancient Mysteries &amp; Documentary Archive</title>
<meta name="description" content="Explore all Lost History Unveiled documentaries: ancient monuments, buried cities, lost manuscripts, and frontier science investigations with primary sources.">
<meta property="og:title" content="Lost History Unveiled — Documentary Episode Archive">
<meta property="og:description" content="Ancient mysteries, lost manuscripts, and historical investigations backed by primary sources.">
<meta property="og:image" content="{hero_thumb}">
<meta property="og:url" content="{SITE_URL}/">
<link rel="canonical" href="{SITE_URL}/">
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><text y='.9em' font-size='90'>⏳</text></svg>">
<style>{SHARED_CSS}</style>
<script type="application/ld+json">{json.dumps(org_ld, ensure_ascii=False)}</script>
</head>
<body>
{render_header()}
<main>
  <div class="hero">
    <img src="{hero_thumb}" alt="{escape(hero["title"])}">
    <a class="play" href="/episodes/{escape(hero_slug)}/" aria-label="Watch {escape(hero["title"])}"><span class="circle"></span></a>
  </div>
  <h1>{escape(hero["title"])}</h1>
  <p class="lead">{escape(hero["meta_description"])}</p>
  <div class="btn-row">
    <a class="cta" href="/episodes/{escape(hero_slug)}/">Read Full Investigation &amp; Watch</a>
    <a class="cta sec watch" href="{hero_yt}">▶ Open on YouTube</a>
  </div>

  <section style="margin-top:42px">
    <h2>All Public Documentary Episodes</h2>
    <div class="filters">
      {"".join(filter_btns)}
    </div>
    <div class="grid" id="ep-grid">
{chr(10).join(cards)}
    </div>
  </section>
</main>
{render_footer()}
<script>
  document.querySelectorAll('.fbtn').forEach(function(btn){{
    btn.addEventListener('click',function(){{
      document.querySelectorAll('.fbtn').forEach(function(b){{b.classList.remove('active');}});
      btn.classList.add('active');
      var cat = btn.getAttribute('data-cat');
      document.querySelectorAll('#ep-grid .card').forEach(function(c){{
        c.style.display = (cat === 'all' || c.getAttribute('data-cat') === cat) ? 'flex' : 'none';
      }});
    }});
  }});
</script>
{CONVERSION_SCRIPT}
</body>
</html>
"""

def build_sitemap(episodes: list) -> str:
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    urls = [
        f"""  <url>
    <loc>{SITE_URL}/</loc>
    <lastmod>{today}</lastmod>
    <changefreq>daily</changefreq>
    <priority>1.0</priority>
  </url>"""
    ]
    for e in episodes:
        lastmod = e["publish_date"][:10] or today
        urls.append(f"""  <url>
    <loc>{SITE_URL}/episodes/{escape(e["slug"])}/</loc>
    <lastmod>{lastmod}</lastmod>
    <changefreq>monthly</changefreq>
    <priority>0.8</priority>
  </url>""")
    return '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(urls) + "\n</urlset>\n"

def main():
    with open(EPISODES_JSON, "r", encoding="utf-8") as f:
        episodes = json.load(f)
    episodes.sort(key=lambda x: x["publish_date"], reverse=True)

    # Write home
    with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8") as f:
        f.write(build_home(episodes))

    # Write episode pages
    ep_root = os.path.join(ROOT, "episodes")
    os.makedirs(ep_root, exist_ok=True)
    for i, ep in enumerate(episodes):
        rel = [x for j, x in enumerate(episodes) if j != i][:4]
        ep_dir = os.path.join(ep_root, ep["slug"])
        os.makedirs(ep_dir, exist_ok=True)
        html = build_episode_page(ep, rel)
        with open(os.path.join(ep_dir, "index.html"), "w", encoding="utf-8") as f:
            f.write(html)

    # Write sitemap.xml & robots.txt
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write(build_sitemap(episodes))
    with open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\n")

    print(f"Built index.html + {len(episodes)} episode pages + sitemap.xml + robots.txt")

if __name__ == "__main__":
    main()
