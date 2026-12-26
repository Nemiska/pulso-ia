#!/usr/bin/env python3
"""Actualiza PULSO IA con RSS públicos. Sin claves ni servicios de pago.

Uso: python scripts/actualizar.py
Solo reemplaza data/noticias.json si pudo consultar al menos un feed.
"""
from __future__ import annotations
import datetime as dt
import hashlib
import html
import json
import re
import sys
import tempfile
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "noticias.json"
UA = "PulsoIA/1.0 (+https://github.com/features/pages; RSS lector personal)"
UTC = dt.timezone.utc
NOW = dt.datetime.now(UTC)
SPAN = dt.timedelta(days=21)

FEEDS = [
    ("TechCrunch AI", "https://techcrunch.com/category/artificial-intelligence/feed/", False),
    ("The Verge · IA", "https://www.theverge.com/rss/ai-artificial-intelligence/index.xml", False),
    ("MIT Technology Review", "https://www.technologyreview.com/topic/artificial-intelligence/feed", False),
    ("Google AI", "https://blog.google/technology/ai/rss/", False),
    ("Google Research", "https://research.google/blog/rss/", False),
    ("Google News · IA (ES)", "https://news.google.com/rss/search?q=" + urllib.parse.quote("inteligencia artificial OpenAI OR Gemini OR Claude OR NVIDIA OR Mistral when:5d") + "&hl=es-419&gl=UY&ceid=UY:es-419", True),
    ("Google News · agentes (ES)", "https://news.google.com/rss/search?q=" + urllib.parse.quote("agentes inteligencia artificial automatización tecnología when:5d") + "&hl=es-419&gl=UY&ceid=UY:es-419", True),
    ("Google News · desarrollo (ES)", "https://news.google.com/rss/search?q=" + urllib.parse.quote("IA programación Google Microsoft OpenAI herramientas when:5d") + "&hl=es-419&gl=UY&ceid=UY:es-419", True),
]
KEYWORDS = [
    ("Agentes", ["agent", "agente", "computer use", "skydive", "automation", "automatiz", "workspace", "robot", "asistent", "asistente", "operator"]),
    ("Desarrollo", ["codex", "coding", "code", "program", "software", "developer", "develop", "github", "api", "chip", "cpu", "hardware", "sheets", "html", "script", "benchmark"]),
    ("Creación", ["image", "video", "music", "lyria", "foto", "imagen", "canci", "diseño", "design", "creative", "cinema", "animation"]),
    ("Investigación", ["science", "research", "investig", "physics", "paper", "mathematic", "cientí", "fisic", "físic"]),
    ("Impacto", ["law", "regulat", "policy", "safety", "privac", "ban", "lawsuit", "legal", "riesgo", "seguridad", "regul", "demanda", "ética"]),
    ("Modelos", ["model", "modelo", "gpt", "openai", "claude", "anthropic", "gemini", "mistral", "llm", "nvidia", "inteligencia artificial", "ai", "ia"]),
]
RELEVANT = [" ai ", "ia ", "inteligencia artificial", "artificial intelligence", "openai", "anthropic", "claude", "gemini", "mistral", "nvidia", "deepmind", "robot", "agent", "agente", "gpt", "llm", "machine learning"]

def plain(s: str, maximum: int = 240) -> str:
    s = html.unescape(re.sub(r"<[^>]*>", " ", s or ""))
    s = re.sub(r"\s+", " ", s).strip()
    return s[:maximum - 1].rstrip() + "…" if len(s) > maximum else s

def when(s: str) -> dt.datetime | None:
    if not s: return None
    try: return parsedate_to_datetime(s).astimezone(UTC)
    except Exception: pass
    try: return dt.datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(UTC)
    except Exception: return None

def kind(title: str, desc: str) -> str:
    s = (title + " " + desc).casefold()
    for cat, words in KEYWORDS:
        if any(word in s for word in words): return cat
    return "Otros"

def get_text(elem: ET.Element, options: list[str]) -> str:
    for name in options:
        found = elem.find(name)
        if found is not None and found.text:
            return found.text.strip()
    return ""

def item_to_story(elem: ET.Element, provider: str, is_google: bool) -> dict | None:
    title = plain(get_text(elem, ["title", "{http://www.w3.org/2005/Atom}title"]), 190)
    link = get_text(elem, ["link"])
    if not link:
        node = elem.find("{http://www.w3.org/2005/Atom}link")
        link = node.attrib.get("href", "") if node is not None else ""
    description = plain(get_text(elem, ["description", "{http://www.w3.org/2005/Atom}summary", "{http://www.w3.org/2005/Atom}content"]), 205)
    published = when(get_text(elem, ["pubDate", "{http://www.w3.org/2005/Atom}published", "{http://www.w3.org/2005/Atom}updated", "{http://purl.org/dc/elements/1.1/}date"]))
    if not title or not published or published < NOW - SPAN or published > NOW + dt.timedelta(hours=12): return None
    parsed = urllib.parse.urlparse(link)
    if parsed.scheme not in ("http", "https") or not parsed.hostname: return None
    if is_google:
        src = elem.find("source")
        if src is not None and src.text:
            provider = plain(src.text, 45)
        # Google News RSS gives headlines often suffixed by source name.
        if title.endswith(" - " + provider): title = title[:-(len(provider)+3)]
    else:
        hay = f" {title} {description} ".lower()
        if not any(keyword in hay for keyword in RELEVANT): return None
    category = kind(title, description)
    score = 60 + (8 if category in ("Agentes", "Desarrollo", "Modelos") else 0)
    if any(k in (title+description).lower() for k in ["sheet", "automatiz", "agente", "software", "codex", "workspace", "windows"]): score += 5
    return {
        "id": "rss-" + hashlib.sha256((link + title).encode()).hexdigest()[:16],
        "title": title,
        "summary": description or "Abrí el medio original para consultar la noticia completa.",
        "why": "", "category": category, "source": provider,
        "url": link, "date": published.isoformat().replace("+00:00", "Z"),
        "lang": "es" if is_google else "original", "score": score, "curated": False,
    }

def read_feed(url: str, provider: str, is_google: bool) -> list[dict]:
    req = urllib.request.Request(url, headers={"User-Agent": UA,"Accept": "application/rss+xml, application/atom+xml, application/xml, text/xml, */*"})
    with urllib.request.urlopen(req, timeout=25) as res:
        raw = res.read(2_000_000)
    root = ET.fromstring(raw)
    elems = root.findall(".//item")
    if not elems: elems = root.findall(".//{http://www.w3.org/2005/Atom}entry")
    if not elems: raise ValueError("No hay entradas RSS/Atom")
    return [article for node in elems if (article := item_to_story(node,provider,is_google))]

def main():
    existing = json.loads(OUT.read_text(encoding="utf8"))
    curated = [a for a in existing.get("articles",[]) if a.get("curated")]
    previous = [a for a in existing.get("articles",[]) if not a.get("curated")]
    incoming, failures, good = [], [], 0
    for provider, url, google in FEEDS:
        try:
            found = read_feed(url,provider,google)
            incoming.extend(found)
            good += 1
            print(f"OK {provider}: {len(found)} noticias elegibles")
        except Exception as exc:
            failures.append(f"{provider}: {type(exc).__name__} ({str(exc)[:65]})")
            print(f"AVISO {failures[-1]}", file=sys.stderr)
    if good == 0:
        print("No se modificó el archivo: ninguna fuente respondió correctamente.")
        return 0
    unique, seen_url, seen_title = [], set(), set()
    for a in curated + sorted(incoming + previous, key=lambda x:x["date"],reverse=True):
        if not a.get("curated"):
            published = when(a["date"])
            if not published or published < NOW - SPAN: continue
        u = a["url"].split("?utm_")[0].rstrip("/")
        t = re.sub(r"\W+", "",a["title"].casefold())[:95]
        if u in seen_url or t in seen_title: continue
        seen_url.add(u);seen_title.add(t);unique.append(a)
    all_news = curated + [a for a in unique if not a.get("curated")][:70]
    result = {
        "generated_at": NOW.isoformat().replace("+00:00", "Z"),
        "last_success_at": NOW.isoformat().replace("+00:00", "Z"),
        "sources_ok":good,
        "sources_total":len(FEEDS),
        "source_errors":failures,
        "update_mode":"rss_automatico",
        "articles":all_news,
    }
    with tempfile.NamedTemporaryFile("w",dir=OUT.parent,encoding="utf8",delete=False,suffix=".json") as f:
        json.dump(result,f,ensure_ascii=False,indent=2)
        f.write("\n")
        temp=Path(f.name)
    temp.replace(OUT)
    print(f"Guardadas {len(all_news)} noticias ({len(curated)} editoriales; {len(all_news)-len(curated)} RSS). Fuentes: {good}/{len(FEEDS)}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
