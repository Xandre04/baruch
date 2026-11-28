"""Legge i contenuti scritti con l'editor (cartella contenuti/) e prepara le immagini.

- contenuti/articoli/*.json  articoli del Diario (il nome del file è l'indirizzo della pagina)
- contenuti/opere/*.json     progetti su commissione della sezione "Mondi illustrati"
- contenuti/media/           foto caricate: qui vengono convertite nelle due misure del sito
"""
import hashlib
import html
import json
import re
import unicodedata
from pathlib import Path

from PIL import Image

RADICE = Path(__file__).parent.parent
CONTENUTI = RADICE / "contenuti"
MEDIA = CONTENUTI / "media"
SITO = RADICE / "sito"
USCITA = SITO / "assets/img/contenuti"   # foto pronte per il sito
MISURE = (720, 1400)

MESI = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio",
        "agosto", "settembre", "ottobre", "novembre", "dicembre"]


# ---------------- immagini ----------------
def nome_sito(stem):
    """Nome della foto per il sito, senza spazi né accenti: 'Opera senza titolo 1' -> 'opera-senza-titolo-1'.
    Uno spazio spezzerebbe l'elenco delle versioni (srcset) e la foto non si caricherebbe."""
    ascii_ = unicodedata.normalize("NFKD", stem).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", ascii_.lower()).strip("-") or "foto"



_impronte = {}   # nome della foto -> impronta del suo contenuto
_misure = {}


def prepara_immagini():
    """Converte ogni foto di contenuti/media in WebP 720 e 1400 px e rimuove le versioni non più usate.

    Il nome delle versioni contiene un'impronta della foto: se la foto non cambia il file non si rifà
    (niente modifiche inutili nel repository), se cambia il nome cambia e i browser la riscaricano.
    """
    USCITA.mkdir(parents=True, exist_ok=True)
    attese = {}   # nome della versione -> foto originale
    for src in sorted(MEDIA.iterdir()):
        if src.suffix.lower() not in (".jpg", ".jpeg", ".png", ".webp", ".gif", ".tif", ".tiff"):
            continue
        impronta = hashlib.md5(src.read_bytes()).hexdigest()[:8]
        _impronte[src.stem] = impronta
        for w in MISURE:
            attese[f"{nome_sito(src.stem)}-{impronta}-{w}.webp"] = (src, w)
    # prima si tolgono le versioni non più usate, confrontando i nomi esatti:
    # su Windows "6-GIUGNO.webp" e "6-giugno.webp" sarebbero lo stesso file
    for out in USCITA.glob("*.webp"):
        if out.name not in attese:
            out.unlink()
    presenti = {p.name for p in USCITA.iterdir()}
    for nome, (src, w) in attese.items():
        if nome in presenti:
            continue
        with Image.open(src) as im:
            im = im.convert("RGBA" if "A" in im.getbands() else "RGB")
            if im.width > w:
                im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
            im.save(USCITA / nome, "WEBP", quality=82, method=6)
        print("immagine", nome)


def immagine(percorso):
    """Da '/contenuti/media/foto.jpg' alle informazioni per <img>: file nel sito e misure della versione piccola."""
    stem = Path(percorso).stem
    if stem not in _impronte:
        raise FileNotFoundError(f"Foto non trovata in contenuti/media: {percorso}")
    base = f"assets/img/contenuti/{nome_sito(stem)}-{_impronte[stem]}"
    if stem not in _misure:
        with Image.open(SITO / f"{base}-720.webp") as im:
            # scontornata: ha davvero dei pixel trasparenti (es. un oggetto su sfondo vuoto)
            trasparente = "A" in im.getbands() and im.getchannel("A").getextrema()[0] < 250
            _misure[stem] = (*im.size, trasparente)
    w, h, trasparente = _misure[stem]
    return {"piccola": f"{base}-720.webp", "grande": f"{base}-1400.webp", "w": w, "h": h, "trasparente": trasparente}


def pdf(percorso):
    """'/assets/pdf/x.pdf' -> (percorso nel sito, peso leggibile)."""
    rel = percorso.lstrip("/")
    mb = (SITO / rel).stat().st_size / 1_048_576
    return rel, f"PDF, {mb:.0f} MB" if mb >= 1 else "PDF"


# ---------------- testo Markdown ----------------
IMG_MD = re.compile(r'!\[([^\]]*)\]\(\s*<?([^)\s>]+)>?(?:\s+"[^"]*")?\s*\)')


def in_linea(t):
    """Grassetto, corsivo e link; tutto il resto è testo semplice."""
    t = html.escape(t, quote=False)
    link = []   # gli indirizzi dei link restano intatti: niente corsivo dentro un URL

    def tieni(m):
        link.append(m[2])
        return f"[{m[1]}]\x00{len(link) - 1}\x00"

    t = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", tieni, t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", t)
    t = re.sub(r"(?<![\w_])_(?!\s)(.+?)(?<!\s)_(?![\w_])", r"<em>\1</em>", t)

    def rimetti(m):
        url = link[int(m[2])]
        extra = ' target="_blank" rel="noopener"' if url.startswith("http") else ""
        return f'<a href="{url}"{extra}>{m[1]}</a>'

    t = re.sub(r"\[([^\]]+)\]\x00(\d+)\x00", rimetti, t)
    t = re.sub(r"\\([\\`*_{}\[\]()#+\-.!>~|])", r"\1", t)
    t = re.sub(r"(?: {2,}|\\)\n", "<br>", t)
    return t.replace("\n", " ")


def blocchi(md):
    """Markdown dell'editor -> lista di blocchi: ('p'|'h'|'q'|'ul'|'ol', html) oppure ('img', percorso, alt)."""
    out = []
    for blocco in re.split(r"\n\s*\n", (md or "").strip()):
        b = blocco.strip()
        if not b:
            continue
        righe = b.splitlines()
        if all(r.lstrip().startswith(">") for r in righe):
            out.append(("q", in_linea("\n".join(re.sub(r"^\s*>\s?", "", r) for r in righe))))
        elif b.startswith("#"):
            out.append(("h", in_linea(b.lstrip("#").strip())))
        elif all(re.match(r"\s*[-*+]\s", r) for r in righe):
            out.append(("ul", "".join(f"<li>{in_linea(re.sub(r'^\s*[-*+]\s+', '', r))}</li>" for r in righe)))
        elif all(re.match(r"\s*\d+[.)]\s", r) for r in righe):
            out.append(("ol", "".join(f"<li>{in_linea(re.sub(r'^\s*\d+[.)]\s+', '', r))}</li>" for r in righe)))
        else:
            immagini = IMG_MD.findall(b)
            testo = IMG_MD.sub("", b).strip()
            if testo:
                out.append(("p", in_linea(testo)))
            out += [("img", src, alt) for alt, src in immagini]
    return out


# ---------------- lettura dei contenuti ----------------
# campi di testo semplice che finiscono nelle pagine: si proteggono i caratteri speciali (& < > ")
TESTO_SEMPLICE = ("titolo", "titolo_breve", "sottotitolo", "estratto", "categoria", "committente", "tecnica", "pdf_etichetta")


def _leggi(cartella):
    voci = []
    for f in sorted((CONTENUTI / cartella).glob("*.json")):
        dati = json.loads(f.read_text(encoding="utf-8"))
        if dati.get("pubblicato", True):
            dati["slug"] = f.stem
            for k in TESTO_SEMPLICE:
                if isinstance(dati.get(k), str):
                    dati[k] = html.escape(dati[k])
            voci.append(dati)
    return voci


def articoli():
    voci = _leggi("articoli")
    for a in voci:
        a["data"] = str(a["data"])[:10]
        anno, mese, giorno = a["data"].split("-")
        a["data_it"] = f"{int(giorno)} {MESI[int(mese) - 1]} {anno}"
    return sorted(voci, key=lambda a: a["data"], reverse=True)


def opere():
    return sorted(_leggi("opere"), key=lambda o: (o.get("ordine") or 999, o["titolo"]))


def collaborazioni():
    """La pagina Collaborazioni per le aziende, com'è nell'editor; le voci senza immagine o senza titolo si saltano."""
    dati = json.loads((CONTENUTI / "collaborazioni.json").read_text(encoding="utf-8"))
    dati["collezioni"] = [c for c in dati.get("collezioni") or [] if c.get("titolo")]
    for c in dati["collezioni"]:
        for k in ("prodotti", "personaggi", "pattern"):
            c[k] = [v for v in c.get(k) or [] if v.get("immagine")]
    dati["immagini"] = [v for v in dati.get("immagini") or [] if v.get("immagine") and v.get("in_pagina", True)]
    return dati


def home():
    """La frase e i tre bottoni della home (Illustro, Insegno, Creo oggetti); i bottoni senza titolo si saltano."""
    file = CONTENUTI / "home.json"
    dati = json.loads(file.read_text(encoding="utf-8")) if file.exists() else {}
    dati["bottoni"] = [b for b in dati.get("bottoni") or [] if b.get("titolo")]
    for b in dati["bottoni"]:
        b["foto"] = [f for f in b.get("foto") or [] if f.get("immagine")]
        b["pulsanti"] = [p for p in b.get("pulsanti") or [] if p.get("testo")]
    return dati


def annunci():
    """Gli annunci della fascia "Adesso" in home, nell'ordine scelto nell'editor."""
    file = CONTENUTI / "adesso.json"
    dati = json.loads(file.read_text(encoding="utf-8")) if file.exists() else {}
    return [a for a in dati.get("annunci") or [] if a.get("titolo")]


def link_sicuro(v):
    """Solo indirizzi web o email; 'www.x.it' diventa 'https://www.x.it'. Altro testo non diventa un link."""
    v = (v or "").strip()
    if v.startswith("www."):
        v = "https://" + v
    return html.escape(v) if re.match(r"(https?://|mailto:)\S+$", v) else ""


# ---------------- foto caricate in blocco ----------------
def _scrivi(file, dati):
    file.write_text(json.dumps(dati, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def accogli_caricamenti():
    """Le foto caricate con "Carica più immagini insieme" entrano nel loro elenco, dove si possono
    titolare, riordinare o togliere; il campo di caricamento torna vuoto. Restituisce i file modificati."""
    modificati = []
    file = CONTENUTI / "collaborazioni.json"
    dati = json.loads(file.read_text(encoding="utf-8"))
    nuove = dati.get("carica") or []
    if nuove:
        presenti = {v.get("immagine") for v in dati.get("immagini") or []}
        voci = [{"immagine": p, "titolo": "", "committente": "", "nota": "", "descrizione": "", "in_pagina": True}
                for p in nuove if p not in presenti]
        dati["immagini"] = voci + (dati.get("immagini") or [])   # le nuove in cima ai lavori
        dati["carica"] = []
        _scrivi(file, dati)
        modificati.append(file)
    for file in sorted((CONTENUTI / "opere").glob("*.json")):
        dati = json.loads(file.read_text(encoding="utf-8"))
        nuove = dati.get("carica_tavole") or []
        if nuove:
            presenti = {t.get("immagine") for t in dati.get("tavole") or []}
            dati["tavole"] = (dati.get("tavole") or []) + [{"immagine": p, "alt": ""} for p in nuove if p not in presenti]
            dati["carica_tavole"] = []
            _scrivi(file, dati)
            modificati.append(file)
    return modificati


if __name__ == "__main__":
    # controllo: python sorgenti/contenuti.py
    assert nome_sito("Opera_senza_titolo 1") == "opera-senza-titolo-1"
    assert link_sicuro("www.baruch.it") == "https://www.baruch.it"
    assert link_sicuro("https://a.it/b?c=1&d=2") == "https://a.it/b?c=1&amp;d=2"
    assert link_sicuro("javascript:alert(1)") == "" and link_sicuro("scrivimi") == "" and link_sicuro("") == ""
    assert nome_sito("Copertina IL MANTELLO DELLA FIDUCIA") == "copertina-il-mantello-della-fiducia"
    assert nome_sito("Perché è così") == "perche-e-cosi"
    print("ok")
