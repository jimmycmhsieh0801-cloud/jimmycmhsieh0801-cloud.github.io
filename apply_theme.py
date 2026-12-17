"""Idempotent v3 visual-first upgrader for hub_site (Inline SVG micro-charts + KPI split cards)."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from bs4 import BeautifulSoup

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")

BASE_DIR = Path(__file__).resolve().parent
CSS_HREF = "/assets/theme.v2.css"
JS_SRC = "/assets/ui.v2.js"
SITE_URL = "https://jimmycmhsieh0801-cloud.github.io/"

PILOT_GUIDES = [
    "guide-shopee-1211-fee-65-vs-65pct.html",
    "guide-gift-tax-273w-inheritance-1492w-2027.html",
    "guide-income-tax-2027-115-vs-116-frozen.html",
]

OG_IMAGE_MAP = {
    "index.html": f"{SITE_URL}assets/og/og-hub.v1.jpg",
    "guide-shopee-1211-fee-65-vs-65pct.html": f"{SITE_URL}assets/og/og-shopee.v1.jpg",
    "guide-gift-tax-273w-inheritance-1492w-2027.html": f"{SITE_URL}assets/og/og-gift-2027.v1.jpg",
    "guide-income-tax-2027-115-vs-116-frozen.html": f"{SITE_URL}assets/og/og-income-2027.v1.jpg",
}

CAT_OG_MAP = {
    "house": f"{SITE_URL}assets/og/og-house.v1.jpg",
    "labor": f"{SITE_URL}assets/og/og-labor.v1.jpg",
    "ecom": f"{SITE_URL}assets/og/og-shopee.v1.jpg",
    "tax": f"{SITE_URL}assets/og/og-tax.v1.jpg",
    "life": f"{SITE_URL}assets/og/og-life.v1.jpg",
}

FEATURED_SLUGS = [
    "tw-ecommerce-margin-calc",
    "tw-mortgage-calc",
    "tw-income-tax-calc",
    "tw-labor-pension-calc",
]

SVG_CALC = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="2" width="16" height="20" rx="2"/><line x1="8" y1="6" x2="16" y2="6"/><line x1="8" y1="10" x2="8" y2="10.01"/><line x1="12" y1="10" x2="12" y2="10.01"/><line x1="16" y1="10" x2="16" y2="10.01"/><line x1="8" y1="14" x2="8" y2="14.01"/><line x1="12" y1="14" x2="12" y2="14.01"/><line x1="16" y1="14" x2="16" y2="14.01"/><line x1="8" y1="18" x2="16" y2="18"/></svg>'

BENTO_CHARTS = {
    "tw-ecommerce-margin-calc": (
        '<div class="tw-ui-svg-box">'
        '<svg viewBox="0 0 260 66" role="img" aria-label="蝦皮免運方案 6.5% 與 65 元交叉圖">'
        '<title>蝦皮 12/11 新制：客單價 1,000 元為 6.5% 與 65 元分水嶺</title>'
        '<line x1="16" y1="54" x2="244" y2="54" stroke="#cbd5e1" stroke-width="1"/>'
        '<line x1="16" y1="52" x2="244" y2="12" stroke="#c2410c" stroke-width="2"/>'
        '<polyline points="16,52 130,32 244,32" fill="none" stroke="#1d4ed8" stroke-width="2.2"/>'
        '<circle cx="130" cy="32" r="4" fill="#0f172a"/>'
        '<text x="130" y="22" text-anchor="middle" font-size="9" font-weight="700" fill="#0f172a">分水嶺 $1,000</text>'
        '<text x="200" y="13" font-size="8" fill="#c2410c">6.5%</text>'
        '<text x="204" y="43" font-size="8" font-weight="700" fill="#1d4ed8">固定 $65</text>'
        '</svg>'
        '<div class="tw-ui-svg-cap">客單 &lt; $1,000 選 6.5%｜&gt; $1,000 選 65 元更省</div>'
        '</div>'
    ),
    "tw-mortgage-calc": (
        '<div class="tw-ui-svg-box">'
        '<svg viewBox="0 0 260 66" role="img" aria-label="房貸寬限期前後月付金對比圖">'
        '<title>千萬房貸 2.2% 30 年（寬限 5 年）：寬限期 $18,333 跳升至 $43,372</title>'
        '<rect x="34" y="34" width="66" height="20" rx="4" fill="#93c5fd"/>'
        '<rect x="150" y="10" width="66" height="44" rx="4" fill="#1d4ed8"/>'
        '<text x="67" y="29" text-anchor="middle" font-size="9" font-weight="700" fill="#0f172a">$18,333</text>'
        '<text x="183" y="28" text-anchor="middle" font-size="9" font-weight="700" fill="#ffffff">$43,372</text>'
        '<text x="67" y="63" text-anchor="middle" font-size="8" fill="#475569">寬限期內(只繳息)</text>'
        '<text x="183" y="63" text-anchor="middle" font-size="8" fill="#475569">期滿後(2.36倍)</text>'
        '</svg>'
        '<div class="tw-ui-svg-cap">以 1,000 萬 / 2.2% / 30 年（寬限 5 年）試算</div>'
        '</div>'
    ),
    "tw-income-tax-calc": (
        '<div class="tw-ui-svg-box">'
        '<svg viewBox="0 0 260 66" role="img" aria-label="115及116年度單身免稅門檻構成條">'
        '<title>2027/5 報稅適用 115 年度：免稅 10.1 萬 + 標扣 13.6 萬 + 薪扣 22.7 萬 = 46.4 萬</title>'
        '<rect x="14" y="18" width="50" height="18" rx="3" fill="#60a5fa"/>'
        '<rect x="66" y="18" width="68" height="18" rx="3" fill="#2563eb"/>'
        '<rect x="136" y="18" width="110" height="18" rx="3" fill="#1e3a8a"/>'
        '<text x="39" y="30" text-anchor="middle" font-size="8" font-weight="700" fill="#fff">10.1萬</text>'
        '<text x="100" y="30" text-anchor="middle" font-size="8" font-weight="700" fill="#fff">13.6萬</text>'
        '<text x="191" y="30" text-anchor="middle" font-size="8" font-weight="700" fill="#fff">薪扣 22.7萬</text>'
        '<text x="130" y="53" text-anchor="middle" font-size="9" font-weight="700" fill="#0f172a">單身年薪 ≤ NT$ 46.4 萬免繳稅（116年凍漲同額）</text>'
        '</svg>'
        '<div class="tw-ui-svg-cap">115 年度免稅額＋標扣＋薪扣合計 46.4 萬</div>'
        '</div>'
    ),
    "tw-labor-pension-calc": (
        '<div class="tw-ui-svg-box">'
        '<svg viewBox="0 0 260 66" role="img" aria-label="勞退自提 6% 與 4% 複利累積對比圖">'
        '<title>雇主提繳 6% 與自提合計 12% 複利累積差距</title>'
        '<path d="M16,52 Q130,44 244,28" fill="none" stroke="#94a3b8" stroke-width="2" stroke-dasharray="4 3"/>'
        '<path d="M16,52 Q130,34 244,8" fill="none" stroke="#047857" stroke-width="2.5"/>'
        '<circle cx="244" cy="8" r="3.5" fill="#047857"/>'
        '<text x="240" y="13" text-anchor="end" font-size="8" font-weight="700" fill="#047857">自提+6% (雙倍+節稅)</text>'
        '<text x="240" y="42" text-anchor="end" font-size="8" fill="#64748b">僅雇主6%</text>'
        '</svg>'
        '<div class="tw-ui-svg-cap">2026 提繳級距 29,500～150,000 元｜自提免計薪資稅</div>'
        '</div>'
    ),
}

GUIDE_VISUALS = {
    "guide-shopee-1211-fee-65-vs-65pct.html": (
        '<!-- TW-VISUAL:START -->'
        '<div class="tw-ui-kpi-split">'
        '<div class="tw-ui-kpi-card"><div class="tw-ui-kpi-cond">2026/12/11 起｜客單價 &lt; NT$ 1,000</div><div class="tw-ui-kpi-big">選 6.5% 比例</div><div class="tw-ui-kpi-note">微額訂單（≤ $99）一律強制 6.5%</div></div>'
        '<div class="tw-ui-kpi-card is-alt"><div class="tw-ui-kpi-cond">2026/12/11 起｜客單價 &gt; NT$ 1,000</div><div class="tw-ui-kpi-big">選固定 NT$ 65</div><div class="tw-ui-kpi-note">限非冷凍方案一／二；小舖不適用</div></div>'
        '</div>'
        '<figure class="tw-ui-figure">'
        '<svg viewBox="0 0 560 150" role="img" aria-label="蝦皮免運專案 6.5% 與 65 元損益分水嶺折線圖">'
        '<title>蝦皮 12/11 新制免運費率曲線：1,000 元交叉點</title>'
        '<line x1="50" y1="125" x2="530" y2="125" stroke="#cbd5e1" stroke-width="1"/>'
        '<line x1="50" y1="20" x2="50" y2="125" stroke="#cbd5e1" stroke-width="1"/>'
        '<line x1="50" y1="120" x2="530" y2="20" stroke="#c2410c" stroke-width="2.5"/>'
        '<polyline points="50,120 260,76 530,76" fill="none" stroke="#1d4ed8" stroke-width="2.8"/>'
        '<circle cx="260" cy="76" r="5" fill="#0f172a"/>'
        '<text x="260" y="62" text-anchor="middle" font-size="12" font-weight="700" fill="#0f172a">分水嶺 $1,000（免運費 $65）</text>'
        '<text x="520" y="18" text-anchor="end" font-size="11" font-weight="700" fill="#c2410c">6.5% 方案（越高越貴）</text>'
        '<text x="430" y="95" font-size="11" font-weight="700" fill="#1d4ed8">每筆固定 $65</text>'
        '</svg>'
        '<figcaption>圖解：12/11 起蝦皮免運專案公式 <code>65 ÷ 0.065 = 1,000 元</code>，客單破千選 每筆固定 65 元才划算（另須加計 2.5% 金流費與品類成交費）。</figcaption>'
        '</figure>'
        '<!-- TW-VISUAL:END -->'
    ),
    "guide-gift-tax-273w-inheritance-1492w-2027.html": (
        '<!-- TW-VISUAL:START -->'
        '<div class="tw-ui-kpi-split">'
        '<div class="tw-ui-kpi-card"><div class="tw-ui-kpi-cond">2027/1/1 起｜每人每年贈與稅免稅額</div><div class="tw-ui-kpi-big">NT$ 273 萬 <span style="font-size:0.9rem;color:#047857;">(+29萬)</span></div><div class="tw-ui-kpi-note">父母合贈 1 年免稅 NT$ 546 萬</div></div>'
        '<div class="tw-ui-kpi-card is-alt"><div class="tw-ui-kpi-cond">2027/1/1 起｜遺產稅免稅額</div><div class="tw-ui-kpi-big">NT$ 1,492 萬 <span style="font-size:0.9rem;color:#047857;">(+159萬)</span></div><div class="tw-ui-kpi-note">兩稅課稅級距（10%–20%）維持不變</div></div>'
        '</div>'
        '<figure class="tw-ui-figure">'
        '<svg viewBox="0 0 560 140" role="img" aria-label="2026 與 2027 年贈與稅免稅額階梯對比圖">'
        '<title>2026 vs 2027 贈與稅與跨年雙倍免稅移轉空間</title>'
        '<rect x="40" y="34" width="140" height="24" rx="4" fill="#94a3b8"/>'
        '<rect x="40" y="76" width="160" height="24" rx="4" fill="#1d4ed8"/>'
        '<rect x="220" y="76" width="300" height="24" rx="4" fill="#047857"/>'
        '<text x="110" y="50" text-anchor="middle" font-size="11" font-weight="700" fill="#fff">2026 單人 $244萬</text>'
        '<text x="120" y="92" text-anchor="middle" font-size="11" font-weight="700" fill="#fff">2027 單人 $273萬</text>'
        '<text x="370" y="92" text-anchor="middle" font-size="11" font-weight="700" fill="#fff">2027 夫妻合贈 $546萬（跨年可達 $1,034萬）</text>'
        '</svg>'
        '<figcaption>圖解：依財政部 116 年公告，2027/1/1 起單人年免稅額由 244 萬升至 273 萬；搭配 2026/12/31 前後跨年分批贈與，父母最高可免稅移轉 1,034 萬元。</figcaption>'
        '</figure>'
        '<!-- TW-VISUAL:END -->'
    ),
    "guide-income-tax-2027-115-vs-116-frozen.html": (
        '<!-- TW-VISUAL:START -->'
        '<div class="tw-ui-kpi-split">'
        '<div class="tw-ui-kpi-card"><div class="tw-ui-kpi-cond">2027 年 5 月報稅（適用 115 年度所得）</div><div class="tw-ui-kpi-big">免稅額 NT$ 10.1 萬</div><div class="tw-ui-kpi-note">單身年薪 ≤ 46.4 萬、雙薪夫妻 ≤ 92.8 萬免稅</div></div>'
        '<div class="tw-ui-kpi-card is-alt"><div class="tw-ui-kpi-cond">2028 年 5 月報稅（財政部公告 116 年度）</div><div class="tw-ui-kpi-big">凍漲維持不變</div><div class="tw-ui-kpi-note">CPI 漲 1.87% 未達 3% 門檻，沿用 115 年度額度</div></div>'
        '</div>'
        '<figure class="tw-ui-figure">'
        '<svg viewBox="0 0 560 135" role="img" aria-label="115年度與116年度單身免稅額扣除額構成圖">'
        '<title>單身受薪族 2027 年 5 月報稅免稅門檻構成 46.4 萬</title>'
        '<rect x="30" y="32" width="110" height="32" rx="4" fill="#60a5fa"/>'
        '<rect x="144" y="32" width="148" height="32" rx="4" fill="#2563eb"/>'
        '<rect x="296" y="32" width="234" height="32" rx="4" fill="#1e3a8a"/>'
        '<text x="85" y="52" text-anchor="middle" font-size="11" font-weight="700" fill="#fff">免稅 10.1 萬</text>'
        '<text x="218" y="52" text-anchor="middle" font-size="11" font-weight="700" fill="#fff">單身標扣 13.6 萬</text>'
        '<text x="413" y="52" text-anchor="middle" font-size="11" font-weight="700" fill="#fff">薪資特別扣除額 22.7 萬</text>'
        '<text x="280" y="96" text-anchor="middle" font-size="12" font-weight="700" fill="#0f172a">合計 NT$ 464,000 元以下免繳稅（2027/5 及 2028/5 報稅皆適用此基準）</text>'
        '</svg>'
        '<figcaption>圖解：115 年度（2027 年 5 月申報）已較 114 年度多出 1.8 萬免稅空間；財政部 2026/12/01 公告凍漲的「116 年度」是指 2028 年 5 月申報適用。</figcaption>'
        '</figure>'
        '<!-- TW-VISUAL:END -->'
    ),
}


def strip_emoji(txt: str) -> str:
    return re.sub(r"[\U00010000-\U0010ffff\u2600-\u27bf]", "", txt).strip()


def classify_text(txt: str) -> str:
    t = txt.lower()
    if any(k in t for k in ["房貸", "青安", "買房", "換屋", "契稅", "租金", "租屋"]):
        return "house"
    if any(k in t for k in ["勞退", "勞保", "加班", "資遣", "失業", "特休", "基本工資", "國定假日", "產假", "育嬰", "育兒", "傷病", "國保"]):
        return "labor"
    if any(k in t for k in ["蝦皮", "網拍", "賣家", "定存", "活存", "股", "etf", "當沖", "手續費", "跨境", "關稅", "日韓", "刷卡"]):
        return "ecom"
    if any(k in t for k in ["稅", "健保", "補充保費", "長照", "年終"]):
        return "tax"
    return "life"


def build_nav_html() -> str:
    return (
        '<!-- TW-NAV:START -->'
        '<nav class="tw-ui-nav" aria-label="主導覽列">'
        '<div class="tw-ui-nav-inner">'
        f'<a class="tw-ui-brand" href="{SITE_URL}"><span class="tw-ui-brand-mark">TW</span>台灣實用計算機工具箱</a>'
        '<div class="tw-ui-links">'
        f'<a href="{SITE_URL}">全部工具</a>'
        f'<a href="{SITE_URL}tw-ecommerce-margin-calc/">蝦皮試算</a>'
        f'<a href="{SITE_URL}tw-mortgage-calc/">房貸試算</a>'
        f'<a href="{SITE_URL}tw-income-tax-calc/">所得稅</a>'
        f'<a href="{SITE_URL}tw-labor-pension-calc/">勞退自提</a>'
        f'<a href="{SITE_URL}#guideList">深度攻略</a>'
        '</div></div></nav>'
        '<!-- TW-NAV:END -->'
    )


def ensure_v2_assets(soup: BeautifulSoup, filename: str = "", title_txt: str = "") -> None:
    head = soup.head
    if not head:
        return
    for link in head.find_all("link", attrs={"href": "/assets/theme.v1.css"}):
        link.decompose()
    for scr in head.find_all("script", attrs={"src": "/assets/ui.v1.js"}):
        scr.decompose()
    if not head.find("link", attrs={"href": CSS_HREF}):
        head.append(soup.new_tag("link", rel="stylesheet", href=CSS_HREF))
    if not head.find("script", attrs={"src": JS_SRC}):
        scr = soup.new_tag("script", src=JS_SRC)
        scr["defer"] = ""
        head.append(scr)
    og_url = OG_IMAGE_MAP.get(filename) or CAT_OG_MAP.get(classify_text(title_txt or filename), f"{SITE_URL}assets/og/og-hub.v1.jpg")
    if og_url:
        for prop, val in [
            ("og:image", og_url),
            ("og:image:width", "1200"),
            ("og:image:height", "630"),
        ]:
            tag = head.find("meta", attrs={"property": prop})
            if tag:
                tag["content"] = val
            else:
                head.append(soup.new_tag("meta", property=prop, content=val))
        tw = head.find("meta", attrs={"name": "twitter:card"})
        if not tw:
            head.append(soup.new_tag("meta", attrs={"name": "twitter:card", "content": "summary_large_image"}))


def snapshot_seo(html_text: str) -> dict:
    soup = BeautifulSoup(html_text, "html.parser")
    return {
        "title": soup.title.get_text(strip=True) if soup.title else "",
        "canonical": (soup.find("link", rel="canonical") or {}).get("href", ""),
        "has_ga4": "G-71C7MD759Q" in html_text,
        "has_adsense": "ca-pub-4296280593601685" in html_text,
        "jsonld_count": len(soup.find_all("script", attrs={"type": "application/ld+json"})),
        "h1": soup.h1.get_text(strip=True) if soup.h1 else "",
    }


def assert_seo_preserved(before: dict, after: dict, name: str) -> None:
    for k in ("title", "canonical", "has_ga4", "has_adsense", "jsonld_count", "h1"):
        if before[k] != after[k]:
            raise RuntimeError(f"SEO integrity check failed on {name} [{k}]: {before[k]} != {after[k]}")


def extract_tools_from_index(soup: BeautifulSoup) -> list[dict]:
    tools: list[dict] = []
    old_grid = soup.body.find("div", class_="grid")
    if old_grid:
        for art in old_grid.find_all("article", class_="card"):
            a = art.find("a", href=True)
            h2 = art.find("h2")
            p = art.find("p")
            if a and h2:
                tools.append({
                    "href": a["href"],
                    "title": strip_emoji(h2.get_text(" ", strip=True)),
                    "desc": strip_emoji(p.get_text(" ", strip=True)) if p else "",
                    "cat": classify_text(art.get_text(" ", strip=True)),
                })
    else:
        for card in soup.body.select("a.tw-ui-feat-card, a.tw-ui-compact-card"):
            t_el = card.select_one(".tw-ui-feat-title, .tw-ui-compact-title")
            d_el = card.select_one(".tw-ui-feat-desc, .tw-ui-compact-sub")
            if t_el:
                tools.append({
                    "href": card["href"],
                    "title": t_el.get_text(" ", strip=True),
                    "desc": d_el.get_text(" ", strip=True) if d_el else "",
                    "cat": card.get("data-tw-cat") or classify_text(card.get_text(" ", strip=True)),
                })
    return tools


def get_bento_chart(href: str) -> str:
    for slug, chart_html in BENTO_CHARTS.items():
        if slug in href:
            return chart_html
    return ""


def upgrade_index() -> dict:
    path = BASE_DIR / "index.html"
    orig_txt = path.read_text(encoding="utf-8")
    before = snapshot_seo(orig_txt)
    soup = BeautifulSoup(orig_txt, "html.parser")

    ensure_v2_assets(soup, "index.html")
    if soup.body:
        soup.body["class"] = ["tw-ui-v2"]

        old_nav = soup.body.find("nav", class_="tw-ui-nav") or soup.body.find("nav", class_="topnav")
        nav_soup = BeautifulSoup(build_nav_html(), "html.parser")
        if old_nav:
            old_nav.replace_with(nav_soup)
        else:
            soup.body.insert(0, nav_soup)

        hdr = soup.body.find("header")
        if hdr:
            hero_html = """
            <header class="tw-ui-hero-v2">
              <div>
                <span class="tw-ui-eyebrow">2026 / 2027 台灣最新法規與費率資料庫</span>
                <h1>台灣實用生活計算機工具箱</h1>
                <p class="tw-ui-hero-lead">圖解化試算 21 項財稅、房貸、勞工與電商規則，數據對齊財政部與勞動部最新公告。</p>
                <input type="search" id="twUiSearch" class="tw-ui-hero-search" placeholder="搜尋計算機或 2027 新制攻略（如：蝦皮、贈與稅、房貸）" aria-label="搜尋工具或攻略" />
              </div>
              <div class="tw-ui-preview" aria-label="快速試算預覽">
                <div class="tw-ui-preview-head">
                  <span class="tw-ui-preview-title">蝦皮 12/11 新制毛利快算</span>
                  <span class="tw-ui-preview-meta">估算｜一般賣場 5.5%+檔期 4%</span>
                </div>
                <div id="twUiPreviewNet" class="tw-ui-preview-val tw-ui-num">NT$ 313</div>
                <div id="twUiPreviewSub" class="tw-ui-preview-sub tw-ui-num">售價 NT$ 1,000｜假設成本 50%｜總抽成 NT$ 187 (18.7%)</div>
                <input id="twUiPreviewPrice" class="tw-ui-preview-range" type="range" min="200" max="3000" step="50" value="1000" aria-label="調整預覽商品售價" />
                <a id="twUiPreviewLink" class="tw-ui-preview-cta" href="https://jimmycmhsieh0801-cloud.github.io/tw-ecommerce-margin-calc/?sellPrice=1000&amp;costPrice=500&amp;freeShipPlan=cap">帶入完整參數去細算 →</a>
              </div>
            </header>
            """
            hdr.replace_with(BeautifulSoup(hero_html, "html.parser"))

        tools = extract_tools_from_index(soup)
        featured = [t for t in tools if any(slug in t["href"] for slug in FEATURED_SLUGS)]
        others = [t for t in tools if not any(slug in t["href"] for slug in FEATURED_SLUGS)]

        feat_cards_html = "".join(
            f'<a class="tw-ui-feat-card" href="{t["href"]}" data-tw-cat="{t["cat"]}">'
            f'<div><div class="tw-ui-card-top"><span class="tw-ui-icon-box">{SVG_CALC}</span><span class="tw-ui-arrow">→</span></div>'
            f'<div class="tw-ui-feat-title">{t["title"]}</div>'
            f'<p class="tw-ui-feat-desc">{t["desc"]}</p></div>'
            f'{get_bento_chart(t["href"])}'
            '</a>'
            for t in featured
        )
        comp_cards_html = "".join(
            f'<a class="tw-ui-compact-card" href="{t["href"]}" data-tw-cat="{t["cat"]}">'
            f'<div class="tw-ui-compact-main"><div class="tw-ui-compact-title">{t["title"]}</div>'
            f'<div class="tw-ui-compact-sub">{t["desc"]}</div></div>'
            '<span class="tw-ui-arrow">→</span>'
            '</a>'
            for t in others
        )

        tools_section_html = f"""
        <div id="twUiToolsWrap">
          <div class="tw-ui-sec-head">
            <h2 class="tw-ui-sec-title">精選主力計算機（圖解預覽）</h2>
            <div class="tw-ui-tabs" role="tablist" aria-label="分類篩選">
              <button type="button" class="tw-ui-tab active" data-cat="all">全部</button>
              <button type="button" class="tw-ui-tab" data-cat="tax">稅務</button>
              <button type="button" class="tw-ui-tab" data-cat="house">房貸</button>
              <button type="button" class="tw-ui-tab" data-cat="labor">勞工</button>
              <button type="button" class="tw-ui-tab" data-cat="ecom">電商理財</button>
              <button type="button" class="tw-ui-tab" data-cat="life">生活</button>
            </div>
          </div>
          <div class="tw-ui-feat-grid">{feat_cards_html}</div>
          <div class="tw-ui-sec-head"><h2 class="tw-ui-sec-title">更多實用試算工具</h2></div>
          <div class="tw-ui-compact-grid">{comp_cards_html}</div>
        </div>
        """

        old_grid = soup.body.find("div", class_="grid") or soup.body.find("div", id="twUiToolsWrap")
        if old_grid:
            old_grid.replace_with(BeautifulSoup(tools_section_html, "html.parser"))

        glist = soup.body.find("ul", id="guideList")
        if glist:
            glist["class"] = ["tw-ui-guide-grid"]
            for li in glist.find_all("li", recursive=False):
                li["data-tw-cat"] = classify_text(li.get_text(" ", strip=True))

    out_html = str(soup)
    after = snapshot_seo(out_html)
    assert_seo_preserved(before, after, "index.html")
    path.write_text(out_html, encoding="utf-8")
    return {"file": "index.html", "ok": True, "svg_charts": len(soup.select(".tw-ui-svg-box svg"))}


def upgrade_guide(filename: str) -> dict:
    path = BASE_DIR / filename
    orig_txt = path.read_text(encoding="utf-8")
    before = snapshot_seo(orig_txt)
    soup = BeautifulSoup(orig_txt, "html.parser")

    ensure_v2_assets(soup, filename, before["title"])
    if soup.body:
        soup.body["class"] = ["tw-ui-v2", "tw-ui-article"]

        if not soup.body.find(id="twUiProgress"):
            pb = soup.new_tag("div", id="twUiProgress")
            pb["class"] = "tw-ui-progress"
            soup.body.insert(0, pb)

        old_nav = soup.body.find("nav", class_="tw-ui-nav")
        nav_soup = BeautifulSoup(build_nav_html(), "html.parser")
        if old_nav:
            old_nav.replace_with(nav_soup)
        else:
            soup.body.insert(0, nav_soup)

        art = soup.body.find("article")
        if art:
            # Remove existing visual block for clean idempotent re-injection
            for old_vis in art.select(".tw-ui-kpi-split, figure.tw-ui-figure"):
                old_vis.decompose()

            vis_html = GUIDE_VISUALS.get(filename)
            if vis_html:
                # Insert visual block right after the first lead paragraph (.meta + p)
                meta_div = art.find("div", class_="meta")
                first_p = meta_div.find_next_sibling("p") if meta_div else art.find("p")
                if first_p:
                    first_p.insert_after(BeautifulSoup(vis_html, "html.parser"))

            if not art.find("nav", class_="tw-ui-toc"):
                h2s = [h for h in art.find_all("h2") if not h.find_parent("section", attrs={"data-related": "1"})]
                if len(h2s) >= 2:
                    toc_items = []
                    for idx, h2 in enumerate(h2s, 1):
                        sec_id = h2.get("id") or f"sec-{idx}"
                        h2["id"] = sec_id
                        toc_items.append(f'<li><a href="#{sec_id}">{h2.get_text(strip=True)}</a></li>')
                    toc_html = (
                        '<nav class="tw-ui-toc" aria-label="文章目錄">'
                        '<div class="tw-ui-toc-title">本文重點目錄</div>'
                        f'<ul>{"".join(toc_items)}</ul></nav>'
                    )
                    h2s[0].insert_before(BeautifulSoup(toc_html, "html.parser"))

    out_html = str(soup)
    after = snapshot_seo(out_html)
    assert_seo_preserved(before, after, filename)
    path.write_text(out_html, encoding="utf-8")
    return {
        "file": filename,
        "ok": True,
        "has_kpi": bool(soup.select(".tw-ui-kpi-split")),
        "has_figure": bool(soup.select("figure.tw-ui-figure svg")),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--index", action="store_true")
    parser.add_argument("--guides", action="store_true")
    parser.add_argument("--all-guides", action="store_true")
    args = parser.parse_args()
    res = []
    if args.index:
        res.append(upgrade_index())
    if args.guides:
        for g in PILOT_GUIDES:
            res.append(upgrade_guide(g))
    if args.all_guides:
        for p in sorted(BASE_DIR.glob("guide-*.html")):
            res.append(upgrade_guide(p.name))
    print(json.dumps({"ok": True, "count": len(res), "results": res[:6]}, ensure_ascii=False))
