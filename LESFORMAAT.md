# Lesformaat van het Lesbord

Elke les staat in een eigen map: `lessen/<les-id>/`. De mapnaam bevat alleen kleine letters, cijfers en streepjes, bijvoorbeeld `g6-rekenen-breuken-vergelijken`.

In die map staan:

| Bestand | Wat |
|---|---|
| `les.json` | De les zelf: gegevens, schermen en voorbereiding |
| `voorbereiding.pdf` | Wordt gemaakt door `tools/publiceer.py` |
| `presentatie.pdf` | Wordt gemaakt door `tools/publiceer.py` |
| afbeeldingen | Optioneel, en vanuit een blok aan te roepen met alleen de bestandsnaam |

Na elke wijziging draai je `python3 tools/publiceer.py`. Daarnaast doet GitHub dit automatisch bij elke push die een `les.json` verandert (`.github/workflows/publiceer.yml`). Lessen kunnen ook in de app zelf gemaakt en bewerkt worden (`bewerk.html`, in Prowise-stijl met vrije tekstvakken; zie *Vrije elementen* hieronder). Lessen uit de app hebben `"pdfs": false`, en daarvoor worden geen PDF's gemaakt. Dat controleert de lessen, werkt `lessen/catalogus.json` bij (het overzicht op de site) en maakt de PDF's.

## les.json

```json
{
  "id": "g5-rekenen-afronden",          // gelijk aan de mapnaam
  "titel": "Afronden op tientallen",
  "groep": "5",                          // tekst: "5", "5/6", "7-8"
  "vak": "Rekenen",
  "blok": "Blok 3, les 2",               // optioneel: methode, blok of week
  "onderwerp": "Afronden",               // optioneel
  "duur": 30,                            // optioneel, in minuten
  "edi": true,                           // alleen als de les in EDI-vorm is ontworpen
  "samenvatting": "Eén zin voor het overzicht.",
  "trefwoorden": ["afronden", "tiental"],
  "gemaakt": "2026-10-08",
  "lesdoel": "Ik kan …",                 // optioneel
  "lesdoelInHoek": true,                 // lesdoel klein in de hoek van elk scherm
  "bijlagen": [{ "titel": "Verrijking", "bestand": "verrijking.pdf" }],  // optioneel: extra downloads op het lesbord (bestand staat in de map van de les)
  "schermen": [ … ],
  "voorbereiding": { … }
}
```

## Schermen

Een scherm is 1600 × 900 en schaalt mee op elk bord.

```json
{
  "fase": "Begeleide inoefening",   // optioneel: label bovenin (alleen voor de leerkracht zichtbaar in de balk)
  "achtergrond": "leeg",            // "leeg", "ruitjes" of "lijntjes"
  "uitlijning": "midden",           // optioneel: inhoud verticaal in het midden
  "lesdoelVerbergen": true,         // optioneel: geen lesdoel in de hoek op dit scherm
  "lesdoelLinks": true,             // optioneel: lesdoel linksonder in plaats van rechtsonder
  "ruim": true,                     // optioneel: smallere witte rand, meer ruimte (bijv. voor ruitjespapier)
  "anker": "uitslag",               // optioneel: naam waar een keuzeknop naartoe springt (zie "Splitsen")
  "notitie": "Alleen voor de leerkracht (knop met tekstballon).",
  "blokken": [ … ]
}
```

### Bloktypes

| type | velden | gebruik |
|---|---|---|
| `kop` | `tekst` | Grote titel |
| `subkop` | `tekst` | Groene tussenkop |
| `tekst` | `tekst` | Gewone tekst |
| `klein` | `tekst` | Kleine grijze tekst |
| `vraag` | `tekst` | Vraag of opdracht in een groen kader |
| `groot` | `tekst` | Heel groot (een getal of woord) |
| `fase` | `tekst` | Klein label op het scherm zelf |
| `lijst` | `items`, `genummerd` | Opsomming |
| `stappen` | `items` | Genummerde stappen in kaartjes |
| `tabel` | `rijen`, `kopRij` | Eerste rij is kop, tenzij `kopRij: false` |
| `afbeelding` | `src`, `alt` | Bestand in de lesmap of een URL |
| `schrijfvak` | `label` | Gestippeld vak om in te schrijven |
| `kolommen` | `kolommen` (lijst van lijsten met blokken), `verhouding` | Naast elkaar, bijv. `["2fr","1fr"]` |
| `html` | `html` | Maatwerk, zoals een getallenlijn of liniaal in SVG |
| `stellingen` | `items` (`titel`, `onzin`), `antwoord`, `id` | Quizkaart met A, B, C. Na een tik komt het antwoord en krijgt elke kaart een stempel *feit* of *onzin*. Met een `id` en telefoons (zie Live) kiezen teams op hun telefoon: **Antwoorden dicht** → verhaal → **Punten toekennen** (stempels, 1 punt per goed antwoord, en goed of fout op de telefoon) |
| `smaken` | `items` | Smaken als kaartjes (proefronde), meestal met `"verborgen": true` |
| `keuze` | `items` (`tekst`, `uitleg`, `naar`, `hoofd`) | Grote knoppen die naar een ander scherm springen, zie "Splitsen" |
| `weetjes` | `items`, `kop` | Weetjes op scheve briefjes met plakband, om zelf te lezen (bijv. naast een `proef`-blok in `kolommen`) |
| `eindstand` | – | Ranglijst van het scorebord (alleen met `scorebord` in de les, zie hieronder) |

### Stap voor stap tonen

Op het bord verschijnt informatie pas als je hem nodig hebt:

- `"stapsgewijs": true` bij `lijst` of `stappen`: elk item is eerst verborgen, en verschijnt als je het aantikt.
- `"verborgen": true` bij elk ander blok (bijvoorbeeld een antwoord): het hele blok is verborgen tot je het aantikt.

Tonen gaat alleen door aan te tikken. **Volgende** (knop, pijltje of presenter) gaat altijd meteen naar het volgende scherm, ook als er nog iets verborgen is. Aantikken werkt in de stand *Aanwijzen*. Nog eens tikken verbergt het weer. In de presentatie-PDF is alles zichtbaar.

### Splitsen: zelf kiezen hoe je verdergaat

Met een `keuze`-blok maak je een splitsing in de les, bijvoorbeeld: naar de afsluiting, of eerst nog extra oefeningen. Elke knop springt naar het scherm met dat `anker`:

```json
{ "fase": "Hoe verder?", "blokken": [
  { "type": "kop", "tekst": "Hoe gaan we verder?" },
  { "type": "keuze", "items": [
    { "tekst": "Naar de afsluiting", "naar": "afsluiting", "hoofd": true },
    { "tekst": "Extra oefeningen", "uitleg": "4 sommen · 10 minuten", "naar": "extra" } ] } ] }
```

Op een keuzescherm werkt **volgende** niet: je kiest met een knop. `hoofd` maakt een knop opvallend. Zet aan het eind van een extra deel weer een keuzescherm, zodat je daarna opnieuw kunt kiezen.

**Ergens anders heen?** Tik onderaan op het schermnummer (bijvoorbeeld *12 / 30*). Je krijgt een lijst met alle schermen, met hun `fase` (of anders de kop). Dat werkt in elke les.

### Slepen op het bord

In een `html`-blok kun je onderdelen sleepbaar maken (in de stand *Aanwijzen*):

- `data-sleep="bron"`: slepen maakt een **kopie**, zodat je er zoveel neerlegt als je wilt, bijvoorbeeld schaallijnen onder een tekening om hem op te meten. Kopieën die tegen elkaar aan komen, klikken aan elkaar. Een kopie terugslepen op de bron haalt hem weg.
- `data-sleep` (zonder waarde): het onderdeel zelf schuift mee.

Staat het onderdeel in een verborgen blok, dan tik je het eerst tevoorschijn. Kopieën verdwijnen als je naar een ander scherm gaat.

### Invulvakken op het bord

Een `<textarea>` of `<input type="text">` in een `html`-blok kun je op het bord aantikken en erin typen, bijvoorbeeld namen onder spelletjes. Wat je typt wordt **alleen op dat apparaat** bewaard (in de browser, per les en per scherm), zodat het blijft staan als je van scherm wisselt of de pagina herlaadt. Het komt niet op de site en niet in de pdf's, dus namen van leerlingen kunnen hier wel. Zet zelf nooit namen in `les.json`.

Elk blok mag ook `stijl` hebben (extra CSS), bijvoorbeeld `"stijl": "color:#d6453d"`.

Opmaak in tekst: `**vet**`, `*schuin*`, `==gemarkeerd==`. Een nieuwe regel maak je met `\n`.

## Vrije elementen (uit de app)

Naast `blokken` kan een scherm `elementen` hebben: vrij geplaatste onderdelen, zoals in Prowise. Ze liggen bovenop de blokken. De coördinaten gaan uit van het scherm van 1600 × 900.

```json
"elementen": [
  { "soort": "tekst", "x": 200, "y": 150, "b": 800, "html": "<b>Wat is groter?</b>",
    "letter": "school", "grootte": 96, "kleur": "#1d2b24", "vulling": "#fff3b0", "uitlijning": "center", "verstopt": true },
  { "soort": "afdek", "x": 500, "y": 300, "b": 600, "h": 200, "vulling": "#2f9e63" },
  { "soort": "afbeelding", "x": 450, "y": 150, "b": 600, "src": "plaatje.jpg", "alt": "…" }
]
```

- `letter`: `standaard`, `school` (Playpen Sans), `hand` (Caveat), `klassiek` (Lora) of `rond` (Fredoka).
- `html`: alleen `b`, `i`, `u`, `br`, `div`, `p`, `ul`, `ol` en `li`. De rest wordt weggefilterd.
- `verstopt: true`: eerst verborgen, en tevoorschijn met een tik.
- `afdek`: een gekleurd blok dat iets afdekt en verdwijnt als je erop tikt.
- Bij het tonen hoort alles in dezelfde volgorde als de blokken: eerst de blokken, dan de elementen.

## Tekst aanpassen in de app

In de app (`bewerk.html`, het potloodje in het overzicht) kun je **elke tekst van een les** aanpassen, ook in lessen uit de chat: dubbelklik op de tekst, of zet **Tekst aanpassen** aan en tik erop. Je past precies dat stukje tekst aan; de opmaak eromheen blijft staan. Staat dezelfde tekst één keer op het scherm en ook in de voorbereiding, dan wordt hij daar ook aangepast. Daarna op **Opslaan** drukken; de PDF's worden dan vanzelf opnieuw gemaakt.

Daarom geldt voor elke les: **tekst is altijd echte tekst**, in een blok of in een `html`-blok (ook in SVG mag, met `<text>`). Nooit tekst in een afbeelding.

## Voorbereiding

Hier komt **alleen** wat in het ontwerpgesprek besproken is.

```json
{
  "benodigdheden": ["Wisbordjes"],
  "verloop": [
    { "tijd": "0–5 min", "fase": "Lesdoel", "wat": "Wat er gebeurt." }
  ],
  "secties": [
    { "kop": "Aandachtspunten", "items": ["…"] },
    { "kop": "Na de les", "tekst": "…" }
  ]
}
```

`fase` mag weg als de les geen fases heeft. Met `"faseKop": "Onderdeel"` in `voorbereiding` krijgt die kolom een andere kop dan "Lesfase". Dan verdwijnt die kolom in de PDF. Hetzelfde geldt voor `tijd`.

## Scorebord (quizzen en spellen)

Voor een quiz, spel of wedstrijd zet je in `les.json` op het hoogste niveau:

```json
"scorebord": { "teams": 3 }
```

`teams` is een aantal (2 tot 8) of een lijst met standaardnamen, bijvoorbeeld `["Rood", "Blauw", "Geel"]`.

Wat je dan krijgt:

- **Een balk onderaan elk scherm** met de teams en hun punten. Het team met de meeste punten is groen gemarkeerd.
- **Punten geven:** tik op "Punten geven". In het paneel typ je de teamnamen (dat opent de eerste keer vanzelf), vink je aan welke teams het goed hadden, kies je 1 tot 4 punten en tik je op "Optellen". Er is ook "Laatste ongedaan maken", corrigeren met + en − per team, en "Alles op nul" (met een tweede tik ter bevestiging).
- **Bewaard in de browser:** de stand en de teamnamen blijven staan als je van scherm wisselt of de pagina herlaadt. Ze staan alleen op het apparaat waarmee je presenteert, niet op de site en niet in de pdf's.
- **Blok `eindstand`:** zet dit op een slotscherm voor een grote ranglijst met plaats, naam en punten (gelijke stand = gelijke plaats). In de pdf van de presentatie staat daar een lege plek met een korte tekst.

Het scorebord staat in `assets/score.js`.

## Thema en grapjes

- **`"thema": "pub"`** (op het hoogste niveau van `les.json`) geeft de les een pub-look: houten planken, een krijtbord, bierviltjes als letters en een houten scorebalk. Zonder `thema` blijft de gewone groene stijl.
- **`"thema": "kerst"`** geeft een donkere kerstavondsfeer rond het hele bord: donkere balken boven en onder, een donkere achtergrond rond het scherm en een kleinere rand, zodat het scherm groter wordt. Het scherm zelf maak je met een `html`-blok (bijvoorbeeld lampjes, sneeuw en sterren), zie de dagplanning van donderdag.
- **`"thema": "sint"`** werkt zoals `kerst`, maar alles is pikzwart en rond het scherm staan kleine sinterklaasdingetjes (cadeautjes, pepernoten, Sinterklaasjes; `assets/sint-rand.svg`). Zie de dagplanning van Sinterklaasdag (vrijdag).
- **`"grap"`** bij een scherm zet een kort grapje op een briefje in de hoek, bijvoorbeeld `"grap": "Wie vals speelt, trakteert."`. Werkt ook zonder thema.

## Live: telefoons laten meedoen

Met `"live": true` op het hoogste niveau van `les.json` krijgt het bord een telefoon-icoon. Teams doen mee met hun eigen telefoon of tablet: ze scannen een QR-code, kiezen een teamnaam en beantwoorden de vragen die jij op het bord zet. Er is geen account of naam nodig.

**Hoe het werkt:** de pagina `doe.html` (voor de telefoons) en het bord praten via een kleine database bij Firebase (Realtime Database). Elke avond krijgt een eigen kamer met een willekeurige code van zes tekens onder `rooms/<CODE>`. De antwoorden bestaan alleen in die kamer en verdwijnen als je de kamer stopt ("Stop en wis kamer").

**Instellen (eenmalig):**
1. Maak een Firebase-project met een Realtime Database (locatie Europa, vergrendelde modus).
2. Zet de regels uit `firebase-regels.json` bij *Regels* en klik op *Publiceren*.
3. Zet het webadres van de database in `assets/live-config.js`.

**Gebruiken op het bord:**
- Tik op het telefoon-icoon en kies **Start telefoons**. De kamer onthoudt zichzelf als je de pagina herlaadt.
- De namen die teams kiezen komen automatisch in het scorebord (de eerste teams die aansluiten, zoveel als in `scorebord.teams`). Elk team houdt zijn plek en punten.
- **Team verwijderen:** in het telefoonpaneel staat achter elk team een kruisje (twee keer tikken). De telefoon gaat terug naar het scherm om een naam te kiezen. Een team kan zich ook zelf afmelden onderaan de telefoonpagina.
- De telefoonpagina neemt de titel en het thema van de les over.

**Blokken:**

| type | velden | gebruik |
|---|---|---|
| `live-aansluiten` | – | Grote QR-code, de code en de teams die binnenkomen. Zet dit op het welkomstscherm. |
| `live` | `id`, `soort`, `vraag`, `opties`, `groepen` | Stuurt een vraag naar de telefoons en laat zien wie geantwoord heeft. |

Soorten vragen (`soort`):
- `tekst`: een vrij antwoord (maximaal 400 tekens).
- `keuze`: kiezen uit A, B, C…, met `opties` als lijst met teksten.
- `vinkjes`: meerdere dingen aanvinken, met `groepen`: `[{ "naam": "Citrus", "items": ["citroen", "limoen"] }, …]`.

`id` moet per vraag uniek zijn. Onder het blok staan **Toon antwoorden** en **Sluit de vraag** (na het sluiten kunnen de teams niets meer wijzigen).

**Spellen in stappen** (één scherm per woord of drankje; zonder telefoons blijft een gewone versie met verborgen antwoord staan):

| type | velden | gebruik |
|---|---|---|
| `bluf` | `id`, `woord`, `betekenis` | Teams verzinnen een betekenis → **Naar het stemmen** (alle verzinsels plus de echte, gehusseld, als A, B, C…) → teams stemmen, niet op hun eigen verzinsel → **Onthul**. Punten: 2 voor wie de echte kiest, 1 voor elke stem op je verzinsel. |
| `proef` | `id`, `naam`, `echteNaam`, `goed`, `groepen` | Teams vinken smaken aan uit `groepen` (zoals bij `vinkjes`) → **Onthul de smaken**: de goede smaken (`goed`) en per team wat klopte. Punten: goede min foute smaken, nooit minder dan 0. `echteNaam` verschijnt bij het onthullen. |

Na het onthullen zet **Punten toekennen** de punten in één keer in het scorebord. **Opnieuw** begint het spel op dat scherm opnieuw. De stand van elk spel wordt in de browser bewaard, dus herladen kan gewoon.

**Let op:** de kamercode is de enige beveiliging. Gebruik live niet voor gevoelige gegevens. Voor lessen met leerlingen: laat ze geen namen of persoonlijke gegevens invullen en stem af met school wat daar mag.

## Leerlingopdrachten (zoals toetsen)

Leerlingen maken een opdracht op hun eigen apparaat. De leerkracht ziet de resultaten direct binnenkomen. De leerkracht noemt dit ook **leerlingtaken**.

**Let op, twee soorten "7a":** in de leerlingopdrachten zijn 7A–7P en 8A–8F **letters van individuele leerlingen** (wie bij welke letter hoort, staat alleen op papier bij de leerkracht). In de **Weektaak** (Weekplanning Generator) zijn 7a, 7b enzovoort **subgroepen**. Dat zijn twee verschillende dingen.

- **Vaste link voor de leerlingen:** `opdracht.html`. Ze kiezen **eerst hun letter** (uit `opdrachten/klas.json`: 7A–7P en 8A–8F, zonder namen; het apparaat onthoudt hem, met onderaan "Ben je niet 7C? Tik hier."). Daarna zien ze alleen de vakken en opdrachten die voor hen klaarstaan (voor iedereen, of voor hun letter). Ze tikken een opdracht aan en beginnen meteen met hun letter, vullen in en leveren in. Hun score zien ze niet. Wat ze al hebben ingeleverd, krijgt op hun apparaat "✓ Klaar". Staat er niets klaar, dan zien ze "Even wachten".
- **Voor de leerkracht:** `leerlingopdrachten.html` (knop **Leerlingopdrachten** in het Lesbord, alleen met de sleutel). Daar kies je eerst een vak (Rekenen, Spelling met werkwoordspelling, Taal, Wetenswaardig, Engels, Weektaak, Topo; de lijst staat in `opdrachten/overzicht.json` bij `vakken`). Daarna staan de opdrachten van dat vak als blokjes:
  - **Zet klaar voor iedereen:** de opdracht verschijnt bij alle leerlingen. Er kunnen meerdere opdrachten tegelijk klaarstaan.
  - **Kies leerlingen:** tik de letters aan (of "hele groep") en zet de opdracht alleen voor die leerlingen klaar. Andere leerlingen zien hem niet, ook niet in de lijst met vakken. Met **Leerlingen aanpassen** bij de resultaten kun je later letters toevoegen of weghalen, of hem toch voor iedereen klaarzetten. De resultatentabel toont dan alleen de gekozen letters.
  - Tik op een blokje voor de resultaten: per letter de score en wat er fout ging, per zin het percentage goed. Hier kun je ook downloaden voor Excel (in de volgorde van de letters) en een letter vrijgeven.
  - **Af en archiveren:** de opdracht verdwijnt bij de leerlingen en komt in het **Archief**, per datum. Vanuit het archief kun je de resultaten altijd terugzien en downloaden, of ze wissen.
- **Opslag:** in de Firebase-database van Live. `rooms/KLASTOETS/actief/<kamer>` geeft de opdrachten die klaarstaan, en `rooms/KLASTOETS/geschiedenis/<kamer>` alle rondes (met `af` als ze gearchiveerd zijn). Elke ronde heeft een eigen kamer met een willekeurige code. Een ronde is `{ "toets": <opdracht-id>, "gestart": <tijd>, "voor": ["7A", "7B"] }`; zonder `voor` is hij voor iedereen. `voor` staat ook in `rooms/<kamer>/info`. Bewaar daar alleen letters, geen namen.
- **Vanuit een gesprek met Claude:** `python3 tools/leerlingtaak.py` doet hetzelfde als de pagina: `lijst`, `klaar <id> [letters]`, `voor <kamer> <letters|iedereen>` en `af <kamer>` (met `--proef` eerst laten zien wat er gebeurt). Hiervoor moet de omgeving de database `lesbord-live-default-rtdb.europe-west1.firebasedatabase.app` kunnen bereiken.

**Een opdracht toevoegen:** maak `opdrachten/<id>/opdracht.json` en zet hem in `opdrachten/overzicht.json` (met `vak`, een van de `vakken`). Of het een toets is, staat gewoon in de titel.

```json
{ "id": "g7-8-werkwoorden-toets-1", "titel": "Werkwoordentoets", "vak": "Spelling", "groep": "7-8",
  "opdracht": "Schrijf het werkwoord in de goede vorm op de lijn.",
  "vragen": [ { "ww": "antwoorden", "voor": "Hij", "na": "altijd netjes op de vragen.", "a": "<gecodeerd>" } ] }
```

**Soort `woorden` (woorden oefenen):** met `"soort": "woorden"` (ook in `overzicht.json`, met `vragen` = aantal woorden) en een lijst `woorden` van `{ "plaatje": "🐒", "a": "<gecodeerd>" }`. Elk woord komt twee keer langs. Ronde 1: plaatje en woord staan er; zodra het kind begint te typen verdwijnt het woord (lezen, overtypen). Ronde 2: plaatje en alleen de eerste letter; het kind typt het woord uit het hoofd. Een fout woord probeert het kind opnieuw tot het goed is; in ronde 2 komt het woord na 3 foute pogingen 4 seconden in beeld. Elke foute poging wordt bewaard (`leerlingen/<letter>/fouten/w<stap>`, voortgang in `stap`), en de leerkracht ziet per woord en per ronde wat er fout getypt werd. Het plaatje is emoji (lettertype Noto Color Emoji), dus echte tekst en geen afbeelding uit een methode.

**Zinnen in de sommen-vorm (oefenen met meteen nakijken):** vragen met `{ "soort": "zin", "ww": "wonen", "voor": "Vroeger", "na": "wij in een klein dorp.", "a": "<gecodeerd>" }` binnen een opdracht met `"soort": "sommen"`. Zet er `"label": "Zin"` bij (dan staat er "Zin 3" in plaats van "Som 3") en `"blad": false` (geen herinnering aan het aantekeningenblad). Hoofdletters en spaties tellen niet mee. Voorbeeld: `g7-8-werkwoorden-oefenen-tweetallen`.

**Soort `dictee` (zinnendictee, alleen toetswoorden nakijken):** de leerkracht leest de zinnen voor van papier; het kind ziet alleen "Zin 1", "Zin 2" … met een groot tekstvak, typt de hele zin en levert in (zoals bij een gewone opdracht: overzicht, dan inleveren). `"soort": "dictee"` (ook in `overzicht.json`, met `vragen` = aantal zinnen) en `vragen` met per zin `{ "a": "<gecodeerd>" }`, waarin `a` de lijst **toetswoorden** van die zin is. **De zinnen zelf staan nergens in `lessen`** (komen ze uit een methode, dan bewaart de leerkracht ze zelf, of ze staan privé in `lesontwerp-studio`). Nakijken: per toetswoord kijkt de app of het precies zo in de getypte zin staat. Een toetswoord met één foutje is helemaal fout; de rest van de zin telt niet mee; hoofdletters tellen niet mee. De leerkracht ziet per letter goed/totaal en een percentage, per toetswoord ✓/✗, en daaronder wat elk kind typte (met de foute toetswoorden). Is de opdracht voor iedereen klaargezet en heeft hij `"groep": "7"` of `"8"`, dan staan in de tabel alleen de letters van die groep. Voorbeeld: `g8-spelling-zinnendictee-blok-3`.

**Soort `sommen` (antwoorden van een werkblad):** de sommen staan op papier én in de app (`tekst` per vraag, `{3/5}` wordt een breuk); het kind rekent op het aantekeningenblad en vult het antwoord in. `"soort": "sommen"`, `"letOp"` (tekst die eerst verschijnt, bijvoorbeeld over het aantekeningenblad) en `vragen` met `{ "soort": "getal" | "breuk" | "keuze", "eenheid": "euro", "opties": [...] (bij keuze), "a": "<gecodeerd>" }`. Bij een fout: "Probeer het nog een keer". Het goede antwoord verschijnt **nooit**. De sommen mogen in elke volgorde: **Sla over** gaat naar de volgende som die nog niet goed is, en met de nummers onderaan springt het kind naar elke som die nog open staat (overgeslagen sommen zijn geel; bewaard in `overgeslagen/v<i>`). De taak is klaar als alle sommen goed zijn. Getallen mogen met komma of punt (20,25 = 20.25, 10.900 = 10900); een breuk is goed als hij dezelfde waarde heeft (4/10 = 2/5). Komen de sommen van een methode of site, schrijf de tekst dan in eigen woorden, met dezelfde getallen (dan klopt het antwoord met het blad).

**Verhoudingstabel in een som:** geef een vraag `"tabel": [["aantal", "6", "1", "5"], ["prijs in €", "12", "", ""]]` (per rij eerst het label, daarna de vakjes; een leeg vakje is `""`). Onder de somtekst verschijnt dan een verhoudingstabel met grijze lege vakjes, bijvoorbeeld om over te schrijven. Voorbeeld: `g7-rekenen-verhoudingstabel-oefenen`.

**Tip en plaatje bij een som:** geef een vraag `"tip": "Loop je vast? Teken het uit."` (staat altijd onder de som, `{3/5}` wordt een breuk) en/of `"tekening": { "heel": 2, "teller": 1, "noemer": 6 }`. Met een tekening krijgt het kind de knop **Laat het plaatje zien**: dan verschijnen cirkels in stukjes (hier 2 hele cirkels en een cirkel met 1 van de 6 stukjes gekleurd). Het plaatje staat standaard verborgen. Ook `letOp` mag `{3/5}`-breuken bevatten. Voorbeeld: `g8-rekenen-gemengd-getal-naar-breuk`.

**Soort `topo` (topografie met een kaart):** `"soort": "topo"` (ook in `overzicht.json`, met `vragen` = aantal vragen), `"kaart": "kaart.svg"` (een SVG in de map van de opdracht) en `vragen` met `{ "nr": "3", "soort": "land" | "hoofdstad" | "stad", "a": "<gecodeerd>" }`. Op de kaart staat bij elk nummer of elke letter een groep `<g class="vak" data-nr="3">…</g>`; die wordt geel en groter bij de vraag die het kind nu maakt. Het kind ziet de kaart met "Welk land is nummer 3?" of "Welke hoofdstad is letter B?" en typt de naam; daarna het overzicht en inleveren, zoals bij een gewone opdracht. Teken de kaart zelf (bijvoorbeeld uit Natural Earth, vrij te gebruiken) en zet de namen er niet op: alleen nummers en letters. Voorbeeld: `g7-8-topo-zuid-europa`.

**Spelling telt niet mee (`"spellingVrij": true`):** werkt bij de gewone vorm en bij `topo`. Accenten, spaties en streepjes tellen niet mee, en een paar letters verschil mag (1 bij woorden tot 4 letters, 2 tot 8 letters, 3 bij langere woorden). Zo is "Kroatie", "Itallie" of "Kosofo" goed. In de resultaten staat bij zo'n antwoord een ✓ met daaronder wat het kind typte. Zet bij `a` gerust een paar andere goede namen (bijvoorbeeld "Macedonië" naast "Noord-Macedonië").

**Fouten bekijken en toch goed rekenen** (gewone vorm en `topo`): in de resultaten staat bij elk rood antwoord **goed rekenen**, en onder de tabel staat per vraag een lijst met de foute en bijna-goede antwoorden. Goedgekeurd wordt opgeslagen in `rooms/<kamer>/leerlingen/<letter>/goedgekeurd/v<i>` en telt mee in de score, de percentages en de download. Vanuit een gesprek: `python3 tools/leerlingtaak.py archief` (kamercodes), `antwoorden <kamer>` (per vraag de foute en bijna-goede antwoorden) en `goed <kamer> <letter> <vraag>` of `fout …` om het terug te draaien. Claude keurt alleen spelfouten goed, nooit een ander land of een andere stad, en meldt daarna wat er is goedgekeurd.

`a` is de lijst met goede antwoorden, gecodeerd zodat leerlingen ze niet zomaar kunnen lezen: `base64(omgekeerde UTF-8-bytes van JSON)`. In Python: `base64.b64encode(json.dumps(["antwoordt"]).encode()[::-1]).decode()`. Bij het nakijken tellen hoofdletters en extra spaties niet mee.
