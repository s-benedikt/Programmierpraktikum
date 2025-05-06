import nltk
import spacy
from nltk.corpus import wordnet as wn
from collections import Counter

nlp = spacy.load("en_core_web_sm")
nlp.max_length = 2000000

with open("output4.txt", "r", encoding="utf-8") as file:
    text = file.read()

doc = nlp(text)

def get_synonyms(word):
    synonyms = set()
    for syn in wn.synsets(word):
        for lemma in syn.lemmas():
            synonyms.add(lemma.name().lower())
    return synonyms

word_to_find = "eastern"


synonyms = get_synonyms(word_to_find)

synonyms.add(word_to_find.lower())

word_freq = Counter()

for token in doc:
    if token.text.lower() in synonyms:
        word_freq[token.text.lower()] += 1

# Print the frequencies of the word and its synonyms
#print(f"Frequencies of '{word_to_find}' and its synonyms:")
#for word, freq in word_freq.items():
#    print(f"'{word}': {freq}")

import re

phrase = "East Central Europe"
matches = re.findall(re.escape(phrase), text)

count = len(matches)
print(f"The phrase '{phrase}' appears {count} time(s).")