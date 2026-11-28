# Ein Paar sieht weniger

Juri Janovski · HALVETH SYNC LAB · Reproduktionspaket v1.0.0

Die Untersuchung umfasst alle 65.536 vollständigen Automaten auf vier beschrifteten Zuständen mit den benannten Buchstaben A und B. Die Startmenge ist die gesamte Zustandsmenge. Gezählt wird, wann die Auswahl eines kürzesten Wortes je schwierigstem Paar ein globales Resetwort an der Paaruntergrenze findet.

## Nachrechnen

Im entpackten Verzeichnis mit Bash, Python ab 3.11 und Node.js (geprüft mit Version 24):

```bash
bash pruefen.sh
```

Der Lauf prüft die Zahlen gegen die mitgelieferten JSON-Dateien, überprüft die Zeilen der Klassentabelle, vergleicht zwei Schleifenreihenfolgen und erzeugt die vier Projektionen neu. Für eine Prüfung der Zahlen allein genügt `python3 -B pruefen.py`. Die Python-Skripte benötigen nur die Standardbibliothek. Der formale Beweis lässt sich mit Lean 4.0.0 prüfen:

```bash
bash pruefen.sh lean
```

## Zu den einzelnen Ergebnissen

- [Paarindex und Zertifikatsuche](paarzeugen.py) sowie [separate Zählung mit Bitmengen](rotationsaudit.py). Die Rückwärtssuche startet mit (0,0), (1,1), (2,2), (3,3) in einer FIFO-Warteschlange. Für jedes entnommene Zielpaar werden die ungeordneten Vorgängerpaare lexikografisch durchlaufen, je Paar A vor B. Die erste Entdeckung legt das Wort fest. Die Wörter sämtlicher Paare maximaler Distanz werden auf der vollen Startmenge geprüft.
- [Zählung und Unterteilung](belege/rotationsaudit.json). Die feste Auswahl trifft 39.648 Tabellen an der Paaruntergrenze. Weitere 2.992 erreichen sie mit anderen Wörtern. Davon entfallen 484 auf Rotationen, 112 auf weitere Umordnungen und 2.396 auf andere Buchstabenanzahlen. Bei vertauschter Schleifenreihenfolge ergeben sich 3.036 Zusatzfälle.
- [Klassenprüfer](klassen.py), [Klassentabelle](belege/klassen.csv) und [Zielvergleich](belege/paarzielaudit.json). Unter 1.815 Klassen mit erreichter Paaruntergrenze gelingt die Auswahl in 1.609 Klassen bei jeder Nummerierung, in 153 bei einem Teil und in 53 bei keiner. Der Zielvergleich zählt beschriftete Tabellen.
- [Lean-Beweis](quellen/Rotation.lean). Für totale Zustandsabbildungen gilt: Setzt das Wort uv die volle Menge Q zurück, dann setzt auch (vu)² ganz Q zurück. Die Datei enthält die allgemeine Potenzidentität.
- [ABA-Projektionen](optik/ansichten.mjs) und [geometrische Gegenrechnung](grafiktest.py) für 16 Punktidentitäten in vier Ansichten.
