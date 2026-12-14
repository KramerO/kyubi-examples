# Pharma-Beispiel (synthetisch)

Stammdaten für das Beispielprojekt aus `KyubiETL/docs/wp/WP-37.0.md` (M37). Alle Namen sind fiktiv;
die Länder sind echte ISO-Codes. Lizenz: Apache-2.0 wie das Repo (D-271).

Erzeugen (gleicher Seed → gleiche Dateien):

    python3 examples/pharma/generate.py --out <ordner> --seed 37

Tests (nur Standardbibliothek):

    python3 -m unittest examples/pharma/test_generate.py

Stand: WP-37.1 (Stammdaten). Marktdaten, Patente, Studien und Verkauf folgen in WP-37.2 bis 37.4.
