import spacy
import csv
from collections import Counter

nlp = spacy.load("en_core_web_sm")
nlp.max_length = 2000000

with open("output4.txt", "r", encoding="utf-8") as f:
    text = f.read()

doc = nlp(text)

# Tokenize and filter (exclude punctuation, stop words, and spaces)
words = [token.text.lower() for token in doc if token.is_alpha and not token.is_stop]

word_freq = Counter(words)

print(word_freq.most_common(20))

with open("word_frequencies.csv", "w", newline="", encoding="utf-8") as csvfile:
    writer = csv.writer(csvfile)
    writer.writerow(["Word", "Frequency"])
    for word, freq in word_freq.items():
        writer.writerow([word, freq])