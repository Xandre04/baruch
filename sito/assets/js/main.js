/* Baruch · comportamenti del sito */

/* Il modulo contatti invia i messaggi tramite sito/contatti/invia.php (stesso indirizzo lì).
   Questa email serve solo di riserva, se l'invio non riesce.
   I link dei social sono in sorgenti/build.py (SOCIAL_LINK). */
const CONFIG = {
  email: "illustraremondi@gmail.com",
};

document.documentElement.classList.add("js");

/* ---------- Altezza della barra del menu (l'immagine della home si ferma sotto di essa) ---------- */
const barra = document.querySelector(".site-nav");
if (barra && "ResizeObserver" in window) {
  new ResizeObserver(() =>
    document.documentElement.style.setProperty("--nav-h", `${barra.offsetHeight}px`)
  ).observe(barra);
}

/* ---------- Menu mobile ---------- */
const menu = document.getElementById("mobile-menu");
const openBtn = document.querySelector("[data-menu-open]");
const closeBtn = document.querySelector("[data-menu-close]");
function setMenu(open) {
  if (!menu) return;
  menu.classList.toggle("is-open", open);
  menu.toggleAttribute("inert", !open);
  openBtn?.setAttribute("aria-expanded", String(open));
  document.body.style.overflow = open ? "hidden" : "";
  (open ? closeBtn : openBtn)?.focus();
}
if (menu) {
  menu.setAttribute("inert", "");
  openBtn?.addEventListener("click", () => setMenu(true));
  closeBtn?.addEventListener("click", () => setMenu(false));
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && menu.classList.contains("is-open")) setMenu(false);
  });
  // tornando indietro con il browser o girando il tablet in orizzontale il menu non deve restare aperto
  const chiudi = () => menu.classList.contains("is-open") && setMenu(false);
  addEventListener("pageshow", (e) => e.persisted && chiudi());
  matchMedia("(min-width: 881px)").addEventListener("change", (e) => e.matches && chiudi());
}

/* ---------- Comparsa allo scorrimento ---------- */
const reveals = document.querySelectorAll(".reveal");
if ("IntersectionObserver" in window) {
  const io = new IntersectionObserver(
    (entries) => {
      entries.forEach((en) => {
        if (en.isIntersecting) {
          en.target.classList.add("is-in");
          io.unobserve(en.target);
        }
      });
    },
    { rootMargin: "0px 0px -8% 0px", threshold: 0.12 }
  );
  reveals.forEach((el) => io.observe(el));
} else {
  reveals.forEach((el) => el.classList.add("is-in"));
}

/* ---------- I disegni che si muovono piano (style.css, "Movimento") si fermano quando escono dallo schermo ---------- */
const vivi = document.querySelectorAll(".scrivimi, .tile--come-fiori-selvatici, .to-top, .pagina-chi .about__art, .pagina-chi .cate__photo");
if ("IntersectionObserver" in window) {
  const vista = new IntersectionObserver((entries) =>
    entries.forEach((en) => en.target.classList.toggle("in-vista", en.isIntersecting))
  );
  vivi.forEach((el) => vista.observe(el));
} else {
  vivi.forEach((el) => el.classList.add("in-vista"));
}

/* ---------- A mattoncini (Mondi illustrati e pagine del Diario): ogni scheda occupa le righe da 8px che le servono ---------- */
if ("ResizeObserver" in window) {
  const RIGA = 8; // come grid-auto-rows nel CSS; lo spazio tra le schede è --spazio
  const misura = new ResizeObserver((voci) =>
    voci.forEach(({ target }) => {
      const spazio = parseFloat(getComputedStyle(target.parentElement).getPropertyValue("--spazio")) || 48;
      target.style.gridRowEnd = `span ${Math.ceil((target.getBoundingClientRect().height + spazio) / RIGA)}`;
    })
  );
  document.querySelectorAll(".works > *, .entries > *").forEach((el) => misura.observe(el));
}

/* ---------- Lavori in corso in home: via gli annunci scaduti, al massimo tre ---------- */
document.querySelectorAll("[data-annunci]").forEach((box) => {
  const oggi = new Date().toLocaleDateString("sv"); // AAAA-MM-GG nell'ora di chi visita
  const max = +box.dataset.annunci || Infinity;
  let visibili = 0;
  box.querySelectorAll("[data-fino]").forEach((a) => {
    const scaduto = a.dataset.fino && a.dataset.fino < oggi;
    a.hidden = scaduto || visibili >= max;
    if (!a.hidden) visibili++;
  });
  box.classList.toggle("vuoto", !visibili); // senza annunci visibili la fascia sparisce
});

/* ---------- Filtro del Diario per sezione ---------- */
const filtro = document.querySelector("[data-filtro]");
if (filtro) {
  const lista = document.querySelector("[data-voci]");
  const voci = [...lista.children];
  const chips = [...filtro.querySelectorAll("[data-sez]")];
  const vuoto = document.querySelector(".filtro__vuoto");
  const applica = (sez) => {
    if (!chips.some((c) => c.dataset.sez === sez)) sez = "tutte";
    chips.forEach((c) => c.setAttribute("aria-current", String(c.dataset.sez === sez)));
    let n = 0;
    voci.forEach((v) => {
      v.hidden = sez !== "tutte" && v.dataset.sezione !== sez;
      if (!v.hidden) {
        n++;
        v.classList.add("is-in");
      }
    });
    vuoto.hidden = n > 0;
  };
  chips.forEach((c) =>
    c.addEventListener("click", (e) => {
      e.preventDefault();
      applica(c.dataset.sez);
      history.replaceState(null, "", c.dataset.sez === "tutte" ? location.pathname : `#${c.dataset.sez}`);
    })
  );
  applica(decodeURIComponent(location.hash.slice(1)) || "tutte");
}

/* ---------- Home: i tre bottoni Illustro, Insegno, Creo oggetti ----------
   Un bottone apre la sua scheda sotto la fila e chiude le altre; ricliccandolo si richiude. */
const servizi = document.querySelector("[data-servizi]");
if (servizi) {
  const bottoni = [...servizi.querySelectorAll("[aria-controls]")];
  const apri = (b) => {
    bottoni.forEach((x) => {
      const aperto = x === b && x.getAttribute("aria-expanded") !== "true";
      x.setAttribute("aria-expanded", aperto);
      const scheda = document.getElementById(x.getAttribute("aria-controls"));
      scheda.classList.toggle("aperto", aperto);
      if (aperto) {
        const r = scheda.getBoundingClientRect();
        if (r.bottom > innerHeight) scheda.scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth", block: "nearest" });
      }
    });
  };
  bottoni.forEach((b) => b.addEventListener("click", () => apri(b)));
  servizi.querySelectorAll("[data-chiudi]").forEach((c) =>
    c.addEventListener("click", () => {
      const b = bottoni.find((x) => x.getAttribute("aria-expanded") === "true");
      if (b) { apri(b); b.focus(); }
    })
  );
}

/* ---------- Lightbox (galleria e diario) ---------- */
const box = document.getElementById("lightbox");
if (box) {
  const img = box.querySelector("img");
  const cap = box.querySelector(".lightbox__caption");
  const prev = box.querySelector(".lightbox__prev");
  const next = box.querySelector(".lightbox__next");
  const items = [...document.querySelectorAll("[data-full]")];
  let index = 0;
  let opener = null;

  const show = (i) => {
    index = (i + items.length) % items.length;
    const it = items[index];
    const thumb = it.querySelector("img");
    img.src = it.dataset.full;
    img.alt = thumb ? thumb.alt : "";
    cap.innerHTML = "";
    if (it.dataset.title) cap.append(it.dataset.title);
    if (it.dataset.note) {
      const s = document.createElement("small");
      s.textContent = it.dataset.note;
      cap.append(s);
    }
  };

  items.forEach((it, i) =>
    it.addEventListener("click", () => {
      opener = it;
      show(i);
      box.showModal();
    })
  );
  const single = items.length < 2 || box.dataset.single !== undefined;
  prev.hidden = next.hidden = single;
  prev.addEventListener("click", () => show(index - 1));
  next.addEventListener("click", () => show(index + 1));
  box.querySelector("[data-close]").addEventListener("click", () => box.close());
  box.addEventListener("click", (e) => {
    if (e.target === box || e.target.classList.contains("lightbox__stage")) box.close();
  });
  box.addEventListener("keydown", (e) => {
    if (single) return;
    if (e.key === "ArrowLeft") show(index - 1);
    if (e.key === "ArrowRight") show(index + 1);
  });
  box.addEventListener("close", () => {
    img.removeAttribute("src");
    opener?.focus();
  });

  /* scorrimento col dito */
  let x0 = null;
  box.addEventListener("touchstart", (e) => (x0 = e.touches[0].clientX), { passive: true });
  box.addEventListener("touchend", (e) => {
    if (x0 === null || single) return;
    const dx = e.changedTouches[0].clientX - x0;
    if (Math.abs(dx) > 50) show(index + (dx < 0 ? 1 : -1));
    x0 = null;
  });
}

/* ---------- Modulo contatti ---------- */
const form = document.getElementById("contact-form");
if (form) {
  const status = form.querySelector(".form__status");
  const button = form.querySelector("[type=submit]");
  const fields = [...form.querySelectorAll("[required]")];

  const rules = {
    nome: (v) => (v.trim().length >= 2 ? "" : "Scrivi il tuo nome."),
    email: (v) => (/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v.trim()) ? "" : "Controlla l'indirizzo email."),
    messaggio: (v) => (v.trim().length >= 10 ? "" : "Il messaggio è un po' corto: raccontami qualcosa in più."),
  };
  const check = (field) => {
    const msg = rules[field.name]?.(field.value) ?? "";
    field.setAttribute("aria-invalid", msg ? "true" : "false");
    document.getElementById(field.name + "-error").textContent = msg;
    return !msg;
  };
  fields.forEach((f) => f.addEventListener("blur", () => f.value && check(f)));

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    if (!fields.map(check).every(Boolean)) {
      fields.find((f) => f.getAttribute("aria-invalid") === "true")?.focus();
      status.textContent = "";
      return;
    }
    const data = new FormData(form);
    button.disabled = true;
    status.textContent = "Invio in corso…";
    try {
      // invia.php spedisce il messaggio via email (su Keliweb)
      const res = await fetch(form.action, { method: "POST", body: data });
      if (!(await res.json()).ok) throw new Error();
      status.textContent = "Grazie! Il messaggio è arrivato, ti rispondo appena posso.";
      form.reset();
    } catch {
      // senza PHP (anteprima su GitHub) o se l'invio fallisce: si apre la posta con il messaggio già scritto
      const d = Object.fromEntries(data);
      const body = `${d.messaggio}\n\n${d.nome}\n${d.email}`;
      location.href = `mailto:${CONFIG.email}?subject=${encodeURIComponent("Messaggio dal sito Baruch")}&body=${encodeURIComponent(body)}`;
      status.textContent = `Si è aperto il tuo programma di posta. Se non vedi nulla, scrivi a ${CONFIG.email}.`;
    } finally {
      button.disabled = false;
    }
  });
}
