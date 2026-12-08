# LZ 127 „Graf Zeppelin“ – prozedurales Blender-Modell

Dieses Verzeichnis enthält eine vollständig prozedural erzeugte
3D-Rekonstruktion des Starrluftschiffs **LZ 127 „Graf Zeppelin“**
(Kennzeichen **D-LZ 127**). Das Modell wird von einem einzigen
Blender-Python-Skript (`build_lz127.py`) aufgebaut. Es werden keine
externen Meshes, Texturen oder CAD-Dateien geladen.

> **Hinweis:** Das Modell ist eine künstlerische Rekonstruktion auf Basis
> historischer Fotos und Zeichnungen. Es ist **kein zertifiziertes
> Konstruktions-, Festigkeits- oder Aerodynamikmodell**. Abmessungen,
> Farbtöne und Detailpositionen sind Näherungen.

![Hero-Ansicht](renders/01_hero.png)

---

## Kurzdaten

| Merkmal | Wert |
| --- | --- |
| Bauart | Deutsches Starrluftschiff, Wasserstoff-Traggas |
| Länge | 236,6 m |
| Maximaler Durchmesser | 30,5 m |
| Gesamthöhe (mit Leitwerk) | ca. 33,5 m (Quellen nennen 33,5–33,7 m) |
| Hüllenvolumen | 105.000 m³ |
| Antrieb | 5 × Maybach VL II, je ca. 410 kW (550 PS) |
| Propeller | Zweiblättrige Holzpropeller, 3,4 m Durchmesser |
| Passagiergondel | ca. 30 m × 6 m |
| Erster Flug | 18. September 1928 |
| Außerdienststellung | 1937 |

Die im Modell verwendeten Koordinaten:

- Ursprung: Hüllenmitte
- **+X** = Bug, **−X** = Heck
- **+Y** = Steuerbord, **−Y** = Backbord
- **+Z** = oben
- Einheit: **Meter**

---

## Dateien

| Datei | Inhalt |
| --- | --- |
| `build_lz127.py` | Vollständiges, reproduzierbares Aufbau-, Render- und Exportskript (bpy). |
| `LZ127_GrafZeppelin.blend` | Bearbeitbare Szene mit Modell, Materialien, Kameras und Lichtsetup. |
| `LZ127_GrafZeppelin.glb` | glTF-2.0-Export für Viewer und Web-Darstellung (mit gepackter Flag-Textur). |
| `LZ127_GrafZeppelin_CFD.stl` | Vereinfachte Oberfläche für externe CFD-Vorbereitung (Binär-STL, Meter). |
| `model_manifest.json` | Maschinenlesbare Metadaten: Abmessungen, Statistik, Dateien, Grenzen. |
| `renders/` | Sieben Vorschau-Renderings (1600 × 900 px). |
| `lz127_graf_zeppelin.json` | Bestehende historische Datensammlung (Markdown-Inhalt mit `.json`-Endung). |
| `recommendations.md` | Bestehender Projektplan zum Thema 3D-Rekonstruktion und CFD. |

---

## Neu erzeugen

Voraussetzungen: **Blender 4.0.2** (headless getestet) mit Eevee.

```bash
cd examples/LZ127GrafZeppelin
blender --background --python build_lz127.py
```

Das Skript:

1. baut die Szene von Grund auf neu auf,
2. rendert die sieben Ansichten nach `renders/`,
3. exportiert `LZ127_GrafZeppelin.glb` und `LZ127_GrafZeppelin_CFD.stl`,
4. schreibt `model_manifest.json`,
5. speichert `LZ127_GrafZeppelin.blend`.

Die Laufzeit beträgt auf einem normalen Linux-Rechner wenige Minuten.
Alle Pfade sind relativ zum Skriptverzeichnis.

---

## Modellaufbau

- **Hüllenkörper:** Rotationskörper mit 240 Profilstützstellen und
  128 Umfangssegmenten; 18 ringförmige Gerüstnähte als leicht erhabene
  Bänder.
- **Bug und Heck:** Metallabschlüsse, Bugkappe und Heckkonus.
- **Leitwerk:** Vier feste Flossen und vier bewegliche Ruder-/Höhenruder-
  platten. Die obere und untere Seitenruderfläche tragen die
  Schwarz-Weiß-Rot-Flagge; die seitlichen Flächen sind neutral.
  Die Flossen sind leicht verrundet (Bevel) und als separate Platten
  aufgebaut.
- **Passagiergondel:** 30 m lange, tropfenförmige Gondel unter dem Bug mit
  durchgehendem Fensterband, Fensterrahmen und horizontalen Rails.
- **Motorgondeln:** Fünf Gondeln (zwei seitliche Paare bei 0,38 und 0,51
  der Länge sowie eine mittlere Heckgondel bei 0,70), jeweils mit
  Streben, Propellerwelle und zweiblättrigem Holzpropeller.
- **Beschriftung:** „GRAF ZEPPELIN“ am unteren Bugflankenbereich,
  „D-LZ 127“ an der hinteren Rumpfflanke und auf der festen Seitenflosse.
  Die Schriften werden als flache Glyphen erzeugt, auf die gekrümmte
  Hüllenoberfläche projiziert und für die Gegenseite gespiegelt.
- **Materialien:** Silberne, leicht metallische Hüllen- und Flossen-
  materialien, dunkle Fenstergläser, Metallrahmen, Holzpropeller sowie
  separate Schwarz-, Weiß- und Rot-Töne für die Flagge.

### Struktur in der `.blend`-Datei

- 63 Mesh-Objekte, alle unter dem Empty `LZ127_Root` aufgehängt
- 53.308 Vertices, 96.660 Dreiecke
- 13 Materialien, eine gepackte 8 × 96-Pixel-Flaggentextur
- 7 Kameras und 3 Sonnenlichter (nicht Teil des Modell-Rigs)

### GLB und STL

- **GLB:** 63 Meshes, 13 Materialien, 1 eingebettetes Bild; Y-up gemäß
  glTF-Konvention.
- **STL:** 53 Objekte, 85.716 Dreiecke, Binärformat. Enthält Hülle,
  Endbeschläge, Leitwerke, Gondelkörper und Motorgondeln. Nicht enthalten
  sind Nähte, Fensterrahmen, Beschriftungen und die Flaggentextur.
- Das STL besteht bewusst aus **getrennten, überlappenden Hüllflächen**
  (keine Boolean-Vereinigung). Für eine CFD-Rechnung muss es in einem
  Meshing-Werkzeug repariert bzw. vereinigt werden.

---

## Vorschau-Renderings

Alle Bilder: Eevee, 1600 × 900 px, 48 Samples, AgX-Farbmanagement.

| Ansicht | Datei |
| --- | --- |
| Hero / Dreiviertelansicht | [`renders/01_hero.png`](renders/01_hero.png) |
| Seite Steuerbord | [`renders/02_side_starboard.png`](renders/02_side_starboard.png) |
| Front | [`renders/03_front.png`](renders/03_front.png) |
| Draufsicht | [`renders/04_top.png`](renders/04_top.png) |
| Bug und Passagiergondel | [`renders/05_nose_gondola.png`](renders/05_nose_gondola.png) |
| Heck und Leitwerk | [`renders/06_tail_fins.png`](renders/06_tail_fins.png) |
| Heck-Dreiviertelansicht | [`renders/07_rear_quarter.png`](renders/07_rear_quarter.png) |

---

## Durchgeführte Prüfungen

- Das Build-Skript lief vollständig durch (`blender --background --python
  build_lz127.py`) und erzeugte alle sieben Renderings sowie `.blend`,
  `.glb`, `.stl` und `model_manifest.json`.
- GLB-Header und JSON-Chunk geparst: gültiges glTF 2.0, 63 Meshes,
  13 Materialien, 1 Bild.
- STL-Größe geprüft: 85.716 Dreiecke entsprechen exakt der erwarteten
  Binär-STL-Dateigröße (4.285.884 Bytes).
- In der `.blend`: 63 Mesh-Objekte, alle unter `LZ127_Root`; keine
  verwaisten Modellobjekte.
- Alle sieben Renderings visuell auf Beschriftung, Flaggen, Leitwerk,
  Gondel, Motoren und Propeller geprüft.

Eine automatische Mannigfaltigkeits-/Selbstschnittprüfung der STL-
Hüllflächen wurde nicht durchgeführt; die überlappenden Schalen sind
beabsichtigt und im Manifest dokumentiert.

---

## Grenzen des Modells

- Die Hülle ist ein glatter Rotationskörper. Innere Struktur, Gasszellen,
  Gerüst, Drähte und Ballastanlage sind nicht modelliert.
- Die Beschriftungen und die Flaggenanordnung folgen historischen Fotos,
  sind aber in Größe, Position und Farbton angenähert.
- Die Motorgondeln und Propeller sind stark vereinfacht; die
  Propellerblätter sind keine aerodynamisch geformten Profile.
- Das Modell ist nicht für Festigkeits-, Volumen- oder
  Widerstandsrechnungen validiert.
- Das STL ist keine fertige CFD-Geometrie, sondern eine Ausgangsbasis.

---

## Quellen und Referenzen

Für die historischen Abmessungen und die Gestaltung wurden unter anderem
herangezogen:

- Wikipedia: „LZ 127 Graf Zeppelin“
- Airships.net: LZ-127 Graf Zeppelin
- Zeppelin Museum Friedrichshafen (historische Fotos)
- Zeitgenössische Fotos und technische Zeichnungen, u. a. die in
  `recommendations.md` genannten Referenzen

Die Quellen dienen der Orientierung; das Ergebnis ist eine Interpretation,
keine Vermessung des Originals.

---

## KI-Hinweis

Dieses Modell und die zugehörigen Dateien wurden am 8. Dezember 2026 von
einem KI-Agenten erstellt:

- **Modell:** DeepSeek V4.1 Flash Free
- **Rolle:** KI-Agent (Geometrie, Materialien, Renderings, Exporte)
- **Werkzeug:** Blender 4.0.2, Python/bpy, headless unter Linux

Die Erzeugung ist über `build_lz127.py` reproduzierbar. Es wird keine
menschliche Urheberschaft an der prozeduralen Geometrie beansprucht.
