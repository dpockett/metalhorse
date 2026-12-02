#!/usr/bin/env python3
"""Metal Horse SEO: окрема сторінка для кожної запчастини + сторінки моделей + sitemap.xml.
Запуск у папці зібраного сайту (де лежить catalog.json): python3 ../gen_seo.py"""
import json, os, re, html, datetime, shutil
from urllib.parse import quote

BASE = "https://metalhorse.com.ua"
ROOT = "zapchastyny"
d = json.load(open("catalog.json", encoding="utf-8"))
CDN = d.get("cdn") or "https://cdn.dntrade.com.ua/"
parts = d["parts"]
MODELS = {m["m"]: m for m in d.get("models", [])}
TODAY = datetime.date.today().isoformat()
PHONES = [("+380990309949", "+380 99 030 99 49"), ("+380990309969", "+380 99 030 99 69"), ("+380976451194", "+380 97 645 11 94")]

TR = dict(zip("абвгґдеєжзиіїйклмнопрстуфхцчшщьюя'ʼ", ["a","b","v","h","g","d","e","ie","zh","z","y","i","i","i","k","l","m","n","o","p","r","s","t","u","f","kh","ts","ch","sh","shch","","iu","ia","",""]))
def slug(s):
    s = s.lower().replace("ё", "e").replace("ы", "y").replace("э", "e").replace("ъ", "")
    s = "".join(TR.get(c, c) for c in s)
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s[:80].rstrip("-")
e = lambda s: html.escape(str(s or ""), quote=True)
def img(p): return CDN + "/".join(quote(x) for x in p.split("/")) if p else ""
def price_num(p):
    m = re.search(r"[\d\s]+", p or "")
    return re.sub(r"\s", "", m.group(0)) if m else ""

def model_info(m):
    mi = MODELS.get(m) or {}
    brand = mi.get("b", "")
    full = (brand + " " + (mi.get("full") or m)).strip()
    return brand, full, mi.get("y", "")
def model_slug(m): return slug(model_info(m)[1]) if m else "inshi"
def part_path(p): return f"/{ROOT}/{slug(p['n'])}-{p['code']}/"

CSS = """*{box-sizing:border-box}body{margin:0;background:#060709;color:#e9ecef;font:16px/1.55 system-ui,-apple-system,Segoe UI,Roboto,Arial,sans-serif}
a{color:#ff6a13;text-decoration:none}a:hover{text-decoration:underline}.w{max-width:1100px;margin:0 auto;padding:0 20px}
header{border-bottom:1px solid #1c1f24;background:#0b0c0f}@media(max-width:520px){.hl a:not(:first-child){display:none}}header .w{display:flex;align-items:center;justify-content:space-between;gap:16px;height:64px}
.logo{display:flex;align-items:center;gap:10px;color:#fff;font-weight:800;letter-spacing:.06em}.logo img{width:34px;height:40px}.logo b{color:#ff6a13}
.hl{display:flex;gap:18px;font-size:14px}.hl a{color:#c9ced4}
.bc{font-size:13px;color:#8b929a;margin:22px 0 10px}.bc a{color:#8b929a}
h1{font-size:clamp(24px,3.4vw,36px);line-height:1.2;margin:6px 0 18px;color:#fff}
.g{display:grid;grid-template-columns:1.1fr 1fr;gap:32px;margin-bottom:40px}@media(max-width:820px){.g{grid-template-columns:1fr}}
.ph{display:grid;gap:10px;align-content:start}.ph img{width:100%;border-radius:16px;background:#111317;aspect-ratio:4/3;object-fit:cover}
.ph .th{display:grid;grid-template-columns:repeat(4,1fr);gap:8px}.ph .th img{aspect-ratio:1;border-radius:10px}
.price{font-size:34px;font-weight:800;color:#fff;margin:0 0 6px}.ok{display:inline-block;color:#4ade80;font-size:14px;margin-bottom:18px}
table{width:100%;border-collapse:collapse;margin:8px 0 22px;font-size:15px}td{padding:10px 0;border-bottom:1px solid #1c1f24;vertical-align:top}td:first-child{color:#8b929a;width:42%}
.btn{display:inline-block;background:#ff6a13;color:#0b0c0f;font-weight:800;padding:15px 24px;border-radius:999px;margin:4px 8px 8px 0}.btn:hover{text-decoration:none;filter:brightness(1.08)}
.btn.o{background:transparent;color:#fff;border:1px solid #3a3f46}
.box{background:#0e1013;border:1px solid #1c1f24;border-radius:18px;padding:20px;margin:18px 0}
.box p{margin:6px 0;color:#c9ced4;font-size:15px}
h2{font-size:22px;color:#fff;margin:34px 0 14px}
.list{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:12px;margin-bottom:30px}
.it{display:flex;gap:12px;align-items:center;background:#0e1013;border:1px solid #1c1f24;border-radius:14px;padding:10px;color:#e9ecef}
.it:hover{border-color:#ff6a13;text-decoration:none}.it img{width:64px;height:64px;border-radius:10px;object-fit:cover;flex:none;background:#15181c}
.it span{font-size:14px;line-height:1.3}.it small{display:block;color:#ff6a13;font-weight:700;margin-top:3px}
.mods{display:flex;flex-wrap:wrap;gap:10px}.mods a{border:1px solid #2a2e34;border-radius:999px;padding:9px 16px;color:#e9ecef}.mods a small{color:#8b929a}
footer{border-top:1px solid #1c1f24;margin-top:40px;padding:28px 0;color:#8b929a;font-size:14px}footer a{color:#c9ced4}"""

def page(title, desc, path, body, og_img="", ld=None):
    lds = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in (ld or []))
    phones = " · ".join(f'<a href="tel:{a}">{b}</a>' for a, b in PHONES)
    return f"""<!DOCTYPE html><html lang="uk"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{BASE}{path}">
<meta property="og:type" content="product"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{BASE}{path}"><meta property="og:image" content="{e(og_img or BASE + '/og.png')}"><meta property="og:site_name" content="Metal Horse">
<link rel="icon" type="image/svg+xml" href="/favicon.svg"><link rel="stylesheet" href="/seo.css?v=1">{lds}</head><body>
<header><div class="w"><a class="logo" href="/"><img src="/favicon.svg" alt="Metal Horse">METAL <b>HORSE</b></a><nav class="hl"><a href="/{ROOT}/">Запчастини</a><a href="/#avto">Авто</a><a href="/#kontakty">Контакти</a></nav></div></header>
<main class="w">{body}</main>
<footer><div class="w">Metal Horse — авто та запчастини з США · Рівне, вул. Боярка, 40а · Пн–Пт 9:00–17:00<br>{phones} · <a href="https://t.me/MetalhorseRV">Telegram</a> · <a href="/">metalhorse.com.ua</a></div></footer>
</body></html>"""

def write(path, txt):
    fp = path.strip("/") + "/index.html"
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    open(fp, "w", encoding="utf-8").write(txt)

def card(p):
    return f'<a class="it" href="{part_path(p)}"><img loading="lazy" src="{e(img(p.get("img")))}" alt=""><span>{e(p["n"])}<small>{e(p.get("p",""))}</small></span></a>'

if os.path.isdir(ROOT): shutil.rmtree(ROOT)
open("seo.css", "w", encoding="utf-8").write(CSS)
urls = []
by_model = {}
for p in parts: by_model.setdefault(p.get("m") or "", []).append(p)

# ---------- сторінки запчастин ----------
seen = set()
for p in parts:
    if not p.get("code") or p["code"] in seen: continue
    seen.add(p["code"])
    path = part_path(p)
    brand, full, yrs = model_info(p.get("m"))
    fit = p.get("fit") or full
    pn = p.get("pn") or ""
    imgs = [x for x in [p.get("img")] + (p.get("imgs") or []) if x]
    title = f"{p['n']}{(' ' + pn) if pn and pn not in p['n'] else ''} — б/у оригінал, купити | Metal Horse Рівне"
    desc = (f"{p['n']}. Оригінальна б/у запчастина з авто з США" + (f" для {fit}" if fit else "") + (f", каталожний номер {pn}" if pn else "")
            + f". Ціна {p.get('p','за запитом')}. В наявності в Рівному, відправка по Україні.")
    rows = [("Ціна", p.get("p", "за запитом")), ("Стан", "Б/у, оригінал, з авто з США"), ("Сумісність", fit), ("Каталожний номер (OEM)", pn),
            ("Категорія", p.get("c", "") + (" · " + p["sc"] if p.get("sc") else "")), ("Код на складі", p["code"]), ("Наявність", "В наявності, Рівне")]
    tbl = "".join(f"<tr><td>{e(a)}</td><td>{e(b)}</td></tr>" for a, b in rows if b)
    phs = "".join(f'<img loading="lazy" src="{e(img(x))}" alt="{e(p["n"])} фото {i+2}">' for i, x in enumerate(imgs[1:5]))
    main_img = f'<img src="{e(img(imgs[0]))}" alt="{e(p["n"])}">' if imgs else ""
    same = [x for x in by_model.get(p.get("m") or "", []) if x is not p]
    same = sorted(same, key=lambda x: (x.get("c") != p.get("c"), x["code"]))[:12]
    ms = model_slug(p.get("m"))
    body = f"""<div class="bc"><a href="/">Головна</a> › <a href="/{ROOT}/">Запчастини</a> › <a href="/{ROOT}/{ms}/">{e(full or 'Інші')}</a> › {e(p.get('c',''))}</div>
<h1>{e(p['n'])}</h1><div class="g"><div class="ph">{main_img}<div class="th">{phs}</div></div><div>
<div class="price">{e(p.get('p','Ціна за запитом'))}</div><span class="ok">● В наявності в Рівному</span>
<table>{tbl}</table>
<a class="btn" href="/?p={p['code']}">Замовити на сайті</a><a class="btn o" href="tel:{PHONES[0][0]}">Подзвонити</a>
<div class="box"><p>Запчастина знята з авто, привезеного з США. Перед відправкою перевіряємо й фотографуємо деталь.</p><p>Доставка Новою поштою по всій Україні або самовивіз: Рівне, вул. Боярка, 40а.</p><p>Уточнити сумісність за VIN: {" · ".join(f'<a href="tel:{a}">{b}</a>' for a,b in PHONES[:2])} · <a href="https://t.me/MetalhorseRV">Telegram</a></p></div>
</div></div>
{f'<h2>Інші запчастини {e(full)}</h2><div class="list">' + "".join(card(x) for x in same) + '</div>' if same else ''}"""
    pr = price_num(p.get("p"))
    ld = [{"@context": "https://schema.org", "@type": "Product", "name": p["n"], "sku": str(p["code"]), **({"mpn": pn} if pn else {}),
           **({"brand": {"@type": "Brand", "name": brand}} if brand else {}), "image": [img(x) for x in imgs[:5]], "description": desc,
           "category": p.get("c", ""),
           "offers": {"@type": "Offer", "url": BASE + path, "priceCurrency": "USD", **({"price": pr} if pr else {}),
                      "availability": "https://schema.org/InStock", "itemCondition": "https://schema.org/UsedCondition",
                      "seller": {"@type": "AutoPartsStore", "name": "Metal Horse", "url": BASE}}},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "Головна", "item": BASE + "/"},
              {"@type": "ListItem", "position": 2, "name": "Запчастини", "item": f"{BASE}/{ROOT}/"},
              {"@type": "ListItem", "position": 3, "name": full or "Інші", "item": f"{BASE}/{ROOT}/{ms}/"},
              {"@type": "ListItem", "position": 4, "name": p["n"], "item": BASE + path}]}]
    write(path, page(title, desc, path, body, img(imgs[0]) if imgs else "", ld))
    urls.append(path)

# ---------- сторінки моделей ----------
order = sorted(by_model, key=lambda m: (m == "", -len(by_model[m])))
for m in order:
    L = by_model[m]; brand, full, yrs = model_info(m); ms = model_slug(m)
    name = full or "інших авто"
    path = f"/{ROOT}/{ms}/"
    cats = {}
    for p in L: cats.setdefault(p.get("c") or "Інше", []).append(p)
    body = f'<div class="bc"><a href="/">Головна</a> › <a href="/{ROOT}/">Запчастини</a> › {e(full or "Інші")}</div>'
    body += f"<h1>Запчастини {e(name)}{(' ' + e(yrs)) if yrs else ''} б/у з США</h1>"
    body += f'<p>{len(L)} оригінальних запчастин {e(name)} в наявності в Рівному. Кузов, оптика, підвіска, електрика, салон — з фото, кодом і ціною. Відправка по Україні.</p>'
    body += '<div class="mods">' + "".join(f'<a href="#{slug(c)}">{e(c)} <small>{len(v)}</small></a>' for c, v in sorted(cats.items(), key=lambda x: -len(x[1]))) + "</div>"
    for c, v in sorted(cats.items(), key=lambda x: -len(x[1])):
        body += f'<h2 id="{slug(c)}">{e(c)} {e(full)}</h2><div class="list">' + "".join(card(p) for p in v) + "</div>"
    title = f"Запчастини {name} б/у з США — {len(L)} в наявності | Metal Horse Рівне"
    desc = f"Б/у оригінальні запчастини {name}: {len(L)} деталей в наявності з фото і цінами. Розборка авто з США в Рівному, відправка по Україні."
    write(path, page(title, desc, path, body))
    urls.append(path)

# ---------- головна сторінка запчастин ----------
body = f'<div class="bc"><a href="/">Головна</a> › Запчастини</div><h1>Б/у запчастини до авто з США</h1>'
body += f'<p>{len(seen)} оригінальних запчастин в наявності в Рівному: електромобілі та авто з США. Оберіть модель:</p><div class="mods">'
for m in order:
    if not m: continue
    body += f'<a href="/{ROOT}/{model_slug(m)}/">{e(model_info(m)[1])} <small>{len(by_model[m])}</small></a>'
if "" in by_model: body += f'<a href="/{ROOT}/inshi/">Інші / універсальні <small>{len(by_model[""])}</small></a>'
body += '</div><h2>Нові надходження</h2><div class="list">' + "".join(card(p) for p in sorted(parts, key=lambda x: -x["code"])[:24]) + "</div>"
write(f"/{ROOT}/", page("Б/у запчастини з США в Рівному — каталог | Metal Horse",
      f"{len(seen)} б/у оригінальних запчастин до авто з США в наявності: Chevrolet, Hyundai, Kia, Acura, VinFast, Polestar, Tesla та ін. Рівне, відправка по Україні.",
      f"/{ROOT}/", body))
urls.insert(0, f"/{ROOT}/")

# ---------- sitemap ----------
sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
      f"<url><loc>{BASE}/</loc><lastmod>{TODAY}</lastmod><changefreq>daily</changefreq><priority>1.0</priority></url>"]
for u in urls:
    sm.append(f"<url><loc>{BASE}{quote(u)}</loc></url>")
sm.append("</urlset>")
open("sitemap.xml", "w", encoding="utf-8").write("\n".join(sm))
print("seo pages:", len(seen), "parts,", len(order), "models; sitemap", len(urls) + 1, "urls")
