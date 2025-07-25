# Programmierpraktikum
## Requirements
- Python 3
- Neo4j 17+
- Java 17 or 21 (!) Java 22+ is unsupported by the Neo4j Bulk Import
- An existing Neo4j DBMS
- An existing Neo4j DB
- A machine with Windows 11+, macOS 15+ or a up-to-date Unix-Based Linux Distribution
## Execute
Go into the `text_analysis_tool` folder. Create a `.venv` and install the `requirements.txt`. Also install the language package you want to use:
```python
python -m spacy download en_core_web_sm
```
Use the CMD, navigate to the folder `text_analysis_tool` and run the command `pip install -e .` to install the package. 
Additionally, run the following code to activate VADER lexicon from NLTK: 
```python
import nltk
nltk.downloader.download('vader_lexicon')
```
Then execute the `main.py` file.


### Usage
In Neo4j Desktop 2, copy the path of the DB directory into the first Directory Input Bar.

Then you can drag and drop your input file into the second Directory Input Bar.

Hit run for execution and wait for it to complete.

## Licence
Please reference LICENCE.md
## Sources
Please reference SOURCES.md
## Project Information
Please refenece INFO.md
## Documents
Documents that were required to create during the Seminar and from the Product Owner are stored in the `Documents` folder.
