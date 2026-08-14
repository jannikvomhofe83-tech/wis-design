#!/usr/bin/env python3
"""Generate the WIS Design sub-pages from the shared shell in index.html."""
import re, os

ROOT = "/Users/jannikvomhofe/Desktop/Webdesign/WIS Design"
index = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()

# Pull the shared chrome straight out of the homepage so it can never drift.
loader_to_header = re.search(r'(<!-- =+ loader -->.*?</header>)', index, re.S).group(1)
footer = re.search(r'(  <!-- =+ footer -->.*?</footer>)', index, re.S).group(1)
footer = re.sub(r'\s*<p class="footer-col-title" style="margin-top:2\.4rem".*?</div>\s*(?=\n\s*</div>)',
                '', footer, flags=re.S)
scripts = re.search(r'(<script src="js/vendor/.*?<script src="js/main\.js"></script>\n)', index, re.S).group(1)

# The loader only belongs on the homepage.
chrome = re.sub(r'<!-- =+ loader -->.*?<div class="trans"', '<div class="trans"', loader_to_header, flags=re.S)


def page(slug, title, desc, namespace, body):
    return f"""<!DOCTYPE html>
<html lang="de" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#241b12">
<link rel="canonical" href="https://wis-design.com/{slug}">
<meta property="og:url" content="https://wis-design.com/{slug}">
<meta property="og:type" content="website">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="https://wis-design.com/img/hero-see.jpg">
<meta property="og:locale" content="de_DE">
<link rel="icon" href="img/logo-dark.png">
<link rel="preload" href="fonts/archivo-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="css/fonts.css">
<link rel="stylesheet" href="css/main.css">
</head>

<body>

<a class="skip-link" href="#main">Zum Inhalt springen</a>

{chrome}

<main id="main" data-barba="wrapper">
<div data-barba="container" data-barba-namespace="{namespace}" data-header="dark">

{body}

{footer}

</div>
</main>

{scripts}<script>document.getElementById('year').textContent = new Date().getFullYear();</script>
</body>
</html>
"""


def hero(eyebrow, h1, lead, img, alt):
    return f"""  <section class="page-hero">
    <div class="page-hero-bg"><img src="img/{img}" alt="{alt}" fetchpriority="high" data-hero-push></div>
    <div class="container page-hero-inner">
      <p class="eyebrow">{eyebrow}</p>
      <h1 class="h1">{h1}</h1>
      <p class="lead">{lead}</p>
    </div>
  </section>"""


def cta():
    return """  <section class="section cta" data-unfold>
    <div class="cta-bg"><img src="img/footer-bg.jpg" alt="" loading="lazy"></div>
    <div class="container cta-inner">
      <p class="eyebrow" data-reveal="up">Ihr Projekt</p>
      <h2 class="h2" data-reveal="lines">Sprechen wir über<br>Ihr Projekt</h2>
      <p class="lead muted" style="max-width:56ch" data-reveal="up" data-delay=".15">
        Ob Yachtprojekt, Bodenbelag oder kompletter Innenausbau — schildern Sie uns Ihr Vorhaben.
        Wir melden uns kurzfristig persönlich bei Ihnen.
      </p>
      <a class="btn btn--light mt-s" data-magnetic href="kontakt.html" data-reveal="up" data-delay=".25">Kontakt aufnehmen</a>
    </div>
  </section>"""


# ---------------------------------------------------------------- leistungen
SERVICES = [
    ("boeden", "01", "Exklusive Holzböden", "l1-boeden.jpg",
     "Fischgrätparkett aus Eiche in einer Villenhalle",
     """<p class="body muted">Ob Foyer, Wohnraum, Küche oder Fitnessbereich — wir beraten Sie zur Materialwahl
     und zu dem, was in Ihrem Objekt tatsächlich möglich ist. Auf Wunsch veredeln oder restaurieren wir
     bestehende Böden.</p>
     <p class="body muted mt-s">Verzierungen, Intarsien und Sonderformate gehören zum Repertoire.
     Ein Boden mit Wiedererkennungswert — und mit einer Strapazierfähigkeit, die ihn über Jahrzehnte trägt.</p>"""),

    ("yacht", "02", "Yachtausbau", "l2-yacht.jpg",
     "Hochglänzendes Teakdeck einer Superyacht",
     """<p class="body muted">Für einen festen Stamm an Werften fertigen wir Projektarbeiten für Mega- und
     Superyachten sowie Motor- und Segelyachten aller Art. Im Schwerpunkt Hochglanzböden und
     Spezialanfertigungen im Mobiliar.</p>
     <p class="body muted mt-s">Selbstverständlich unter 100 % Diskretion. Sie haben ein Yachtprojekt und
     wünschen eine unverbindliche Erstberatung? Sprechen Sie uns an.</p>"""),

    ("moebel", "03", "Möbelmanufaktur", "l3-moebel.jpg",
     "Sideboard aus massivem Nussbaum nach Maß",
     """<p class="body muted">Sie haben feste Maße, nach denen gefertigt werden soll? Sie wünschen Ihre Möbel
     vollständig nach den Maßen und Regeln des Feng-Shui? Wir unterstützen Sie bereits in der Planung.</p>
     <p class="body muted mt-s">Vom einfachen Tisch bis zum vollständig in Holz verkleideten Zimmer mit
     eingebauten Kleiderschränken — wir realisieren das Vorhaben so, wie Sie es sich vorstellen.</p>"""),

    ("hotel", "04", "Hotels & Edelgastronomie", "l4-hotel.jpg",
     "Lobby eines Boutiquehotels mit Eichenvertäfelung",
     """<p class="body muted">Moderne Hotels und Gastronomiebetriebe setzen von Beginn an auf ein zeitgemäßes,
     einladendes Ambiente. Nur so werden aus Gästen wiederkehrende Besucher.</p>
     <p class="body muted mt-s">Wir begleiten unsere Partner seit Jahren dabei, Wohn- und Nutzraum in
     angenehmer Atmosphäre zu realisieren — vom Einzelstück bis zum kompletten Um- oder Neubau.</p>"""),

    ("privat", "05", "Private Objektausstattung", "l5-privat.jpg",
     "Chaletwohnraum mit Altholzvertäfelung und offenem Kamin",
     """<p class="body muted">Anspruchsvolle Innenarchitektur verlangt einen Partner, der Qualität,
     Termintreue und Diskretion gleichermaßen beherrscht.</p>
     <p class="body muted mt-s">Setzen Sie auf einen Betrieb, der Holz höchster
     Wertigkeit in Passform bringt und Ihr Projekt pünktlich und zur Zufriedenheit der Eigentümer vollendet.</p>"""),
]

svc_rows = "\n".join(f"""      <div class="svc-row" id="{sid}">
        <figure class="svc-media" data-reveal="clip">
          <img src="img/{img}" alt="{alt}" data-parallax="10" loading="lazy">
        </figure>
        <div class="svc-body">
          <span class="eyebrow num" data-reveal="up">{num}</span>
          <h2 class="h3" data-reveal="lines">{title}</h2>
          {text}
          <a class="link-u mt-m" href="kontakt.html" data-reveal="up">Projekt anfragen</a>
        </div>
      </div>""" for sid, num, title, img, alt, text in SERVICES)

leistungen = page(
    "leistungen.html",
    "Leistungen — WIS Design | Yachtausbau, Holzböden & Möbel nach Maß",
    "Exklusive Holzböden, Yachtausbau, Möbelmanufaktur, Hotelausstattung und private Objektausstattung — "
    "gefertigt in Handarbeit von einem Schreinermeisterbetrieb aus Bayern.",
    "leistungen",
    hero("Was wir tun", "Unsere<br>Leistungen",
         "Seit 1984 fertigen wir hochwertigste Holzarbeiten — von Superyachten der Seefahrt bis zu den "
         "schönsten Privatchalets in den Alpen.",
         "hero-leistungen.jpg", "Raumhohe Wand aus spiegelbildlich gefügtem Nussbaummaser-Furnier")
    + f"""

  <section class="section bg-cream">
    <div class="container">
{svc_rows}
    </div>
  </section>


  <section class="section bg-wood">
    <div class="container">
      <div class="sec-head">
        <p class="eyebrow" data-reveal="up">Werkstoff</p>
        <h2 class="h2" data-reveal="words">Das Material<br>entscheidet</h2>
        <p class="lead muted mt-m" style="max-width:56ch" data-reveal="up" data-delay=".15">
          Jedes Furnierblatt und jede Bohle wählen wir selbst aus — nach Maserung, Farbe und
          Charakter. Das Holz bestimmt, wie ein Raum sich in dreißig Jahren anfühlt.
        </p>
      </div>

      <div class="mat-grid mt-l" data-reveal="stagger">
        <figure class="mat-card">
          <div class="mat-media"><img src="img/mat-eiche.jpg" alt="Makro einer geräucherten Eichenbohle mit offener Porenstruktur" loading="lazy" data-parallax="8"></div>
          <figcaption>
            <span class="num">01</span>
            <span class="mat-title">Eiche</span>
            <p class="body muted">Geräuchert, gebürstet oder geseift. Der Klassiker für Böden und Vertäfelung —
            hart, ruhig und über Generationen belastbar.</p>
          </figcaption>
        </figure>
        <figure class="mat-card">
          <div class="mat-media"><img src="img/mat-nussbaum.jpg" alt="Makro von Nussbaummaser-Furnier mit dichter Maserung" loading="lazy" data-parallax="8"></div>
          <figcaption>
            <span class="num">02</span>
            <span class="mat-title">Nussbaum</span>
            <p class="body muted">Warm, tief und lebendig. Als Maserfurnier spiegelbildlich gefügt, entsteht
            aus einem Stamm eine durchgehende Zeichnung über die ganze Wand.</p>
          </figcaption>
        </figure>
        <figure class="mat-card">
          <div class="mat-media"><img src="img/mat-makassar.jpg" alt="Makro von Makassar-Ebenholz mit dunkler Streifenzeichnung" loading="lazy" data-parallax="8"></div>
          <figcaption>
            <span class="num">03</span>
            <span class="mat-title">Makassar</span>
            <p class="body muted">Das Material des Yachtbaus. Dramatisch gestreift, hochglanzpoliert —
            und in der Verarbeitung kompromisslos anspruchsvoll.</p>
          </figcaption>
        </figure>
      </div>
    </div>
  </section>

  <section class="section bg-cream">
    <div class="container">
      <div class="sec-head">
        <p class="eyebrow" data-reveal="up">Ablauf</p>
        <h2 class="h2" data-reveal="lines">Von der Idee<br>zur Übergabe</h2>
      </div>
      <ol class="steps mt-l" data-reveal="stagger">
        <li class="step">
          <span class="num">01</span>
          <h3 class="h4">Erstgespräch</h3>
          <p class="body muted">Wir hören zu, sehen uns das Objekt an und sagen offen, was sinnvoll ist —
          und was nicht. Unverbindlich.</p>
        </li>
        <li class="step">
          <span class="num">02</span>
          <h3 class="h4">Entwurf &amp; Muster</h3>
          <p class="body muted">Zeichnung, Materialauswahl und Musterstücke zum Anfassen. Erst wenn das
          Muster überzeugt, geht es weiter.</p>
        </li>
        <li class="step">
          <span class="num">03</span>
          <h3 class="h4">Fertigung</h3>
          <p class="body muted">Im eigenen Atelier in Sauerlach. Jedes Stück geht über die Bank eines
          Meisters, nicht über ein Fließband.</p>
        </li>
        <li class="step">
          <span class="num">04</span>
          <h3 class="h4">Montage</h3>
          <p class="body muted">Durch das eigene Team — in München, in Kitzbühel oder an der Werft
          in Bremen oder Ancona.</p>
        </li>
      </ol>
    </div>
  </section>

  <section class="section bg-sand">
    <div class="container container--narrow">
      <div class="sec-head">
        <p class="eyebrow" data-reveal="up">Häufige Fragen</p>
        <h2 class="h2" data-reveal="lines">Bevor Sie anfragen</h2>
      </div>

      <div class="acc mt-l" data-reveal="up">
        <div class="acc-item">
          <button class="acc-head" type="button">
            <span class="acc-title">In welchen Regionen arbeiten Sie?</span>
            <span class="acc-icon"></span>
          </button>
          <div class="acc-body"><div class="acc-body-inner">
            <p class="body muted">Unser Kerngebiet ist der D-A-CH-Raum. Darüber hinaus arbeiten wir regelmäßig
            in Italien, den Niederlanden und dem Vereinigten Königreich — im Yachtausbau ohnehin dort,
            wo die Werft liegt.</p>
          </div></div>
        </div>
        <div class="acc-item">
          <button class="acc-head" type="button">
            <span class="acc-title">Übernehmen Sie auch kleinere Arbeiten?</span>
            <span class="acc-icon"></span>
          </button>
          <div class="acc-body"><div class="acc-body-inner">
            <p class="body muted">Ja. Neben Luxusausstattung und Spezialanfertigung fertigen wir auch
            einfache Böden und klassische Schreinerarbeiten für unseren gewachsenen Kundenkreis.</p>
          </div></div>
        </div>
        <div class="acc-item">
          <button class="acc-head" type="button">
            <span class="acc-title">Wie läuft ein Projekt bei Ihnen ab?</span>
            <span class="acc-icon"></span>
          </button>
          <div class="acc-body"><div class="acc-body-inner">
            <p class="body muted">In vier Schritten: Materialauswahl, Planung und Detailzeichnung,
            Fertigung in unserer Werkstatt in Sauerlach und Montage vor Ort durch unser eigenes Team.
            Sie haben durchgehend einen Ansprechpartner.</p>
          </div></div>
        </div>
        <div class="acc-item">
          <button class="acc-head" type="button">
            <span class="acc-title">Arbeiten Sie diskret?</span>
            <span class="acc-icon"></span>
          </button>
          <div class="acc-body"><div class="acc-body-inner">
            <p class="body muted">Absolut. Gerade im Yachtbau und bei privaten Anwesen arbeiten wir unter
            vollständiger Verschwiegenheit. Namen von Eignern und Objekten nennen wir grundsätzlich nicht.</p>
          </div></div>
        </div>
      </div>
    </div>
  </section>

""" + cta())

# ---------------------------------------------------------------- referenzen
PROJECTS = [
    ("Eignersuite, Superyacht", "Niederlande", "ref-yacht-suite.jpg",
     "Eignersuite einer Superyacht mit Nussbaum-Maserfurnier",
     "Gebogene Maserfurnierwand, spiegelbildlich zusammengesetzt, mit integrierter indirekter Beleuchtung."),
    ("Treppenanlage, Stadtvilla", "München", "ref-villa-stair.jpg",
     "Freitragende Eichentreppe in einer Stadtvilla",
     "Massive Eichenstufen, freitragend aus der Wand geführt, mit schlankem Handlauf aus brüniertem Stahl."),
    ("Chaletausbau", "Kitzbühel", "ref-chalet.jpg",
     "Chalet-Esszimmer mit Altholzvertäfelung",
     "Wand- und Deckenverkleidung aus gebürstetem Altholz, dazu ein Esstisch aus massiver Eiche nach Maß."),
    ("Restaurant, Boutiquehotel", "Tegernsee", "ref-hotel-restaurant.jpg",
     "Restaurant eines Boutiquehotels mit Eichenbänken",
     "Gebogene Bankanlage in Eiche, Lamellendecke und Einbauten — geplant und montiert im laufenden Betrieb."),
    ("Penthouse-Ausbau", "Bayern", "ref-penthouse.jpg",
     "Penthouse-Wohnraum mit Eichendielen und Bibliothekswand",
     "Geölte Eichendielen in Überlänge und eine raumhohe Bibliothekswand, fugenlos in den Baukörper eingepasst."),
    ("Skylounge-Bar, Superyacht", "Ancona", "ref-yacht-bar.jpg",
     "Skylounge-Bar einer Superyacht mit gebogener Makassar-Front",
     "Gebogene Front aus Makassar-Ebenholz mit Bronzefußleiste und hinterleuchteten Onyxregalen."),
    ("Konferenzbereich, Kanzlei", "München", "ref-kanzlei.jpg",
     "Konferenzraum einer Kanzlei mit kannelierter Eichenvertäfelung",
     "Massiver Nussbaumtisch und kannelierte Eichenvertäfelung mit flächenbündig integrierter Bronzeleiste."),
]

ref_cards = "\n".join(f"""        <div class="ref-card" data-reveal="up">
          <span class="ref-card-img"><img src="img/{img}" alt="{alt}" loading="lazy"></span>
          <span class="ref-card-meta">
            <span class="ref-card-title">{title}</span>
            <span class="num muted">{place}</span>
          </span>
          <p class="body muted mt-s" style="max-width:46ch">{desc}</p>
        </div>""" for title, place, img, alt, desc in PROJECTS)

YARDS = ["Lürssen Werft · Bremen", "HDW · Kiel", "De Vries Scheepsbouw · Makkum",
         "Royal Van Lent · Kaag", "Damen Yachting · Vlissingen", "Oceanco · Alblasserdam",
         "ISA Shipyard · Ancona", "Pendik Naval · Istanbul", "Pendennis · Falmouth"]
yard_cells = "\n".join(f"""        <div class="partner">
          <span class="partner-name">{y.split(' · ')[0]}</span>
          <span class="partner-meta">{y.split(' · ')[1]}</span>
        </div>""" for y in YARDS)

PARTNERS = ["Wimmer GmbH", "Vedder GmbH", "Arnold Möbelmanufaktur", "Der GERG",
            "Schotten & Hansen", "Exclusive Living", "Tegernseer Dielenwerk", "MUWI Architekturbüro"]
partner_cells = "\n".join(f"""        <div class="partner"><span class="partner-name">{p}</span></div>"""
                          for p in PARTNERS)

referenzen = page(
    "referenzen.html",
    "Referenzen — WIS Design | Projekte für Werften, Villen und Chalets",
    "Referenzprojekte von WIS Design: Superyachten europäischer Werften, Villen, Chalets, Hotels und "
    "Penthouses in München, Tegernsee, Kitzbühel, St. Moritz und Monaco.",
    "referenzen",
    hero("Ausgewählte Projekte", "Referenzen",
         "Was unsere Arbeit auszeichnet, sind Material, Fügung und Detail. Die folgenden "
         "Darstellungen zeigen Machart und Niveau — konkrete Kundenobjekte zeigen und "
         "nennen wir aus Diskretion nicht.",
         "hero-referenzen.jpg", "Oberdeck einer Superyacht mit hochglänzendem Teakboden in der Dämmerung")
    + f"""

  <section class="section bg-cream">
    <div class="container">
      <div class="ref-grid">
{ref_cards}
      </div>
    </div>
  </section>


  <section class="section bg-wood">
    <div class="container">
      <div class="sec-head">
        <p class="eyebrow" data-reveal="up">Leistungstiefe</p>
        <h2 class="h2" data-reveal="words">Was in einem<br>Projekt steckt</h2>
        <p class="lead muted mt-m" style="max-width:58ch" data-reveal="up" data-delay=".15">
          Zwischen erstem Aufma&szlig; und &Uuml;bergabe liegen bei einem Yachtinterieur regelm&auml;&szlig;ig
          neun bis achtzehn Monate. Was dabei durch unsere H&auml;nde geht:
        </p>
      </div>

      <div class="stats mt-l" data-reveal="stagger">
        <div class="stat">
          <span class="stat-num" data-count="18" data-suffix=" Mon.">18 Mon.</span>
          <span class="stat-label">L&auml;ngste Projektlaufzeit</span>
        </div>
        <div class="stat">
          <span class="stat-num" data-count="24" data-suffix="+">24+</span>
          <span class="stat-label">Holzarten im Lager</span>
        </div>
        <div class="stat">
          <span class="stat-num" data-count="1400" data-suffix="">1400</span>
          <span class="stat-label">Quadratmeter Furnier pro Yacht</span>
        </div>
        <div class="stat">
          <span class="stat-num">0,1</span>
          <span class="stat-label">Millimeter Fugentoleranz</span>
        </div>
      </div>
    </div>
  </section>

  <section class="section bg-sand">
    <div class="container">
      <div class="sec-head">
        <p class="eyebrow" data-reveal="up">Yachtausbau</p>
        <h2 class="h2" data-reveal="lines">Werften, auf deren<br>Yachten wir arbeiten</h2>
        <p class="body muted" data-reveal="up" data-delay=".15">
          Unser Yachtausbau findet auf den unterschiedlichsten Yachten dieser Werften statt.
        </p>
      </div>
      <div class="partners mt-l" data-reveal="up">
{yard_cells}
      </div>
    </div>
  </section>

  <section class="section bg-cream">
    <div class="container">
      <div class="sec-head">
        <p class="eyebrow" data-reveal="up">Gemeinsam realisiert</p>
        <h2 class="h2" data-reveal="lines">Partnerunternehmen</h2>
        <p class="body muted" data-reveal="up" data-delay=".15">
          Villen, Privathäuser, Penthouses, Kanzleien, Arztpraxen, Hotels und Geschäftsräume —
          verwirklicht mit und für diese Häuser.
        </p>
      </div>
      <div class="partners mt-l" data-reveal="up">
{partner_cells}
      </div>

      <div class="sec-head mt-l">
        <p class="eyebrow" data-reveal="up">Wo wir gebaut haben</p>
        <p class="lead" style="max-width:78ch" data-reveal="up" data-delay=".1">
          München · Feldafing · Gräfelfing · Kassel · Erlangen · Ingolstadt · Grünwald · Irschenberg ·
          Tegernsee · Rosenheim · Bad Wimpfen · Berlin · Potsdam · Zermatt · St. Moritz · Zürich ·
          Genf · Liechtenstein · Moskau · Istanbul · Wien · Kitzbühel · Aurach · Kirchberg ·
          Salzburg · Monaco
        </p>
      </div>
    </div>
  </section>

""" + cta())

# ------------------------------------------------------------------ ueber uns
ueber = page(
    "ueber-uns.html",
    "Über uns — WIS Design | Schreinermeisterbetrieb seit 1984",
    "WIS Design ist ein Schreinermeisterbetrieb mit langjähriger Erfahrung in Luxusausstattung und "
    "Spezialanfertigung. Geleitet von Schreinermeister Christian Widmann.",
    "ueber-uns",
    hero("Über uns", "Aus Liebe<br>zum Holz",
         "Ein Schreinermeisterbetrieb mit langjähriger Erfahrung in der Luxusausstattung "
         "und Spezialanfertigung — für Märkte jenseits des Mainstreams.",
         "hero-ueberuns.jpg", "Lichtdurchflutete Ausstellungshalle mit sortiertem Edelholzlager")
    + """

  <section class="section bg-cream">
    <div class="container container--narrow">
      <div class="sec-head">
        <p class="eyebrow" data-reveal="up">Unser Ziel</p>
        <h2 class="h2" data-reveal="lines">Die Schaffung eines<br>Lebensraumes zum<br>Wohlfühlen</h2>
        <p class="body muted" data-reveal="up" data-delay=".15">
          Der professionelle Yachtenbau, die High-End-Immobilienentwicklung und die Ausstattung
          exklusiver Privatanwesen sind die Metiers unserer Wahl. Gerne fertigen wir aber auch
          einfache Böden und Schreinereiarbeiten für unseren lieb gewonnenen Kundenkreis im
          D-A-CH-Bereich, in Italien, dem United Kingdom sowie den Niederlanden.
        </p>
        <p class="body muted" data-reveal="up" data-delay=".2">
          Unser Unternehmen stellt dabei höchste Ansprüche an die Verarbeitung und die Qualität
          der Ergebnisse. Nur so ist es uns möglich, über Jahre hinweg dem Anspruch unserer Kunden
          nach dem perfekten Ergebnis gerecht zu werden.
        </p>
      </div>
    </div>
  </section>

  <section class="bleed">
    <img src="img/tab4-montage.jpg" alt="Fertig montierte Wandvert&auml;felung aus spiegelbildlich gef&uuml;gtem Nussbaumfurnier" data-parallax="16" loading="lazy">
    <div class="bleed-scrim"></div>
    <div class="container bleed-caption">
      <p class="eyebrow" data-reveal="up">Anspruch</p>
      <p class="h3 mt-s" data-reveal="lines">
        Wir liefern nicht ab.<br>Wir &uuml;bergeben.
      </p>
    </div>
  </section>

  <section class="section bg-sand">
    <div class="container">
      <div class="story">

        <div class="story-row">
          <div class="story-txt">
            <p class="eyebrow" data-reveal="up">Betriebsleitung</p>
            <h3 class="h3 mt-s" data-reveal="lines">Christian Widmann</h3>
            <p class="body mt-m muted" data-reveal="up" data-delay=".15">
              Schreinermeister, geprüft 1984, leitet den Betrieb WIS Design im operativen Projektgeschäft.
              Seine Fähigkeit, die Schreinerkunst zur Perfektion zu führen und dabei gleichzeitig
              lösungsorientiert sowie kostenbewusst zu arbeiten, zeichnet ihn im Bereich des
              Holzhandwerks besonders aus.
            </p>
            <p class="body mt-s muted" data-reveal="up" data-delay=".2">
              Ein Vorausdenken sowie der richtige logistische Ansatz bei Projektplanung und
              Projektabwicklung sind so für jedes Kundenprojekt umfassend gewährleistet.
            </p>
          </div>
          <figure class="story-img" data-reveal="clip">
            <img src="img/intro-detail.jpg" alt="Hände eines Schreinermeisters beim Hobeln" data-parallax="10" loading="lazy">
          </figure>
        </div>

        <div class="story-row story-row--flip">
          <div class="story-txt">
            <p class="eyebrow" data-reveal="up">Das Team</p>
            <h3 class="h3 mt-s" data-reveal="lines">Derselbe Anspruch,<br>an jeder Bank</h3>
            <p class="body mt-m muted" data-reveal="up" data-delay=".15">
              Unsere Mitarbeiter und alle, die mit und für uns arbeiten, haben denselben Anspruch:
              die Handwerksleistung in Perfektion an den Kunden zu übergeben.
            </p>
            <p class="body mt-s muted" data-reveal="up" data-delay=".2">
              100 % Handarbeit, made in Germany. Echte Handwerkskunst aus Bayern.
            </p>
          </div>
          <figure class="story-img" data-reveal="clip">
            <img src="img/story-detail.jpg" alt="Gehrungsfuge in Nussbaum mit Messingintarsie" data-parallax="10" loading="lazy">
          </figure>
        </div>

      </div>
    </div>
  </section>

  <section class="section bg-wood">
    <div class="container container--narrow quote">
      <figure>
        <blockquote data-reveal="lines">
          &bdquo;Wir finden Lösungen, wo andere aufgeben. Wir gehen Wege, die andere nicht betreten.&ldquo;
        </blockquote>
        <figcaption class="eyebrow" data-reveal="up" data-delay=".2">Unsere Philosophie</figcaption>
      </figure>
    </div>
  </section>


  <section class="section bg-cream">
    <div class="container">
      <div class="sec-head">
        <p class="eyebrow" data-reveal="up">Vier Jahrzehnte</p>
        <h2 class="h2" data-reveal="words">Der Weg hierher</h2>
      </div>

      <div class="miles mt-l" data-reveal="stagger">
        <div class="mile">
          <span class="mile-year">1984</span>
          <div class="mile-body">
            <span class="mile-title">Der Meisterbrief</span>
            <p class="body muted">Christian Widmann legt die Meisterpr&uuml;fung im Schreinerhandwerk ab.
            Aus der Prüfungsarbeit wird ein Betrieb.</p>
          </div>
        </div>
        <div class="mile">
          <span class="mile-year">1990er</span>
          <div class="mile-body">
            <span class="mile-title">Vom Boden zum Innenausbau</span>
            <p class="body muted">Aus Parkettarbeiten f&uuml;r Privatkunden wird der komplette Innenausbau —
            Vert&auml;felung, Einbauten und Mobiliar aus einer Hand.</p>
          </div>
        </div>
        <div class="mile">
          <span class="mile-year">2000er</span>
          <div class="mile-body">
            <span class="mile-title">Die erste Werft</span>
            <p class="body muted">Der Einstieg in den Yachtausbau. Hochglanzb&ouml;den und Sonderanfertigungen
            f&uuml;r Werften in Deutschland, den Niederlanden und Italien.</p>
          </div>
        </div>
        <div class="mile">
          <span class="mile-year">2010er</span>
          <div class="mile-body">
            <span class="mile-title">Alpen und Metropolen</span>
            <p class="body muted">Chalets in Kitzb&uuml;hel, St.&nbsp;Moritz und Zermatt, Stadtvillen in M&uuml;nchen,
            Berlin und Wien — h&auml;ufig gemeinsam mit renommierten Innenarchitekturb&uuml;ros.</p>
          </div>
        </div>
        <div class="mile">
          <span class="mile-year">Heute</span>
          <div class="mile-body">
            <span class="mile-title">Zwei Standorte, ein Anspruch</span>
            <p class="body muted">Planung und Verwaltung in Irschenberg, Fertigung in Sauerlach.
            Klein genug, dass jedes St&uuml;ck &uuml;ber die Bank eines Meisters geht.</p>
          </div>
        </div>
      </div>
    </div>
  </section>

  <section class="section bg-espresso">
    <div class="container">
      <div class="story-row">
        <figure class="story-img" data-reveal="clip">
          <img src="img/atelier-veneers.jpg" alt="Furnierlager mit sortierten Bl&auml;ttern aus Nussbaummaser, Olivesche und Makassar" loading="lazy" data-parallax="12">
        </figure>
        <div class="story-txt">
          <p class="eyebrow" data-reveal="up">Das Lager</p>
          <h3 class="h3 mt-s" data-reveal="lines">Vierundzwanzig<br>Holzarten</h3>
          <p class="body muted mt-m" data-reveal="up" data-delay=".15">
            Furniere kauft man nicht nach Bedarf, sondern wenn der Stamm gut ist. Wir legen
            ganze Partien ein und lagern sie, bis das passende Projekt kommt — nur so l&auml;sst sich
            eine Wand aus einem einzigen Stamm spiegelbildlich f&uuml;gen.
          </p>
          <a class="link-u mt-m" href="leistungen.html" data-reveal="up" data-delay=".25">Unsere Leistungen</a>
        </div>
      </div>
    </div>
  </section>

  <section class="section bg-cream">
    <div class="container">
      <div class="sec-head">
        <p class="eyebrow" data-reveal="up">Zwei Standorte</p>
        <h2 class="h2" data-reveal="lines">Planung und<br>Produktion</h2>
      </div>
      <div class="loc-grid mt-l" data-reveal="stagger">
        <div class="loc-card">
          <h3 class="h4">Büro & Verwaltung</h3>
          <address>
            Loiderdinger Str. 5<br>83737 Irschenberg<br><br>
            <a href="tel:+498062800469">Telefon 08062 800469</a>
            <a href="mailto:info@wis-design.com">info@wis-design.com</a>
          </address>
        </div>
        <div class="loc-card">
          <h3 class="h4">Werkstatt & Produktion</h3>
          <address>
            Oberhamer Str. 21<br>82054 Sauerlach / Arget
          </address>
        </div>
      </div>
    </div>
  </section>

""" + cta())

# -------------------------------------------------------------------- kontakt
kontakt = page(
    "kontakt.html",
    "Kontakt — WIS Design | Schreinerei Irschenberg & Sauerlach",
    "Kontaktieren Sie WIS Design: Büro Irschenberg, Werkstatt Sauerlach. "
    "Telefon 08062 800469, info@wis-design.com.",
    "kontakt",
    hero("Kontakt", "Sprechen wir<br>über Ihr Projekt",
         "Schildern Sie uns Ihr Vorhaben — wir melden uns kurzfristig persönlich "
         "mit einer ersten Einschätzung.",
         "hero-kontakt.jpg", "Atelier von WIS Design in der Abenddämmerung vor dem Alpenvorland")
    + """

  <section class="section bg-cream">
    <div class="container">
      <div class="story-row">
        <div class="story-txt">
          <p class="eyebrow" data-reveal="up">Anfrage</p>
          <h2 class="h3 mt-s" data-reveal="lines">Erzählen Sie uns<br>von Ihrem Projekt</h2>
          <p class="body mt-m muted" data-reveal="up" data-delay=".1">
            Je mehr wir wissen, desto konkreter können wir antworten: Art des Objekts, ungefährer
            Umfang, gewünschtes Material und Ihr Zeitrahmen.
          </p>

          <!-- Backend anbinden: data-endpoint="https://formspree.io/f/XXXX" method="post" ergänzen.
               Solange leer, öffnet das Formular das E-Mail-Programm mit fertiger Anfrage. -->
          <form class="form mt-m" data-form data-endpoint="" data-reveal="up" data-delay=".15">
            <div class="form-row">
              <div class="field">
                <label for="name">Name</label>
                <input id="name" name="name" type="text" autocomplete="name" required>
              </div>
              <div class="field">
                <label for="email">E-Mail</label>
                <input id="email" name="email" type="email" autocomplete="email" required>
              </div>
            </div>
            <div class="form-row">
              <div class="field">
                <label for="phone">Telefon (optional)</label>
                <input id="phone" name="phone" type="tel" autocomplete="tel">
              </div>
              <div class="field">
                <label for="topic">Projektart</label>
                <select id="topic" name="topic">
                  <option>Exklusive Holzböden</option>
                  <option>Yachtausbau</option>
                  <option>Möbelmanufaktur</option>
                  <option>Hotels & Edelgastronomie</option>
                  <option>Private Objektausstattung</option>
                  <option>Sonstiges</option>
                </select>
              </div>
            </div>
            <div class="field">
              <label for="msg">Ihr Projekt</label>
              <textarea id="msg" name="msg" rows="5" required></textarea>
            </div>
            <div>
              <button class="btn btn--solid" type="submit">Anfrage senden</button>
              <p class="form-note mt-s">
                Ihre Angaben verwenden wir ausschließlich zur Bearbeitung Ihrer Anfrage.
                Wie wir mit Ihren Daten umgehen, lesen Sie in der
                <a href="datenschutz.html" style="text-decoration:underline">Datenschutzerklärung</a>.
              </p>
              <p class="form-status mt-s" role="status"></p>
            </div>
          </form>
        </div>

        <figure class="story-img" data-reveal="clip">
          <img src="img/l2-yacht.jpg" alt="Hochglänzendes Teakdeck einer Yacht" data-parallax="10" loading="lazy">
        </figure>
      </div>
    </div>
  </section>

  <section class="section bg-sand">
    <div class="container">
      <div class="loc-grid" data-reveal="stagger">
        <div class="loc-card">
          <h3 class="h4">Büro & Verwaltung</h3>
          <address>
            Loiderdinger Str. 5<br>83737 Irschenberg<br><br>
            <a href="tel:+498062800469">Telefon 08062 800469</a>
            <span class="muted">Fax 08062 800420</span>
            <a href="mailto:info@wis-design.com">info@wis-design.com</a>
          </address>
        </div>
        <div class="loc-card">
          <h3 class="h4">Werkstatt & Produktion</h3>
          <address>
            Oberhamer Str. 21<br>82054 Sauerlach / Arget<br><br>
            <span class="muted">Besuche nach Vereinbarung</span>
          </address>
        </div>
      </div>
    </div>
  </section>
""")

for name, html in [("leistungen.html", leistungen), ("referenzen.html", referenzen),
                   ("ueber-uns.html", ueber), ("kontakt.html", kontakt)]:
    with open(os.path.join(ROOT, name), "w", encoding="utf-8") as fh:
        fh.write(html)
    print(f"wrote {name}  ({len(html)//1024} KB)")


# ------------------------------------------------------------------- legal
def legal(slug, title, h1, lead, body):
    return page(slug, f"{h1} — WIS Design", lead, slug.replace('.html',''),
        f"""  <section class="page-hero" style="min-height:clamp(34rem,44svh,48rem)">
    <div class="page-hero-bg"><img src="img/footer-bg.jpg" alt=""></div>
    <div class="container page-hero-inner">
      <p class="eyebrow">Rechtliches</p>
      <h1 class="h1" data-reveal="lines" style="font-size:var(--fs-h2)">{h1}</h1>
    </div>
  </section>

  <section class="section bg-cream">
    <div class="container container--narrow legal-doc" data-reveal="up">
{body}
    </div>
  </section>
""")


TODO = ('<mark style="background:#f5e2c2;padding:.1em .4em">bitte ergänzen</mark>')

impressum = legal("impressum.html", "Impressum", "Impressum",
  "Impressum und Anbieterkennzeichnung von WIS Design, Irschenberg.",
  f"""      <h2 class="h4">Angaben gemäß § 5 DDG</h2>
      <p class="body mt-s">
        WIS Design &mdash; Rechtsform: {TODO}<br>
        Inhaber / vertreten durch: Christian Widmann, Schreinermeister<br>
        Loiderdinger Str. 5<br>
        83737 Irschenberg<br>
        Deutschland
      </p>

      <h2 class="h4 mt-l">Kontakt</h2>
      <p class="body mt-s">
        Telefon: <a href="tel:+498062800469">08062 800469</a><br>
        Telefax: 08062 800420<br>
        E-Mail: <a href="mailto:info@wis-design.com">info@wis-design.com</a>
      </p>

      <h2 class="h4 mt-l">Werkstatt &amp; Produktion</h2>
      <p class="body mt-s">
        Oberhamer Str. 21<br>
        82054 Sauerlach / Arget
      </p>

      <h2 class="h4 mt-l">Berufsrechtliche Angaben</h2>
      <p class="body mt-s">
        Gesetzliche Berufsbezeichnung: Schreinermeister (verliehen in der Bundesrepublik Deutschland)<br>
        Zuständige Handwerkskammer: Handwerkskammer für München und Oberbayern, Max-Joseph-Str. 4, 80333 München<br>
        Eintragung in der Handwerksrolle: {TODO}<br>
        Es gelten die Handwerksordnung (HwO) sowie die Berufsordnung der Handwerkskammer.
        Einsehbar unter <a href="https://www.gesetze-im-internet.de/hwo/" rel="noopener" target="_blank" style="text-decoration:underline">gesetze-im-internet.de/hwo</a>.
      </p>

      <h2 class="h4 mt-l">Umsatzsteuer-Identifikationsnummer</h2>
      <p class="body mt-s">Gemäß § 27 a Umsatzsteuergesetz: {TODO}</p>

      <h2 class="h4 mt-l">Verantwortlich für den Inhalt nach § 18 Abs. 2 MStV</h2>
      <p class="body mt-s">Christian Widmann, Anschrift wie oben.</p>

      <h2 class="h4 mt-l">EU-Streitschlichtung</h2>
      <p class="body mt-s">
        Die Europäische Kommission stellt eine Plattform zur Online-Streitbeilegung bereit:
        <a href="https://ec.europa.eu/consumers/odr/" rel="noopener" target="_blank" style="text-decoration:underline">ec.europa.eu/consumers/odr</a>.
        Wir sind nicht bereit und nicht verpflichtet, an Streitbeilegungsverfahren vor einer
        Verbraucherschlichtungsstelle teilzunehmen.
      </p>

      <h2 class="h4 mt-l">Haftung für Inhalte und Links</h2>
      <p class="body mt-s">
        Als Diensteanbieter sind wir für eigene Inhalte auf diesen Seiten nach den allgemeinen Gesetzen
        verantwortlich. Wir sind jedoch nicht verpflichtet, übermittelte oder gespeicherte fremde
        Informationen zu überwachen. Unser Angebot enthält Links zu externen Websites Dritter, auf deren
        Inhalte wir keinen Einfluss haben. Für diese fremden Inhalte ist stets der jeweilige Anbieter
        verantwortlich. Bei Bekanntwerden von Rechtsverletzungen entfernen wir derartige Links umgehend.
      </p>

      <h2 class="h4 mt-l">Urheberrecht</h2>
      <p class="body mt-s">
        Die durch die Seitenbetreiber erstellten Inhalte und Werke auf diesen Seiten unterliegen dem
        deutschen Urheberrecht. Beiträge Dritter sind als solche gekennzeichnet.
      </p>
      <p class="body mt-s muted">
        Hinweis zur Bildsprache: Ein Teil der auf dieser Website gezeigten Abbildungen ist eine
        Visualisierung zur Darstellung von Materialität und Gestaltungsniveau. Konkrete Kundenobjekte
        werden aus Gründen der Diskretion nicht abgebildet.
      </p>""")

datenschutz = legal("datenschutz.html", "Datenschutz", "Datenschutz&shy;erklärung",
  "Datenschutzerklärung von WIS Design gemäß DSGVO.",
  f"""      <h2 class="h4">1. Verantwortlicher</h2>
      <p class="body mt-s">
        WIS Design, Inhaber Christian Widmann<br>
        Loiderdinger Str. 5, 83737 Irschenberg<br>
        Telefon <a href="tel:+498062800469">08062 800469</a> · <a href="mailto:info@wis-design.com">info@wis-design.com</a>
      </p>

      <h2 class="h4 mt-l">2. Hosting und Server-Logfiles</h2>
      <p class="body mt-s">
        Beim Aufruf dieser Website erhebt der Hosting-Anbieter automatisch Informationen, die Ihr Browser
        übermittelt (Server-Logfiles): Browsertyp und -version, verwendetes Betriebssystem, Referrer-URL,
        Hostname des zugreifenden Rechners, Uhrzeit der Serveranfrage und IP-Adresse. Rechtsgrundlage ist
        Art. 6 Abs. 1 lit. f DSGVO; unser berechtigtes Interesse liegt im technisch fehlerfreien und
        sicheren Betrieb der Website. Die Daten werden nach {TODO} Tagen gelöscht.
      </p>
      <p class="body mt-s">Hosting-Anbieter: {TODO}</p>

      <h2 class="h4 mt-l">3. Kontaktaufnahme und Anfrageformular</h2>
      <p class="body mt-s">
        Wenn Sie uns per Formular, E-Mail oder Telefon kontaktieren, verarbeiten wir die von Ihnen
        mitgeteilten Daten (Name, E-Mail-Adresse, ggf. Telefonnummer, Projektart und Ihre Nachricht)
        zur Bearbeitung Ihrer Anfrage. Rechtsgrundlage ist Art. 6 Abs. 1 lit. b DSGVO, soweit die Anfrage
        auf den Abschluss eines Vertrages gerichtet ist, im Übrigen Art. 6 Abs. 1 lit. f DSGVO. Wir löschen
        diese Daten, sobald sie für den Zweck der Erhebung nicht mehr erforderlich sind und keine
        gesetzlichen Aufbewahrungsfristen entgegenstehen.
      </p>

      <h2 class="h4 mt-l">4. Schriftarten und externe Dienste</h2>
      <p class="body mt-s">
        Diese Website bindet keine externen Schriften, Skripte oder Content-Delivery-Netzwerke ein.
        Die Schriftart „Archivo“ sowie sämtliche Programmbibliotheken werden ausschließlich von
        unserem eigenen Server ausgeliefert. Beim Besuch dieser Website findet dadurch keine
        Datenübermittlung an Google, jsDelivr oder andere Dritte statt.
      </p>

      <h2 class="h4 mt-l">5. Cookies</h2>
      <p class="body mt-s">
        Diese Website setzt keine Tracking- oder Marketing-Cookies. Für die Sprachauswahl und die
        einmalige Anzeige der Startanimation werden Angaben ausschließlich lokal in Ihrem Browser
        (localStorage / sessionStorage) gespeichert und nicht an uns übertragen.
      </p>

      <h2 class="h4 mt-l">6. Ihre Rechte</h2>
      <p class="body mt-s">
        Sie haben das Recht auf Auskunft (Art. 15 DSGVO), Berichtigung (Art. 16), Löschung (Art. 17),
        Einschränkung der Verarbeitung (Art. 18), Datenübertragbarkeit (Art. 20) sowie ein
        Widerspruchsrecht gegen Verarbeitungen auf Grundlage von Art. 6 Abs. 1 lit. f DSGVO (Art. 21).
        Eine erteilte Einwilligung können Sie jederzeit mit Wirkung für die Zukunft widerrufen.
      </p>
      <p class="body mt-s">
        Ihnen steht ferner ein Beschwerderecht bei einer Aufsichtsbehörde zu, für uns:
        Bayerisches Landesamt für Datenschutzaufsicht (BayLDA), Promenade 18, 91522 Ansbach.
      </p>

      <h2 class="h4 mt-l">7. SSL-/TLS-Verschlüsselung</h2>
      <p class="body mt-s">
        Diese Seite nutzt aus Sicherheitsgründen eine SSL-/TLS-Verschlüsselung. Eine verschlüsselte
        Verbindung erkennen Sie an „https://“ in der Adresszeile Ihres Browsers.
      </p>

      <p class="body mt-l muted">Stand: {TODO}</p>""")

for name, html in [("impressum.html", impressum), ("datenschutz.html", datenschutz)]:
    with open(os.path.join(ROOT, name), "w", encoding="utf-8") as fh:
        fh.write(html)
    print(f"wrote {name}  ({len(html)//1024} KB)")
