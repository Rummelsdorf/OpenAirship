# Projektplan: LZ 127 Graf Zeppelin – 3D-Rekonstruktion und virtuelle Windkanalsimulation

Ich würde dein Projekt so aufbauen, dass du möglichst wenig programmieren musst und trotzdem am Ende eine technisch interessante, historisch orientierte Rekonstruktion der LZ 127 erhältst.

Meine Empfehlung für deinen Linux-PC:

- Blender: 3D-Modellierung des Zeppelins.
- FreeCAD: Technische Geometrie und Maßhaltigkeit.
- SimScale: CFD-Windkanalsimulation über den Browser.
- ParaView: Visualisierung und Analyse der Strömungsergebnisse.

Du musst dafür zunächst weder Python noch OpenFOAM beherrschen.

## 1. Software installieren

Ich würde mit diesen vier Programmen arbeiten:

1. Blender – 3D-Modellierung
Unbedingt installieren- Kostenlos
- Linux-Unterstützung
- Rumpf, Leitwerke und Gondeln modellieren

[Blender herunterladen](<https://www.blender.org/download/>)

2. FreeCAD – technische Konstruktion
- Kostenlos
- Exakte Abmessungen
- Technische Bauteile konstruieren

[FreeCAD herunterladen](<https://www.freecad.org/downloads.php>)

3. SimScale – Windkanal
Einfachster CFD-Einstieg- Browserbasiert
- Grafische Benutzeroberfläche
- Keine lokale CFD-Installation erforderlich

[SimScale öffnen](<https://www.simscale.com/>)

4. ParaView – Simulationsergebnisse
- Druckverteilungen
- Strömungslinien
- Geschwindigkeitsfelder
- 3D-Visualisierung

[ParaView herunterladen](<https://www.paraview.org/download/?utm_source=chatgpt.com>)

FreeCAD ist am Anfang optional. Für den ersten Rumpf reicht Blender vollkommen aus.

## 2. Die historischen Abmessungen als Grundlage

Für die Rekonstruktion würde ich zunächst mit den dokumentierten Hauptabmessungen arbeiten.

AVIÕES MILITARES: Zeppelin - Dirigiveis rigidos alemães

[asasdeferro.blogspot.com](<https://asasdeferro.blogspot.com/2020/01/zeppelin-dirigiveis-rigidos-alemaes_4.html?utm_source=chatgpt.com>)

| Merkmal | Historischer Wert |
| --- | --- |
| Gesamtlänge | 236,6 m |
| Maximaler Durchmesser | 30,5 m |
| Maximale Höhe | ca. 33,7 m |
| Gasvolumen | 105.000 m³ |
| Motoren | 5 × Maybach VL II |

Quelle: historische technische Beschreibung der LZ 127.
Hekma Verlag Maikammer

Ich empfehle, im 3D-Modell konsequent mit Metern zu arbeiten.

## 3. Schritt für Schritt: Zeppelin in Blender modellieren

### Phase A – Rumpf erstellen
1. Blender starten und eine neue Szene öffnen.
2. Den Standardwürfel löschen.
3. Eine UV-Kugel hinzufügen.
4. Die Kugel entlang der Längsachse skalieren.
5. Die Abmessungen zunächst auf 236,6 × 30,5 × 30,5 Meter einstellen.
6. Mit proportionaler Bearbeitung die Enden stärker verjüngen.
7. Die Oberfläche glätten.

Das Ergebnis ist zunächst ein vereinfachter ellipsoidischer Rumpf.

Für die historische Form solltest du anschließend die Längsprofile anhand von technischen Zeichnungen anpassen. Ein Zeppelin besitzt keinen einfachen Ellipsoid-Rumpf.

### Phase B – Leitwerke modellieren
Die LZ 127 hatte eine charakteristische Heckkonstruktion mit vier Leitwerksflächen.
- Oberes Leitwerk
- Unteres Leitwerk
- Linkes Seitenleitwerk
- Rechtes Seitenleitwerk

Diese lassen sich in Blender aus einfachen Mesh-Flächen aufbauen.

### Phase C – Gondeln und Motoren
Engine pod of the original "Graf Zeppelin" with a Maybach VL2 engine. Build in 1928, on display at the Zeppelin Museum Fr… | Zeppelin, Friedrichshafen, Freizeitpark

Anschließend ergänzt du:
- Fünf Motorgondeln.
- Passagiergondel im vorderen unteren Bereich.
- Propeller.
- Fahrwerk und Verbindungselemente.

Für die erste aerodynamische Simulation kannst du die Propeller weglassen. Sie würden die Simulation unnötig komplizieren.

### Phase D – Historische Details
Wenn die Grundform steht, kannst du das Modell weiter verfeinern:
- Duraluminium-Gerüst
- Ringstrukturen
- Hülle
- Gondelfenster
- Motoraufhängungen
- Steuerflächen

Ich würde dafür zwei getrennte Blender-Dateien führen:

- `LZ127_Historical.blend` – vollständiges historisches Modell.
- `LZ127_CFD.blend` – vereinfachtes aerodynamisches Modell.

Das ist wichtig, weil kleine Details bei einer CFD-Simulation häufig keinen Nutzen bringen, aber die Berechnung erschweren.

## 4. Windkanal aufbauen – SimScale
Das ist der spannendste Teil des Projekts.

Ich würde SimScale verwenden, weil du die Simulation grafisch konfigurieren kannst.

### Schritt 1 – Modell exportieren
In Blender:
1. Das vereinfachte CFD-Modell auswählen.
2. Auf `File → Export → STL` gehen.
3. Einheit Meter verwenden.
4. Nur die für die Strömung relevanten Oberflächen exportieren.

Falls SimScale mit der importierten STL-Geometrie Probleme hat, kannst du die Geometrie vorher in FreeCAD reparieren oder als STEP exportieren.

### Schritt 2 – Projekt erstellen
In SimScale:
1. Neues Projekt erstellen.
2. Geometrie hochladen.
3. Als Simulationstyp externe Strömung (Incompressible Flow) auswählen.
4. Eine äußere Strömungsdomäne um den Zeppelin erzeugen.

Der Zeppelin befindet sich dabei in einem virtuellen Windkanal.

### Schritt 3 – Randbedingungen definieren
Für die ersten Untersuchungen würde ich folgende Parameter verwenden:
| Parameter | Startwert |
| --- | --- |
| Luftdichte | 1,225 kg/m³ |
| Lufttemperatur | 15 °C |
| Anströmgeschwindigkeit | 20 m/s |
| Turbulenzmodell | k-ω SST |
| Strömung | Stationär |
| Fluid | Luft |

Die Werte sind ein sinnvoller Ausgangspunkt für eine vereinfachte Simulation auf Meereshöhe, keine historischen Messwerte der LZ 127.

### Schritt 4 – Windgeschwindigkeit variieren
Anschließend würde ich drei Simulationen durchführen:
Versuchsreihe: Geschwindigkeit

10 m/s

36 km/h

Langsame Anströmung

20 m/s

72 km/h

Mittlere Anströmung

30 m/s

108 km/h

Höhere Anströmung

Bei jeder Simulation solltest du insbesondere den Luftwiderstand und die Druckverteilung untersuchen.

### Schritt 5 – Seitenwind untersuchen
Das wäre eine besonders interessante Untersuchung für die LZ 127.
Du kannst die Anströmrichtung verändern und beispielsweise folgende Winkel betrachten:
- 0° – direkte Anströmung von vorne
- 5° – leichter Seitenwind
- 10° – stärkerer Seitenwind
- 15° – ausgeprägte Schräganströmung

Damit kannst du untersuchen, wie sich Seitenkräfte und Momente verändern.

Wichtige Einschränkung: Diese Simulation untersucht die äußere Aerodynamik. Der statische Auftrieb des Zeppelins entsteht hauptsächlich durch den Dichteunterschied zwischen Traggas und Umgebungsluft. Den kann eine gewöhnliche externe Windkanalsimulation nicht vollständig abbilden.

## 5. Simulationsergebnisse mit ParaView untersuchen

In ParaView kannst du deine Ergebnisse visuell untersuchen.

Ich würde vier Darstellungen erstellen:

1. Pressure Contour: Druckverteilung auf der Zeppelinoberfläche.
2. Velocity Contour: Geschwindigkeit der Luft um den Rumpf.
3. Streamlines: Strömungslinien entlang und hinter dem Zeppelin.
4. Wake Visualization: Nachlaufströmung hinter dem Zeppelin.

Besonders interessant wäre ein Vergleich zwischen dem ursprünglichen Rumpf und einem leicht modifizierten Rumpf.

Damit könntest du untersuchen, wie Änderungen an der Rumpfform den Widerstand beeinflussen.

## 6\. Ein realistischer Projektplan

Ich würde das Projekt in fünf Etappen aufteilen.

## Dein Projektfahrplan

   - Blender installieren
   - Oberfläche kennenlernen
   - Historische Referenzzeichnungen sammeln
   - Maßstab und Projektordner festlegen
   - Rumpf modellieren
   - Leitwerke ergänzen
   - Gondeln positionieren
   - Hauptabmessungen überprüfen
   - Motoren und Propeller ergänzen
   - Gerüststruktur modellieren
   - Details und Materialien hinzufügen
   - CFD-Version erstellen
   - SimScale einrichten
   - Geometrie importieren
   - Windkanal erzeugen
   - Netz erstellen
   - Erste Simulation durchführen
   - Unterschiedliche Windgeschwindigkeiten testen
   - Seitenwind untersuchen
   - Druckverteilungen vergleichen
   - Ergebnisse dokumentieren
   Ergebnis: Aerodynamischer Bericht

## 7\. Zwei wichtige technische Hinweise

Erstens: SimScale ist nicht zwingend kostenlos für alle Berechnungen. Die verfügbaren Rechenkontingente und Funktionen hängen vom Tarif ab. Prüfe deshalb vor dem Aufbau des gesamten Projekts die aktuellen Community-Bedingungen. Die offizielle Dokumentation enthält auch ein Tutorial für externe inkompressible Aerodynamik.

Zweitens: OpenFOAM würde ich vorerst nicht installieren. Das wäre meine spätere Alternative, wenn du mehr Kontrolle über die Berechnung möchtest. Die Integration über FreeCAD/CfdOF benötigt mehrere zusätzliche Komponenten und ist für einen Einstieg unnötig komplex.

## 8\. Meine Quellen für die historische Rekonstruktion
Diese Quellen würde ich als Ausgangspunkt verwenden:
- Airship Heritage Trust – [LZ 127 Graf Zeppelin](<https://airshipsonline.com/airships/lz127-graf-zeppelin/?utm_source=chatgpt.com>): technische Informationen und historische Dokumente.
- Deutsches Historisches Museum – [Historische Aufnahme über New York](<https://www.dhm.de/lemo/bestand/objekt/luftschiff-lz-127-ueber-new-york-1929?utm_source=chatgpt.com>) .
- SimScale – [CFD-Tutorial für externe Aerodynamik](<https://www.simscale.com/docs/tutorials/aerodynamic-simulation-vehicle/?utm_source=chatgpt.com>).
- Blender – [Offizielles Handbuch](<https://docs.blender.org/manual/en/latest/?utm_source=chatgpt.com>).

