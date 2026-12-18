#!/usr/bin/env python3
"""Genera en/index.html a partire da index.html.

Uso:  python3 tools/build_en.py

Ogni testo italiano della pagina ha qui la sua traduzione. Se un testo di
index.html cambia e la traduzione non viene aggiornata, lo script si ferma
e indica quale frase non trova più: così le due lingue non si disallineano.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://www.safarapavia.com/"

# (italiano, inglese, numero di occorrenze attese)
TEXT = [
    ('<html lang="it">', '<html lang="en">', 1),
    ("<title>Safarà — Cocktail Bar a Pavia | Aperitivo e feste di laurea in Strada Nuova</title>",
     "<title>Safarà — Cocktail Bar in Pavia, Italy | Aperitivo & Parties in Strada Nuova</title>", 1),
    ('content="Safarà è il cocktail bar di Strada Nuova 30/C, nel centro di Pavia. Aperto tutti i giorni dalle 18:00: cocktail, aperitivo fino alle 21:30, feste di laurea e di compleanno. Prenota su WhatsApp."',
     'content="Safarà is the cocktail bar at Strada Nuova 30/C, in the centre of Pavia, Italy. Open every day from 6 pm: cocktails, aperitivo until 9:30 pm, graduation and birthday parties. Book on WhatsApp."', 1),
    ('<link rel="canonical" href="https://www.safarapavia.com/">', '<link rel="canonical" href="https://www.safarapavia.com/en/">', 1),
    ('<meta property="og:locale" content="it_IT">', '<meta property="og:locale" content="en_GB">', 1),
    ('<meta property="og:title" content="Safarà — Cocktail Bar a Pavia">', '<meta property="og:title" content="Safarà — Cocktail Bar in Pavia, Italy">', 1),
    ('content="Low lights / tall glasses. Cocktail, aperitivo e feste in Strada Nuova 30/C. Aperto tutti i giorni dalle 18:00."',
     'content="Low lights / tall glasses. Cocktails, aperitivo and parties at Strada Nuova 30/C. Open every day from 6 pm."', 1),
    ('<meta property="og:url" content="https://www.safarapavia.com/">', '<meta property="og:url" content="https://www.safarapavia.com/en/">', 1),

    ("Vai al contenuto", "Skip to content", 1),
    ('aria-label="Safarà Cocktail Bar — inizio pagina"', 'aria-label="Safarà Cocktail Bar — top of page"', 1),
    ('aria-label="Apri il menu di navigazione"', 'aria-label="Open the navigation menu"', 1),
    ('aria-label="Principale"', 'aria-label="Main"', 1),
    ('<a href="#locale">Il locale</a>', '<a href="#locale">The bar</a>', 1),
    ('<a href="#feste">Feste</a>', '<a href="#feste">Parties</a>', 1),
    ('<a href="#contatti">Contatti</a>', '<a href="#contatti">Contact</a>', 1),
    ('<a class="lang" href="en/" lang="en" hreflang="en" aria-label="English version">EN</a>',
     '<a class="lang" href="../" lang="it" hreflang="it" aria-label="Versione italiana">IT</a>', 1),
    ('href="#prenota">Prenota</a>', 'href="#prenota">Book</a>', 1),

    ("Aperto tutti i giorni dalle 18:00</span></p>", "Open every day from 18:00</span></p>", 1),
    ("Safarà · Cocktail bar a Pavia", "Safarà · Cocktail bar in Pavia", 1),
    ("Safarà è il cocktail bar di <strong>Strada Nuova</strong>, nel cuore di Pavia. Grandi classici e signature della casa, aperitivo fino alle 21:30 e serate che finiscono tardi.",
     "Safarà is the cocktail bar on <strong>Strada Nuova</strong>, in the heart of Pavia. Great classics and house signatures, aperitivo until 21:30 and nights that end late.", 1),
    ("Prenota un tavolo", "Book a table", 1),
    ("Guarda il menu", "See the menu", 1),
    ('aria-label="Seguici sui social"', 'aria-label="Follow us on social media"', 1),
    ("Illustrazione Safarà: una pin-up dai capelli verde acqua immersa in un grande cocktail rosso alle fragole",
     "Safarà illustration: a pin-up with teal hair lounging in a large red strawberry cocktail", 1),
    ("<span>Aperti tutti i giorni dalle 18:00</span>", "<span>Open every day from 18:00</span>", 2),
    ("<span>Feste di laurea</span>", "<span>Graduation parties</span>", 2),
    ("<span>Compleanni</span>", "<span>Birthdays</span>", 2),

    ('<p class="eyebrow">Il locale</p>', '<p class="eyebrow">The bar</p>', 1),
    ('<span class="thin">Benvenuti</span> al Safarà', '<span class="thin">Welcome</span> to Safarà', 1),
    ("Un bancone, luci basse e bicchieri alti: da noi si viene per bere bene e stare in compagnia, a due passi dall’Università, lungo la via più viva del centro.",
     "A bar counter, low lights and tall glasses: people come here for good drinks and good company, a short walk from the University, on the liveliest street in the old town.", 1),
    ("Il Safarà è uno dei locali storici di Strada Nuova: da queste sale sono passate generazioni di studenti e di pavesi, tra aperitivi, feste di laurea e serate finite tardi. Dal 2016 lo guidiamo noi: dieci anni di nuova gestione, con il locale rinnovato da cima a fondo e l’anima di sempre.",
     "Safarà is one of the historic bars of Strada Nuova: generations of students and locals have passed through these rooms, between aperitivo, graduation parties and late nights. We have been running it since 2016: ten years of new management, with the bar renovated from top to bottom and the same soul as ever.", 1),
    ("Dietro al banco ci siamo noi, Davide e Stefano, con una carta di classici, signature della casa e analcolici pensati con la stessa cura. Si comincia con l’aperitivo e si va avanti fino a notte.",
     "Behind the counter you’ll find us, Davide and Stefano, with a list of classics, house signatures and alcohol-free drinks made with the same care. It starts with aperitivo and goes on into the night.", 1),
    ("<span>aperti tutti i giorni</span>", "<span>open every day</span>", 1),
    ("<span>si alza la serranda</span>", "<span>doors open</span>", 1),
    ("<span>chiusura venerdì e sabato</span>", "<span>closing time on Fridays and Saturdays</span>", 1),
    ("Bozzetto ad acquerello del concept del Safarà: il bancone, gli sgabelli e l’illustrazione del cocktail sulla parete",
     "Watercolour sketch of the Safarà concept: the bar counter, the stools and the cocktail illustration on the wall", 1),
    ("Il murale del Safarà dipinto sul muro di mattoni bianchi: la pin-up dai capelli blu nel grande bicchiere di fragole",
     "The Safarà mural painted on the white brick wall: the blue-haired pin-up in the tall glass of strawberries", 1),
    ("Dettaglio del murale: l’etichetta con la scritta Safarà dipinta a mano", "Detail of the mural: the hand-painted Safarà label", 1),
    ("Dal bozzetto al muro: il murale del Safarà", "From sketch to wall: the Safarà mural", 1),

    ("Tutti i giorni in Strada Nuova", "Every day on Strada Nuova", 1),
    ('<h2>Aperitivo <span class="thin">a Pavia</span></h2>', '<h2>Aperitivo <span class="thin">in Pavia</span></h2>', 1),
    ('<span class="thin">dalle</span> 18:00 <span class="thin">alle</span> 21:30', '<span class="thin">from</span> 18:00 <span class="thin">to</span> 21:30', 1),
    ("Ordini da bere e aggiungi la formula aperitivo, anche in versione baby. Il modo migliore per cominciare la serata in Strada Nuova.",
     "Order your drink and add our aperitivo — the Italian pre-dinner ritual of drinks with food — also available in a smaller “baby” version. The best way to start an evening on Strada Nuova.", 1),
    ('data-occasione="Aperitivo"', 'data-occasione="Aperitivo"', 1),
    ("Prenota l’aperitivo", "Book your aperitivo", 1),
    ("Illustrazione: una ragazza con bandana rossa sorseggia un cocktail tra fragole, lime e angurie",
     "Illustration: a girl in a red bandana sips a cocktail among strawberries, limes and watermelons", 1),

    ('aria-label="Chiudi l’avviso"', 'aria-label="Close this notice"', 1),
    ("Feste e serate", "Parties and nights", 1),
    ("La tua festa, in tre mosse", "Your party in three steps", 1),
    ("<b>Scrivici</b> la data e in quanti siete.", "<b>Tell us</b> the date and how many you are.", 1),
    ("<b>Scegliamo insieme</b> la formula: aperitivo o dopocena.", "<b>We choose together</b>: aperitivo or after-dinner drinks.", 1),
    ("<b>Ti confermiamo</b> i tavoli. Tu pensa agli invitati.", "<b>We confirm</b> your tables. You take care of the guest list.", 1),
    ("Serate a tema e Tandem Night", "Theme nights and Tandem Nights", 1),
    ("Oltre alle feste private, il Safarà ospita serate a tema e le Tandem Night con ESN Pavia: il modo più semplice per conoscere studenti da tutto il mondo davanti a un drink.",
     "Besides private parties, Safarà hosts theme nights and Tandem Nights with ESN Pavia: the easiest way to meet students from all over the world over a drink.", 1),
    ("Date e locandine escono su Instagram: è lì che trovi il calendario aggiornato.", "Dates and flyers are posted on Instagram: that’s where you’ll find the latest calendar.", 1),
    ("Vedi le prossime serate", "See upcoming nights", 1),
    ('<span class="thin">Si organizzano</span> feste di laurea <span class="thin">e</span> di compleanno',
     '<span class="thin">We host</span> graduation <span class="thin">and</span> birthday parties', 1),
    ("Corona d’alloro in testa o candeline da spegnere: raccontaci quanti siete e che serata hai in mente. Per la tua festa di laurea o di compleanno a Pavia, al resto pensiamo noi.",
     "A laurel wreath on your head or candles to blow out: tell us how many you are and the kind of night you have in mind. For your graduation or birthday party in Pavia, we’ll take care of the rest.", 1),
    ('data-occasione="Festa di laurea"', 'data-occasione="Graduation party"', 1),
    ("Organizza la tua festa", "Plan your party", 1),
    ("Chiamaci", "Call us", 1),

    ('<p class="eyebrow">Recensioni</p>', '<p class="eyebrow">Reviews</p>', 1),
    ('<span class="thin">Dicono</span> di noi', '<span class="thin">What people</span> say', 1),
    ('aria-label="4,4 su 5: 563 recensioni su Google"', 'aria-label="4.4 out of 5: 563 reviews on Google"', 1),
    ("<b>4,4</b>", "<b>4.4</b>", 1),
    ("<small>563 recensioni su Google</small>", "<small>563 reviews on Google</small>", 1),
    ('aria-label="5 stelle su 5"', 'aria-label="5 stars out of 5"', 2),
    ('aria-label="4 stelle su 5"', 'aria-label="4 stars out of 5"', 1),
    ("Leggi tutte le recensioni", "Read all reviews", 1),
    ("Lascia una recensione", "Leave a review", 1),
    ("Estratti di recensioni pubblicate su Google. Valutazione media e numero di recensioni aggiornati a dicembre 2026.",
     "Excerpts from reviews published on Google, shown in the original Italian. Average rating and number of reviews as of December 2026.", 1),
    ("Scheda del locale, foto e recensioni", "Our listing, photos and reviews", 1),

    ("Dietro al bancone", "Behind the counter", 1),
    ('<span class="thin">Ecco il</span> nostro team', '<span class="thin">Meet</span> our team', 1),
    ("Il team del Safarà in posa con le magliette del locale", "The Safarà team posing in the bar’s T-shirts", 1),

    ('<p class="eyebrow">La carta</p>', '<p class="eyebrow">The list</p>', 1),
    ("Menu in PDF", "Menu (PDF, in Italian)", 1),
    ('aria-label="Sezioni del menu"', 'aria-label="Menu sections"', 1),
    ('aria-selected="true">Cocktail</button>', 'aria-selected="true">Cocktails</button>', 1),
    ('aria-selected="false">Analcolici</button>', 'aria-selected="false">Alcohol-free</button>', 1),
    ('aria-selected="false">Birre</button>', 'aria-selected="false">Beer</button>', 1),
    ('aria-selected="false">Vino &amp; Bollicine</button>', 'aria-selected="false">Wine &amp; Bubbles</button>', 1),
    ('aria-selected="false">Altro</button>', 'aria-selected="false">More</button>', 1),
    ("<h3>Cocktail</h3>", "<h3>Cocktails</h3>", 1),
    ("<h3>Analcolici</h3>", "<h3>Alcohol-free</h3>", 1),
    ('<h3>Birre alla spina</h3><span class="mnote">piccola o media</span>', '<h3>Draught beer</h3><span class="mnote">small or medium</span>', 1),
    ("<h3>Birre in bottiglia</h3>", "<h3>Bottled beer</h3>", 1),
    ('<h3>Vino</h3><span class="mnote">al calice o in bottiglia</span>', '<h3>Wine</h3><span class="mnote">by the glass or by the bottle</span>', 1),
    ("<h5>Rossi</h5>", "<h5>Reds</h5>", 1),
    ("<h5>Bianchi</h5>", "<h5>Whites</h5>", 1),
    ('<h3>Bollicine</h3><span class="mnote">al calice o in bottiglia</span>', '<h3>Sparkling</h3><span class="mnote">by the glass or by the bottle</span>', 1),
    ("<h3>Altri drink</h3>", "<h3>Other drinks</h3>", 1),
    ("<h4>Bibite</h4>", "<h4>Soft drinks</h4>", 1),
    ("<h4>Amari &amp; grappe</h4>", "<h4>Amari &amp; grappa</h4>", 1),
    ("<h4>Shot</h4>", "<h4>Shots</h4>", 1),
    ("Per allergie o intolleranze chiedi al bancone: ti aiutiamo a scegliere.</p>\n  </div>",
     "If you have allergies or intolerances, ask at the bar: we’ll help you choose.</p>\n  </div>", 1),

    ('<span class="thin">Seguici,</span> taggaci, scrivici', '<span class="thin">Follow us,</span> tag us, message us', 1),
    ("Condividi il Safarà", "Share Safarà", 1),
    ("Nuovi drink, serate ed eventi: le novità passano prima da Instagram.", "New drinks, nights and events: the news lands on Instagram first.", 1),
    ("Mostra gli ultimi post", "Show the latest posts", 1),
    ("Apri Instagram", "Open Instagram", 1),
    ("I post vengono caricati da Instagram solo dopo il tuo clic: fino ad allora nessun dato viene condiviso con Meta.",
     "Posts are loaded from Instagram only after you click: until then, no data is shared with Meta.", 1),
    ("Foto, reel e storie dal bancone", "Photos, reels and stories from the bar", 1),
    ("Eventi e aggiornamenti", "Events and updates", 1),
    ("Scrivici in chat", "Chat with us", 1),
    ("Info e prenotazioni al volo", "Quick info and bookings", 1),

    ("Domande frequenti", "Frequently asked questions", 1),
    ('<span class="thin">Buono a</span> sapersi', '<span class="thin">Good to</span> know', 1),

    ('<p class="eyebrow">Contatti</p>', '<p class="eyebrow">Contact</p>', 1),
    ('<span class="thin">Vieni a</span> trovarci', '<span class="thin">Come and</span> find us', 1),
    ("<h3>Prenota su WhatsApp</h3>", "<h3>Book on WhatsApp</h3>", 1),
    ("Compila e premi invia: si apre WhatsApp con il messaggio già pronto. Ti rispondiamo noi per la conferma.",
     "Fill in the form and press send: WhatsApp opens with your message ready. We’ll reply to confirm.", 1),
    ('<label class="f-full">Nome<input', '<label class="f-full">Name<input', 1),
    ("<label>Giorno<input", "<label>Date<input", 1),
    ("<label>Ora<input", "<label>Time<input", 1),
    ("<label>Persone<input", "<label>Guests<input", 1),
    ("<label>Occasione\n", "<label>Occasion\n", 1),
    ("<option>Dopocena</option>", "<option>After-dinner drinks</option>", 1),
    ("<option>Festa di laurea</option>", "<option>Graduation party</option>", 1),
    ("<option>Compleanno</option>", "<option>Birthday</option>", 1),
    ("<span>Note <small>(facoltative)</small></span>", "<span>Notes <small>(optional)</small></span>", 1),
    ("Invia su WhatsApp", "Send on WhatsApp", 1),
    ('<p class="or">oppure chiama</p>', '<p class="or">or call</p>', 1),
    ("<h3>Orari</h3>", "<h3>Opening hours</h3>", 1),
    ('<th scope="row">Lunedì</th>', '<th scope="row">Monday</th>', 1),
    ('<th scope="row">Martedì</th>', '<th scope="row">Tuesday</th>', 1),
    ('<th scope="row">Mercoledì</th>', '<th scope="row">Wednesday</th>', 1),
    ('<th scope="row">Giovedì</th>', '<th scope="row">Thursday</th>', 1),
    ('<th scope="row">Venerdì</th>', '<th scope="row">Friday</th>', 1),
    ('<th scope="row">Sabato</th>', '<th scope="row">Saturday</th>', 1),
    ('<th scope="row">Domenica</th>', '<th scope="row">Sunday</th>', 1),
    ('<h3 class="mt">Dove siamo</h3>', '<h3 class="mt">Where we are</h3>', 1),
    ("<address>Strada Nuova 30/C<br>27100 Pavia (PV)</address>", "<address>Strada Nuova 30/C<br>27100 Pavia (PV), Italy</address>", 1),
    ("Mostra la mappa", "Show the map", 1),
    ("Indicazioni<svg>", "Directions<svg>", 1),

    ('aria-label="Torna su"', 'aria-label="Back to top"', 1),
    ("<p>Safarà Cocktail Bar · Strada Nuova 30/C, 27100 Pavia (PV)</p>", "<p>Safarà Cocktail Bar · Strada Nuova 30/C, 27100 Pavia (PV), Italy</p>", 1),
    (">Menu PDF</a>", ">Menu (PDF)</a>", 1),
    (">Aiuti ricevuti</a>", ">Public aid received (in Italian)</a>", 1),
    ("Questo sito non usa cookie di profilazione né strumenti di tracciamento.", "This site uses no profiling cookies and no tracking tools.", 1),
    ("Bevi responsabilmente.", "Please drink responsibly.", 1),
    ('aria-label="Prenota su WhatsApp"', 'aria-label="Book on WhatsApp"', 1),
]

FAQ = [
    ("Dove si trova il Safarà?", "In Strada Nuova 30/C, nel centro storico di Pavia (27100).",
     "Where is Safarà?", "At Strada Nuova 30/C, in the old town of Pavia (27100), Italy."),
    ("Quali sono gli orari di apertura?", "Siamo aperti tutti i giorni dalle 18:00. Da domenica a giovedì chiudiamo all’1:00, venerdì e sabato alle 3:00.",
     "What are the opening hours?", "We are open every day from 18:00. From Sunday to Thursday we close at 1:00, on Fridays and Saturdays at 3:00."),
    ("Fate l’aperitivo?", "Sì, tutti i giorni dalle 18:00 alle 21:30: ordini da bere e aggiungi la formula aperitivo, disponibile anche in versione baby.",
     "Do you serve aperitivo?", "Yes, every day from 18:00 to 21:30: order your drink and add our aperitivo, also available in a smaller “baby” version."),
    ("Si può prenotare un tavolo?", "Sì. Puoi scriverci su WhatsApp dal modulo di prenotazione di questa pagina oppure chiamare Davide (335 643 5890) o Stefano (338 595 2124).",
     "Can I book a table?", "Yes. Message us on WhatsApp using the booking form on this page, or call Davide (+39 335 643 5890) or Stefano (+39 338 595 2124)."),
    ("Organizzate feste di laurea e di compleanno?", "Sì, organizziamo feste di laurea e di compleanno. Scrivici quanti siete e la data: ti rispondiamo con la proposta più adatta.",
     "Do you host graduation and birthday parties?", "Yes, we host graduation and birthday parties. Tell us how many you are and the date: we’ll get back to you with the best option."),
    ("Avete cocktail analcolici e opzioni senza glutine?", "In carta trovi otto cocktail analcolici, una birra analcolica e una IPA artigianale senza glutine del Birrificio Oltrepò. Per allergie o intolleranze chiedi al bancone.",
     "Do you have alcohol-free cocktails and gluten-free options?", "Our list includes eight alcohol-free cocktails, an alcohol-free beer and a gluten-free craft IPA by Birrificio Oltrepò. If you have allergies or intolerances, ask at the bar."),
]

# Ingredienti e note del menu (testo dei <p> dentro le schede)
WHOLE = {
    "pimm’s (liquore composto da gin, chinino, frutta ed erbe aromatiche), ginger ale": "Pimm’s (a liqueur made with gin, quinine, fruit and herbs), ginger ale",
    "birra IPA artigianale senza glutine — Birrificio Oltrepò": "gluten-free craft IPA — Birrificio Oltrepò",
    "farfalla metodo classico pinot nero oltrepò pavese": "Farfalla, traditional-method pinot noir, Oltrepò Pavese",
    "pinot nero dell’oltrepò pavese": "pinot noir from Oltrepò Pavese",
    "oltrepò pavese": "Oltrepò Pavese",
    "etna rosso doc": "Etna Rosso DOC",
    "millesimato cuvée brüt": "vintage cuvée brut",
    "galìe prosecco doc": "Galìe Prosecco DOC",
    "contadi castaldi brüt": "Contadi Castaldi brut",
    "muratori brüt": "Muratori brut",
    "analcolica": "alcohol-free",
}
ING = {
    "biancosarti": "Biancosarti", "vermouth bianco": "white vermouth", "gin": "gin", "crodino": "Crodino", "vodka": "vodka",
    "succo d’arancia": "orange juice", "amaretto disaronno": "Disaronno amaretto", "southern comfort": "Southern Comfort",
    "granatina": "grenadine", "succo di limone": "lemon juice", "sciroppo di zucchero": "sugar syrup", "rum chiaro": "white rum",
    "triple sec": "triple sec", "coca cola": "Coca-Cola", "liquore al melone": "melon liqueur", "lemonsoda": "Lemonsoda",
    "liquore alla pesca": "peach liqueur", "succo di cranberry": "cranberry juice", "tequila bianca": "blanco tequila",
    "kahlúa": "Kahlúa", "succo d’ananas": "pineapple juice", "purea di cocco": "coconut purée", "purea al cocco": "coconut purée",
    "rum goslings": "Goslings rum", "ginger beer": "ginger beer", "rum scuro": "dark rum",
    "spicchi di lime e arancia": "lime and orange wedges", "zucchero": "sugar", "ginger ale": "ginger ale",
    "rum scuro domenicano": "Dominican dark rum", "sciroppo al passion fruit": "passion fruit syrup",
    "sciroppo alla fragola": "strawberry syrup", "succo di lime": "lime juice", "soda al pompelmo rosa": "pink grapefruit soda",
    "menta": "mint", "havana 3": "Havana Club 3", "soda": "soda", "jack daniel’s": "Jack Daniel’s", "whisky": "whisky",
    "bitter campari": "Campari", "cedrata": "cedrata (citron soda)", "liquore alla liquirizia": "liquorice liqueur",
    "rum scuro jamaicano": "Jamaican dark rum", "liquore St. Germain": "St-Germain liqueur", "prosecco": "prosecco",
    "foglie di menta": "mint leaves", "succo di mirtillo": "blueberry juice", "spicchi di lime": "lime wedges",
}


def fail(msg):
    sys.exit("build_en.py: " + msg)


def translate_ingredients(text):
    if text in WHOLE:
        return WHOLE[text]
    out = []
    for part in text.split(", "):
        if part not in ING:
            fail("ingrediente senza traduzione: «%s» (in «%s»)" % (part, text))
        out.append(ING[part])
    return ", ".join(out)


def main():
    src = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
    s = src

    # 1. menu: traduce ingredienti e note
    a = s.index('<div class="panels">')
    b = s.index('<p class="fine">Per allergie')
    panels = re.sub(r"<p>(.*?)</p>", lambda m: "<p>" + translate_ingredients(m.group(1)) + "</p>", s[a:b])
    s = s[:a] + panels + s[b:]

    # 2. testi della pagina
    for it, en, n in TEXT:
        if s.count(it) != n:
            fail("mi aspettavo %d occorrenze, trovate %d: «%s»" % (n, s.count(it), it))
        s = s.replace(it, en)

    # 3. domande frequenti (pagina e dati strutturati)
    i = s.index('<script type="application/ld+json">') + len('<script type="application/ld+json">')
    j = s.index("</script>", i)
    data = json.loads(s[i:j])
    for q_it, a_it, q_en, a_en in FAQ:
        block = "<summary>%s</summary><p>%s</p>" % (q_it, a_it)
        if s.count(block) != 1:
            fail("domanda frequente non trovata nella pagina: «%s»" % q_it)
        s = s.replace(block, "<summary>%s</summary><p>%s</p>" % (q_en, a_en))
    for node in data["@graph"]:
        if node["@type"] == "BarOrPub":
            node["description"] = ("Cocktail bar on Strada Nuova, in the centre of Pavia, Italy: cocktails, aperitivo every day "
                                   "from 18:00 to 21:30, graduation and birthday parties.")
            node["hasMenu"] = SITE + "en/#menu"
        elif node["@type"] == "WebSite":
            node["inLanguage"] = ["it-IT", "en"]
        elif node["@type"] == "FAQPage":
            got = [(q["name"], q["acceptedAnswer"]["text"]) for q in node["mainEntity"]]
            if got != [(f[0], f[1]) for f in FAQ]:
                fail("le domande frequenti nei dati strutturati non coincidono con quelle di questo script")
            node["inLanguage"] = "en"
            node["mainEntity"] = [{"@type": "Question", "name": f[2], "acceptedAnswer": {"@type": "Answer", "text": f[3]}} for f in FAQ]
    s = s[:i] + "\n" + json.dumps(data, ensure_ascii=False, indent=1) + "\n" + s[j:]

    # 4. percorsi relativi: la pagina inglese sta in /en/
    def fix(m):
        attr, url = m.group(1), m.group(2)
        if re.match(r"(https?:|#|tel:|mailto:|\.\./)", url):
            return m.group(0)
        return '%s="../%s"' % (attr, url)
    s = re.sub(r'\b(href|src)="([^"]+)"', fix, s)
    s = re.sub(r'srcset="([^"]+)"', lambda m: 'srcset="' + ", ".join("../" + p.strip() for p in m.group(1).split(",")) + '"', s)

    body = re.sub(r'<blockquote lang="it">.*?</blockquote>', "", s.split("</head>")[1], flags=re.S)  # le recensioni restano in italiano
    leftovers = re.findall(r"[^<>]*\b(?:dalle|della|nostro|siamo|tutti i giorni)\b[^<>]*", body)
    if leftovers:
        fail("testo italiano rimasto nella pagina inglese: %r" % leftovers[:3])

    os.makedirs(os.path.join(ROOT, "en"), exist_ok=True)
    open(os.path.join(ROOT, "en", "index.html"), "w", encoding="utf-8").write(s)
    print("en/index.html aggiornato")


if __name__ == "__main__":
    main()
