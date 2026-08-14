# WIS Design — Website

Statische Website (HTML/CSS/JS), kein Build-Schritt, kein Node nötig zum Betrieb.
Aufbau, Struktur und Animationssprache orientieren sich an der Referenz kudanil.com
(Webflow + GSAP + Lenis + Barba); hier nachgebaut in Vanilla-Technik.

**Alle Dateien liegen lokal.** Es werden keine Google Fonts, keine CDNs und keine
sonstigen Drittanbieter geladen — die Seite funktioniert vollständig offline und
überträgt keine Besucherdaten an Dritte.

## Lokal ansehen

```bash
cd "WIS Design"
python3 serve.py
# → http://localhost:8788
```

**Bitte `serve.py` benutzen, nicht `python3 -m http.server`.** Der eingebaute Server
beantwortet nur eine Anfrage gleichzeitig; während der Browser noch Bilder lädt, bleibt
ein Klick auf einen Link hängen und die Seite scheint erst nach dem Aktualisieren zu
laden. `serve.py` ist threaded und liefert zusätzlich ohne Cache aus, damit Änderungen
sofort sichtbar sind.

Nicht per Doppelklick (`file://`) öffnen — relative Pfade und einige Effekte brauchen HTTP.

## Struktur

```
index.html          Startseite (einzige Seite mit DE/EN-Umschalter)
leistungen.html     5 Leistungen + FAQ-Akkordeon
referenzen.html     Projektraster, Werften, Partner
ueber-uns.html      Betrieb, Christian Widmann, Standorte
kontakt.html        Anfrageformular + Standorte
impressum.html      Pflichtangaben  ← Lücken ausfüllen, s. u.
datenschutz.html    DSGVO-Text      ← Lücken ausfüllen, s. u.
css/main.css        Designsystem + alle Komponenten
css/fonts.css       @font-face für Archivo
fonts/              Archivo woff2 (latin, latin-ext, vietnamese)
js/main.js          Motion-Engine
js/vendor/          GSAP, ScrollTrigger, SplitText, Lenis
serve.py            lokaler Vorschau-Server (threaded)
img/                Bildmaterial
build_pages.py      erzeugt die Unterseiten aus der Shell von index.html
```

## Startseite: rotierende Hero

Die Hero wechselt alle 5,2 Sekunden durch die fünf Metiers — Bild und Schlagzeile
gemeinsam („Handwerkskunst für die See / für Chalets / für Hotels / für Anwesen /
für Unikate“). Die Labels unten links zeigen den Fortschritt und sind anklickbar;
Mausklick oder Hover pausiert. Reihenfolge und Texte stehen in `index.html` im Block
`<section class="hero" data-hero-rotate>`, die Logik in `js/main.js` → `buildHeroRotator()`.
Ein Metier ergänzen heißt: ein `.hero-slide`, ein `.hero-word` und ein `.hero-dot` ergänzen —
das JavaScript zählt selbst durch.

## Technik

| Bibliothek | Zweck |
|---|---|
| GSAP 3.13 + ScrollTrigger | Scroll-Animationen, Parallax, Scrub |
| GSAP SplitText | zeilenweises Aufdecken der Überschriften |
| Lenis 1.1 | weiches Scrollen |
| eigener Fade | Seitenübergang beim Navigieren |

Schrift: **Archivo** als freier Ersatz für die kostenpflichtige Forma DJR der Referenz.
Typo-Skala, Schriftschnitt und Laufweite sind an der Referenz nachgemessen
(H1 100 px / Weight 500 / Laufweite +0.01em).

## Vor dem Livegang — offene Punkte

1. **Impressum / Datenschutz**: Alle gelb markierten Stellen (`bitte ergänzen`) füllen —
   **Rechtsform** (Einzelunternehmen oder GmbH — das ändert die Pflichtangaben!),
   Handwerksrollen-Eintrag, USt-IdNr., Hosting-Anbieter, Logfile-Löschfrist, Stand-Datum.
2. **Kontaktformular**: Ohne Backend öffnet es das E-Mail-Programm des Besuchers mit
   fertig ausgefüllter Anfrage an info@wis-design.com — funktioniert also, wirkt aber
   weniger professionell. Für echten Serverversand in `kontakt.html` ergänzen:
   ```html
   <form class="form" data-form data-endpoint="https://formspree.io/f/XXXX"
         action="https://formspree.io/f/XXXX" method="post">
   ```
   Sobald `data-endpoint` gesetzt ist, hält sich das JavaScript komplett heraus und der
   Browser sendet normal ab.
3. **Bildmaterial**: Die gezeigten Fotos sind KI-generierte Visualisierungen zur Darstellung
   von Materialität und Niveau — keine echten Kundenobjekte. Bewusst ist **keine Person**
   abgebildet: Das hält die Bildsprache konsistent und vermeidet, dass fremde Gesichter als
   Mitarbeiter gelesen werden. Sobald echte Projektfotos vorliegen, unter gleichem Dateinamen
   in `img/` ersetzen. Ein Hinweis dazu steht im Impressum, und die Referenztexte behaupten
   bewusst keine konkreten Kundenobjekte.
4. **Porträtfoto Christian Widmann** fehlt — ein echtes Porträt auf `ueber-uns.html` wäre
   der stärkste einzelne Zugewinn für die Seite.
5. **Werften-Nennung freigeben lassen**: Lürssen, HDW, De Vries, Royal Van Lent, Damen,
   Oceanco, ISA, Pendik, Pendennis stehen namentlich auf `referenzen.html`. Die Angaben
   stammen von der bisherigen Website — trotzdem vor dem Livegang schriftlich bestätigen lassen.

## Unterseiten neu erzeugen

Header und Footer werden aus `index.html` gezogen, damit sie nicht auseinanderlaufen.
Ändert man sie, danach einmal laufen lassen:

```bash
python3 build_pages.py
```

Für den Betrieb ist das Skript nicht nötig — die HTML-Dateien sind vollständig und
eigenständig.

## Sprachumschalter

Nur auf der Startseite, unten rechts (DE / EN). Übersetzt werden alle Elemente mit einem
`data-en`-Attribut; die deutsche Fassung wird beim ersten Umschalten automatisch gesichert.
Weitere Texte übersetzbar machen: `data-en="…"` am jeweiligen Element ergänzen. Die
Unterseiten sind bewusst einsprachig — dort wurde der Umschalter entfernt, statt einen
Schalter anzubieten, der nichts tut.

## Barrierefreiheit & Browser

Chrome, Safari, Firefox, Edge — jeweils aktuelle Versionen. Sichtbarer Fokusrahmen,
Skip-Link, Tastaturbedienung, `aria-expanded` an Menü und Akkordeon. Die automatisch
weiterlaufende Prozess-Sektion pausiert bei Hover und Tastaturfokus. `prefers-reduced-motion`
wird respektiert: Dann entfallen Ladeanimation und Bewegungseffekte, die Inhalte bleiben
vollständig sichtbar.
