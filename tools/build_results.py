#!/usr/bin/env python3
"""Genera /en/results/ y /es/resultados/ desde data/cases.json.

Uso (desde la raiz del sitio):
  python3 tools/build_results.py                      # regenera paginas, results.css y sitemap.xml
  python3 tools/build_results.py import CASE_ID f.csv # agrega semanas desde un CSV exportado de Ads Manager

Las metricas se guardan como TEXTO tal como vienen de Meta. El script nunca las calcula,
redondea ni corrige; solo agrega separador de miles y simbolos ($ / %) al mostrarlas.
"""
import csv, html, json, os, re, sys, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data", "cases.json")
BASE = "https://sonics-ai.com"

MONTHS = {
    "en": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
    "es": ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"],
}
FULL = {
    "en": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
    "es": ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"],
}

T = {
    "en": {
        "lang": "en", "path": "/en/results/", "other": "/es/resultados/", "home": "/en/",
        "title": "Success Stories | Real Meta Ads Numbers | Sonics AI",
        "desc": "Real campaign numbers from Facebook and Instagram ads, copied as reported by Meta Ads Manager. Our first cases are our own businesses.",
        "nav": [("/en/#services", "Services"), ("/en/#packages", "Packages"), ("/en/#process", "How it works"), ("/en/#contact", "Contact")],
        "nav_here": "Success Stories",
        "book": "Get a Free Review", "book_href": "/en/#contact",
        "h1": "Success Stories",
        "sub": "Real campaign numbers, posted as they come in. Each case is its own card, so new projects get added over time.",
        "how_h": "How to read this page",
        "how": [
            "Our first cases are our own businesses, not outside clients. When we add client cases, they will be labeled as such and published with the client's permission.",
            "Numbers are copied as shown in Meta Ads Manager. We do not edit or adjust them. Screenshots show the date range.",
            "No result is guaranteed. Results vary by business, offer, market and budget, and past results do not predict future ones.",
            "The sample numbers on our home page are an example layout, not results. They stay labeled as an example.",
        ],
        "cases_h": "Cases", "jump": "Jump to a case",
        "own": "Our own business", "client": "Client case (published with permission)",
        "type": "Business type", "objective": "Campaign goal", "dates": "Campaign dates", "tbd": "To be announced",
        "to": "to", "ongoing": "ongoing",
        "weekly_h": "Weekly numbers (as reported by Meta)",
        "empty_table": "No numbers yet. They will be added here week by week once the campaign runs.",
        "shots_h": "Ads Manager screenshots",
        "empty_shots": "Screenshots will be added here, with the date visible, once there is data to show.",
        "captured": "Captured",
        "cols": ["Week", "Spend", "Impressions", "Clicks", "CTR", "CPC", "{r}", "Cost per result"],
        "table_cap": "Weekly campaign numbers for {n}, as reported by Meta Ads Manager",
        "table_note": "Currency: {c}. Clicks, CTR and CPC are the figures Meta reported for the campaign; the exact click definition is noted per case when it matters.",
        "status": {"preparing": "In preparation", "first_results": "First results", "active": "Running", "completed": "Completed"},
        "first_results_note": "First results from a short period. Too early to draw conclusions.",
        "updated": "Last updated", "case_updated": "Case last updated",
        "cta_h": "Want numbers like these tracked for your business?",
        "cta_p": "Ask for a free written review. We will tell you honestly whether Meta Ads makes sense for you.",
        "footer_by": "Serving the USA & Latin America",
        "disc": "Sonics AI is an independent marketing business and is not affiliated with Meta Platforms, Inc. Facebook and Instagram are trademarks of Meta Platforms, Inc. Advertising results vary by market, offer and budget; no specific result is guaranteed.",
        "legal": [("/en/privacy/", "Privacy Policy"), ("/en/terms/", "Terms of Service")],
        "stories_link": "Success Stories",
        "alt": "Meta Ads Manager screenshot, {n}",
    },
    "es": {
        "lang": "es", "path": "/es/resultados/", "other": "/en/results/", "home": "/es/",
        "title": "Casos de éxito | Números reales de Meta Ads | Sonics AI",
        "desc": "Números reales de campañas de Facebook e Instagram, copiados tal como los reporta Meta Ads Manager. Nuestros primeros casos son negocios propios.",
        "nav": [("/es/#services", "Servicios"), ("/es/#packages", "Paquetes"), ("/es/#process", "Cómo funciona"), ("/es/#contact", "Contacto")],
        "nav_here": "Casos de éxito",
        "book": "Pide tu revisión gratis", "book_href": "/es/#contact",
        "h1": "Casos de éxito",
        "sub": "Números reales de campañas, publicados a medida que llegan. Cada caso es su propia tarjeta, así que se pueden sumar proyectos nuevos con el tiempo.",
        "how_h": "Cómo leer esta página",
        "how": [
            "Nuestros primeros casos son negocios propios, no clientes externos. Cuando sumemos casos de clientes, se indicará y se publicarán con permiso del cliente.",
            "Los números se copian tal como aparecen en Meta Ads Manager. No los editamos ni los ajustamos. Las capturas muestran el rango de fechas.",
            "Ningún resultado está garantizado. Los resultados varían según el negocio, la oferta, el mercado y el presupuesto, y los resultados pasados no predicen los futuros.",
            "Los números de ejemplo de nuestra página principal son un diseño de ejemplo, no resultados. Siguen etiquetados como ejemplo.",
        ],
        "cases_h": "Casos", "jump": "Ir a un caso",
        "own": "Negocio propio", "client": "Caso de cliente (publicado con permiso)",
        "type": "Tipo de negocio", "objective": "Objetivo de la campaña", "dates": "Fechas de la campaña", "tbd": "Por anunciar",
        "to": "al", "ongoing": "en curso",
        "weekly_h": "Números semanales (según Meta)",
        "empty_table": "Todavía no hay números. Se agregarán aquí semana a semana cuando la campaña esté activa.",
        "shots_h": "Capturas de Ads Manager",
        "empty_shots": "Las capturas se agregarán aquí, con la fecha visible, cuando haya datos para mostrar.",
        "captured": "Captura del",
        "cols": ["Semana", "Gasto", "Impresiones", "Clics", "CTR", "CPC", "{r}", "Costo por resultado"],
        "table_cap": "Números semanales de la campaña de {n}, según Meta Ads Manager",
        "table_note": "Moneda: {c}. Clics, CTR y CPC son las cifras que Meta reportó para la campaña; cuando importa, se indica por caso la definición exacta de clic.",
        "status": {"preparing": "En preparación", "first_results": "Primeros resultados", "active": "En curso", "completed": "Finalizada"},
        "first_results_note": "Primeros resultados de un periodo corto. Es muy pronto para sacar conclusiones.",
        "updated": "Última actualización", "case_updated": "Caso actualizado",
        "cta_h": "¿Quieres números como estos, medidos para tu negocio?",
        "cta_p": "Pide una revisión gratis por escrito. Te diremos con honestidad si Meta Ads tiene sentido para ti.",
        "footer_by": "Atendemos EE. UU. y Latinoamérica",
        "disc": "Sonics AI es un negocio de marketing independiente y no está afiliado a Meta Platforms, Inc. Facebook e Instagram son marcas de Meta Platforms, Inc. Los resultados de la publicidad varían según el mercado, la oferta y el presupuesto; no se garantiza ningún resultado específico.",
        "legal": [("/es/privacidad/", "Política de Privacidad"), ("/es/terminos/", "Términos del Servicio")],
        "stories_link": "Casos de éxito",
        "alt": "Captura de Meta Ads Manager, {n}",
    },
}

CSS = """/* Seccion Success Stories / Casos de exito. Se carga ademas de style.css */
.rs{--rs-accent:#1f4fd8;--rs-line:#d9e2ee;--rs-soft:#f4f7fb;--rs-mut:#5b6b80}
.rs h1{margin:0 0 8px}
.rs .rs-sub{max-width:760px;color:var(--rs-mut);font-size:1.05rem;line-height:1.55;margin:0 0 20px}
.rs-note{border:1px solid var(--rs-line);border-left:4px solid var(--rs-accent);background:var(--rs-soft);border-radius:10px;padding:16px 20px;max-width:900px;margin:8px 0 28px}
.rs-note h2{font-size:1.05rem;margin:0 0 8px}
.rs-note ul{margin:0;padding-left:20px;list-style:disc}
.rs-note li{line-height:1.55;margin:4px 0}
.rs-jump{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 24px;padding:0;list-style:none}
.rs-jump a{display:inline-block;border:1px solid var(--rs-line);border-radius:999px;padding:6px 14px;text-decoration:none;font-size:.95rem}
.rs-case{border:1px solid var(--rs-line);border-radius:14px;padding:22px;margin:0 0 28px;background:#fff;scroll-margin-top:84px}
.rs-head{display:flex;flex-wrap:wrap;gap:10px;align-items:center;justify-content:space-between;margin-bottom:6px}
.rs-head h3{margin:0;font-size:1.35rem}
.rs-badges{display:flex;flex-wrap:wrap;gap:6px}
.rs-badge{display:inline-block;border-radius:999px;padding:3px 11px;font-size:.8rem;font-weight:600;border:1px solid var(--rs-line);background:var(--rs-soft)}
.rs-badge.own{border-color:#c7d6f7;background:#eaf0fe;color:#1b3fa8}
.rs-badge.st-preparing{background:#fff6e0;border-color:#f1d9a0;color:#7a5800}
.rs-badge.st-first_results{background:#e9f7ee;border-color:#b9e2c8;color:#1d6a3a}
.rs-badge.st-active{background:#e9f7ee;border-color:#b9e2c8;color:#1d6a3a}
.rs-badge.st-completed{background:#eef1f5;color:#44546a}
.rs-facts{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:14px;margin:14px 0 18px}
.rs-facts div{background:var(--rs-soft);border-radius:10px;padding:10px 14px}
.rs-facts dt{font-size:.8rem;color:var(--rs-mut);margin:0 0 2px}
.rs-facts dd{margin:0;line-height:1.4}
.rs-status{border-radius:10px;padding:10px 14px;margin:0 0 16px;background:#fff6e0;border:1px solid #f1d9a0;line-height:1.5}
.rs-case h4{font-size:1.02rem;margin:20px 0 8px}
.rs-tablewrap{overflow-x:auto;border:1px solid var(--rs-line);border-radius:10px}
.rs-table{border-collapse:collapse;width:100%;min-width:640px;font-size:.93rem;font-variant-numeric:tabular-nums}
.rs-table caption{position:absolute;left:-9999px}
.rs-table th,.rs-table td{padding:9px 12px;border-bottom:1px solid var(--rs-line);text-align:right;white-space:nowrap}
.rs-table th:first-child,.rs-table td:first-child{text-align:left;position:sticky;left:0;background:#fff}
.rs-table thead th{background:var(--rs-soft);font-weight:600}
.rs-table tbody tr:last-child td{border-bottom:0}
.rs-small{font-size:.85rem;color:var(--rs-mut);margin:8px 0 0;line-height:1.5}
.rs-empty{border:1px dashed var(--rs-line);border-radius:10px;padding:14px 16px;color:var(--rs-mut);line-height:1.5}
.rs-shots{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:16px;margin:0;padding:0;list-style:none}
.rs-shots figure{margin:0;border:1px solid var(--rs-line);border-radius:10px;overflow:hidden;background:#fff}
.rs-shots img{display:block;width:100%;height:auto}
.rs-shots figcaption{padding:8px 12px;font-size:.88rem;line-height:1.45}
.rs-upd{font-size:.82rem;color:var(--rs-mut);margin:14px 0 0}
.rs-cta{text-align:center;margin:36px 0 8px}
@media (max-width:600px){.rs-case{padding:16px}}
"""

SOCIAL = [("Facebook", "https://facebook.com/sonicsaiagency"), ("Instagram", "https://instagram.com/sonicsaiagency"),
          ("LinkedIn", "https://linkedin.com/in/jampty-roldan"), ("X", "https://x.com/sonicsaiagency"),
          ("TikTok", "https://tiktok.com/@sonicsaiagency"), ("YouTube", "https://youtube.com/@sonicsaiagency"),
          ("Threads", "https://threads.com/@sonicsaiagency"),
          ("Pinterest", "https://www.pinterest.com/sonicsaiagency/")]
LOGO = '<img src="/assets/logo.svg" width="32" height="32" alt="" style="vertical-align:middle;margin-right:8px">'
HEAD_CSS_NOTE = '<link rel="stylesheet" href="/assets/results.css">'


def e(s):
    return html.escape(str(s), quote=True)


def d(iso):
    return datetime.date.fromisoformat(iso)


def fmt_date(iso, lang, year=True):
    x = d(iso)
    if lang == "en":
        return f"{FULL['en'][x.month-1]} {x.day}, {x.year}" if year else f"{MONTHS['en'][x.month-1]} {x.day}"
    return f"{x.day} de {FULL['es'][x.month-1]} de {x.year}" if year else f"{x.day} {MONTHS['es'][x.month-1]}"


def fmt_week(a, b, lang):
    x, y = d(a), d(b)
    if lang == "en":
        left = f"{MONTHS['en'][x.month-1]} {x.day}"
        right = f"{MONTHS['en'][y.month-1]} {y.day}, {y.year}"
    else:
        left = f"{x.day} {MONTHS['es'][x.month-1]}"
        right = f"{y.day} {MONTHS['es'][y.month-1]} {y.year}"
    return f"{left} – {right}"


def thousands(s):
    s = str(s).strip()
    m = re.fullmatch(r"(-?)(\d+)(\.\d+)?", s)
    if not m:
        return s
    sign, ip, dec = m.group(1), m.group(2), m.group(3) or ""
    return sign + f"{int(ip):,}" + dec


def show(val, kind):
    if val is None or str(val).strip() == "":
        return "—"
    v = thousands(val)
    if kind == "money":
        return "$" + v
    if kind == "pct":
        return v + "%"
    return v


def render_case(c, t, lang, cur):
    cid = c["id"]
    st = c.get("status", "preparing")
    badges = []
    badges.append(f'<span class="rs-badge own">{e(t["own"])}</span>' if c.get("own_business") else f'<span class="rs-badge">{e(t["client"])}</span>')
    badges.append(f'<span class="rs-badge st-{e(st)}">{e(t["status"].get(st, st))}</span>')
    if c.get("start"):
        dates = fmt_date(c["start"], lang) + " " + t["to"] + " " + (fmt_date(c["end"], lang) if c.get("end") else t["ongoing"])
    else:
        dates = t["tbd"]
    note = c.get("status_note", {}).get(lang, "")
    if not note and st == "first_results":
        note = t["first_results_note"]
    status_html = f'<p class="rs-status">{e(note)}</p>' if note and st in ("preparing", "first_results") else ""
    label = c.get("result_label", {}).get(lang, "Leads")
    cols = [x.replace("{r}", label) for x in t["cols"]]
    weeks = c.get("weeks", [])
    if weeks:
        rows = []
        for w in weeks:
            rows.append(
                "<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>" % (
                    e(fmt_week(w["start"], w["end"], lang)), e(show(w.get("spend"), "money")), e(show(w.get("impressions"), "int")),
                    e(show(w.get("clicks"), "int")), e(show(w.get("ctr"), "pct")), e(show(w.get("cpc"), "money")),
                    e(show(w.get("results"), "int")), e(show(w.get("cost_per_result"), "money"))))
        head = "".join(f'<th scope="col">{e(x)}</th>' for x in cols)
        cap = t["table_cap"].format(n=c["name"])
        tbl = (f'<div class="rs-tablewrap" role="region" aria-label="{e(cap)}" tabindex="0"><table class="rs-table"><caption>{e(cap)}</caption>'
               f'<thead><tr>{head}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>'
               f'<p class="rs-small">{e(t["table_note"].format(c=cur))}')
        extra = c.get("metrics_note", {}).get(lang, "")
        if extra:
            tbl += " " + e(extra)
        tbl += "</p>"
    else:
        tbl = f'<p class="rs-empty">{e(t["empty_table"])}</p>'
    shots = c.get("screenshots", [])
    if shots:
        items = []
        for s in shots:
            cap = s.get("caption", {}).get(lang, "")
            when = (t["captured"] + " " + fmt_date(s["date"], lang)) if s.get("date") else ""
            alt = s.get("alt", {}).get(lang) or (t["alt"].format(n=c["name"]) + (", " + when if when else ""))
            src = "/" + s["file"].lstrip("/")
            line = " — ".join(x for x in (cap, when) if x)
            items.append(f'<li><figure><a href="{e(src)}" target="_blank" rel="noopener"><img src="{e(src)}" alt="{e(alt)}" loading="lazy"></a><figcaption>{e(line)}</figcaption></figure></li>')
        shots_html = f'<ul class="rs-shots">{"".join(items)}</ul>'
    else:
        shots_html = f'<p class="rs-empty">{e(t["empty_shots"])}</p>'
    upd = c.get("updated")
    upd_html = f'<p class="rs-upd">{e(t["case_updated"])}: {e(fmt_date(upd, lang))}</p>' if upd else ""
    return (f'<article class="rs-case" id="{e(cid)}"><div class="rs-head"><h3>{e(c["name"])}</h3><div class="rs-badges">{"".join(badges)}</div></div>'
            f'{status_html}'
            f'<dl class="rs-facts"><div><dt>{e(t["type"])}</dt><dd>{e(c["type"][lang])}</dd></div>'
            f'<div><dt>{e(t["objective"])}</dt><dd>{e(c["objective"][lang])}</dd></div>'
            f'<div><dt>{e(t["dates"])}</dt><dd>{e(dates)}</dd></div></dl>'
            f'<h4>{e(t["weekly_h"])}</h4>{tbl}<h4>{e(t["shots_h"])}</h4>{shots_html}{upd_html}</article>')


def page(data, lang):
    t = T[lang]
    cur = data.get("currency", "USD")
    other = "es" if lang == "en" else "en"
    url = BASE + t["path"]
    url_o = BASE + T[other]["path"]
    en_url = BASE + T["en"]["path"]
    es_url = BASE + T["es"]["path"]
    nav = "".join(f'<a href="{h}">{e(x)}</a>' for h, x in t["nav"]) + f'<a href="{t["path"]}" aria-current="page"><b>{e(t["nav_here"])}</b></a>'
    switch = (f'<b>EN</b> | <a href="{T["es"]["path"]}" hreflang="es">ES</a>' if lang == "en" else f'<b>ES</b> | <a href="{T["en"]["path"]}" hreflang="en">EN</a>')
    jump = "".join(f'<li><a href="#{e(c["id"])}">{e(c["name"])}</a></li>' for c in data["cases"])
    cases = "".join(render_case(c, t, lang, cur) for c in data["cases"])
    how = "".join(f"<li>{e(x)}</li>" for x in t["how"])
    social = " • ".join(f'<a href="{u}" target="_blank" rel="noopener">{n}</a>' for n, u in SOCIAL)
    legal = " • ".join(f'<a href="{h}">{e(x)}</a>' for h, x in t["legal"])
    last = data.get("updated") or max((c.get("updated", "") for c in data["cases"]), default="")
    return f"""<!DOCTYPE html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(t["title"])}</title><meta name="description" content="{e(t["desc"])}">
<link rel="alternate" hreflang="en" href="{en_url}"><link rel="alternate" hreflang="es" href="{es_url}"><link rel="alternate" hreflang="x-default" href="{en_url}"><link rel="canonical" href="{url}">
<link rel="icon" href="/assets/logo.svg" type="image/svg+xml"><link rel="icon" href="/favicon.ico"><link rel="stylesheet" href="/assets/style.css">{HEAD_CSS_NOTE}<script src="/assets/site.js"></script></head><body>
<header><div class="w bar"><a class="logo" href="{t["home"]}">{LOGO}Sonics AI</a><nav>{nav}</nav><span class="lang">{switch}</span><a class="btn" href="{t["book_href"]}">{e(t["book"])}</a></div></header>
<main><section class="rs"><div class="w"><h1>{e(t["h1"])}</h1><p class="rs-sub">{e(t["sub"])}</p>
<div class="rs-note"><h2>{e(t["how_h"])}</h2><ul>{how}</ul></div>
<h2>{e(t["cases_h"])}</h2><ul class="rs-jump" aria-label="{e(t["jump"])}">{jump}</ul>
{cases}
<p class="rs-upd"><b>{e(t["updated"])}: {e(fmt_date(last, lang))}</b></p>
<div class="rs-cta"><h2>{e(t["cta_h"])}</h2><p>{e(t["cta_p"])}</p><a class="btn" href="{t["book_href"]}">{e(t["book"])}</a></div>
</div></section></main>
<footer><div class="w"><p><b>Sonics AI</b> — {e(t["footer_by"])}<br><a href="mailto:info@sonics-ai.com">info@sonics-ai.com</a></p><p>{social}</p><p><a href="{t["path"]}">{e(t["stories_link"])}</a> • {legal}</p><p>{e(t["disc"])}</p></div></footer></body></html>
"""


def validate(data):
    ids = set()
    for c in data["cases"]:
        if c["id"] in ids:
            sys.exit("ID repetido: " + c["id"])
        ids.add(c["id"])
        for w in c.get("weeks", []):
            if d(w["end"]) < d(w["start"]):
                print("AVISO:", c["id"], "semana con fin antes de inicio", w["start"])
        for s in c.get("screenshots", []):
            if not os.path.exists(os.path.join(ROOT, s["file"])):
                print("AVISO:", c["id"], "falta la imagen", s["file"])
            if not s.get("date"):
                print("AVISO:", c["id"], "captura sin fecha:", s["file"])


def write_sitemap(data):
    last = data.get("updated", "")
    urls = [("/", None), ("/en/", None), ("/es/", None), ("/en/privacy/", None), ("/en/terms/", None), ("/es/privacidad/", None), ("/es/terminos/", None),
            ("/en/results/", last), ("/es/resultados/", last)]
    out = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for p, lm in urls:
        out.append(f"<url><loc>{BASE}{p}</loc>" + (f"<lastmod>{lm}</lastmod>" if lm else "") + "</url>")
    out.append("</urlset>")
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")


def build():
    data = json.load(open(DATA, encoding="utf-8"))
    validate(data)
    for lang in ("en", "es"):
        t = T[lang]
        p = os.path.join(ROOT, t["path"].strip("/"), "index.html")
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            f.write(page(data, lang))
    with open(os.path.join(ROOT, "assets", "results.css"), "w", encoding="utf-8") as f:
        f.write(CSS)
    write_sitemap(data)
    print("Listo:", ", ".join(T[l]["path"] for l in T), "| actualizado:", data.get("updated"))


# ---- importar CSV de Ads Manager ----
ALIASES = {
    "start": ["reporting starts", "inicio del informe"],
    "end": ["reporting ends", "fin del informe"],
    "spend": ["amount spent", "importe gastado"],
    "impressions": ["impressions", "impresiones"],
    "clicks": ["link clicks", "clics en el enlace"],
    "ctr": ["ctr (link click-through rate)", "ctr (porcentaje de clics en el enlace)"],
    "cpc": ["cpc (cost per link click)", "cpc (costo por clic en el enlace)"],
    "results": ["results", "resultados"],
    "cost_per_result": ["cost per result", "costo por resultado"],
}


def clean(v):
    v = (v or "").strip().replace("$", "").replace("%", "")
    if re.fullmatch(r"-?\d{1,3}(,\d{3})+(\.\d+)?", v):
        v = v.replace(",", "")
    return v


def do_import(case_id, path):
    data = json.load(open(DATA, encoding="utf-8"))
    case = next((c for c in data["cases"] if c["id"] == case_id), None)
    if not case:
        sys.exit("No existe el caso: " + case_id)
    rows = list(csv.DictReader(open(path, encoding="utf-8-sig")))
    if not rows:
        sys.exit("CSV vacio")
    heads = {h.lower().strip(): h for h in rows[0].keys()}

    def col(key):
        for a in ALIASES[key]:
            for lh, h in heads.items():
                if lh.startswith(a):
                    return h
        return None
    cmap = {k: col(k) for k in ALIASES}
    if not cmap["start"] or not cmap["end"]:
        sys.exit("El CSV necesita columnas de inicio y fin del informe (Reporting starts/ends). Exporta con desglose por semana.")
    n = 0
    for r in rows:
        w = {"start": r[cmap["start"]].strip(), "end": r[cmap["end"]].strip()}
        for k in ("spend", "impressions", "clicks", "ctr", "cpc", "results", "cost_per_result"):
            w[k] = clean(r[cmap[k]]) if cmap[k] else ""
        old = next((x for x in case["weeks"] if x["start"] == w["start"] and x["end"] == w["end"]), None)
        if old:
            old.update(w)
        else:
            case["weeks"].append(w)
        n += 1
    case["weeks"].sort(key=lambda x: x["start"])
    today = datetime.date.today().isoformat()
    case["updated"] = today
    data["updated"] = today
    json.dump(data, open(DATA, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"{n} semanas importadas en {case_id}. Columnas no encontradas:", [k for k, v in cmap.items() if not v] or "ninguna")
    build()


if __name__ == "__main__":
    if len(sys.argv) >= 4 and sys.argv[1] == "import":
        do_import(sys.argv[2], sys.argv[3])
    else:
        build()
