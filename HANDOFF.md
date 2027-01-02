# LUFTGITARRE - Stand 30.12.2026

1.0 ist seit 27.12.2026 draussen. 1.1: lange Toene klingen aus, HARMONIC und TREMOLO abgeschaltet. 1.3: LOW KEYS. 1.4: HOLD, das Pedal haelt den ganzen Akkord (PR #5, abgenommen am 28.12.2026).

## Offen
- HARMONIC und TREMOLO sollen spaeter richtig gemacht werden (Wunsch des Auftraggebers), bis dahin aus: `Band::ready()` in `dsp/band.h` (`all` = nur fuer Tests),
  Schrift und Helligkeit der zwei Felder in `assets.py` (`LOW`, `KEYS`, `write`), Tooltips und Manual-Zeilen (in 1.0 nachlesen). Das Muster ELEVATOR besteht aus Flageoletts und ist deshalb auch aus:
  `HIDDEN`/`patternFor()` in `dsp/patterns.h`; in GLASS HOTEL war es Slot 4 (Wert 8), jetzt 6.

## Vibrato durch Druecken (Nutzerwunsch, Osmose)
- Aftertouch: `Rock` aus MOLLOCH, `press/pd/pdTo` je Kanal in `dsp/voice.h`, `Band::pressAt`. Mit MPE nur die eigene Saite, ohne alle (Kanal 1). Mod-Rad und VIBRATO unveraendert.
  Am 2.1.2027 freigegeben. Auf einem echten Osmose noch nicht geprueft. Texte zu MPE und VIBRATO im Manual (Homepage) ziehen per PR mit Label after-release mit.

## LOW KEYS (Nutzerwunsch)
- Schalter aus = alle Tasten unter E1 aus der DAW werden ueberhoert (`processBlock`), Knoepfe am Panel gehen weiter. Gehoert zum Projekt, nicht zum Sound (`ofTheSound`).

## SLIDE ueber gehaltenem Klang (1.5, gleich wie in MOLLOCH)
- `stays()`, `lineKey`, `SPLIT` in `dsp/band.h`, `split()` in `dsp/voice.h`: was Pedal, F#0 oder ein gegriffener Akkord haelt, klingt weiter; der Slide laeuft als Kopie auf eigener Saite, nur er wandert.
- Zwei Hals-Aufnahmen (Ton 58, 66) endeten mit dem Loslassen der Hand; in `bank.bin` gekuerzt, `lift()` in `bank.py` macht es beim naechsten Bauen selbst.

## HOLD (gleich wie in MOLLOCH)
- Lampe rechts neben LOW KEYS, auch Pedal und F#0: ein Muster laeuft nach dem Loslassen weiter; die naechste neue Taste macht den neuen Akkord aus allem, was in dem Moment gedrueckt ist (`Band::keep`, `Key::in`).
  Finger, die den alten Akkord bis 160 ms zu spaet verlassen, nehmen ihn mit. Stoppt der Song, stoppt HOLD. Gehoert zum Projekt, nicht zum Sound.
- Die Lampe ist im fertigen Bild (`res/gui/panel.jpg`, `lit.jpg`) eingesetzt; beim naechsten vollen Rendern macht das `assets.py` (`onemore`).

## Umschalttasten (Fehler bis 1.5, Meldung aus den Kommentaren: blieb auf DEAD)
- `Band::artBase` = wohin die Hand zurueckgeht, `held[]` = gehaltene Tasten, `settle()` rechnet beides aus. Der Parameter ART weiss nichts von den Tasten, deshalb steht
  die echte Spielart als `hand` im Projekt, und `prepareToPlay` setzt sie nicht zurueck.

## Ausklang (Fehler aus 1.0)
- Nach dem Ende der Aufnahme klingt eine Schleife weiter (`Voice::loop`). `loop.n` muss bei jedem Anschlag auf 0: sonst brach ab dem zweiten langen Ton einer Saite alles
  nach 2,5 s ab. `lg_test` haelt deshalb jede Taste viermal. Tempo des Ausklangs: `Guitarist::dying()` misst es an der Aufnahme.

## Entscheidungen
- Klangquelle: die eigene schwarze Gitarre des Auftraggebers (drei Single-Coils), selbst eingespielt am 27.12.2026: mittlerer und Hals-Tonabnehmer,
  Palm Mutes, Bund 0/3/7/12 auf jeder Saite, leise und hart. Nur die fertige Bank liegt im Repo, die Rohaufnahmen nicht. INIT klingt wie die Aufnahme.
- Fruehere Referenzaufnahmen waren nicht selbst gespielt: nie ins Repo.
- Oberflaeche (Bild abgenommen am 27.12.2026): seine Gitarre als Vorlage (weisses Schlagbrett, Gold, dunkles Griffbrett mit abgeplatzter Ecke),
  schwarzer Grund mit Rauch, Neon in Mint, geflammter Ahorn in Dunkelgruen, Perlmutt, Schildpatt. Kein Markenname, keine Kopfplatte.
- Funktionen nach dem Prinzip eines bekannten Gitarren-Plugins, aber eigene Muster, eigene Namen, eigene Sounds.

## Wo was steht
- `dsp/voice.h` Saiten, Tonabnehmer, MUTE, Flageolett; `dsp/board.h` TONE, SQUEEZE, DRIVE, Verstaerker, Raum; `dsp/band.h` Spiellogik,
  Umschalttasten (MIDI 24-39), Musterhand; `dsp/patterns.h` 16 Muster; `src/` JUCE-Huelle und Panel (1500 x 960).
- Toene: `python3 tools/sound/bank.py ORDNER` (Open, NECK, PALM MUTES, NOISE.wav) -> `res/tones`. Aendert sich der Verstaerker in `board.h`, die Liste `AMP` dort mitaendern.
- Bilder: `tools/design/scene.py` (Blender), ein Push auf `art/...` rechnet die Teile aus `now.txt` (Liste `jobs.txt`) auf GitHub, dann `join.py DIR dark.exr a`,
  `join.py DIR lit.exr b`, `sel0..4`, `smoke.py DIR/smoke.npy`, `assets.py DIR res/gui` (schreibt auch `src/Places.h`).

## Bauen und testen
- `cmake -B build -G Ninja -DCMAKE_BUILD_TYPE=Release -DLG_TOOLS=ON -DLG_FORMATS=VST3` und `cmake --build build --target lg_test`,
  dann `xvfb-run -a .../lg_test shots` (Klang, Bedienung, Bilder). Mit `SEE=1` zeigt er Messwerte.
- `-DSWTD_STANDARD=ON`: Ziele `StandardTest`, `TuningTest`.

## Lehren
- Palm Mutes nicht nachbauen: aufnehmen. Keine Datei `strings.h` im Suchpfad, sie verdeckt die Systemdatei.
- Autokorrelation haelt eine Oktave hoeher leicht fuer die leere Saite (bank.py, `strokes`).

## Urteil zur Testversion (27.12.2026)
- Gut: GLASS HOTEL, alle Muster ausser CORNER SHOP. BURNT SUGAR abgelehnt, dafuer OPEN ROAD (offen, Klang von MIDNIGHT TOLL ohne Muster, mit DRIVE).
- Der berechnete Schlag ueber abgedaempfte Saiten klang schlecht. Jetzt aufgenommen (`DIR/scratch.wav`) und in der Bank: kind 3 runter (12), 4 rauf (10),
  5 Plektrum die Saite entlang (7, Taste B-1). `Guitarist::strike()` spielt sie als ganze Schlaege; eine tote Note = Palm Mute, sofort gestoppt, plus ein Schlag im Band der Saite.
  Die Aufnahme hat keine leisen Schlaege (Verstaerker gleicht aus): leiser = dunkler und leiser gerechnet.

- Zweite Runde (27.12.2026): eine Taste sprang links/rechts, Akkorde schnitten sich ab.
  - Standard ist EINE Gitarre in der Mitte (DOUBLE aus). SPREAD (unter MPE) verteilt nur, was zusammen angeschlagen wird (55 ms); ein einzelner Ton bleibt immer mittig.
    Chorus, Echo und Hall verschieben ihn nicht mehr. Regel fuer alles Neue: ohne DOUBLE/SPREAD wandert nichts, `lg_test` misst es in jedem Preset.
  - `NS` = 16 Saitenplaetze: 6 echte, 10 weitere (`home[]` = nach welcher Saite sie klingen). `place()` nimmt nie eine Saite weg, die noch gehalten wird. Hammer-on nur in SOLO.
  - `act()`: Loslassen vor dem Anschlag stoppt den Ton jetzt sicher (kurz getippte Akkorde hingen).

- Dritte Runde: SLIDE (F0, Klick, MIDI Learn, CC 65/68) klang wie eine schlechte Lap Steel. Jetzt: in den ersten Ton rutscht nie etwas; vom gehaltenen Ton zum naechsten
  geht der Finger ohne neuen Anschlag, auch wenn die Tasten sich nicht ueberlappen (190 ms, `Key::until`). Akkorde rutschen als Ganzes.
- SLIDE und Akkorde von Hand (Fund der Endpruefung): Finger landen nie gleichzeitig. Bis 45 ms nach dem ersten Ton (25 ms nach einem Slide) ist eine neue Taste ein
  weiterer Finger mit eigener Saite; ein Akkordwechsel wartet hoechstens 35 ms auf die ganze Hand. `lg_test` spielt 50 Faelle davon.
- Die Slides sind echte Aufnahmen (`DIR/SLIDES`: tiefes E, A, G, hohes E, 5. zu 6., 7., 9., 12. Bund, nur aufwaerts; abwaerts = dieselben Buende einzeln, vorwaerts, in umgekehrter Reihenfolge. Nicht rueckwaerts abspielen: das Aufsetzen klingt dann falsch herum).
  `bank.py` findet jeden Bund (`frets()`), macht drei Tempi (Pausen auf den Buenden gekuerzt) und traegt jede Strecke 1-7 als eigenen Einstieg ein: kind 6 rauf, 7 runter, LUF3.
  `Guitarist::slide()` waehlt nach Ziel, Saite und Zeit, `takeOver()` blendet phasengleich hinein. Weiter oder zu schnell: `step()` (berechnet) bis kurz davor, dann `later[]`. Palm Mutes nur `step()`.
  Gemessen: wird im Slide pro Bund heller (rund +10 dB Hoehen), kommt 20-30 Cent zu hoch an und setzt sich. Beides steckt in den Aufnahmen.

## Naechste Schritte
1. Nach dem Release: Karte, Manual, P0RT4L und Discord-Post pruefen. Danach nur noch Meldungen und Wuensche.

## MPE schaltet sich selbst ein (2.1.2027)
- `src/MpeEar.h` merkt, dass ein MPE-Keyboard spielt (zwei Finger auf eigenen Kanaelen 2 bis 16 mit eigenem Bend, ein dritter Kanal nacheinander, oder RPN 6), `mpeFound()` gibt jedem gehaltenen Ton seinen Kanal. Anlass: Osmose, Lampe aus, Punkt blieb stehen.
- Von Hand ausgeschaltet bleibt aus (`mpeEar` im Projekt). Projekte von vorher bleiben, wie sie waren. Ein normales Keyboard auf irgendeinem Kanal loest nichts aus. Test: `tools/mpe_ear_test.h`, gleich in LUFTGITARRE, BRUMMBAER, MOLLOCH.
