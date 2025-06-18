# Programmierpraktikum
## Requirements
- Python 3
- Neo4j 17+
- An existing Neo4j DBMS
- An existing Neo4j DB
- A machine with Windows 11+, macOS 15+ or a up-to-date Unix-Based Linux Distribution
## Execute
Go into the **text_analysis_tool** folder. Create a **.venv** and install the requirements.txt. Also install the languge package you want to use. Use the CMD, navigate to the folder **text_analysis_tool** and run the command **pip install -e .** to install the package. Then execute the **main.py** file.
## Licence
Please reference LICENCE.md
## Sources
Please reference SOURCES.md
## Project Information
Please refenece INFO.md
## Documents
Documents that were required to create during the Seminar and from the Product Owner are stored in the **Documents** folder.

---
## Große Aufgabenblöcke
### NLP Komponente 
- Levensthein-Distanz zur Fehlererkennung 
- Duden zur Ausbesserung der fehlerhaften Wörter
- Personen/Wörter/Länder mit geringer Levensthein-Distanz könnten identisch sein
- Erkennen von Datumsangaben, also z.B 1920 oder 13.12.1920 oder 12/13/1920 usw.
- Synonyme sollten kategorisiert werden
### Graphdatenbank
- Erkannte Wörter von interesse müssen mit anderen Worten in verbindung gebracht werden
- Strukturieren dieser Daten z.B. (Ereignis, Person, Ort, Datum, Kontext, Land)
- Erstellen einer sinnvollen Struktur für die Graphdatenbank
- Einpflegen der Daten
- Aktualisieren der Daten mögl. bzw. löschen
- vereinfachen von Anfragen
### Testen
- Blackbox Testing
- Whitebox Testing
## Ansatz
- Gut Planen und einzelne Bauteile auf interoperabilität auslegen (vor dem Programmieren schon)
- Sprints alle 14 Tage
- Tracken des Fortschritts und was noch gemacht werden muss (am besten wöchentlich)
- Regelmäßige Rücksprache untereinander und mit Product Owner und ggf. mit den Anwendungsexperten