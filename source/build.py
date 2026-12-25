"""The home page and the support page in each language, from one template.
usage: build.py site <site folder> | build.py preview <folder>
`site` writes <lang>/index.html and <lang>/support.html, and the English pages again at the root, for a host that does not run
worker.js. `preview` writes one flat folder, whose pages open without a server (copy home.css, home.js, icon.svg and img/ beside them).
The texts are in WORDS here (Italian and English), words.py (the other languages) and support.py.
The demo promises "only true things": each a1-a3 line says no more than its question asked, in every language."""
import os, sys
from urllib.parse import quote
from html.parser import HTMLParser

# Spanish and Portuguese serve several countries: the address with no country opens the reader's own store on a phone.
STORE = {l: f"https://apps.apple.com/{c}app/id6823070290" for l, c in {"de": "de/", "en": "", "es": "", "fr": "fr/", "it": "it/", "pt": ""}.items()}
NAMES = {"de": "Deutsch", "en": "English", "es": "Español", "fr": "Français", "it": "Italiano", "pt": "Português"}
TAGS = {l: l for l in NAMES} | {"pt": "pt-BR"}
WORDS = {
"it": dict(
  title="Curriculum in PDF gratis su iPhone e iPad | PrestoCV",
  description="Crea il curriculum dal telefono e invialo in PDF. Parti dal CV che hai già, da un esempio o da zero. Gratis, senza account né pubblicità.",
  h1="Il tuo curriculum in PDF, dal telefono", lead="Gratis e <mark>senza registrarti</mark>. Parti dal CV che hai già, da un esempio o da zero.",
  get="Scarica gratis dall’App Store", needs="Per iPhone e iPad con iOS o iPadOS 26.5 o successivi.",
  cv_alt="Un CV di una pagina: Sara Fontana, operatrice socio-sanitaria a Bologna, con profilo, due esperienze, formazione, competenze e lingue.",
  credit="Questo CV usa il modello Compatto dell’app. Sara Fontana è una persona inventata.",
  bring="Hai già un CV? Portalo dentro", bring_p="Non riscrivi tutto da capo. L’app legge il testo e ti mostra cosa controllare.",
  s1="Un PDF", s2="Un testo copiato e incollato", s3="Una copia stampata, scansionata con la fotocamera", s4="L’archivio dei tuoi dati di LinkedIn",
  models="Quattro modelli tra cui scegliere", models_p="Cambi caratteri e colori quando vuoi. I titoli delle sezioni seguono la lingua del CV.",
  compact="Compatto", professional="Professionale", modern="Moderno", minimal="Minimale",
  each="Un CV per ogni annuncio", each_p="Duplicalo e cambia solo ciò che serve. Qui Sara ha cambiato <mark>titolo, profilo e competenze</mark>. Il resto era già pronto.",
  v1="Per una residenza", v1_alt="Il CV di Sara con il titolo Operatrice socio-sanitaria e un profilo che parla di turni e di lavoro in squadra.",
  v2="Per l’assistenza a domicilio", v2_alt="Lo stesso CV con il titolo Assistente domiciliare e un profilo che parla di lavoro autonomo e di famiglie.",
  next="Cosa bolle in pentola", next_p="Il foglio c’è. Adesso prepariamo le domande: tu rispondi, e sul CV finisce la riga scritta bene. Prova.",
  yes="Sì", no="No", role="Operatrice socio-sanitaria", place="Residenza Valmora, Bologna",
  q1="Usi il sollevapersone?", a1="Mobilizzazione degli ospiti con il sollevatore.",
  q2="Fai anche le notti?", a2="Lavoro su turni, anche di notte.",
  q3="Aiuti a mangiare chi fatica a deglutire?", a3="Alimentazione della persona con disfagia.",
  d_start="Le righe compaiono con le tue risposte.", d_yes="Scritto. Puoi sempre cambiarlo.", d_no="Non lo fai, quindi non si scrive.",
  d_kept="Ecco fatto. Solo cose vere.", d_none="Va bene così. Solo cose vere.", d_again="Riprova",
  taste="È un assaggio: nell’app non c’è ancora. Stiamo preparando i CV di elettricista, OSS, cameriere, sviluppatore e altri mestieri.",
  road="Dal foglio al colloquio",
  r1="Il CV", r1_s="Già nell’app", r1_p="Lo scrivi, lo sistemi e lo invii in PDF.",
  r2="Le domande giuste", r2_s="Ci stiamo lavorando", r2_p="Il CV del tuo mestiere, da confermare riga per riga.",
  r3="La candidatura", r3_s="Più avanti", r3_p="Lettera e CV in un solo PDF, e le candidature in un posto solo.",
  r4="Il colloquio", r4_s="Più avanti", r4_p="Ti prepari alle domande prima di entrare.",
  ask="Che lavoro fai? Scrivilo a {mail}: ci aiuta a scegliere i prossimi mestieri.",
  yours="È gratis, e i dati restano tuoi", y1="L’app è gratis", y1_p="Niente pubblicità e niente abbonamento.",
  y2="I tuoi CV restano sul tuo iPhone o iPad", y2_p="Nessun account e nessun tracciamento. Il PDF lo invii solo tu.",
  y3="Una mancia, se vuoi", y3_p="È un ringraziamento e non sblocca nulla, perché non c’è nulla di bloccato.",
  y4="Il codice è pubblico", y4_p='Chiunque può <a href="https://github.com/PigLardLord/PrestoCV">controllare come funziona</a>.',
  end="Hai un CV da mandare?", end_p="Comincia da quello che hai.", computer="Sei al computer? Apri prestocv.app dal telefono.",
  help="Serve aiuto?", pages="Altre pagine", support="Assistenza", privacy="Privacy", source="Codice sorgente", language="Lingua"),
"en": dict(
  title="Make your CV as a PDF on iPhone, free | PrestoCV",
  description="Make your CV on your phone and send it as a PDF. Start from the CV you have, an example or a blank page. Free, with no account and no ads.",
  h1="Your CV as a PDF, from your phone", lead="Free, with <mark>no sign-up</mark>. Start from the CV you already have, an example or a blank page.",
  get="Get it free on the App Store", needs="For iPhone and iPad with iOS or iPadOS 26.5 or later.",
  cv_alt="A one-page CV: Emma Hartley, care assistant in Leeds, with a profile, two jobs, education, skills and languages.",
  credit="This CV uses the app’s Compact template. Emma Hartley is an invented person.",
  bring="Already have a CV? Bring it in", bring_p="No typing it all again. The app reads the text and shows you what to check.",
  s1="A PDF", s2="Text you copy and paste", s3="A printed copy, scanned with the camera", s4="Your LinkedIn data archive",
  models="Four templates to choose from", models_p="Change fonts and colours whenever you like. Section headings follow the language of your CV.",
  compact="Compact", professional="Professional", modern="Modern", minimal="Minimal",
  each="One CV for each job", each_p="Duplicate it and change only what matters. Here Emma changed <mark>the title, the profile and the skills</mark>. The rest was ready.",
  v1="For a care home", v1_alt="Emma’s CV with the title Care Assistant and a profile about shifts and teamwork.",
  v2="For home care", v2_alt="The same CV with the title Home Care Assistant and a profile about working alone and with families.",
  next="What’s cooking", next_p="The page is there. Now we are preparing the questions: you answer, and a well-written line lands on your CV. Try it.",
  yes="Yes", no="No", role="Care Assistant", place="Calderwick House, Leeds",
  q1="Do you use a hoist?", a1="Moving and handling residents with a hoist.",
  q2="Do you work nights too?", a2="Shift work, nights included.",
  q3="Do you help people who struggle to swallow?", a3="Support with eating and drinking for people with dysphagia.",
  d_start="The lines appear as you answer.", d_yes="Written. You can always change it.", d_no="You don’t do it, so it isn’t written.",
  d_kept="Done. Only true things.", d_none="That’s fine. Only true things.", d_again="Try again",
  taste="This is a taste: it is not in the app yet. We are preparing CVs for electricians, care assistants, waiters, software developers and other trades.",
  road="From the page to the interview",
  r1="The CV", r1_s="In the app now", r1_p="Write it, tidy it up and send it as a PDF.",
  r2="The right questions", r2_s="We are working on it", r2_p="The CV of your trade, to confirm line by line.",
  r3="The application", r3_s="Later", r3_p="Letter and CV in one PDF, and your applications in one place.",
  r4="The interview", r4_s="Later", r4_p="Get ready for the questions before you walk in.",
  ask="What is your job? Tell us at {mail}: it helps us choose the next trades.",
  yours="It’s free, and your data stays yours", y1="The app is free", y1_p="No ads and no subscription.",
  y2="Your CVs stay on your iPhone or iPad", y2_p="No account and no tracking. Only you send the PDF.",
  y3="A tip, if you like", y3_p="It is a thank-you and unlocks nothing, because nothing is locked.",
  y4="The code is public", y4_p='Anyone can <a href="https://github.com/PigLardLord/PrestoCV">check how it works</a>.',
  end="Have a CV to send?", end_p="Start from what you have.", computer="On a computer? Open prestocv.app on your phone.",
  help="Need help?", pages="Other pages", support="Support", privacy="Privacy", source="Source code", language="Language"),
}
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import words, support
WORDS |= words.WORDS
MAIL = '<a href="mailto:support@prestocv.app">support@prestocv.app</a>'

def frame(lang, mode, file, words, main, script=""):
    """The parts every page shares, around its own `main`. `file` is "" for the home page, or support.html."""
    w = WORDS[lang]; home = lambda l: f"https://prestocv.app/{l}/{file}"
    root = "" if mode == "preview" else "/"  # from the root: the same file answers at "/" and at its own address
    def other(l, file=file):
        if mode == "preview": return f"support-{l}.html" if file else "index.html" if l == "it" else f"{l}.html"
        return f"/{l}/{file}"
    more = (lambda f: f"https://prestocv.app/{f}") if mode == "preview" else (lambda f: root + f)
    switch = "".join(f'<li><a href="{other(l)}" lang="{TAGS[l]}" hreflang="{TAGS[l]}">{NAMES[l]}</a></li>' for l in NAMES if l != lang)
    if mode == "preview" and file: head = f'<title>{words["title"]}</title>'
    elif mode == "preview":
        head = f'<title>Anteprima di prestocv.app{"" if lang == "it" else " (" + NAMES[lang] + ")"}</title>'
    else:
        head = "\n".join([f'<title>{words["title"]}</title>', f'<meta name="description" content="{words["description"]}">', '<meta name="apple-itunes-app" content="app-id=6823070290">',
          f'<link rel="canonical" href="{home(lang)}">', *[f'<link rel="alternate" hreflang="{l}" href="{home(l)}">' for l in NAMES], f'<link rel="alternate" hreflang="x-default" href="{home("en")}">',
          '<meta property="og:type" content="website">', f'<meta property="og:title" content="{words["h1"]}">', f'<meta property="og:description" content="{words["description"]}">',
          f'<meta property="og:url" content="{home(lang)}">', f'<meta property="og:image" content="https://prestocv.app/og-{lang}.png">'])
    return f'''<!DOCTYPE html>
<html lang="{TAGS[lang]}">
<head>
<meta charset="utf-8">
{head}
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="icon" href="{root}icon.svg" type="image/svg+xml">
<link rel="preload" href="{root}fonts/besley.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{root}home.css">
{script}</head>
<body>
<header class="bar"><a class="brand" href="{other(lang, "")}"><img src="{root}icon.svg" alt="" width="32" height="32">PrestoCV</a><a href="{other(lang, "support.html")}"{" aria-current=" + chr(34) + "page" + chr(34) if file else ""}>{w["support"]}</a><nav aria-label="{w["language"]}"><details><summary>{NAMES[lang]}</summary><ul>{switch}</ul></details></nav></header>
<main>
{main}</main>
<footer><p>{w["help"]} {MAIL}</p><nav aria-label="{w["pages"]}"><a href="{other(lang, "support.html")}">{w["support"]}</a><a href="{more("privacy.html")}">{w["privacy"]}</a><a href="{more("source.html")}">{w["source"]}</a></nav></footer>
</body>
</html>
'''

# The heights of the pictures sheet.py draws (the widths are 1400 for the CV and 600 for a template).
HEIGHTS = {"cv": 1821, "compact": 793, "professional": 797, "modern": 800, "minimal": 790}
# The paper clip in two parts: the wire that goes behind the sheet, and the one that lies on it.
CLIP = {"back": '<path d="M22 12a9 9 0 0 0-9 9v40"/>', "front": '<path class="shade" d="M20 34v38a6 6 0 0 0 12 0V22"/><path d="M19 32v38a6 6 0 0 0 12 0V21a9 9 0 0 0-9-9"/><path class="light" d="M18.4 34v36a6.6 6.6 0 0 0 1.4 4M30.4 66V21a8.4 8.4 0 0 0-8.4-8.4"/>'}
clip = lambda part: f'<svg class="clip {part}" viewBox="6 6 34 78" fill="none" aria-hidden="true">{CLIP[part]}</svg>'

def page(lang, mode):
    w = WORDS[lang]; root = "" if mode == "preview" else "/"; nl = "\n"
    get = f'<a class="get" href="{STORE[lang]}">{w["get"]}</a>'
    figure = lambda d: f'<figure><div class="lying"><img src="{root}img/{lang}-{d}.webp" width="600" height="{HEIGHTS[d]}" alt="" loading="lazy"></div><figcaption>{w[d]}</figcaption></figure>'
    line = lambda n: f'<li class="yes" data-question="{w["q%d" % n]}"><span>{w["a%d" % n]}</span></li>'
    step = lambda n: f'<li><h3>{w["r%d" % n]}</h3><p>{w["r%d_p" % n]}</p><p class="state">{w["r%d_s" % n]}</p></li>'
    version = lambda n: f'<figure><figcaption>{w["v%d" % n]}</figcaption><div class="marked"><img src="{root}img/{lang}-version-{n}.webp" width="1000" height="408" alt="{w["v%d_alt" % n]}" loading="lazy"></div></figure>'
    fact = lambda n: f'<li><h3>{w["y%d" % n]}</h3><p>{w["y%d_p" % n]}</p></li>'
    return frame(lang, mode, "", w, f'''<article class="page">
<div class="top">
<div class="say">
<h1>{w["h1"]}</h1>
<p class="big">{w["lead"]}</p>
<p class="cta">{get}</p>
<p class="small">{w["needs"]}</p>
</div>
<figure class="sample">
<div class="lying" id="cv">{clip("back")}<img src="{root}img/{lang}-cv.webp" width="1400" height="{HEIGHTS["cv"]}" alt="{w["cv_alt"]}" fetchpriority="high">{clip("front")}</div>
<figcaption>{w["credit"]}</figcaption>
</figure>
</div>

<section>
<h2>{w["bring"]}</h2>
<div>
<p class="big">{w["bring_p"]}</p>
<ul class="from"><li>{w["s1"]}</li><li>{w["s2"]}</li><li>{w["s3"]}</li><li>{w["s4"]}</li></ul>
</div>
</section>

<section>
<h2>{w["models"]}</h2>
<div>
<p class="big">{w["models_p"]}</p>
<div class="pile">
{nl.join(map(figure, ("compact", "professional", "modern", "minimal")))}
</div>
</div>
</section>

<section>
<h2>{w["each"]}</h2>
<div>
<p class="big">{w["each_p"]}</p>
<div class="versions">
{version(1)}
{version(2)}
</div>
</div>
</section>
</article>

<article class="page">
<section>
<h2>{w["next"]}</h2>
<div>
<p class="big">{w["next_p"]}</p>
<div class="try" id="try" data-start="{w["d_start"]}" data-yes="{w["d_yes"]}" data-no="{w["d_no"]}" data-kept="{w["d_kept"]}" data-none="{w["d_none"]}" data-again="{w["d_again"]}">
<div class="voice">
<p class="question" aria-live="polite">{w["q1"]}</p>
<div class="answers"><button type="button" data-answer="yes">{w["yes"]}</button><button type="button" data-answer="no">{w["no"]}</button></div>
</div>
<div class="draft">
<h3>{w["role"]}</h3>
<p class="place">{w["place"]}</p>
<ul class="lines">
{nl.join(map(line, (1, 2, 3)))}
</ul>
<p class="said" aria-live="polite"></p>
</div>
</div>
<p class="small">{w["taste"]}</p>
</div>
</section>

<section>
<h2>{w["road"]}</h2>
<div>
<ol class="road">
{nl.join(map(step, (1, 2, 3, 4)))}
</ol>
<p class="small">{w["ask"].format(mail=MAIL)}</p>
</div>
</section>

<section>
<h2>{w["yours"]}</h2>
<ul class="facts">
{nl.join(map(fact, (1, 2, 3, 4)))}
</ul>
</section>

<section>
<h2>{w["end"]}</h2>
<div>
<p class="big">{w["end_p"]}</p>
<p class="cta">{get}</p>
<p class="small">{w["computer"]}</p>
</div>
</section>
</article>
''', f'<script src="{root}home.js" defer></script>\n')

def help_page(lang, mode):
    w = support.WORDS[lang]; mail = f'mailto:support@prestocv.app?subject={quote(w["subject"])}&amp;body={quote(w["body"].replace(chr(10), chr(13) + chr(10)))}'
    answers = "\n".join(f"<li><h3>{q}</h3><p>{a}</p></li>" for q, a in w["faqs"])
    return frame(lang, mode, "support.html", w, f'''<article class="page">
<div class="say">
<h1>{w["h1"]}</h1>
<p class="big">{w["lead"]}</p>
<p class="cta"><a class="get" href="{mail}">{w["button"]}</a></p>
<p class="small">{w["fine"].format(mail=MAIL)}</p>
</div>

<section>
<h2>{w["app"]}</h2>
<div><p class="big">{w["app_p"]}</p></div>
</section>

<section>
<h2>{w["faq"]}</h2>
<ul class="faq">
{answers}
</ul>
</section>
</article>
''')

class Check(HTMLParser):
    """Tags closed in order, and every local file there."""
    VOID = {"meta", "link", "img", "br", "hr", "input"}
    def __init__(self, path): super().__init__(); self.path, self.open, self.faults, self.images = path, [], [], 0
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag not in self.VOID: self.open.append(tag)
        if tag == "img" and "alt" not in a: self.faults.append("img without alt")
        for k in ("src", "href"):
            v = a.get(k)
            if v and not v.startswith(("http", "mailto:", "#")):
                f = os.path.join(out, v[1:]) if v.startswith("/") else os.path.join(os.path.dirname(self.path), v); f = os.path.normpath(f); f = os.path.join(f, "index.html") if os.path.isdir(f) else f
                if not os.path.exists(f): self.faults.append("missing " + v)
    def handle_endtag(self, tag):
        if not self.open or self.open.pop() != tag: self.faults.append("not closed in order: " + tag)

mode, out = sys.argv[1:]
paths = {l: os.path.join(out, ("index.html" if l == "it" else f"{l}.html") if mode == "preview" else f"{l}/index.html") for l in WORDS}
for l in WORDS: assert set(WORDS[l]) == set(WORDS["en"]), (l, set(WORDS[l]) ^ set(WORDS["en"]))
for l in WORDS: assert set(support.WORDS[l]) == set(support.WORDS["en"]) and len(support.WORDS[l]["faqs"]) == 7, l
helps = {l: os.path.join(out, f"support-{l}.html" if mode == "preview" else f"{l}/support.html") for l in WORDS}
def write(path, text): os.makedirs(os.path.dirname(path) or ".", exist_ok=True); open(path, "w", encoding="utf-8").write(text)
if mode == "site": write(os.path.join(out, "index.html"), page("en", mode)); write(os.path.join(out, "support.html"), help_page("en", mode))
for l in WORDS: write(paths[l], page(l, mode)); write(helps[l], help_page(l, mode))
bad = 0
for p in [*paths.values(), *helps.values()]:
    c = Check(p); c.feed(open(p, encoding="utf-8").read()); c.faults += [f"left open: {t}" for t in c.open]; bad += len(c.faults); print(p, "ok" if not c.faults else c.faults)
sys.exit(1 if bad else 0)
