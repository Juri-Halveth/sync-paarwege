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

Der Workflow [Reproduce finite census](.github/workflows/reproduce.yml) führt
bei Pushes und Pull Requests den regulären Zahlen- und Projektionslauf sowie
den Lean-Beweis in getrennten Jobs erneut aus. Die Lean-Laufzeit ist auf
Version 4.0.0 und die SHA-256-Prüfsumme ihres Linux-Releasearchivs festgelegt.

## Zu den einzelnen Ergebnissen

- [Paarindex und Zertifikatsuche](paarzeugen.py) sowie [separate Zählung mit Bitmengen](rotationsaudit.py). Die Rückwärtssuche startet mit (0,0), (1,1), (2,2), (3,3) in einer FIFO-Warteschlange. Für jedes entnommene Zielpaar werden die ungeordneten Vorgängerpaare lexikografisch durchlaufen, je Paar A vor B. Die erste Entdeckung legt das Wort fest. Die Wörter sämtlicher Paare maximaler Distanz werden auf der vollen Startmenge geprüft.
- [Zählung und Unterteilung](belege/rotationsaudit.json). Die feste Auswahl trifft 39.648 Tabellen an der Paaruntergrenze. Weitere 2.992 erreichen sie mit anderen Wörtern. Davon entfallen 484 auf Rotationen, 112 auf weitere Umordnungen und 2.396 auf andere Buchstabenanzahlen. Bei vertauschter Schleifenreihenfolge ergeben sich 3.036 Zusatzfälle.
- [Klassenprüfer](klassen.py), [Klassentabelle](belege/klassen.csv) und [Zielvergleich](belege/paarzielaudit.json). Unter 1.815 Klassen mit erreichter Paaruntergrenze gelingt die Auswahl in 1.609 Klassen bei jeder Nummerierung, in 153 bei einem Teil und in 53 bei keiner. Der Zielvergleich zählt beschriftete Tabellen.
- [Lean-Beweis](quellen/Rotation.lean). Für totale Zustandsabbildungen gilt: Setzt das Wort uv die volle Menge Q zurück, dann setzt auch (vu)² ganz Q zurück. Die Datei enthält die allgemeine Potenzidentität.
- [ABA-Projektionen](optik/ansichten.mjs) und [geometrische Gegenrechnung](grafiktest.py) für 16 Punktidentitäten in vier Ansichten.

## Fachliche Einordnung

Die Suche in einem Paarautomaten und die Suche in der Potenzmenge sind
etablierte Verfahren. Eppstein beschreibt die kürzesten Paarwege bereits in
[*Reset Sequences for Monotonic Automata* (1990), Abschnitt zum allgemeinen Fall](https://ics.uci.edu/~eppstein/pubs/Epp-SJC-90.pdf).
Exakte Verfahren für kürzeste globale Resetwörter werden unter anderem von
[Kisielewicz, Kowalski und Szykuła (2013/2015)](https://arxiv.org/abs/1203.2822)
und [Szykuła und Zyzik (ESA 2022)](https://doi.org/10.4230/LIPIcs.ESA.2022.85)
untersucht.

Dieses Paket untersucht eine vollständig festgelegte Auswahlregel und ihre
Verluste in der endlichen Vierzustandszählung. Die 2.992 zusätzlichen Fälle
beziehen sich auf diese Regel und Zählweise; sie sind kein Vergleich mit
allen publizierten Resetwortverfahren. Die globale Bildmenge im Suchkontext
kann exponentiell viele verschiedene Teilmengen annehmen. Eine allgemeine
polynomielle Laufzeit oder eine wissenschaftliche Neuheit gegenüber allen
Vorarbeiten ist damit nicht belegt. Der Lean-Beweis betrifft den angegebenen
Rotationssatz, nicht die vollständige Python-Implementierung oder ihre Zählung.
