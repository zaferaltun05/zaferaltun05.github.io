"""Generate index.html, 18 new project detail pages (projects/<slug>.html), and sitemap.xml.
Preserves all existing classic project pages (mihenk, print-ready, server-deck, troubleshooting, etc.).
Run from repository root: python tools/build.py
"""
from __future__ import annotations

import html
from pathlib import Path
from projects import CATEGORIES, TECH, PROJECTS, EARLIER

ROOT = Path(__file__).resolve().parent.parent
SITE_URL = "https://zaferaltun05.github.io"
GH_USER = "zaferaltun05"

CAT_MAP = {cid: (en, tr) for cid, en, tr in CATEGORIES}


def e(text: str) -> str:
    return html.escape(text, quote=True)


def render_header(prefix: str = "") -> str:
    return f"""  <header class="site-header">
    <div class="container nav-inner">
      <a class="brand" href="{prefix}index.html">
        <span class="brand-mark" aria-hidden="true">ZA</span>
        <span>Zafer Altun</span>
      </a>
      <nav id="primary-nav" class="nav-links" aria-label="Primary navigation">
        <a href="{prefix}index.html#featured" data-en="Featured" data-tr="Öne Çıkanlar">Featured</a>
        <a href="{prefix}index.html#catalog" data-en="All Projects (21)" data-tr="Tüm Projeler (21)">All Projects (21)</a>
        <a href="{prefix}index.html#inside-mihenk" data-en="Inside Mihenk" data-tr="Mihenk">Inside Mihenk</a>
        <a href="{prefix}index.html#skills" data-en="Stack" data-tr="Yetenekler">Stack</a>
        <a href="{prefix}index.html#contact" data-en="Contact" data-tr="İletişim">Contact</a>
      </nav>
      <div class="nav-controls">
        <button id="lang-toggle" class="ctrl-btn" type="button" aria-label="Switch language">TR</button>
        <button id="theme-toggle" class="ctrl-btn" type="button" aria-pressed="true" aria-label="Toggle color theme">Light</button>
        <button id="menu-toggle" class="ctrl-btn menu-toggle" type="button" aria-expanded="false" aria-controls="primary-nav" aria-label="Menu" data-en="Menu" data-tr="Menü">Menu</button>
      </div>
    </div>
  </header>"""


def render_featured_card(p: dict) -> str:
    slug = p["slug"]
    repo_url = f"https://github.com/{GH_USER}/{p['repo']}"
    rel_url = f"{repo_url}/releases/latest"
    cat_en, cat_tr = CAT_MAP[p["cat"]]
    first_shot, alt_en, _ = p["shots"][0]
    img_src = f"assets/screenshots/{slug}/{first_shot}.png"
    tags_html = "".join(f'<span class="tech-tag">{e(t)}</span>' for t in p["tags"])
    return f"""        <article class="surface interactive feat-card">
          <a class="shot-stage" href="projects/{slug}.html" aria-label="{e(p['name'])} details">
            <div class="shot-frame">
              <img src="{img_src}" alt="{e(p['name'])} — {e(alt_en)}" loading="lazy" decoding="async">
            </div>
          </a>
          <div class="card-body">
            <div class="card-meta">
              <span class="cat-label" data-en="{e(cat_en)}" data-tr="{e(cat_tr)}">{e(cat_en)}</span>
              <div class="badges">
                <span class="badge badge-ver">{e(p['version'])}</span>
                <span class="badge badge-ok" data-en="{e(p['tests_en'])}" data-tr="{e(p['tests_tr'])}">{e(p['tests_en'])}</span>
              </div>
            </div>
            <h3 class="card-title"><a href="projects/{slug}.html">{e(p['name'])}</a></h3>
            <p class="card-desc" data-en="{e(p['short'][0])}" data-tr="{e(p['short'][1])}">{e(p['short'][0])}</p>
            <div class="tech-list">{tags_html}</div>
            <div class="card-actions">
              <a class="btn btn-sm btn-primary" href="projects/{slug}.html" data-en="Details" data-tr="İncele">Details</a>
              <a class="btn btn-sm" href="{repo_url}" target="_blank" rel="noopener">GitHub</a>
              <a class="btn btn-sm" href="{rel_url}" target="_blank" rel="noopener" data-en="Latest Release" data-tr="Son Sürüm">Latest Release</a>
            </div>
          </div>
        </article>"""


def render_catalog_card(item: dict, is_classic: bool = False) -> str:
    slug = item["slug"]
    repo_url = f"https://github.com/{GH_USER}/{item['repo']}"
    rel_url = item.get("download") or f"{repo_url}/releases/latest"
    cat_en, cat_tr = CAT_MAP[item["cat"]]
    if is_classic:
        img_src = item["image"]
        alt_text = f"{item['name']} screenshot"
        extra_badge = '<span class="badge" data-en="Classic" data-tr="Klasik">Classic</span>'
    else:
        first_shot, alt_en, _ = item["shots"][0]
        img_src = f"assets/screenshots/{slug}/{first_shot}.png"
        alt_text = f"{item['name']} — {alt_en}"
        extra_badge = ""

    tags_html = "".join(f'<span class="tech-tag">{e(t)}</span>' for t in item["tags"][:4])
    search_blob = " ".join([
        item["name"],
        slug,
        cat_en,
        cat_tr,
        item["short"][0],
        item["short"][1],
        " ".join(item["tags"]),
    ])
    return f"""        <article class="surface interactive catalog-card" data-cat="{item['cat']}" data-tech="{item['tech']}" data-search="{e(search_blob)}">
          <a class="shot-stage" href="projects/{slug}.html" aria-label="{e(item['name'])} details">
            <div class="shot-frame">
              <img src="{img_src}" alt="{e(alt_text)}" loading="lazy" decoding="async">
            </div>
          </a>
          <div class="card-body">
            <div class="card-meta">
              <span class="cat-label" data-en="{e(cat_en)}" data-tr="{e(cat_tr)}">{e(cat_en)}</span>
              <div class="badges">
                {extra_badge}
                <span class="badge badge-ver">{e(item['version'])}</span>
                <span class="badge badge-ok" data-en="{e(item['tests_en'])}" data-tr="{e(item['tests_tr'])}">{e(item['tests_en'])}</span>
              </div>
            </div>
            <h3 class="card-title"><a href="projects/{slug}.html">{e(item['name'])}</a></h3>
            <p class="card-desc" data-en="{e(item['short'][0])}" data-tr="{e(item['short'][1])}">{e(item['short'][0])}</p>
            <div class="tech-list">{tags_html}</div>
            <div class="card-actions">
              <a class="btn btn-sm btn-primary" href="projects/{slug}.html" data-en="Details" data-tr="İncele">Details</a>
              <a class="btn btn-sm" href="{repo_url}" target="_blank" rel="noopener">GitHub</a>
              <a class="btn btn-sm" href="{rel_url}" target="_blank" rel="noopener" data-en="Download" data-tr="İndir">Download</a>
            </div>
          </div>
        </article>"""


def build_index() -> str:
    featured_projects = [p for p in PROJECTS if p.get("featured")]
    featured_html = "\n".join(render_featured_card(p) for p in featured_projects)

    catalog_cards = [render_catalog_card(p, is_classic=False) for p in PROJECTS]
    catalog_cards.extend(render_catalog_card(c, is_classic=True) for c in EARLIER)
    catalog_html = "\n".join(catalog_cards)

    cat_buttons = ['<button class="filter-btn active" type="button" data-cat-filter="all" aria-pressed="true" data-en="All" data-tr="Tümü">All</button>']
    for cid, en, tr in CATEGORIES:
        cat_buttons.append(
            f'<button class="filter-btn" type="button" data-cat-filter="{cid}" aria-pressed="false" data-en="{e(en)}" data-tr="{e(tr)}">{e(en)}</button>'
        )

    tech_buttons = ['<button class="filter-btn active" type="button" data-tech-filter="all" aria-pressed="true" data-en="All" data-tr="Tümü">All</button>']
    for tid, label in TECH:
        tech_buttons.append(
            f'<button class="filter-btn" type="button" data-tech-filter="{tid}" aria-pressed="false">{e(label)}</button>'
        )

    total_projects = len(PROJECTS) + len(EARLIER)
    total_core_tests = sum(p["tests_num"] for p in PROJECTS) + sum(c["tests_num"] for c in EARLIER)

    return f"""<!DOCTYPE html>
<html lang="en" data-theme="dark">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Zafer Altun — Open-Source Systems, AI &amp; Desktop Engineering Portfolio</title>
  <meta name="description" content="Zafer Sezer Altun — {total_projects} MIT-licensed local-first open-source tools across C#/.NET, TypeScript, Python and Rust with {total_core_tests:,} verified automated tests.">
  <meta property="og:title" content="Zafer Altun — Open-Source Engineering Portfolio ({total_projects} Projects)">
  <meta property="og:description" content="Local-first desktop, IT, AI, network and media tools built in C#/.NET 10, TypeScript, Python and Rust. Real screenshots, verified tests and SHA-256 releases.">
  <meta property="og:type" content="website">
  <meta property="og:url" content="{SITE_URL}/">
  <meta property="og:image" content="{SITE_URL}/assets/screenshots/agent-deck/tower-dark-en.png">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="canonical" href="{SITE_URL}/">
  <link rel="icon" href="assets/icon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="assets/css/style.css">
</head>
<body>
  <a class="skip-link" href="#main" data-en="Skip to content" data-tr="İçeriğe geç">Skip to content</a>

{render_header("")}

  <main id="main">
    <section class="hero-section">
      <div class="container">
        <div class="hero-grid">
          <div>
            <div class="hero-status">
              <span class="status-dot" aria-hidden="true"></span>
              <span data-en="Istanbul, TR · Open to IT Support, Systems &amp; Software Roles" data-tr="İstanbul · BT Destek, Sistem ve Yazılım Rollerine Açık">Istanbul, TR · Open to IT Support, Systems &amp; Software Roles</span>
            </div>
            <h1 class="hero-name">Zafer Altun</h1>
            <p class="hero-role" data-en="Local-first desktop utilities, network labs, AI workbenches and creator tools" data-tr="Yerel çalışan masaüstü araçları, ağ laboratuvarları, yapay zekâ ve üretim uygulamaları">Local-first desktop utilities, network labs, AI workbenches and creator tools</p>
            <p class="hero-lead" data-en="I build MIT-licensed, offline-capable software in C# / .NET 10, TypeScript, Python and Rust. The 18 new projects ship with automated tests, SHA-256 checksums, bilingual EN/TR interfaces and explicit notes on what was and was not tested." data-tr="C# / .NET 10, TypeScript, Python ve Rust ile MIT lisanslı, çevrimdışı çalışabilen yazılımlar geliştiriyorum. Yeni 18 proje otomatik testler, SHA-256 doğrulaması, EN/TR arayüz ve nelerin denenip nelerin denenmediğine dair açık notlar içerir.">I build MIT-licensed, offline-capable software in C# / .NET 10, TypeScript, Python and Rust. The 18 new projects ship with automated tests, SHA-256 checksums, bilingual EN/TR interfaces and explicit notes on what was and was not tested.</p>
            <div class="hero-actions">
              <a class="btn btn-primary" href="#featured" data-en="Explore featured projects" data-tr="Öne çıkan projeleri incele">Explore featured projects</a>
              <a class="btn" href="#catalog" data-en="Browse all {total_projects} projects" data-tr="Tüm {total_projects} projeye göz at">Browse all {total_projects} projects</a>
              <a class="btn" href="https://github.com/{GH_USER}" target="_blank" rel="noopener">GitHub</a>
              <a class="btn" href="https://www.linkedin.com/in/zafer-sezer-altun-28934417b/" target="_blank" rel="noopener">LinkedIn</a>
            </div>
          </div>

          <div class="hero-metrics" aria-label="Verified portfolio metrics">
            <div class="metric-box">
              <span class="metric-val accent">{total_projects}</span>
              <span class="metric-lbl" data-en="MIT Open-Source Projects" data-tr="MIT Açık Kaynak Proje">MIT Open-Source Projects</span>
            </div>
            <div class="metric-box">
              <span class="metric-val">{total_core_tests:,}</span>
              <span class="metric-lbl" data-en="Automated Unit &amp; Integration Tests" data-tr="Otomatik Birim ve Entegrasyon Testi">Automated Unit &amp; Integration Tests</span>
            </div>
            <div class="metric-box">
              <span class="metric-val">4</span>
              <span class="metric-lbl" data-en="Stacks: .NET, TS, Python, Rust" data-tr="Yığın: .NET, TS, Python, Rust">Stacks: .NET, TS, Python, Rust</span>
            </div>
            <div class="metric-box">
              <span class="metric-val">EN / TR</span>
              <span class="metric-lbl" data-en="Bilingual, Local, Zero Telemetry" data-tr="Çift Dilli, Yerel, Telemetrisiz">Bilingual, Local, Zero Telemetry</span>
            </div>
            <div class="profile-note">
              <strong data-en="Zafer Sezer Altun · Istanbul" data-tr="Zafer Sezer Altun · İstanbul">Zafer Sezer Altun · Istanbul</strong>
              <span data-en="Computer Engineering (International Balkan University, studies on hold) · Former President, IBU Esports · Windows, Linux, Networking &amp; Software." data-tr="Bilgisayar Mühendisliği (Uluslararası Balkan Üniversitesi, kaydı dondurulmuş) · Eski IBU Esports Başkanı · Windows, Linux, Ağ ve Yazılım.">Computer Engineering (International Balkan University, studies on hold) · Former President, IBU Esports · Windows, Linux, Networking &amp; Software.</span>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section class="section" id="featured">
      <div class="container">
        <div class="sec-head">
          <div>
            <h2 data-en="Featured 6 Projects" data-tr="Öne Çıkan 6 Proje">Featured 6 Projects</h2>
            <p class="sec-sub" data-en="Flagship open-source releases spanning AI agent orchestration, visual Windows automation, encrypted LAN transfer, stream control, network troubleshooting and e-commerce accounting." data-tr="Yapay zekâ ajan yönetimi, görsel Windows otomasyonu, şifreli yerel ağ aktarımı, yayıncı paneli, ağ arıza laboratuvarı ve e-ticaret kâr defterini kapsayan 6 ana proje.">Flagship open-source releases spanning AI agent orchestration, visual Windows automation, encrypted LAN transfer, stream control, network troubleshooting and e-commerce accounting.</p>
          </div>
        </div>

        <div class="featured-grid">
{featured_html}
        </div>
      </div>
    </section>

    <section class="section section-alt" id="catalog">
      <div class="container">
        <div class="sec-head">
          <div>
            <h2 data-en="Complete Project Catalog ({total_projects} Tools)" data-tr="Tüm Proje Kataloğu ({total_projects} Araç)">Complete Project Catalog ({total_projects} Tools)</h2>
            <p class="sec-sub" data-en="All 18 new open-source projects plus the 3 classic releases (Mihenk, PrintReady, ServerDeck). Filter live by name, category or primary language." data-tr="18 yeni açık kaynak proje ile 3 klasik sürüm (Mihenk, PrintReady, ServerDeck). Ad, kategori veya teknolojiye göre anında filtreleyin.">All 18 new open-source projects plus the 3 classic releases (Mihenk, PrintReady, ServerDeck). Filter live by name, category or primary language.</p>
          </div>
        </div>

        <div class="catalog-controls" role="region" aria-label="Project search and filters">
          <div class="search-row">
            <div class="search-wrap">
              <input id="project-search" class="search-input" type="search" placeholder="Search projects, technologies, features..." data-placeholder-en="Search projects, technologies, features..." data-placeholder-tr="Proje, teknoloji veya özellik ara..." aria-label="Search projects">
            </div>
            <span id="catalog-count" class="result-count">{total_projects} of {total_projects} projects</span>
          </div>
          <div class="filter-groups">
            <div class="filter-group" role="group" aria-label="Filter by category">
              <span class="filter-label" data-en="Category:" data-tr="Kategori:">Category:</span>
              {"".join(cat_buttons)}
            </div>
            <div class="filter-group" role="group" aria-label="Filter by technology">
              <span class="filter-label" data-en="Stack:" data-tr="Teknoloji:">Stack:</span>
              {"".join(tech_buttons)}
            </div>
          </div>
        </div>

        <div class="catalog-grid">
{catalog_html}
        </div>

        <div id="catalog-empty" class="empty-state" role="status" aria-live="polite">
          <p data-en="No projects match the current search or filter combination." data-tr="Mevcut arama veya filtrelerle eşleşen proje bulunamadı.">No projects match the current search or filter combination.</p>
          <button id="catalog-reset" class="btn btn-primary" type="button" data-en="Reset filters" data-tr="Filtreleri sıfırla">Reset filters</button>
        </div>
      </div>
    </section>

    <section class="section" id="inside-mihenk">
      <div class="container">
        <div class="sec-head">
          <div>
            <h2 data-en="Inside Mihenk" data-tr="Mihenk&#x27;in İçindekiler">Inside Mihenk</h2>
            <p class="sec-sub" data-en="Nine earlier Windows diagnostic tools consolidated into one local-first program (v0.4.1, 250 automated tests)." data-tr="Daha önce ayrı olan dokuz Windows teşhis aracının tek yerel programda birleşmiş hâli (v0.4.1, 250 otomatik test).">Nine earlier Windows diagnostic tools consolidated into one local-first program (v0.4.1, 250 automated tests).</p>
          </div>
          <a class="btn btn-sm" href="projects/mihenk.html" data-en="Open Mihenk page" data-tr="Mihenk sayfasını aç">Open Mihenk page</a>
        </div>

        <div class="compact-bento">
          <article class="surface interactive compact-card">
            <a class="shot-stage" href="projects/mihenk.html" tabindex="-1" aria-hidden="true">
              <div class="shot-frame"><img src="assets/screenshots/mihenk-checks-dark-en.png" alt="" loading="lazy"></div>
            </a>
            <div class="card-body">
              <h3 class="card-title" data-en="System checks" data-tr="Sistem kontrolleri">System checks</h3>
              <p class="card-desc" data-en="Disk, updates, drivers, startup, services, errors and battery in one list, with clear next actions." data-tr="Disk, güncellemeler, sürücüler, başlangıç, hizmetler, hatalar ve pil tek listede, her biri için net çözüm adımlarıyla.">Disk, updates, drivers, startup, services, errors and battery in one list, with clear next actions.</p>
            </div>
          </article>
          <article class="surface interactive compact-card">
            <a class="shot-stage" href="projects/mihenk.html" tabindex="-1" aria-hidden="true">
              <div class="shot-frame"><img src="assets/screenshots/mihenk-devices-dark-en.png" alt="" loading="lazy"></div>
            </a>
            <div class="card-body">
              <h3 class="card-title" data-en="Internet and network" data-tr="İnternet ve ağ">Internet and network</h3>
              <p class="card-desc" data-en="Outage history with a PDF report for the ISP, step-by-step network tests, LAN devices, open ports and firewall rules." data-tr="Sağlayıcıya sunulacak PDF raporlu kesinti geçmişi, adım adım ağ testi, yerel ağ cihazları, açık portlar ve güvenlik duvarı kuralları.">Outage history with a PDF report for the ISP, step-by-step network tests, LAN devices, open ports and firewall rules.</p>
            </div>
          </article>
          <article class="surface interactive compact-card">
            <a class="shot-stage" href="projects/mihenk.html" tabindex="-1" aria-hidden="true">
              <div class="shot-frame"><img src="assets/screenshots/mihenk-disk-dark-en.png" alt="" loading="lazy"></div>
            </a>
            <div class="card-body">
              <h3 class="card-title" data-en="Disk and files" data-tr="Disk ve dosyalar">Disk and files</h3>
              <p class="card-desc" data-en="Storage map, duplicate finder, undoable bulk renaming and redacting personal data in PDFs and images." data-tr="Disk haritası, kopya dosyalar, geri alınabilen toplu adlandırma ve PDF/resimlerdeki kişisel bilgileri karartma.">Storage map, duplicate finder, undoable bulk renaming and redacting personal data in PDFs and images.</p>
            </div>
          </article>
        </div>
      </div>
    </section>

    <section class="section section-alt" id="troubleshooting">
      <div class="container">
        <div class="sec-head">
          <div>
            <h2 data-en="Troubleshooting Notes" data-tr="Sorun Çözme Notları">Troubleshooting Notes</h2>
            <p class="sec-sub" data-en="Three real problems diagnosed on a Windows PC, from first symptom to verified fix." data-tr="Bir Windows bilgisayarda karşılaşılan üç gerçek sorun; ilk belirtiden doğrulanmış çözüme kadar.">Three real problems diagnosed on a Windows PC, from first symptom to verified fix.</p>
          </div>
          <a class="btn btn-sm" href="projects/troubleshooting.html" data-en="Read all notes" data-tr="Tüm notları oku">Read all notes</a>
        </div>
        <div class="compact-bento">
          <article class="surface interactive compact-card">
            <div class="card-body">
              <h3 class="card-title"><a href="projects/troubleshooting.html#unreliable-connection" data-en="A site that is reachable and unreachable at the same time" data-tr="Hem açılan hem açılmayan site">A site that is reachable and unreachable at the same time</a></h3>
              <p class="card-desc" data-en="The network test reported google.com as unreachable while the browser loaded pages normally." data-tr="Ağ testi google.com için erişilemiyor diyordu, ancak tarayıcı sayfaları sorunsuz açıyordu.">The network test reported google.com as unreachable while the browser loaded pages normally.</p>
            </div>
          </article>
          <article class="surface interactive compact-card">
            <div class="card-body">
              <h3 class="card-title"><a href="projects/troubleshooting.html#firewall-rule" data-en="A firewall rule that blocked nothing" data-tr="Hiçbir şeyi engellemeyen güvenlik duvarı kuralı">A firewall rule that blocked nothing</a></h3>
              <p class="card-desc" data-en="An outbound block rule was created without error, yet the test executable still connected online." data-tr="Bir deneme programını engelleyen kural hatasız eklendi, ancak program yine de internete çıkıyordu.">An outbound block rule was created without error, yet the test executable still connected online.</p>
            </div>
          </article>
          <article class="surface interactive compact-card">
            <div class="card-body">
              <h3 class="card-title"><a href="projects/troubleshooting.html#dns-cache" data-en="An error message nobody could read" data-tr="Okunamayan hata mesajı">An error message nobody could read</a></h3>
              <p class="card-desc" data-en="Clearing the DNS cache failed on Windows 11, and the Turkish error output came back garbled." data-tr="Windows 11'de DNS önbelleğini temizleme başarısız oldu ve Türkçe hata metni bozuk karakterlerle döndü.">Clearing the DNS cache failed on Windows 11, and the Turkish error output came back garbled.</p>
            </div>
          </article>
        </div>
      </div>
    </section>

    <section class="section" id="skills">
      <div class="container">
        <div class="sec-head">
          <div>
            <h2 data-en="Capabilities, Stack &amp; Engineering Standards" data-tr="Yetenekler, Teknoloji Yığını ve Mühendislik Standartları">Capabilities, Stack &amp; Engineering Standards</h2>
            <p class="sec-sub" data-en="Local-first architecture, automated verification and transparent disclosure of test scope." data-tr="Yerel mimari, otomatik doğrulama ve test kapsamının şeffaf paylaşımı.">Local-first architecture, automated verification and transparent disclosure of test scope.</p>
          </div>
        </div>

        <div class="skills-bento">
          <div class="surface skill-tile">
            <h3 data-en="Core Focus Areas" data-tr="Temel Odak Alanları">Core Focus Areas</h3>
            <ul class="skill-list">
              <li data-en="IT Support &amp; Windows 10/11 Systems Troubleshooting" data-tr="BT Destek ve Windows 10/11 Sistem Sorun Giderme">IT Support &amp; Windows 10/11 Systems Troubleshooting</li>
              <li data-en="Network Diagnostics (DNS, VLAN, ACL, NAT, ICMP, TCP/HTTP)" data-tr="Ağ Teşhisi (DNS, VLAN, ACL, NAT, ICMP, TCP/HTTP)">Network Diagnostics (DNS, VLAN, ACL, NAT, ICMP, TCP/HTTP)</li>
              <li data-en="Windows &amp; Linux Server Administration (Docker, SSH, systemd)" data-tr="Windows ve Linux Sunucu Yönetimi (Docker, SSH, systemd)">Windows &amp; Linux Server Administration (Docker, SSH, systemd)</li>
              <li data-en="Local-First Desktop, Cryptography &amp; Automation Tooling" data-tr="Yerel Masaüstü, Şifreleme ve Otomasyon Araçları">Local-First Desktop, Cryptography &amp; Automation Tooling</li>
              <li data-en="AI Agent Workflows &amp; Local LLM Evaluation" data-tr="Yapay Zekâ Ajan İş Akışları ve Yerel LLM Ölçümü">AI Agent Workflows &amp; Local LLM Evaluation</li>
            </ul>
          </div>

          <div class="surface skill-tile">
            <h3 data-en="Technologies &amp; Tooling" data-tr="Teknolojiler ve Araçlar">Technologies &amp; Tooling</h3>
            <div class="stack-pills">
              <span class="stack-pill">C# / .NET 10</span>
              <span class="stack-pill">WinForms + WebView2</span>
              <span class="stack-pill">ASP.NET Core</span>
              <span class="stack-pill">TypeScript</span>
              <span class="stack-pill">Node.js 22/24</span>
              <span class="stack-pill">React</span>
              <span class="stack-pill">Python 3.11+</span>
              <span class="stack-pill">Pillow / NumPy</span>
              <span class="stack-pill">Rust / Tauri 2</span>
              <span class="stack-pill">RustCrypto / rustls</span>
              <span class="stack-pill">SQLite WAL / FTS5</span>
              <span class="stack-pill">xUnit / pytest</span>
              <span class="stack-pill">Docker &amp; SSH</span>
              <span class="stack-pill">GitHub Actions</span>
            </div>
          </div>

          <div class="surface skill-tile">
            <h3 data-en="Transparent AI-Assisted Process" data-tr="Şeffaf Yapay Zekâ Destekli Süreç">Transparent AI-Assisted Process</h3>
            <p data-en="These projects are written with AI coding agents (Claude Code and Antigravity) under human direction. Agents also reviewed each other&#x27;s work." data-tr="Bu projeler, insan yönlendirmesiyle yapay zekâ kodlama ajanları (Claude Code ve Antigravity) kullanılarak yazıldı. Ajanlar birbirinin işini de denetledi.">These projects are written with AI coding agents (Claude Code and Antigravity) under human direction. Agents also reviewed each other&#x27;s work.</p>
            <p data-en="The new projects have automated tests, SHA-256 checksums, no telemetry and a list of known limits that says what was not tested. The programs are not code-signed." data-tr="Yeni projelerde otomatik testler, SHA-256 özetleri ve nelerin denenmediğini söyleyen bir sınırlar listesi vardır; telemetri yoktur. Programlar kod imzalı değildir.">The new projects have automated tests, SHA-256 checksums, no telemetry and a list of known limits that says what was not tested. The programs are not code-signed.</p>
          </div>
        </div>
      </div>
    </section>
  </main>

  <footer class="site-footer" id="contact">
    <div class="container">
      <div class="surface footer-cta">
        <div>
          <h3 data-en="Open to IT Support, Systems &amp; Software Opportunities" data-tr="BT Destek, Sistem Yönetimi ve Yazılım Fırsatlarına Açık">Open to IT Support, Systems &amp; Software Opportunities</h3>
          <p data-en="Based in Istanbul · Computer Engineering studies on hold (International Balkan University)." data-tr="İstanbul · Bilgisayar Mühendisliği, kaydı dondurulmuş (Uluslararası Balkan Üniversitesi).">Based in Istanbul · Computer Engineering studies on hold (International Balkan University).</p>
        </div>
        <div class="hero-actions">
          <a class="btn btn-primary" href="mailto:zafer.s.altun@gmail.com" data-en="Email Zafer" data-tr="E-posta Gönder">Email Zafer</a>
          <a class="btn" href="https://www.linkedin.com/in/zafer-sezer-altun-28934417b/" target="_blank" rel="noopener">LinkedIn</a>
          <a class="btn" href="https://github.com/{GH_USER}" target="_blank" rel="noopener">GitHub</a>
        </div>
      </div>

      <div class="footer-bottom">
        <span data-en="&copy; 2026 Zafer Sezer Altun &middot; MIT Licensed Open-Source Portfolio" data-tr="&copy; 2026 Zafer Sezer Altun &middot; MIT Lisanslı Açık Kaynak Portföyü">&copy; 2026 Zafer Sezer Altun &middot; MIT Licensed Open-Source Portfolio</span>
        <div class="footer-links">
          <a href="https://github.com/{GH_USER}" target="_blank" rel="noopener">GitHub</a>
          <a href="https://www.linkedin.com/in/zafer-sezer-altun-28934417b/" target="_blank" rel="noopener">LinkedIn</a>
          <a href="mailto:zafer.s.altun@gmail.com">zafer.s.altun@gmail.com</a>
        </div>
      </div>
    </div>
  </footer>

  <script src="assets/js/site.js" defer></script>
</body>
</html>
"""


def build_detail_page(idx: int, p: dict) -> str:
    slug = p["slug"]
    repo_url = f"https://github.com/{GH_USER}/{p['repo']}"
    rel_url = f"{repo_url}/releases/latest"
    cat_en, cat_tr = CAT_MAP[p["cat"]]
    hue = p["hue"]
    first_shot = p["shots"][0][0]
    og_img = f"{SITE_URL}/assets/screenshots/{slug}/{first_shot}.png"

    prev_p = PROJECTS[(idx - 1) % len(PROJECTS)]
    next_p = PROJECTS[(idx + 1) % len(PROJECTS)]

    shots_html = []
    for fname, cap_en, cap_tr in p["shots"]:
        shots_html.append(
            f"""        <figure class="surface interactive shot-card">
          <div class="shot-stage"><div class="shot-frame"><img src="../assets/screenshots/{slug}/{fname}.png" alt="{e(p['name'])} — {e(cap_en)}" loading="lazy" decoding="async"></div></div>
          <figcaption><span data-en="{e(cap_en)}" data-tr="{e(cap_tr)}">{e(cap_en)}</span><span data-en="Click to zoom" data-tr="Büyütmek için tıklayın">Click to zoom</span></figcaption>
        </figure>"""
        )

    features_html = "\n".join(
        f'              <li data-en="{e(f_en)}" data-tr="{e(f_tr)}">{e(f_en)}</li>'
        for f_en, f_tr in p["features"]
    )
    tags_html = "".join(f'<span class="stack-pill">{e(t)}</span>' for t in p["tags"])

    return f"""<!DOCTYPE html>
<html lang="en" data-theme="dark">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(p['name'])} ({e(p['version'])}) — Zafer Altun</title>
  <meta name="description" content="{e(p['short'][0])}">
  <meta property="og:title" content="{e(p['name'])} ({e(p['version'])}) — Open-Source Project by Zafer Altun">
  <meta property="og:description" content="{e(p['short'][0])}">
  <meta property="og:type" content="article">
  <meta property="og:url" content="{SITE_URL}/projects/{slug}.html">
  <meta property="og:image" content="{og_img}">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="canonical" href="{SITE_URL}/projects/{slug}.html">
  <link rel="icon" href="../assets/icon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="../assets/css/style.css">
  <style>
    :root {{ --proj-accent: hsl({hue}, 62%, 34%); --proj-soft: hsla({hue}, 62%, 34%, 0.12); }}
    [data-theme="dark"] {{ --proj-accent: hsl({hue}, 74%, 64%); --proj-soft: hsla({hue}, 74%, 64%, 0.16); }}
    [data-theme="dark"] .btn-proj {{ color: #0a100d; font-weight: 700; }}
    [data-theme="dark"] .btn-proj:hover {{ color: #0a100d; }}
  </style>
</head>
<body>
  <a class="skip-link" href="#main" data-en="Skip to content" data-tr="İçeriğe geç">Skip to content</a>

{render_header("../")}

  <main id="main" class="container">
    <nav class="breadcrumb" aria-label="Breadcrumb">
      <a href="../index.html" data-en="Portfolio" data-tr="Portföy">Portfolio</a>
      <span aria-hidden="true">/</span>
      <a href="../index.html#catalog" data-en="Projects" data-tr="Projeler">Projects</a>
      <span aria-hidden="true">/</span>
      <span>{e(slug)}</span>
    </nav>

    <section class="surface detail-aura">
      <span class="sec-eyebrow" style="color:var(--proj-accent)" data-en="{e(cat_en)}" data-tr="{e(cat_tr)}">{e(cat_en)}</span>
      <h1 class="detail-title">{e(p['name'])}</h1>
      <p class="detail-lead" data-en="{e(p['short'][0])}" data-tr="{e(p['short'][1])}">{e(p['short'][0])}</p>
      <div class="hero-actions">
        <a class="btn btn-proj" href="{rel_url}" target="_blank" rel="noopener" data-en="Download Latest Release" data-tr="Son Sürümü İndir">Download Latest Release</a>
        <a class="btn" href="{repo_url}" target="_blank" rel="noopener" data-en="GitHub Source" data-tr="GitHub Kaynak Kodu">GitHub Source</a>
        <a class="btn" href="{repo_url}/issues" target="_blank" rel="noopener" data-en="Report an Issue" data-tr="Sorun Bildir">Report an Issue</a>
      </div>

      <div class="detail-specs">
        <div class="dspec"><span class="dspec-k" data-en="Version" data-tr="Sürüm">Version</span><span class="dspec-v">{e(p['version'])}</span></div>
        <div class="dspec"><span class="dspec-k" data-en="Platform" data-tr="Platform">Platform</span><span class="dspec-v">{e(p['platform'])}</span></div>
        <div class="dspec"><span class="dspec-k" data-en="Verified Tests" data-tr="Doğrulanmış Test">Verified Tests</span><span class="dspec-v" style="color:var(--ok)" data-en="{e(p['tests_en'])}" data-tr="{e(p['tests_tr'])}">{e(p['tests_en'])}</span></div>
        <div class="dspec"><span class="dspec-k" data-en="Repository" data-tr="Depo">Repository</span><span class="dspec-v">{e(p['repo'])}</span></div>
        <div class="dspec"><span class="dspec-k" data-en="License" data-tr="Lisans">License</span><span class="dspec-v">MIT</span></div>
      </div>
    </section>

    <section class="section" style="padding-top:16px">
      <div class="sec-head">
        <div>
          <h2 data-en="Application Screenshots" data-tr="Uygulama Ekran Görüntüleri">Application Screenshots</h2>
          <p class="sec-sub" data-en="Captured directly from the local build. Click any image for full-screen Lightbox preview (arrow keys and Esc supported)." data-tr="Doğrudan yerel derlemeden yakalanmıştır. Tam ekran Lightbox görünümü için görsele tıklayın (ok tuşları ve Esc desteklenir).">Captured directly from the local build. Click any image for full-screen Lightbox preview (arrow keys and Esc supported).</p>
        </div>
      </div>
      <div class="detail-shots">
{chr(10).join(shots_html)}
      </div>
    </section>

    <section class="section" style="padding-top:10px">
      <div class="detail-bento">
        <div class="surface panel-a">
          <h3 data-en="Problem Solved" data-tr="Çözdüğü Sorun">Problem Solved</h3>
          <p data-en="{e(p['why'][0])}" data-tr="{e(p['why'][1])}">{e(p['why'][0])}</p>
          <h3 data-en="Technical Architecture" data-tr="Teknik Mimari">Technical Architecture</h3>
          <p data-en="{e(p['how'][0])}" data-tr="{e(p['how'][1])}">{e(p['how'][0])}</p>
          <h3 data-en="Runtime Requirements" data-tr="Çalışma Zamanı Gereksinimleri">Runtime Requirements</h3>
          <p data-en="{e(p['run'][0])}" data-tr="{e(p['run'][1])}">{e(p['run'][0])}</p>
        </div>
        <div class="surface panel-b">
          <h3 data-en="Key Features" data-tr="Temel Özellikler">Key Features</h3>
          <ul>
{features_html}
          </ul>
          <h3 style="margin-top:22px" data-en="Technologies Used" data-tr="Kullanılan Teknolojiler">Technologies Used</h3>
          <div class="stack-pills">{tags_html}</div>
          <div class="test-cmd-box">
            <strong data-en="Verified test runs: " data-tr="Doğrulanmış test çalıştırmaları: ">Verified test runs: </strong>{e(p['test_cmd'])}
          </div>
        </div>
      </div>
    </section>

    <section class="section" style="padding-top:6px">
      <div class="notice-box">
        <strong data-en="Known Limitations &amp; Integrity: " data-tr="Bilinen Sınırlamalar ve Bütünlük: ">Known Limitations &amp; Integrity: </strong>
        <span data-en="{e(p['limits'][0])}" data-tr="{e(p['limits'][1])}">{e(p['limits'][0])}</span>
        <span data-en=" Verify release downloads against SHA256SUMS.txt." data-tr=" Sürüm indirmelerini SHA256SUMS.txt ile doğrulayın."> Verify release downloads against SHA256SUMS.txt.</span>
      </div>

      <nav class="pager-nav" aria-label="Project navigation">
        <a class="btn" href="{prev_p['slug']}.html">&larr; {e(prev_p['name'])}</a>
        <a class="btn" href="../index.html#catalog" data-en="All projects" data-tr="Tüm projeler">All projects</a>
        <a class="btn" href="{next_p['slug']}.html">{e(next_p['name'])} &rarr;</a>
      </nav>
    </section>
  </main>

  <footer class="site-footer">
    <div class="container">
      <div class="footer-bottom">
        <span>&copy; 2026 Zafer Sezer Altun &middot; MIT License</span>
        <div class="footer-links">
          <a href="{repo_url}" target="_blank" rel="noopener">GitHub</a>
          <a href="{rel_url}" target="_blank" rel="noopener" data-en="Releases" data-tr="Sürümler">Releases</a>
          <a href="../index.html" data-en="Portfolio" data-tr="Portföy">Portfolio</a>
        </div>
      </div>
    </div>
  </footer>

  <script src="../assets/js/site.js" defer></script>
</body>
</html>
"""


def build_sitemap() -> str:
    urls = [f"  <url><loc>{SITE_URL}/</loc></url>"]
    for p in PROJECTS:
        urls.append(f"  <url><loc>{SITE_URL}/projects/{p['slug']}.html</loc></url>")
    for c in EARLIER:
        urls.append(f"  <url><loc>{SITE_URL}/projects/{c['slug']}.html</loc></url>")
    urls.append(f"  <url><loc>{SITE_URL}/projects/troubleshooting.html</loc></url>")
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(urls)
        + "\n</urlset>\n"
    )


def main() -> None:
    (ROOT / "index.html").write_text(build_index(), encoding="utf-8")
    projects_dir = ROOT / "projects"
    projects_dir.mkdir(exist_ok=True)
    for idx, p in enumerate(PROJECTS):
        out = projects_dir / f"{p['slug']}.html"
        out.write_text(build_detail_page(idx, p), encoding="utf-8")
    (ROOT / "sitemap.xml").write_text(build_sitemap(), encoding="utf-8")
    print(f"Generated index.html, {len(PROJECTS)} detail pages, and sitemap.xml.")


if __name__ == "__main__":
    main()
