import spacy
import csv

nlp = spacy.load("en_core_web_sm")
nlp.max_length = 2_000_000

with open("output4.txt", "r", encoding="utf-8") as file:
    text = file.read()

doc = nlp(text)

with open("entities4.csv", "w", newline="", encoding="utf-8") as csvfile:
    writer = csv.writer(csvfile)
    writer.writerow(["Text", "Start", "Ende", "Label"])  # Header

    for ent in doc.ents:
        writer.writerow([ent.text, ent.start_char, ent.end_char, ent.label_])
