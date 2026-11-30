"""Genera le pagine HTML del sito Baruch nella cartella sito/.

Intestazione, menu e piè di pagina sono definiti una sola volta qui sotto.
Dopo una modifica, dalla cartella principale del progetto:  python sorgenti/build.py
"""
import hashlib
import html
import re
from pathlib import Path
from urllib.parse import quote as url_quote

from contenuti import (IMG_MD, accogli_caricamenti, annunci, articoli, blocchi, collaborazioni, home, immagine, in_linea,
                       link_sicuro, nome_sito, opere, pdf, prepara_immagini)
from diario import SEZIONI

SORGENTI = Path(__file__).parent
SITO = SORGENTI.parent / "sito"    # cartella pubblicata

# indirizzi delle pagine, sempre relativi alla radice del sito
HOME, CHI, DIARIO = "index.html", "chi-e-baruch/index.html", "diario/index.html"
COLLAB, SHOP, CONTATTI = "collaborazioni/index.html", "shop/index.html", "contatti/index.html"
PRIVACY = "privacy/index.html"
MONDI_SLUG = "mondi-illustrati"


def versione(file):
    """Impronta del file: cambia quando il file cambia, così i browser non usano la copia vecchia."""
    return hashlib.md5((SITO / file).read_bytes()).hexdigest()[:8]


CSS = f"assets/css/style.css?v={versione('assets/css/style.css')}"
# caratteri e icone sono nel sito: i visitatori non contattano Google Fonts né altri servizi esterni
FONTS_CSS = f"assets/css/fonts.css?v={versione('assets/css/fonts.css')}"
ICONE_CSS = f"assets/css/icone.css?v={versione('assets/css/icone.css')}"
JS = f"assets/js/main.js?v={versione('assets/js/main.js')}"


def url_sezione(slug):
    return f"diario/{slug}/index.html"


def url_articolo(a):
    return f"diario/{a['sezione']}/{a['slug']}.html"


def url_opera(o):
    return f"diario/{MONDI_SLUG}/{o['slug']}.html"


NAV = [
    (HOME, "home", "Home"),
    (CHI, "chi", "Chi è Baruch"),
    (DIARIO, "diario", "Diario"),
    (COLLAB, "collaborazioni", "Collaborazioni"),
    (CONTATTI, "contatti", "Contatti"),
]

# immagine di ogni voce del menu; "chi" ha un nome nuovo da quando l'accento è diventato È (i browser tengono le immagini vecchie)
NAV_IMG = {"chi": "nav-chi-e"}

# icone disegnate a pastello; larghezza in proporzione al disegno originale
SOCIAL_LINK = [
    ("instagram", "Instagram", "https://www.instagram.com/baruch.it/", 186, 148),
    ("linkedin", "LinkedIn", "https://www.linkedin.com/in/caterina-santambrogio-6793813b/", 125, 119),
    ("facebook", "Facebook", "https://www.facebook.com/caterina.santambrogio.12", 125, 163),
]
SOCIAL = '<ul class="social">\n' + "\n".join(
    f'        <li><a href="{u}" target="_blank" rel="noopener" aria-label="{t}"><img src="assets/img/ui/social-{k}.webp" alt="" width="{w}" height="{h}" style="--w:{w}"></a></li>'
    for k, t, u, w, h in SOCIAL_LINK
) + "\n      </ul>"


def cur(key, page):
    return ' aria-current="page"' if key == page else ""


def header(page):
    strip = "\n".join(
        f'        <li class="n-{k}"><a href="{h}"{cur(k, page)}><img src="assets/img/ui/{NAV_IMG.get(k, 'nav-' + k)}.webp" alt="{t}"></a></li>'
        for h, k, t in NAV
    )
    mobile = "\n".join(
        f'        <li><a href="{h}"{cur(k, page)}><img src="assets/img/ui/{NAV_IMG.get(k, 'nav-' + k)}.webp" alt="{t}"></a></li>'
        for h, k, t in NAV
    )
    return f"""<a class="skip" href="#contenuto">Vai al contenuto</a>
  <header class="site-nav">
    <nav class="site-nav__inner" aria-label="Principale">
      <ul class="strip">
{strip}
      </ul>
      {SOCIAL}
      <a class="nav-home-mobile" href="index.html"><img src="assets/img/ui/title.webp" alt="Baruch, torna alla home" width="627" height="187"></a>
      <button class="menu-toggle" type="button" data-menu-open aria-expanded="false" aria-controls="mobile-menu" aria-label="Apri il menu"><i class="ph-bold ph-list" aria-hidden="true"></i></button>
    </nav>
  </header>
  <div class="mobile-menu" id="mobile-menu" role="dialog" aria-modal="true" aria-label="Menu">
    <div class="mobile-menu__top">
      <a class="nav-home-mobile" href="index.html"><img src="assets/img/ui/title.webp" alt="Baruch, torna alla home" width="627" height="187"></a>
      <button class="menu-toggle" type="button" data-menu-close aria-label="Chiudi il menu"><i class="ph-bold ph-x" aria-hidden="true"></i></button>
    </div>
    <ul>
{mobile}
    </ul>
    {SOCIAL}
  </div>"""


SCRIVIMI = f"""<a class="scrivimi reveal" href="{CONTATTI}">
        <img class="scrivimi__pianta" src="assets/img/ui/pianta.webp" alt="" width="500" height="794" loading="lazy">
        <img class="scrivimi__stain" src="assets/img/ui/pennellata-pesca.webp" alt="" width="700" height="316" loading="lazy">
        <img class="scrivimi__baruch" src="assets/img/ui/baruch-lettera.webp" alt="" width="360" height="507" loading="lazy">
        <span class="scrivimi__text">Scrivimi<br>un messaggio</span>
      </a>"""


def footer(with_scrivimi=True):
    sc = f'\n    <div class="footer__scrivimi">\n      {SCRIVIMI}\n    </div>' if with_scrivimi else ""
    return f"""<footer class="footer">{sc}
    <div class="footer__grid">
      <a class="to-top" href="#top" aria-label="Torna su"><img src="assets/img/ui/bottone-freccia.webp" alt="" width="254" height="550" loading="lazy"></a>
      <p class="footer__line">
        <span>Caterina Santambrogio</span><i class="sep"> - </i><span>Pordenone</span><i class="sep"> - </i><span>P.I. 01980800930</span>
      </p>
      <p class="footer__legal"><a href="{PRIVACY}">Privacy e cookie</a></p>
    </div>
  </footer>"""


LIGHTBOX = """<dialog class="lightbox" id="lightbox" aria-label="Immagine ingrandita"{single}>
    <div class="lightbox__bar"><button class="icon-btn" type="button" data-close aria-label="Chiudi"><i class="ph-bold ph-x" aria-hidden="true"></i></button></div>
    <div class="lightbox__stage">
      <button class="icon-btn lightbox__prev" type="button" aria-label="Immagine precedente"><i class="ph-bold ph-arrow-left" aria-hidden="true"></i></button>
      <img alt="">
      <button class="icon-btn lightbox__next" type="button" aria-label="Immagine successiva"><i class="ph-bold ph-arrow-right" aria-hidden="true"></i></button>
    </div>
    <p class="lightbox__caption" aria-live="polite"></p>
  </dialog>"""


def page(file, key, title, desc, main, footer_scrivimi=True, extra="", preload=""):
    html = f"""<!doctype html>
<html lang="it">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <meta name="description" content="{desc}">
  <meta name="theme-color" content="#fefdfb">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{desc}">
  <meta property="og:image" content="assets/img/ui/hero-1100.webp">
  <link rel="icon" href="assets/img/ui/favicon.png">
  <link rel="preload" href="assets/fonts/kalam-400-latin.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="{FONTS_CSS}">
  <link rel="stylesheet" href="{ICONE_CSS}">
  <link rel="stylesheet" href="{CSS}">{preload}
</head>
<body id="top" class="pagina-{key}">
  {header(key)}
  <main id="contenuto">
{main}
  </main>
  {footer(footer_scrivimi)}{extra}
  <script src="{JS}" defer></script>
</body>
</html>
"""
    up = "../" * file.count("/")
    if up:
        # i percorsi sono scritti dalla radice del sito: nelle sottocartelle risalgono
        local = r"(?![a-z][a-z0-9+.-]*:|#|/|\.\./)"
        html = re.sub(r'((?:href|src|data-full|action|poster)=")' + local, r"\1" + up, html)
        html = re.sub(r'((?:srcset|imagesrcset)="|, )(?=assets/)', r"\1" + up, html)
    (SITO / file).parent.mkdir(parents=True, exist_ok=True)
    (SITO / file).write_text(html, encoding="utf-8", newline="\n")
    print("scritto", file)


for f in accogli_caricamenti():
    print("foto caricate in blocco spostate nell'elenco:", f.name)
prepara_immagini()
CATERINA_RITRATTO = immagine("/contenuti/media/caterina-santambrogio-02.webp")
CATERINA_BAMBINA = immagine("/contenuti/media/caterina-santambrogio-01.webp")
CATERINA_LAVORO = immagine("/contenuti/media/caterina-santambrogio-03.webp")


def foto(i, alt, cls="", lazy=True):
    c = f' class="{cls}"' if cls else ""
    lz = ' loading="lazy"' if lazy else ""
    return (f'<img{c} src="{i["piccola"]}" srcset="{i["piccola"]} 720w, {i["grande"]} 1400w" sizes="(max-width: 760px) 90vw, 480px" '
            f'alt="{alt}" width="{i["w"]}" height="{i["h"]}"{lz}>')


# ---------------- CHI È BARUCH ----------------
# testo e foto come su illustraremondi.it, nella versione breve scelta da Caterina
page(
    CHI, "chi",
    "Chi è Baruch · Baruch illustrare mondi",
    "Baruch è un invito a guardare il mondo con occhi nuovi: il progetto artistico di Caterina Santambrogio, illustratrice.",
    f"""    <div class="page page--chi">
      <section class="about">
        <figure class="about__art reveal">
          <img src="assets/img/chi/baruch-cavallo.webp" alt="Baruch, con i capelli ricci e una matita in mano, cavalca un animale fatto di sassi" width="900" height="840">
        </figure>
        <div class="about__text reveal" style="--d:.1s">
          <h1 class="page-title"><img src="assets/img/ui/titolo-chi-e.webp" alt="Chi è Baruch" width="453" height="182"></h1>
          <h2 class="about__sub">Progetto artistico Baruch</h2>
          <p class="about__lead">Baruch è un invito a guardare il mondo con occhi nuovi.</p>
          <p>Nasce da un desiderio di cura e di pace, come un piccolo custode che accompagna tra il visibile e l’immaginario.</p>
          <p>È un progetto aperto, un contenitore di scoperte dove il disegno incontra la materia, la natura si fa trama e le mani danno forma a storie che ancora non esistono.</p>
        </div>
      </section>

      <blockquote class="about__quote reveal">
        <p>Baruch è il mio modo di benedire la curiosità e di trasformare ogni processo creativo in un sentiero da percorrere.</p>
        <p class="about__quote-coda">Ma è anche il desiderio di collaborazioni costruttive, per mescolare esperienze e competenze differenti.</p>
      </blockquote>
    </div>

    <div class="chi-foglio">
      <section class="cate" aria-labelledby="cate-title">
        <div class="cate__photos">
          <figure class="cate__photo reveal">
            <span class="cate__ritratto">
              <img src="assets/img/chi/caterina-ritratto-senza-baruch.webp" alt="Ritratto in bianco e nero di Caterina Santambrogio con un piccolo Baruch disegnato sulla testa" width="900" height="900" loading="lazy">
              <span class="cate__baruch" aria-hidden="true"><img src="assets/img/chi/baruch-sulla-testa.webp" alt="" width="219" height="259" loading="lazy"></span>
            </span>
          </figure>
          <figure class="cate__child reveal" style="--d:.15s">{foto(CATERINA_BAMBINA, "Caterina da bambina, con un piccolo Baruch disegnato tra i capelli")}</figure>
        </div>
        <div class="cate__text reveal" style="--d:.1s">
          <h2 id="cate-title" class="cate__nome">Caterina Santambrogio</h2>
          <p class="cate__motto">Dietro gli occhi di Baruch ci sono i miei.</p>
          <p>Mi chiamo Caterina e sono un’illustratrice che non ha mai smesso di esplorare la materia.</p>
          <p>Il mio percorso inizia dalla passione per il disegno, che mi ha guidata attraverso gli studi artistici alla scoperta di una verità essenziale: un’immagine non è mai solo colore su carta, ma la narrazione profonda di un pensiero o di un’esperienza. È un modo per abitare la vita.</p>
        </div>
      </section>
    </div>

    <div class="page">
      <section class="cate cate--lavoro">
        <div class="cate__text reveal">
          <p>La mia ricerca si muove tra il rigore del disegno dettagliato e la freschezza dell’improvvisazione; spazia dall’immagine naturalistica a quella fiabesca, dalla bidimensionalità della carta alla forma tattile dell’argilla.</p>
          <p>Quando non disegno, conduco laboratori dove invito gli altri a cercare la propria scintilla creativa, perché credo che questo contribuisca a farci sentire persone accese.</p>
          <p class="cate__pulsanti"><a class="cta" href="{url_sezione(MONDI_SLUG)}">Guarda i miei lavori</a> <a class="cta cta--verde" href="{url_sezione('costruire-con-baruch')}">I laboratori</a></p>
        </div>
        <figure class="cate__work reveal" style="--d:.12s">{foto(CATERINA_LAVORO, "Caterina al tavolo di lavoro, china su un disegno tra libri e colori")}</figure>
      </section>
    </div>""",
)

# ---------------- DIARIO ----------------
SEZ = {s["slug"]: s for s in SEZIONI}
ART = articoli()
OPERE = opere()

# le pagine del diario si rigenerano da zero: un articolo cancellato o rinominato non resta online
for vecchia in (SITO / "diario").rglob("*.html"):
    vecchia.unlink()
for cartella in sorted((SITO / "diario").glob("*/"), reverse=True):
    if cartella.is_dir() and not any(cartella.iterdir()):
        cartella.rmdir()


def tinta(v):
    """Colore scelto nell'editor come attributo style; solo codici esadecimali, così niente altro finisce nella pagina."""
    return f' style="color:{v}"' if re.fullmatch(r"#[0-9a-fA-F]{3,8}", v or "") else ""


def pic(percorso, alt, lazy=True, sizes="(max-width: 760px) 100vw, 720px"):
    i = immagine(percorso)
    lz = ' loading="lazy"' if lazy else ""
    return (f'<img src="{i["piccola"]}" srcset="{i["piccola"]} 720w, {i["grande"]} 1400w" '
            f'sizes="{sizes}" alt="{html.escape(alt)}" width="{i["w"]}" height="{i["h"]}"{lz}>')


def entries(arts, heading_tag="h3"):
    """Le pagine del taccuino: foto appoggiata sul foglio, data e titolo scritti a mano."""
    out = []
    for i, a in enumerate(arts):
        s = SEZ[a["sezione"]]
        out.append(f"""        <article class="entry reveal" style="--d:{(i % 2) * 0.1:.1f}s" data-sezione="{a['sezione']}">
          <a class="entry__link" href="{url_articolo(a)}">
            <span class="entry__photo">{pic(a['copertina'], a['copertina_alt'], sizes="(max-width: 760px) 100vw, 560px")}</span>
            <span class="entry__meta"><time datetime="{a['data']}">{a['data_it']}</time> <span class="entry__sez">{s['titolo']}</span></span>
            <{heading_tag} class="entry__title">{a['titolo']}</{heading_tag}>
            <span class="entry__text">{a['estratto']}</span>
            <span class="entry__more">Leggi la pagina <i class="ph-bold ph-arrow-right" aria-hidden="true"></i></span>
          </a>
        </article>""")
    return "\n".join(out)


def testo(md):
    """Testo scritto nell'editor -> HTML; immagini consecutive diventano una griglia ingrandibile."""
    out, run = [], []

    def flush():
        if not run:
            return
        one = len(run) == 1
        cls = "art-figs art-figs--one" if one else "art-figs"
        figs = "\n".join(
            f'          <button class="art-fig" type="button" data-full="{immagine(src)["grande"]}" data-title="">{pic(src, alt, sizes="(max-width: 760px) 100vw, " + ("820px" if one else "420px"))}</button>'
            for src, alt in run
        )
        out.append(f'        <div class="{cls} reveal">\n{figs}\n        </div>')
        run.clear()

    for b in blocchi(md):
        if b[0] == "img":
            run.append((b[1], b[2]))
            continue
        flush()
        if b[0] == "p":
            out.append(f"        <p>{b[1]}</p>")
        elif b[0] == "h":
            out.append(f"        <h2>{b[1]}</h2>")
        elif b[0] == "q":
            out.append(f'        <blockquote class="art-quote reveal"><p>{b[1]}</p></blockquote>')
        else:
            out.append(f"        <{b[0]}>{b[1]}</{b[0]}>")
    flush()
    return "\n".join(out)


def sez_drawing(s, cls=""):
    c = f' class="{cls}"' if cls else ""
    return f'<img{c} src="assets/img/diario/{s["disegno"]}.webp" alt="{s["alt"]}" width="{s["w"]}" height="{s["h"]}">'


# i cinque disegni delle sezioni, in griglia sotto la home:
# a sinistra due righe da due, a destra il ramo di fiori alto quanto le due righe
GRIGLIA = ["mondi-illustrati", "le-avventure-di-baruch", "come-fiori-selvatici",
           "costruire-con-baruch", "le-cose-magiche-di-baruch"]


def url_lavoro(a):
    """La pagina dell'annuncio, solo se c'è qualcosa in più da leggere o da guardare."""
    return f"lavori-in-corso/{nome_sito(a['titolo'])}.html" if a.get("dettagli") or a.get("immagini") or a.get("video") else ""


def link_iscrizione(a):
    url = link_sicuro(a.get("link"))
    return (f'<a class="entry__more" href="{url}">{html.escape(a.get("link_testo") or "Scopri di più")} '
            '<i class="ph-bold ph-arrow-right" aria-hidden="true"></i></a>') if url else ""


def lavoro(a):
    """Un riquadro: la foto (o il video) e, accanto, le informazioni essenziali; foto e titolo aprono la pagina con tutti i dettagli."""
    fino = a.get("fino_al") or ""
    fino = fino[:10] if re.fullmatch(r"\d{4}-\d{2}-\d{2}.*", fino) else ""
    pagina = url_lavoro(a)
    foto, titolo = "", in_linea(a["titolo"])
    if a.get("video") and (a.get("video_in_home") or not a.get("foto")):   # la foto, se c'è, fa da anteprima
        poster = f' poster="{immagine(a["foto"])["piccola"]}"' if a.get("foto") else ""
        foto = (f'<video class="lavoro__foto" src="{url_quote(a["video"].lstrip("/"))}{"" if poster else "#t=0.1"}" controls '
                f'preload="metadata" playsinline{poster} aria-label="{html.escape(a.get("video_descrizione") or a["titolo"])}"></video>')
    elif a.get("foto"):
        img = pic(a["foto"], a.get("foto_alt") or "", sizes="(max-width: 760px) 100vw, 420px")
        foto = (f'<a class="lavoro__foto" href="{pagina}" tabindex="-1" aria-hidden="true">{img}</a>' if pagina else
                f'<button class="art-fig lavoro__foto" type="button" data-full="{immagine(a["foto"])["grande"]}" '
                f'data-title="{html.escape(a["titolo"])}">{img}</button>')
    if pagina:
        titolo = f'<a href="{pagina}">{titolo}</a>'
    quando = f'<p class="lavoro__quando">{in_linea(a["quando"])}</p>' if a.get("quando") else ""
    breve = f'<p class="lavoro__breve">{in_linea(a["testo"])}</p>' if a.get("testo") else ""
    leggi = (f'<a class="entry__more" href="{pagina}">Tutti i dettagli <i class="ph-bold ph-arrow-right" aria-hidden="true"></i></a>'
             if pagina else "")
    return f"""        <article class="lavoro reveal" data-fino="{fino}">
          {foto}
          <div class="lavoro__testo">
            {quando}
            <h3 class="lavoro__titolo">{titolo}</h3>
            {breve}
            <p class="lavoro__link">{leggi}{link_iscrizione(a)}</p>
          </div>
        </article>"""


def fascia_adesso():
    """Lavori in corso, il primo foglio che sale sopra l'immagine della home: riquadri su carta a quadretti.
    Quelli scaduti e oltre il terzo li nasconde main.js, che conosce la data di chi visita.
    L'ancora #lavori-in-corso è il link da mettere nella bio di Instagram."""
    # ponytail: senza JavaScript un annuncio scaduto resta visibile finché non si toglie; filtro in build se mai servisse
    voci = "\n".join(lavoro(a) for a in annunci())
    if not voci:
        return ""
    return f"""      <section class="lavori" id="lavori-in-corso" aria-labelledby="lavori-titolo" data-annunci="3">
        <h2 class="lavori__intestazione reveal" id="lavori-titolo">
          <img class="lavori__disegno" src="assets/img/ui/portapenne.webp" alt="" width="360" height="560"> Lavori in corso
        </h2>
        <div class="lavori__voci">
{voci}
        </div>
      </section>
"""


def porta_a(p):
    """Dove porta un pulsante dentro un bottone della home: una pagina del sito o un indirizzo scritto a mano."""
    dove = p.get("porta_a") or "contatti"
    if dove == "indirizzo":
        return link_sicuro(p.get("indirizzo"))
    if dove in SEZ:
        return url_sezione(dove)
    return {"contatti": CONTATTI, "diario": DIARIO, "collaborazioni": COLLAB, "chi": CHI}.get(dove, CONTATTI)


def scritta(b, cls):
    """Il nome del bottone: la scritta a mano di Caterina se c'è, altrimenti il titolo in Kalam."""
    if b.get("scritta"):
        i = immagine(b["scritta"])
        return f'<img class="{cls} {cls}--disegno" src="{i["piccola"]}" alt="{html.escape(b["titolo"])}" width="{i["w"]}" height="{i["h"]}">'
    return f'<span class="{cls}">{html.escape(b["titolo"])}</span>'


NUOVA = ' target="_blank" rel="noopener"'


def servizi():
    """Home: la frase sotto "illustrare mondi" e i tre bottoni (Illustro, Insegno, Creo oggetti).
    Un bottone apre sotto di sé una scheda breve con le informazioni pratiche, senza cambiare pagina."""
    h = home()
    righe = [html.escape(r.strip()) for r in (h.get("frase") or "").splitlines() if r.strip()]
    frase = f'        <p class="servizi__frase reveal">{"<br>".join(righe)}</p>\n' if righe else ""
    # chi arriva per la prima volta deve capire subito chi c'è dietro Baruch
    frase += f'        <p class="servizi__chi reveal">Sono <a href="{CHI}">Caterina Santambrogio</a>, illustratrice a Pordenone.</p>\n'
    if not h["bottoni"]:
        return f'      <section class="servizi">\n{frase}      </section>\n' if frase else ""
    bottoni, schede = [], []
    for n, b in enumerate(h["bottoni"]):
        sid = f"servizio-{nome_sito(b['titolo'])}"
        bottoni.append(
            f'          <li><button class="servizi__bottone reveal" style="--d:{n * 0.1:.1f}s" type="button" aria-expanded="false" aria-controls="{sid}">'
            f'<img class="servizi__tondo" src="assets/img/ui/bottone-servizi.webp" alt="" width="242" height="238">'
            f'{scritta(b, "servizi__nome")}</button></li>')
        righe_scheda = [f'            <h2 class="servizio__titolo">{scritta(b, "servizio__nome")}</h2>']
        if b.get("frase"):
            righe_scheda.append(f'            <p class="servizio__frase">{html.escape(b["frase"])}</p>')
        for blk in blocchi(b.get("testo")):
            if blk[0] != "img":
                tag = {"h": "h3", "q": "p"}.get(blk[0], blk[0])
                righe_scheda.append(f"            <{tag}>{blk[1]}</{tag}>")
        if b["foto"]:
            righe_scheda.append('            <div class="servizio__foto">')
            for f in b["foto"]:   # come foto_cliccabile(), che è definita più in basso
                alt = f.get("alt") or ""
                righe_scheda.append(f'              <button class="art-fig" type="button" data-full="{immagine(f["immagine"])["grande"]}" data-title="{html.escape(alt)}">'
                                    f'{pic(f["immagine"], alt, sizes="(max-width: 760px) 45vw, 260px")}</button>')
            righe_scheda.append("            </div>")
        link = [(porta_a(p), html.escape(p["testo"])) for p in b["pulsanti"]]
        link = [(u, t) for u, t in link if u]
        if link:
            righe_scheda.append('            <p class="servizio__pulsanti">' + "".join(
                f'<a class="cta" href="{u}"{NUOVA if u.startswith("http") else ""}>{t}</a>' for u, t in link) + "</p>")
        righe_scheda.append('            <button class="servizio__chiudi icon-btn" type="button" aria-label="Chiudi" data-chiudi>'
                            '<i class="ph-bold ph-x" aria-hidden="true"></i></button>')
        schede.append(f'          <div class="servizio" id="{sid}" role="region" aria-label="{html.escape(b["titolo"])}">\n'
                      + "\n".join(righe_scheda) + "\n          </div>")
    nl = "\n"
    return f"""      <section class="servizi" aria-label="Cosa faccio" data-servizi>
{frase}        <ul class="servizi__bottoni">
{nl.join(bottoni)}
        </ul>
        <p class="servizi__invito reveal">Tocca un bottone per scoprire cosa faccio</p>
        <div class="servizi__schede">
{nl.join(schede)}
        </div>
      </section>
"""


def griglia_sezioni():
    tiles = "\n".join(
        f"""      <a class="diary-item tile tile--{k} reveal" style="--d:{i * 0.08:.2f}s" href="{url_sezione(k)}">
        <span class="tile__art">{sez_drawing(SEZ[k])}</span>
        <span class="diary-item__label">{SEZ[k]['titolo']}</span>
      </a>"""
        for i, k in enumerate(GRIGLIA)
    )
    # "copertura": il foglio che, scorrendo, sale sopra l'immagine principale ferma
    return f"""
    <div class="copertura">
{servizi()}{fascia_adesso()}      <h2 class="home-sezioni__titolo reveal"><a href="{DIARIO}">Il diario di Baruch</a></h2>
      <nav class="home-sezioni" aria-label="Le sezioni del diario">
{tiles}
      </nav>
    </div>
"""


# indice del diario: le pagine più recenti, con un filtro per sezione
sezioni_con_pagine = [s for s in SEZIONI if any(a["sezione"] == s["slug"] for a in ART)]
filtro = "\n".join(
    [f'        <a class="chip" href="{DIARIO}" data-sez="tutte" aria-current="true">Tutte</a>']
    + [f'        <a class="chip" href="{url_sezione(MONDI_SLUG)}">{SEZ[MONDI_SLUG]["titolo"]}</a>']
    + [f'        <a class="chip" href="{url_sezione(s["slug"])}" data-sez="{s["slug"]}">{s["titolo"]}</a>' for s in sezioni_con_pagine]
)
page(
    DIARIO, "diario",
    "Diario · Baruch illustrare mondi",
    "Il diario di Baruch: mondi illustrati, fiori selvatici, avventure, cose magiche e laboratori da costruire insieme.",
    f"""    <div class="page">
      <h1 class="page-title reveal"><img src="assets/img/ui/titolo-diario.webp" alt="Diario" width="371" height="201"></h1>
      <nav class="filtro reveal" aria-label="Filtra per sezione" data-filtro>
{filtro}
      </nav>
      <div class="entries" data-voci>
{entries(ART)}
      </div>
      <p class="filtro__vuoto" hidden>Nessuna pagina in questa sezione, per ora.</p>
    </div>""",
)

# ---------------- HOME ----------------
page(
    HOME, "home",
    "Baruch · illustrare mondi · Caterina Santambrogio, illustratrice per l’infanzia",
    "Caterina Santambrogio, illustratrice per l’infanzia: illustrazioni, personaggi e pattern per cartoleria, prodotti per bambini e casa, collaborazioni con aziende ed editori, laboratori creativi.",
    """    <section class="hero" aria-label="Baruch, illustrare mondi">
      <img class="hero__art" src="assets/img/ui/hero.webp" srcset="assets/img/ui/hero-1100.webp 1100w, assets/img/ui/hero.webp 2200w" sizes="100vw"
        alt="Un bambino dipinto sorride tra grandi foglie verdi e fiori, abbracciando una foglia" width="2200" height="1080" fetchpriority="high">
      <h1 class="hero__title">
        <img class="hero__bg" src="assets/img/ui/title-bg.webp" alt="" width="883" height="277">
        <img class="hero__word" src="assets/img/ui/title.webp" alt="Baruch" width="627" height="187">
        <img class="hero__sub" src="assets/img/ui/subtitle.webp" alt="illustrare mondi" width="812" height="181">
      </h1>
    </section>
    <div class="hero-spazio" aria-hidden="true"></div>
""" + griglia_sezioni() + """
""",
    extra="\n  " + LIGHTBOX.format(single=""),
    preload='\n  <link rel="preload" as="image" href="assets/img/ui/hero.webp" imagesrcset="assets/img/ui/hero-1100.webp 1100w, assets/img/ui/hero.webp 2200w" imagesizes="100vw">',
)

# pagine delle sezioni
for s in SEZIONI:
    arts = [a for a in ART if a["sezione"] == s["slug"]]
    intro = "\n".join(f"          <p>{p}</p>" for p in s["intro"])
    body = ""
    if arts:
        body = f"""      <div class="entries">
{entries(arts, "h2")}
      </div>"""
    if s["slug"] == MONDI_SLUG:
        cells = "\n".join(
            f"""        <a class="work reveal" href="{url_opera(o)}">
          <span class="work__img">{pic(o['copertina'], o['copertina_alt'], sizes="(max-width: 760px) 100vw, 600px")}</span>
          <span class="work__cat">{o['categoria']}</span>
          <span class="work__title">{o['titolo']}</span>
          <span class="work__tec">{o['tecnica']}</span>
          <span class="entry__more">Scopri il progetto <i class="ph-bold ph-arrow-right" aria-hidden="true"></i></span>
        </a>"""
            for o in OPERE
        )
        body += f"""      <div class="works">
{cells}
      </div>
      <p class="more-link reveal"><a class="cta" href="{COLLAB}">Tutte le collaborazioni</a></p>"""
    if "gruppi" in s:
        for gt, objs in s["gruppi"]:
            cells = "\n".join(
                f'          <button class="art-fig obj" type="button" data-full="{immagine(foto)["grande"]}" data-title="{gt}">{pic(foto, alt, sizes="(max-width: 760px) 100vw, 380px")}</button>'
                for foto, alt in objs
            )
            body += f"""
      <section class="objects reveal">
        <h2 class="hand-title">{gt}</h2>
        <div class="objects__row">
{cells}
        </div>
      </section>"""
        body += f"""
      <p class="more-link reveal"><a class="cta" href="{CONTATTI}">Scrivimi un messaggio</a></p>"""
    page(
        url_sezione(s["slug"]), "diario",
        f"{s['titolo']} · Diario di Baruch",
        s["intro"][0][:155],
        f"""    <div class="page">
      <a class="back reveal" href="{DIARIO}"><i class="ph-bold ph-arrow-left" aria-hidden="true"></i> Diario</a>
      <header class="sez-head">
        <div class="sez-head__art reveal">{sez_drawing(s)}</div>
        <div class="sez-head__text reveal" style="--d:.1s">
          <h1 class="hand-title hand-title--big">{s['titolo']}</h1>
{intro}
        </div>
      </header>
{body}
    </div>""",
        extra=("\n  " + LIGHTBOX.format(single="")) if "gruppi" in s else "",
    )

# pagine delle opere su commissione
MONDI = SEZ[MONDI_SLUG]
for i, o in enumerate(OPERE):
    breve = o.get("titolo_breve") or o["titolo"]
    quote = f'\n        <blockquote class="art-quote reveal"><p{tinta(o.get("colore_citazione"))}>{in_linea(o["citazione"])}</p></blockquote>' if o.get("citazione") else ""
    pdf_html = ""
    if o.get("pdf"):
        url, peso = pdf(o["pdf"])
        label = o.get("pdf_etichetta") or "Sfoglia il PDF"
        pdf_html = f'\n        <p class="opera__pdf reveal"><a class="cta" href="{url}" target="_blank" rel="noopener" type="application/pdf">{label} <i class="ph-bold ph-book-open" aria-hidden="true"></i></a><small>{peso}</small></p>'
    tavole = "\n".join(
        f'          <button class="art-fig plate{" plate--wide" if immagine(t["immagine"])["w"] > 2 * immagine(t["immagine"])["h"] else ""}" type="button" data-full="{immagine(t["immagine"])["grande"]}" data-title="{breve}">{pic(t["immagine"], t.get("alt", ""), sizes="(max-width: 760px) 50vw, 400px")}</button>'
        for t in o.get("tavole") or []
    )
    tavole_html = f"""
      <section class="opera__plates" aria-labelledby="tavole">
        <h2 class="hand-title reveal" id="tavole">Le tavole</h2>
        <div class="plates reveal">
{tavole}
        </div>
      </section>""" if tavole else ""
    prev_o, next_o = OPERE[i - 1], OPERE[(i + 1) % len(OPERE)]
    sub = f'\n        <p class="article__sub">{o["sottotitolo"]}</p>' if o.get("sottotitolo") else ""
    facts = "\n".join(
        f"            <div><dt>{dt}</dt><dd>{dd}</dd></div>"
        for dt, dd in (("Committente", o.get("committente")), ("Tecnica", (o.get("tecnica") or "").replace("Tecnica mista: ", "mista, ")))
        if dd
    )
    page(
        url_opera(o), "diario",
        f"{breve} · Mondi illustrati",
        html.escape(re.sub(r"\s+", " ", IMG_MD.sub("", o.get("testo") or o["titolo"]).strip().split("\n\n")[0])[:155]),
        f"""    <article class="article opera">
      <a class="back reveal" href="{url_sezione(MONDI_SLUG)}">{sez_drawing(MONDI, "back__art")} {MONDI['titolo']}</a>
      <header class="article__head reveal">
        <p class="article__date">{o.get('categoria', '')}</p>
        <h1 class="hand-title hand-title--big"{tinta(o.get('colore_titolo'))}>{o['titolo']}</h1>{sub}
      </header>
      <div class="opera__intro">
        <figure class="opera__cover reveal">
          <button class="art-fig" type="button" data-full="{immagine(o['copertina'])['grande']}" data-title="{breve}">{pic(o['copertina'], o['copertina_alt'], lazy=False, sizes="(max-width: 760px) 100vw, 520px")}</button>
        </figure>
        <div class="opera__text reveal" style="--d:.1s">
          <dl class="opera__facts">
{facts}
          </dl>
<div{tinta(o.get('colore_testo'))}>
{testo(o.get('testo'))}
        </div>{pdf_html}
        </div>
      </div>{quote}{tavole_html}
      <nav class="opera__nav reveal" aria-label="Altri progetti">
        <a href="{url_opera(prev_o)}"><i class="ph-bold ph-arrow-left" aria-hidden="true"></i> {prev_o.get('titolo_breve') or prev_o['titolo']}</a>
        <a href="{url_opera(next_o)}">{next_o.get('titolo_breve') or next_o['titolo']} <i class="ph-bold ph-arrow-right" aria-hidden="true"></i></a>
      </nav>
    </article>""",
        extra="\n  " + LIGHTBOX.format(single=""),
    )

def galleria_articolo(a):
    """Foto caricate insieme nel campo "Galleria in fondo alla pagina": griglia ingrandibile sotto il testo."""
    foto = [f for f in (a.get("galleria") or []) if f]
    if not foto:
        return ""
    figs = []
    for n, f in enumerate(foto, 1):
        img = pic(f, a["titolo"] + ", foto " + str(n), sizes="(max-width: 760px) 100vw, 420px")
        figs.append(f'          <button class="art-fig" type="button" data-full="{immagine(f)["grande"]}" data-title="">{img}</button>')
    return '\n        <div class="art-figs art-figs--galleria reveal">\n' + "\n".join(figs) + "\n        </div>"


def corpo_articolo(a):
    """La pagina come Caterina l'ha composta a blocchi; per gli articoli vecchi, testo e galleria."""
    if a.get("blocchi"):
        return "\n".join(blocco(b, html.unescape(a["titolo"])) for b in a["blocchi"])
    return testo(a.get("testo")) + galleria_articolo(a)


# larghezza delle foto: come le dimensioni di 'sizes', così il browser scarica la versione giusta
MISURA = {"stretta": "460px", "normale": "720px", "larga": "860px", "piena": "100vw"}


def scelta(b, campo, possibili, predefinita):
    """Valore di un'opzione del blocco, solo tra quelli previsti (un valore strano non rompe la pagina)."""
    v = b.get(campo) or predefinita
    return v if v in possibili else predefinita


def foto_cliccabile(src, alt, sizes, didascalia=""):
    i = immagine(src)
    return (f'<button class="art-fig" type="button" data-full="{i["grande"]}" data-title="{html.escape(didascalia)}">'
            f'{pic(src, alt or "", sizes=sizes)}</button>')


def blocco(b, titolo=""):
    tipo = b.get("tipo")
    c = tinta(b.get("colore_testo"))
    if tipo == "testo":
        return f'        <div class="blk blk-testo"{c}>\n{testo(b.get("testo"))}\n        </div>'
    if tipo == "titoletto":
        stile = scelta(b, "stile", ("mano", "maiuscoletto"), "mano")
        return f'        <h2 class="blk blk-titoletto stile-{stile}"{c}>{in_linea(b.get("testo") or "")}</h2>'
    if tipo == "foto" and b.get("immagine"):
        larg = scelta(b, "larghezza", MISURA, "larga")
        pos = scelta(b, "posizione", ("sinistra", "centro", "destra"), "centro")
        eff = scelta(b, "effetto", ("nessuno", "appoggiata-sinistra", "appoggiata-destra", "polaroid"), "nessuno")
        dida = b.get("didascalia") or ""
        cap = f"<figcaption>{in_linea(dida)}</figcaption>" if dida else ""
        img = foto_cliccabile(b["immagine"], b.get("descrizione"), f"(max-width: 760px) 100vw, {MISURA[larg]}", dida)
        return f'        <figure class="blk blk-foto w-{larg} a-{pos} e-{eff} reveal">{img}{cap}</figure>'
    if tipo == "foto_testo" and b.get("immagine"):
        lato = scelta(b, "lato", ("sinistra", "destra"), "sinistra")
        prop = scelta(b, "proporzione", ("piccola", "meta", "grande"), "meta")
        dida = b.get("didascalia") or ""
        img = foto_cliccabile(b["immagine"], b.get("descrizione"), "(max-width: 760px) 100vw, 480px", dida)
        cap = f"<figcaption>{in_linea(dida)}</figcaption>" if dida else ""
        return (f'        <div class="blk blk-fototesto w-larga lato-{lato} prop-{prop} reveal">\n'
                f'          <figure>{img}{cap}</figure>\n'
                f'          <div class="blk-fototesto__testo"{c}>\n{testo(b.get("testo"))}\n          </div>\n'
                f'        </div>')
    if tipo == "foto_fila":
        foto = [f for f in (b.get("foto") or []) if f.get("immagine")]
        if not foto:
            return ""
        larg = scelta(b, "larghezza", MISURA, "larga")
        fmt = scelta(b, "formato", ("originale", "quadrato"), "originale")
        n = min(len(foto), 4)
        figs = "".join(
            f'<figure>{foto_cliccabile(f["immagine"], f.get("descrizione"), f"(max-width: 760px) 50vw, calc({MISURA[larg]} / {n})", f.get("didascalia") or "")}'
            + (f'<figcaption>{in_linea(f["didascalia"])}</figcaption>' if f.get("didascalia") else "") + "</figure>"
            for f in foto)
        return f'        <div class="blk blk-fila w-{larg} fmt-{fmt} reveal" style="--cols:{n}">{figs}</div>'
    if tipo == "citazione":
        colore = scelta(b, "colore", ("verde", "pesca", "crema"), "verde")
        dim = scelta(b, "dimensione", ("normale", "grande"), "normale")
        return f'        <blockquote class="blk art-quote q-{colore} q-{dim} reveal"><p{c}>{in_linea(b.get("testo") or "")}</p></blockquote>'
    if tipo == "video" and b.get("video"):
        larg = scelta(b, "larghezza", ("normale", "larga", "piena"), "larga")
        src = b["video"].lstrip("/")             # "/assets/video/x.mp4", caricato dall'editor in sito/assets/video
        if not (SITO / src).exists():
            raise FileNotFoundError(f"Video non trovato: {b['video']}")
        poster = f' poster="{immagine(b["copertina"])["grande"]}"' if b.get("copertina") else ""
        desc = b.get("descrizione") or ""
        cap = f"<figcaption>{in_linea(desc)}</figcaption>" if desc else ""
        return (f'        <figure class="blk blk-video w-{larg} reveal"><video src="{url_quote(src)}{"" if poster else "#t=0.1"}" controls preload="metadata" '
                f'playsinline{poster} aria-label="{html.escape(desc or titolo)}"></video>{cap}</figure>')
    if tipo == "galleria":
        foto = [f for f in (b.get("immagini") or []) if f]
        if not foto:
            return ""
        cols = scelta(b, "colonne", ("2", "3", "4"), "3")
        figs = "\n".join(
            "          " + foto_cliccabile(f, f"{titolo or 'Foto'}, foto {n}", f"calc(100vw / {cols})") for n, f in enumerate(foto, 1)
        )
        return f'        <div class="blk art-figs art-figs--galleria reveal" style="--cols:{cols}">\n{figs}\n        </div>'
    if tipo == "spazio":
        alt_ = scelta(b, "altezza", ("piccolo", "medio", "grande"), "medio")
        dec = scelta(b, "decorazione", ("nessuna", "pennellata", "baruch"), "nessuna")
        dentro = {
            "nessuna": "",
            "pennellata": '<img src="assets/img/ui/pennellata-verde.webp" alt="" width="1100" height="413" loading="lazy">',
            "baruch": '<img src="assets/img/ui/baruch-lettera.webp" alt="" width="360" height="507" loading="lazy">',
        }[dec]
        return f'        <div class="blk blk-spazio s-{alt_} d-{dec}" aria-hidden="true">{dentro}</div>'
    return ""


# pagine degli articoli
for a in ART:
    s = SEZ[a["sezione"]]
    altri = [x for x in ART if x["sezione"] == a["sezione"] and x is not a][:2]
    if len(altri) < 2:
        altri += [x for x in ART if x["sezione"] != a["sezione"]][: 2 - len(altri)]
    sub = f'\n        <p class="article__sub">{a["sottotitolo"]}</p>' if a.get("sottotitolo") else ""
    page(
        url_articolo(a), "diario",
        f"{a['titolo']} · Diario di Baruch",
        a["estratto"],
        f"""    <article class="article">
      <a class="back reveal" href="{url_sezione(s['slug'])}">{sez_drawing(s, "back__art")} {s['titolo']}</a>
      <header class="article__head reveal">
        <p class="article__date"><time datetime="{a['data']}">{a['data_it']}</time></p>
        <h1 class="hand-title hand-title--big"{tinta(a.get('colore_titolo'))}>{a['titolo']}</h1>{sub}
      </header>
      <figure class="article__cover reveal">{pic(a['copertina'], a['copertina_alt'], lazy=False, sizes="(max-width: 1040px) 100vw, 1000px")}</figure>
      <div class="article__body">
{corpo_articolo(a)}
        <p class="article__sign">Caterina</p>
      </div>
    </article>
    <section class="page journal journal--more" aria-labelledby="altre">
      <h2 class="hand-title reveal" id="altre">Altre pagine del diario</h2>
      <div class="entries">
{entries(altri)}
      </div>
    </section>""",
        extra="\n  " + LIGHTBOX.format(single=""),
    )

# pagine dei lavori in corso: tutti i dettagli e le foto, come un articolo del diario
for vecchia in (SITO / "lavori-in-corso").glob("*.html"):   # un annuncio tolto o rinominato non lascia pagine orfane
    vecchia.unlink()
for a in annunci():
    if not url_lavoro(a):
        continue
    quando = f'\n        <p class="article__date">{in_linea(a["quando"])}</p>' if a.get("quando") else ""
    sub = f'\n        <p class="article__sub">{in_linea(a["testo"])}</p>' if a.get("testo") else ""
    cover = (f'\n      <figure class="article__cover reveal">{pic(a["foto"], a.get("foto_alt") or "", lazy=False, sizes="(max-width: 1040px) 100vw, 1000px")}</figure>'
             if a.get("foto") else "")
    video = blocco({"tipo": "video", "video": a.get("video"), "descrizione": a.get("video_descrizione"), "larghezza": "larga",
                    "copertina": a.get("foto") if a.get("video_in_home") else ""}, a["titolo"])
    if a.get("video") and a.get("video_in_home"):   # il video è il protagonista anche qui: in alto al posto della foto, che gli fa da anteprima
        cover, video = "\n" + video, ""
    foto = [f for f in (a.get("immagini") or []) if f]
    galleria = blocco({"tipo": "galleria", "immagini": foto, "colonne": "2" if len(foto) < 3 else "3"}, a["titolo"])
    iscrizione = f'\n        <p class="lavoro__link">{link_iscrizione(a)}</p>' if a.get("link") else ""
    page(
        url_lavoro(a), "lavori",
        f"{html.escape(a['titolo'])} · Lavori in corso di Baruch",
        html.escape(a.get("testo") or a["titolo"]),
        f"""    <article class="article">
      <a class="back reveal" href="index.html#lavori-in-corso"><img class="back__art" src="assets/img/ui/portapenne.webp" alt="" width="360" height="560"> Lavori in corso</a>
      <header class="article__head reveal">{quando}
        <h1 class="hand-title hand-title--big">{in_linea(a["titolo"])}</h1>{sub}
      </header>{cover}
      <div class="article__body">
        <div class="blk blk-testo">
{testo(a.get("dettagli"))}
        </div>{iscrizione}
{video}
{galleria}
        <p class="article__sign">Caterina</p>
      </div>
    </article>""",
        extra="\n  " + LIGHTBOX.format(single=""),
    )

# ---------------- COLLABORAZIONI ----------------
# per le aziende: la pagina con le copertine delle collezioni, e una pagina per ogni collezione;
# tutto dall'editor (contenuti/collaborazioni.json)
CD = collaborazioni()


def e(t):
    return html.escape(t or "")


def scheda(voci, cls="hp-scheda"):
    """Le voci della scheda su una pennellata crema; il **grassetto** diventa evidenziato in giallo."""
    righe = "".join(f"<div><dt>{e(v.get('voce'))}</dt><dd>{in_linea(v.get('valore') or '').replace('<strong>', '<mark>').replace('</strong>', '</mark>')}</dd></div>"
                    for v in voci or [] if v.get("voce") or v.get("valore"))
    return f'<dl class="{cls} reveal">{righe}</dl>' if righe else ""


def foto_hp(v, didascalia="", cls="hp-foto reveal", sizes="(max-width: 900px) 50vw, 420px"):
    return f'<figure class="{cls}">{pic(v["immagine"], v.get("descrizione") or v.get("titolo") or "", sizes=sizes)}<figcaption>{didascalia}</figcaption></figure>'


def url_collezione(c):
    return f"collaborazioni/{nome_sito(c['titolo'])}.html"


def collab_main():
    ap = CD.get("apertura") or {}
    apertura_foto = (f"""
        <figure class="hp-foto hp-foto--destra reveal">{pic(ap['foto'], ap.get('foto_alt') or '', lazy=False, sizes="(max-width: 900px) 100vw, 560px")}
          <figcaption>{e(ap.get('didascalia'))}</figcaption>
        </figure>""" if ap.get("foto") else "")
    clienti = "".join(f"<li>{e(c.get('nome'))}</li>" for c in CD.get("clienti") or [] if c.get("nome"))
    clienti = f"""
      <section class="hp-clienti reveal">
        <p>{e(CD.get('clienti_titolo'))}</p>
        <ul>{clienti}</ul>
      </section>""" if clienti else ""
    colori = ("verde", "pesca", "crema")
    servizi = "".join(f"""
          <article class="hp-servizio reveal" style="--d:{.05 + i * .1:.2f}s">
            <h3 class="hp-servizio__titolo hp-servizio__titolo--{colori[i % 3]}"><span>{i + 1}</span> {e(v.get('titolo'))}</h3>
            <p>{in_linea(v.get('testo') or '')}</p>
            <ul>{''.join(f'<li>{in_linea(r.strip())}</li>' for r in (v.get('punti') or '').splitlines() if r.strip())}</ul>
          </article>""" for i, v in enumerate(CD.get("servizi") or []))
    servizi = f"""
      <section class="hp-sezione" id="servizi">
        <h2 class="hp-titolo reveal">{e(CD.get('servizi_titolo'))}</h2>
        <p class="hp-intro reveal">{in_linea(CD.get('servizi_intro') or '')}</p>
        <div class="hp-servizi">{servizi}
        </div>
      </section>""" if servizi else ""
    copertine = "".join(f"""
          <article class="lavoro hp-copertina reveal" style="--d:{.05 + i * .1:.2f}s">
            <a class="lavoro__foto" href="{url_collezione(c)}" tabindex="-1" aria-hidden="true">{pic(c['copertina'], c.get('copertina_alt') or '', sizes="(max-width: 760px) 100vw, 400px") if c.get('copertina') else ''}</a>
            <div class="lavoro__testo">
              <p class="lavoro__quando">Collezione {i + 1}{' · ' + e(c['etichetta']) if c.get('etichetta') else ''}</p>
              <h3 class="lavoro__titolo"><a href="{url_collezione(c)}">{e(c['titolo'])}</a></h3>
              <p class="lavoro__breve">{in_linea(c.get('breve') or '')}</p>
              <p class="lavoro__link"><a class="entry__more" href="{url_collezione(c)}">Apri la collezione <i class="ph-bold ph-arrow-right" aria-hidden="true"></i></a></p>
            </div>
          </article>""" for i, c in enumerate(CD["collezioni"]))
    collezioni = f"""
      <section class="hp-sezione" id="collezioni">
        <h2 class="hp-titolo reveal">{e(CD.get('collezioni_titolo'))}</h2>
        <p class="hp-intro reveal">{in_linea(CD.get('collezioni_intro') or '')}</p>
        <div class="hp-copertine">{copertine}
        </div>
      </section>""" if copertine else ""
    passi = "".join(f"""
          <li class="reveal" style="--d:{.05 + i * .1:.2f}s"><span>{i + 1}</span><strong>{e(v.get('titolo'))}</strong>{in_linea(v.get('testo') or '').replace('<strong>', '<mark>').replace('</strong>', '</mark>')}</li>"""
                    for i, v in enumerate(CD.get("passi") or []))
    metodo = f"""
      <section class="hp-sezione hp-metodo">
        <h2 class="hp-titolo reveal">{e(CD.get('metodo_titolo'))}</h2>
        <ol class="hp-passi">{passi}
        </ol>
        {scheda(CD.get('scheda_tecnica'), 'hp-scheda hp-scheda--larga')}
      </section>""" if passi or CD.get("scheda_tecnica") else ""
    lavori = "".join(
        "\n          " + foto_hp(v, e(v.get("titolo")) + (f"<small>{e(v['committente'])}</small>" if v.get("committente") else ""),
                                 sizes="(max-width: 900px) 50vw, 300px")
        for v in CD["immagini"])
    lavori = f"""
      <section class="hp-sezione">
        <h2 class="hp-titolo reveal">{e(CD.get('lavori_titolo'))}</h2>
        <p class="hp-intro reveal">{in_linea(CD.get('lavori_intro') or '')}</p>
        <div class="hp-lavori">{lavori}
        </div>
      </section>""" if lavori else ""
    mail = f'\n        <p class="hp-mail">{e(CD["fine_email"])}</p>' if CD.get("fine_email") else ""
    return f"""    <div class="page hp">
      <h1 class="page-title page-title--wide reveal"><img src="assets/img/ui/titolo-collaborazioni-2.webp" alt="Collaborazioni" width="680" height="231"></h1>

      <section class="hp-apertura">
        <div class="hp-apertura__testo reveal">
          <p class="hp-occhiello">{e(ap.get('occhiello'))}</p>
          <h2 class="hp-titolo-grande">{e(ap.get('titolo'))} <span>{e(ap.get('titolo_colore'))}</span></h2>
          <p class="hp-lead">{in_linea(ap.get('testo') or '')}</p>
          <p class="hp-azioni"><a class="cta" href="{CONTATTI}">{e(ap.get('pulsante') or 'Scrivimi')}</a>{' <a class="hp-link" href="#collezioni">Guarda le collezioni →</a>' if CD['collezioni'] else ''}</p>
        </div>{apertura_foto}
      </section>
{clienti}{servizi}{collezioni}{metodo}{lavori}

      <section class="hp-sezione hp-fine reveal">
        <h2 class="hp-titolo-grande">{e(CD.get('fine_titolo'))} <span>{e(CD.get('fine_colore'))}</span></h2>
        <p class="hp-lead">{in_linea(CD.get('fine_testo') or '')}</p>
        <p class="hp-azioni"><a class="cta" href="{CONTATTI}">{e(CD.get('fine_pulsante') or 'Scrivimi')}</a></p>{mail}
      </section>
    </div>"""


def collezione_main(i, c):
    titolo_cls = ("verde", "pesca")[i % 2]
    album_cls = ("hp-a1", "hp-a2", "hp-a3", "hp-a4")
    album = "".join("\n          " + foto_hp(v, e(v.get("titolo")), f"hp-foto {album_cls[j] if j < 4 else ''} reveal".replace("  ", " "))
                    for j, v in enumerate(c["prodotti"]))
    album = f'\n        <div class="hp-album">{album}\n        </div>' if album else ""

    def elenco(voci, cls, sizes):
        return "".join(f"\n            <li>{pic(v['immagine'], v.get('nome') or '', sizes=sizes)}<span>{e(v.get('nome'))}</span></li>" for v in voci)
    sotto = lambda t, n: f'{e(t)}{f" <small>{e(n)}</small>" if n else ""}'
    personaggi = (f"""
        <div class="hp-quadretti reveal">
          <h3 class="hp-sottotitolo">{sotto(c.get('personaggi_titolo') or 'I personaggi', c.get('personaggi_nota'))}</h3>
          <ul class="hp-personaggi">{elenco(c['personaggi'], 'hp-personaggi', '(max-width: 900px) 25vw, 140px')}
          </ul>
        </div>""" if c["personaggi"] else "")
    pattern = (f"""
        <h3 class="hp-sottotitolo reveal">{sotto(c.get('pattern_titolo') or 'I pattern', c.get('pattern_nota'))}</h3>
        <ul class="hp-pattern reveal">{elenco(c['pattern'], 'hp-pattern', '(max-width: 900px) 33vw, 220px')}
        </ul>""" if c["pattern"] else "")
    altre = [x for x in CD["collezioni"] if x is not c]
    altra = altre[i % len(altre)] if altre else None
    link_altra = f' <a class="hp-link" href="{url_collezione(altra)}">Guarda anche {e(altra["titolo"])} →</a>' if altra else ""
    return f"""    <div class="page hp">
      <a class="back reveal" href="{COLLAB}#collezioni"><img class="back__art" src="assets/img/ui/portapenne.webp" alt="" width="360" height="560"> Tutte le collezioni</a>

      <section class="hp-sezione hp-sezione--prima">
        <div class="hp-collezione__testa">
          <div class="reveal">
            <p class="hp-occhiello">Collezione {i + 1}{' · ' + e(c['etichetta']) if c.get('etichetta') else ''}</p>
            <h1 class="hp-titolo hp-titolo--{titolo_cls}">{e(c['titolo'])}</h1>
            <p class="hp-lead">{in_linea(c.get('presentazione') or c.get('breve') or '')}</p>
          </div>
          {scheda(c.get('scheda'))}
        </div>{album}{personaggi}{pattern}
      </section>

      <section class="hp-sezione hp-fine reveal">
        <h2 class="hp-titolo-grande">Ti piace <span>{e(c['titolo'])}</span>?</h2>
        <p class="hp-lead">Scrivimi per ricevere i file di prova, le condizioni di licenza o una variante pensata per il vostro catalogo.</p>
        <p class="hp-azioni"><a class="cta" href="{CONTATTI}">Richiedi questa collezione</a>{link_altra}</p>
      </section>
    </div>"""


page(
    COLLAB, "collaborazioni",
    "Collaborazioni per aziende · illustrazioni e pattern per cartoleria e infanzia · Baruch",
    "Caterina Santambrogio, illustratrice: illustrazioni, personaggi e pattern in licenza per cartoleria, prodotti per l’infanzia, poster, tessili e packaging. Collezioni su misura per aziende ed editori.",
    collab_main(),
)
for vecchia in (SITO / "collaborazioni").glob("*.html"):   # una collezione tolta o rinominata non lascia pagine orfane
    if vecchia.name != "index.html":
        vecchia.unlink()
for i, c in enumerate(CD["collezioni"]):
    page(url_collezione(c), "collaborazioni", f"{html.escape(c['titolo'])} · Collaborazioni per le aziende · Baruch",
         html.escape(c.get("breve") or c.get("presentazione") or c["titolo"]), collezione_main(i, c))

# ---------------- SHOP ----------------
OGGETTI_SHOP = [
    ("o-sedia", "19-sedia", "Una sedia di legno decorata con case e alberi"),
    ("o-ciondoli", "15-ciondoli", "Ciondoli in ceramica dipinti con volti e foglie blu"),
    ("o-teiera", "img-6431", "Una teiera in ceramica con un uccellino sul coperchio"),
    ("o-fragole", "img-6334", "Quattro fragole dipinte, due con un volto"),
]
oggetti_shop = "\n".join(
    f'          <figure class="{cls} reveal" style="--d:{(n + 1) * .08:.2f}s"><img src="{i["piccola"]}" alt="{alt}" width="{i["w"]}" height="{i["h"]}" loading="lazy"></figure>'
    for n, (cls, nome, alt) in enumerate(OGGETTI_SHOP)
    for i in [immagine(f"/contenuti/media/{nome}.webp")]
)
page(
    SHOP, "shop",
    "Shop · Baruch illustrare mondi",
    "Stampe, pattern e oggetti dipinti a mano da Baruch. Lo shop è in preparazione.",
    f"""    <div class="page">
      <section class="shop">
        <div class="shop__text reveal">
          <h1 class="page-title"><img src="assets/img/ui/titolo-shop.webp" alt="Shop" width="349" height="171"></h1>
          <p class="lead-hand">Lo shop di Baruch sta prendendo forma.</p>
          <p>Presto qui troverai stampe, pattern esclusivi e oggetti di uso quotidiano decorati a mano. Se desideri un’illustrazione o un oggetto su misura, scrivimi: ne parliamo insieme.</p>
          <a class="cta" href="{CONTATTI}">Scrivimi un messaggio</a>
        </div>
        <div class="shop__objects">
{oggetti_shop}
        </div>
      </section>
    </div>""",
)

# ---------------- PRIVACY E COOKIE ----------------
# Bozza da far verificare a chi segue Caterina per la parte legale.
AGGIORNATA = "6 ottobre 2026"
page(
    PRIVACY, "privacy",
    "Privacy e cookie · Baruch illustrare mondi",
    "Informativa sul trattamento dei dati personali e sui cookie del sito Baruch di Caterina Santambrogio.",
    f"""    <div class="page">
      <article class="legal">
        <h1 class="hand-title hand-title--big">Privacy e cookie</h1>
        <p class="legal__intro">In questa pagina trovi come vengono trattati i tuoi dati quando visiti il sito o mi scrivi, secondo il Regolamento europeo 2016/679 (GDPR) e la normativa italiana. In breve: il sito non usa cookie che ti seguono, non fa statistiche sulle visite e i tuoi dati servono solo a risponderti.</p>

        <h2>Chi tratta i tuoi dati</h2>
        <p>Titolare del trattamento è <strong>Caterina Santambrogio</strong>, Pordenone, partita IVA 01980800930.<br>
        Per qualsiasi domanda sui tuoi dati: <a href="mailto:illustraremondi@gmail.com">illustraremondi@gmail.com</a>, PEC <a href="mailto:caterinasa@pec.it">caterinasa@pec.it</a>.</p>

        <h2>Quali dati</h2>
        <h3>Quando visiti il sito</h3>
        <p>Il server che ospita il sito registra automaticamente alcuni dati tecnici di ogni visita, come l’indirizzo IP, la data e l’ora, la pagina richiesta e il tipo di browser. Servono solo a far funzionare il sito e a proteggerlo da abusi; non vengono usati per identificarti.</p>
        <h3>Quando mi scrivi</h3>
        <p>Se usi il modulo della pagina <a href="{CONTATTI}">Contatti</a> o mi scrivi via email, ricevo il tuo nome, il tuo indirizzo email e quello che scrivi nel messaggio.</p>

        <h2>Perché e su quale base</h2>
        <ul>
          <li><strong>Risponderti</strong> e, se lo chiedi, preparare un preventivo o una collaborazione: è necessario per dar seguito alla tua richiesta (art. 6.1.b GDPR).</li>
          <li><strong>Far funzionare il sito e tenerlo sicuro</strong>: è un legittimo interesse (art. 6.1.f GDPR).</li>
        </ul>
        <p>Non uso i tuoi dati per pubblicità, newsletter o profilazione, e non li vendo né li cedo a nessuno.</p>

        <h2>È obbligatorio darli?</h2>
        <p>No. Ma senza nome e indirizzo email non posso risponderti.</p>

        <h2>Per quanto tempo</h2>
        <p>Conservo i messaggi per il tempo necessario a rispondere e, se nasce una collaborazione, per la sua durata e per gli obblighi fiscali e di legge che ne derivano. I dati tecnici delle visite sono conservati dal fornitore dell’hosting per un periodo limitato, per motivi di sicurezza.</p>

        <h2>Chi altro li vede</h2>
        <p>Solo i fornitori dei servizi che il sito usa, che li trattano per mio conto:</p>
        <ul>
          <li><strong>Keliweb</strong>, che ospita il sito e invia i messaggi del modulo contatti;</li>
          <li><strong>Google</strong> (Gmail), che gestisce la casella email in cui arrivano i messaggi. Google può trattare dati anche negli Stati Uniti, sulla base dell’EU-U.S. Data Privacy Framework e delle clausole contrattuali standard approvate dalla Commissione europea.</li>
        </ul>
        <p>I caratteri e le icone del sito sono ospitati sul sito stesso: visitandolo non comunichi dati a servizi esterni come Google Fonts.</p>

        <h2>Cookie</h2>
        <p>Il sito <strong>non usa cookie</strong>: né di profilazione, né di statistica, né di terze parti. Per questo non ti viene chiesto alcun consenso all’ingresso.</p>
        <p>Se in futuro venissero aggiunti strumenti che usano cookie (per esempio statistiche sulle visite o video incorporati), questa pagina verrà aggiornata e, quando serve, ti verrà chiesto il consenso prima di attivarli.</p>
        <p>L’area riservata all’aggiornamento del sito (<code>/admin</code>), usata solo da chi gestisce il sito, salva nel browser i dati necessari ad accedere.</p>

        <h2>I tuoi diritti</h2>
        <p>In qualsiasi momento puoi chiedere di accedere ai tuoi dati, correggerli, cancellarli, limitarne l’uso, opporti al trattamento o riceverli in un formato leggibile (articoli 15–22 del GDPR). Basta scrivere a <a href="mailto:illustraremondi@gmail.com">illustraremondi@gmail.com</a>.</p>
        <p>Se ritieni che i tuoi dati siano trattati in modo non corretto, puoi presentare reclamo al <a href="https://www.garanteprivacy.it" target="_blank" rel="noopener">Garante per la protezione dei dati personali</a>.</p>

        <p class="legal__data">Ultimo aggiornamento: {AGGIORNATA}</p>
      </article>
    </div>""",
)

# ---------------- CONTATTI ----------------
page(
    CONTATTI, "contatti",
    "Contatti · Baruch illustrare mondi",
    "Scrivi a Caterina Santambrogio per illustrazioni, laboratori creativi e collaborazioni.",
    """    <div class="page">
      <h1 class="page-title reveal"><img src="assets/img/ui/titolo-contatti.webp" alt="Contatti" width="570" height="214"></h1>
      <section class="contact">
        <form class="form reveal" id="contact-form" action="contatti/invia.php" method="post" novalidate>
          <p class="lead-hand">Per illustrazioni, laboratori o una semplice domanda.</p>
          <div class="field">
            <label for="nome">Nome</label>
            <input id="nome" name="nome" type="text" autocomplete="name" required aria-describedby="nome-error">
            <p class="error" id="nome-error" aria-live="polite"></p>
          </div>
          <div class="field">
            <label for="email">Email</label>
            <input id="email" name="email" type="email" autocomplete="email" required aria-describedby="email-help email-error">
            <p class="help" id="email-help">Serve solo per risponderti.</p>
            <p class="error" id="email-error" aria-live="polite"></p>
          </div>
          <div class="field">
            <label for="messaggio">Messaggio</label>
            <textarea id="messaggio" name="messaggio" required aria-describedby="messaggio-error"></textarea>
            <p class="error" id="messaggio-error" aria-live="polite"></p>
          </div>
          <p class="form__trap" aria-hidden="true"><label>Lascia vuoto <input name="sito" tabindex="-1" autocomplete="off"></label></p>
          <button class="cta" type="submit">Invia il messaggio</button>
          <p class="form__note">Il messaggio arriva direttamente a Caterina. Leggi come vengono trattati i tuoi dati nell’<a href="privacy/index.html">informativa sulla privacy</a>.</p>
          <p class="form__status" role="status"></p>
        </form>
        <div class="contact__info reveal" style="--d:.12s">
          <address>
            Caterina Santambrogio<br>
            Pordenone<br>
            P.I. 01980800930<br>
            <a href="mailto:illustraremondi@gmail.com">illustraremondi@gmail.com</a><br>
            PEC <a href="mailto:caterinasa@pec.it">caterinasa@pec.it</a>
          </address>
          """ + SOCIAL + """
          <img class="contact__baruch" src="assets/img/ui/baruch-lettera.webp" alt="Baruch con una lettera in mano" width="360" height="507" loading="lazy">
        </div>
      </section>
    </div>""",
    footer_scrivimi=False,
)


# ---------------- VECCHI INDIRIZZI DI ILLUSTRAREMONDI.IT ----------------
# Quando il dominio punterà a questo sito, i vecchi link (Google, social, segnalibri)
# arrivano alla pagina nuova con un reindirizzamento permanente (301).
# /chi-e-baruch/, /diario/ e /contatti/ esistono già con lo stesso indirizzo.
# Il file .htaccess funziona su Keliweb (Apache); l'anteprima su GitHub Pages lo ignora.
ART_BY = {a["slug"]: a for a in ART}
OPERA_BY = {o["slug"]: o for o in OPERE}
REDIRECT = {
    "mondi-illustrati": url_sezione(MONDI_SLUG),
    "privacy-cookie-policy": PRIVACY,
    "le-avventure-di-baruch": url_sezione("le-avventure-di-baruch"),
    "come-fiori-selvatici": url_sezione("come-fiori-selvatici"),
    "costruire-con-baruch": url_sezione("costruire-con-baruch"),
    "le-cose-magiche-di-baruch": url_sezione("le-cose-magiche-di-baruch"),
    "solidi": url_articolo(ART_BY["solidi-e-chiaroscuro"]),
    "vegetazione-selvaggia": url_articolo(ART_BY["vegetazione-selvaggia"]),
    "prugno-selvatico": url_articolo(ART_BY["prugno-selvatico"]),
    "il-respiro-del-tagliamento": url_articolo(ART_BY["il-respiro-del-tagliamento"]),
    "disegno-naturalistico-dellalbero-di-giuda": url_articolo(ART_BY["albero-di-giuda"]),
    "rosso-papavero": url_articolo(ART_BY["rosso-papavero"]),
    "caraffa": url_articolo(ART_BY["caraffa"]),
    "dal-segno-al-movimento": url_articolo(ART_BY["dal-segno-al-movimento"]),
    "gita-ai-magredi-dove-la-natura-diventa-seta": url_articolo(ART_BY["gita-ai-magredi"]),
    "portfolio/calendario-illustrato-prove-di-volo": url_opera(OPERA_BY["prove-di-volo"]),
    "portfolio/calendario-illustrato-che-effetto-ti-fa": url_opera(OPERA_BY["che-effetto-ti-fa"]),
    "portfolio/teatro-e-bosco-sotto-gli-alberi": url_opera(OPERA_BY["teatro-sotto-gli-alberi"]),
    "portfolio/yan-e-orso": url_opera(OPERA_BY["yan-e-l-orso"]),
    "portfolio/calendario-vuoi-guarire": url_opera(OPERA_BY["vuoi-guarire"]),
}
righe = "\n".join(f"RedirectMatch 301 ^/{old}/?$ /{new}" for old, new in REDIRECT.items())
(SITO / ".htaccess").write_text(f"""# Generato da sorgenti/build.py: non modificare a mano.
DirectoryIndex index.html
Options -Indexes
ErrorDocument 404 /404.html

# Vecchi indirizzi di illustraremondi.it
{righe}
""", encoding="utf-8", newline="\n")
print("reindirizzamenti in .htaccess:", len(REDIRECT))


# ---------------- PAGINA NON TROVATA, SITEMAP, ROBOTS ----------------
# 404.html si apre a qualsiasi indirizzo sbagliato, anche in sottocartelle: i percorsi partono dalla radice ("/assets/...").
# Vale per illustraremondi.it; nell'anteprima su GitHub Pages (sotto /baruch/) la 404 resta senza stile.
page(
    "404.html", "404",
    "Pagina non trovata · Baruch illustrare mondi",
    "Questa pagina non esiste o è stata spostata.",
    f"""    <div class="page page--404">
      <h1 class="hand-title hand-title--big">Questa pagina non c’è</h1>
      <p>Forse è stata spostata, o l’indirizzo ha un errore di battitura.</p>
      <p><a class="cta" href="{HOME}">Torna alla home</a> <a class="cta" href="{DIARIO}">Sfoglia il diario</a></p>
    </div>""",
)
f404 = SITO / "404.html"
h404 = re.sub(r'((?:href|src|action)=")(?![a-z][a-z0-9+.-]*:|#|/)', r"\1/", f404.read_text(encoding="utf-8"))
h404 = re.sub(r'((?:srcset|imagesrcset)="|, )(?=assets/)', r"\1/", h404)
f404.write_text(h404, encoding="utf-8", newline="\n")

DOMINIO = "https://illustraremondi.it/"
pagine = sorted(
    str(f.relative_to(SITO)).replace("\\", "/") for f in SITO.rglob("*.html")
    if not str(f.relative_to(SITO)).startswith(("admin", "404", "shop"))
)
def indirizzo(rel):
    return DOMINIO + ("" if rel == "index.html" else rel.removesuffix("index.html"))
(SITO / "sitemap.xml").write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"  <url><loc>{indirizzo(r)}</loc></url>\n" for r in pagine)
    + "</urlset>\n", encoding="utf-8", newline="\n")
(SITO / "robots.txt").write_text(f"User-agent: *\nDisallow: /admin/\nSitemap: {DOMINIO}sitemap.xml\n", encoding="utf-8", newline="\n")
print("sitemap.xml:", len(pagine), "pagine")
