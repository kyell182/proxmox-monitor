# Ontwerp – Proxmox Monitor

Beschrijft wat in `web/src/styles/` staat. Nieuwe schermen gebruiken deze tokens en bouwstenen; een eigen kleur of
maat is een uitzondering met een reden.

## Kleur

De basis staat in `theme.css`: licht standaard, donker op keuze of volgens het systeem. Kleur heeft een betekenis.

| Token | Betekenis | Licht | Donker |
|---|---|---|---|
| `--accent` | actie, gekozen, focus | `#0e7490` | `#22d3ee` |
| `--ok` | gelukt, in orde | `#15803d` | `#4ade80` |
| `--warn` / `--warn-text` | let op | `#b45309` / `#92400e` | `#f59e0b` / `#fbbf24` |
| `--danger` | fout, iets wat data wist | `#b91c1c` | `#f87171` |
| `--muted` | bijzaak | `#55657a` | `#8b9bb3` |
| `--series-1` … `--series-8` | lijnen in grafieken, in vaste volgorde | | |

- Een toestand is nooit alleen een kleur: er staat ook een woord of teken bij.
- Kleurthema's (`palettes.css`, `glass.css`) veranderen vlakken, tekst en accent. Waarschuwings- en
  grafiekkleuren blijven gelijk.

## Letters

IBM Plex Sans, en IBM Plex Mono voor code en adressen. Ze worden meegeleverd, zonder dienst van buiten.

| Gebruik | Grootte |
|---|---|
| Paginatitel | 28 px |
| Tekst, velden | 15 px |
| Knoppen, kaarttitels, bijzaak | 14 px |
| Labels, kleine knoppen | 13 px, vet |
| Chips | 12 px, vet |

## Vorm

| Onderdeel | Hoekstraal | Opmerking |
|---|---|---|
| Knop, veld, melding | 10 px | minstens 44 px hoog; een kleine knop 34 px |
| Kaart, zwevend paneel | 14 px | rand `--line`, schaduw `--shadow` |
| Chip | rond | |

Zwevende panelen (uitleg, kaartjes, menu) zijn van glas (`floating.css`). Vervaag nooit een vlak waarin iets met
`position: fixed` zit.

## Vaste patronen

| Nodig | Gebruik |
|---|---|
| De ene hoofdactie van een kaart | `button.primary`, hooguit één |
| Iets wat data wist | `button.danger`, met een bevestiging |
| Uitleg bij een veld | `InfoTip`, binnen een `.info-tip-area` |
| Uitleg bij een label of knop | `Tip`, nooit een `title` |
| Procenten, snelheden, leeftijd | `shared/formatFigures.ts` |
| Meerdere delen op één plek | `shared/Tabs.tsx` |

## Schrijfstijl

Nederlands, je-vorm. Een knop zegt wat er gebeurt ("Voorstel maken", "Afwijzen"). Een fout zegt wat er mis is en
wat je kunt doen.

## Smal en toegankelijk

- Formulieren gebruiken een raster dat zelf minder kolommen kiest.
- Alles is met het toetsenbord te bereiken, met een zichtbare focusrand.
- Beweging stopt bij `prefers-reduced-motion`.
