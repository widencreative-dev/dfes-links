"""Gera o index.html. Edite LINKS e CARDS aqui e rode: python3 tools/gerar.py"""
import hashlib
import re
from html import escape
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent

# CONFIRMAR: o site antigo usa DDD 27 e DDD 73 com o mesmo número
WHATSAPP = "5527995803342"


def whats(texto):
    return f"https://wa.me/{WHATSAPP}?text={quote(texto)}"


LINKS = {
    "seguros": whats("Olá! Quero uma cotação de seguro."),
    "consorcios": whats("Olá! Quero saber sobre consórcio."),
    "site": "https://dfesdobrasil.com.br/",
    "chegar": "https://share.google/1092Cf8nYbXGnNpPN",  # Perfil da Empresa no Google
    "instagram": "https://www.instagram.com/dfesdobrasil/",
}

# mesmos traços do componente Icone.astro do site
ICONS = {
    "escudo": '<path d="M12 3 4.5 6v5.500c0 4.5 3.2 7.9 7.5 9.5 4.3-1.6 7.5-5 7.5-9.5V6L12 3Z"/><path d="m8.8 12 2.2 2.2 4.3-4.4"/>',
    "casa": '<path d="m3 11 9-7 9 7M5.5 9.5V20h13V9.5M10 20v-5h4v5"/>',
    "globo": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.6 2.6 3.8 5.6 3.8 9S14.6 18.4 12 21c-2.6-2.6-3.8-5.6-3.8-9S9.4 5.6 12 3Z"/>',
    "mapa": '<path d="M12 21s7-5.7 7-11.5a7 7 0 0 0-14 0C5 15.3 12 21 12 21Z"/><circle cx="12" cy="9.5" r="2.5"/>',
    "instagram": '<rect x="3.5" y="3.5" width="17" height="17" rx="5"/><circle cx="12" cy="12" r="4"/><path d="M17.2 6.8v.1"/>',
}

# art: (left %, top %, height %) para recortes; "mapa" ou "marca" para os painéis desenhados
CARDS = [
    {"id": "seguros", "theme": "noite", "icon": "escudo", "title": "Seguros",
     "sub": "Auto, vida, residencial e empresa", "button": "Quero proteger", "art": (67, 2, 104)},
    {"id": "consorcios", "theme": "papel", "icon": "casa", "title": "Consórcios",
     "sub": "Imóveis, automóveis e serviços", "button": "Quero conquistar", "art": (68, 3, 100)},
    {"id": "site", "theme": "noite", "icon": "globo", "title": "Conheça o site",
     "sub": "Todas as soluções da DFES", "button": "Acessar", "art": "marca"},
    {"id": "chegar", "theme": "verde", "icon": "mapa", "title": "Como chegar",
     "sub": "Av. Almirante Barroso, 121", "button": "Abrir no mapa", "art": "mapa"},
    {"id": "instagram", "theme": "noite", "icon": "instagram", "title": "Siga no Instagram",
     "sub": "Acompanhe as novidades", "button": "@dfesdobrasil", "art": None},
]

LOGO = """<img src="assets/simbolo.webp" width="600" height="490" alt="" draggable="false">"""

_IMG = '<image href="assets/simbolo.webp" width="1927" height="1575"/>'
MARCA = f"""<span class="part person marca" style="left:68%;top:12%;width:25%;height:76%">
                  <span><svg viewBox="0 0 1927 1575" aria-hidden="true">
                    <defs>
                      <clipPath id="m0"><rect width="1927" height="812"/></clipPath>
                      <clipPath id="m1"><rect y="812" width="963" height="763"/></clipPath>
                      <clipPath id="m2"><rect x="963" y="812" width="964" height="763"/></clipPath>
                    </defs>
                    <g style="--p:0;transform-origin:963px 500px"><g clip-path="url(#m0)">{_IMG}</g></g>
                    <g style="--p:1;transform-origin:450px 1300px"><g clip-path="url(#m1)">{_IMG}</g></g>
                    <g style="--p:2;transform-origin:1480px 1300px"><g clip-path="url(#m2)">{_IMG}</g></g>
                  </svg></span>
                </span>"""

MAPA = """<span class="part person mapa" style="left:57.3%;top:0;width:42.7%;height:100%">
                  <span class="mapa__cena">
                    <img src="assets/mapa.webp" width="591" height="420" alt="" loading="lazy" draggable="false">
                    <svg viewBox="0 0 422 300" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
                      <ellipse class="mapa__sombra" cx="270" cy="182" rx="27" ry="9"/>
                      <g transform="translate(270 182) scale(.85) translate(-213 -233)"><g class="mapa__pino">
                        <path fill="#1f8f3a" d="M213 233c-5-9-52-56-52-98a52 52 0 0 1 104 0c0 42-47 89-52 98Z"/>
                        <path fill="#fff" d="M213 108 238 152h-50Z"/>
                      </g></g>
                    </svg>
                  </span>
                </span>"""

# o mascote aparece nos cards de Seguros e do Instagram (este, mais próximo)
ARTE = {"seguros": ("mascote", (67, 2, 104)), "instagram": ("mascote", (68, 6, 128))}


def tamanho(nome):
    """Largura e altura de um WebP com transparência (cabeçalho VP8X)."""
    b = (ROOT / f"assets/{nome}.webp").read_bytes()[:30]
    assert b[12:16] == b"VP8X", nome
    return int.from_bytes(b[24:27], "little") + 1, int.from_bytes(b[27:30], "little") + 1


def versionar(html):
    """Acrescenta ?v=hash às imagens, para o cache longo não segurar versão antiga."""
    def troca(m):
        digest = hashlib.md5((ROOT / m.group(0)).read_bytes()).hexdigest()[:8]
        return f"{m.group(0)}?v={digest}"
    return re.sub(r"assets/[\w/-]+\.(?:webp|png|jpg|svg)", troca, html)


def icon(name):
    return ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[name]}</svg>')


def arte(c):
    if c["art"] == "mapa":
        return MAPA
    if c["art"] == "marca":
        return MARCA
    nome, (left, top, height) = ARTE.get(c["id"], (c["id"], c["art"]))
    w, h = tamanho(nome)
    width = height / 100 * 300 * (w / h) / 989 * 100
    carga = 'fetchpriority="high"' if c["id"] == "seguros" else 'loading="lazy"'
    return (f'<span class="part person" style="left:{left}%;top:{top}%;width:{width:.2f}%;height:{height}%">'
            f'<img src="assets/{nome}.webp" width="{w}" height="{h}" alt="" {carga} draggable="false"></span>')


def card(c):
    words = "".join(f'<span class="word" style="--w:{i}">{escape(w)}</span> '
                    for i, w in enumerate(c["title"].split()))
    a = c["icon"]
    return f"""        <li class="cards__item">
          <a class="card" data-card="{c['id']}" data-theme="{c['theme']}" target="_blank" rel="noopener"
             aria-label="{escape(c['title'])}: {escape(c['sub'])}"
             href="{escape(LINKS[c['id']])}">
              <span class="card__frame">
                <span class="card__bg"></span>
                {arte(c)}
                <span class="part icon icon--a"><span class="badge badge--{a}">{icon(a)}</span></span>
                <span class="part text copy">
                  <span class="title">{words}</span>
                  <span class="sub wipe"><span>{escape(c['sub'])}</span></span>
                </span>
                <span class="part button"><span class="button__body"><span class="button__face">{escape(c['button'])}<span class="button__arrow" aria-hidden="true">→</span></span></span></span>
              </span>
          </a>
        </li>"""


PAGE = f"""<!doctype html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>DFES do Brasil | Links</title>
  <meta name="description" content="DFES do Brasil: seguros, consórcios e soluções financeiras. Faça sua cotação e veja como chegar.">
  <meta name="theme-color" content="#07140d">
  <meta property="og:type" content="website">
  <meta property="og:title" content="DFES do Brasil | Links">
  <meta property="og:description" content="Seguros, consórcios e soluções financeiras.">
  <!-- Ao publicar, troque por uma URL absoluta -->
  <meta property="og:image" content="assets/og.jpg">
  <link rel="icon" type="image/png" href="assets/favicon.png">
  <link rel="preload" as="font" type="font/woff2" href="assets/bricolage.woff2" crossorigin>
  <style>
{{CSS}}
  </style>
  <script>document.documentElement.classList.add('js')</script>
  <!-- Meta Pixel -->
  <script>
    !function(f,b,e,v,n,t,s){{if(f.fbq)return;n=f.fbq=function(){{n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)}};if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}}(window,document,'script','https://connect.facebook.net/en_US/fbevents.js');
    fbq('init','2125312181447299');fbq('track','PageView');
    document.addEventListener('click',function(e){{var a=e.target.closest&&e.target.closest('a[href*="wa.me"]');if(a)fbq('track','Contact')}});
  </script>
  <noscript><img height="1" width="1" style="display:none" alt="" src="https://www.facebook.com/tr?id=2125312181447299&ev=PageView&noscript=1"></noscript>
</head>
<body>
  <div class="beams" aria-hidden="true"><i></i><i></i><i></i></div>

  <main class="page">
    <header class="profile">
      <div class="seal">
        <svg class="seal__ring" viewBox="0 0 200 200" aria-hidden="true">
          <defs>
            <path id="ring" d="M100,100 m-84,0 a84,84 0 1,1 168,0 a84,84 0 1,1 -168,0"/>
          </defs>
          <text><textPath href="#ring" textLength="524" lengthAdjust="spacing">SEGUROS ▲ CONSÓRCIOS ▲ SOLUÇÕES FINANCEIRAS ▲</textPath></text>
        </svg>
        <span class="seal__mark">
          {LOGO}
        </span>
      </div>
      <h1 class="profile__name">DFES <em>do Brasil</em></h1>
    </header>

    <nav aria-label="Links da DFES do Brasil">
      <ul class="cards">
{chr(10).join(card(c) for c in CARDS)}
      </ul>
    </nav>

    <footer class="footer">© <span id="year">2026</span> DFES do Brasil<br>
      Desenvolvido por <a href="https://widencreative.com/" target="_blank" rel="noopener">Widen Creative</a></footer>
  </main>

  <script>
{{JS}}
  </script>
</body>
</html>
"""

css = (ROOT / "styles.css").read_text(encoding="utf-8")
js = (ROOT / "script.js").read_text(encoding="utf-8")
# o CSS vai embutido no HTML, então a fonte também recebe o ?v=
html = versionar(PAGE).replace("{CSS}", css).replace("{JS}", js)
(ROOT / "index.html").write_text(html, encoding="utf-8")
print("index.html gerado")
