import spacy
from collections import Counter
import Levenshtein
import csv
import re

nlp = spacy.load("en_core_web_sm")
nlp.max_length = 1500000

def load_dictionary(csv_path):
    """Load dictionary and create a word-to-index mapping"""
    with open(csv_path, 'r', encoding='utf-8') as file:
        reader = csv.reader(file)
        # Create both lowercase and original case mappings
        word_to_index = {}
        for idx, row in enumerate(reader):
            if row:
                word = row[1].strip()
                word_to_index[word.lower()] = str(idx)  # Lowercase for matching
                word_to_index[word] = str(idx)         # Original case
        return word_to_index

def clean(tokens):
    """Clean tokens by removing stopwords, punctuation, and normalizing case"""
    cleaned = []
    for token in tokens:
        if not token.is_stop:
            if not token.is_punct:
                if not token.text == "\n":
                    cleaned.append(token.text.lower()) # lowercase for simpler text analysis
    return cleaned

def rel_levenshtein(tokens):
    """Find similar words using Levenshtein distance"""
    pairs = set()
    for word1 in tokens:
        for word2 in tokens:
            if not word1 == word2:
                if Levenshtein.ratio(word1, word2) > 0.85:
                    pairs.add((word1, word2))
    return pairs

def analyze(text):
    """Analyze text by cleaning and finding similar words"""
    sentences = list(text.sents)  # For sentence-specific analysis later (not implemented) TODO
    cleaned = clean(text)
    relevantwords = Counter(cleaned)
    similar_pairs = rel_levenshtein(cleaned)
    return relevantwords, similar_pairs

def parse_text(input_path, output_path, word_to_index):
    """Replace known words with indices, leave unknowns as-is"""
    with open(input_path, 'r', encoding='utf-8') as infile, \
         open(output_path, 'w', encoding='utf-8') as outfile:
        
        text_content = infile.read()
        
        # Process the text with spaCy for analysis
        doc = nlp(text_content)
        word_counts, similar_pairs = analyze(doc)
        
        print("Word frequencies:")
        print(word_counts.most_common(10))
        print("\nSimilar word pairs:")
        for pair in similar_pairs:
            print(pair)
        
        # Tokenize while preserving all original characters for parsing
        tokens = re.findall(r'(\w+|\W)', text_content)
        
        processed_tokens = []
        
        for token in tokens:
            if token.strip() and re.match(r'^\w+$', token):  # Only process word tokens
                # Check both original case and lowercase
                replacement = word_to_index.get(token, word_to_index.get(token.lower(), token))
                processed_tokens.append(f"'{replacement}'")
            elif token.strip() == '' or token in {',', '.', '!', '?', ';', ':', '"', "'", 
                                                 '(', ')', '[', ']', '{', '}', '<', '>', 
                                                 '/', '\\', '-', '“', '‘', '’', '”'}:
                # Preserve punctuation and spaces
                processed_tokens.append(token)
            else:
                # Mark unknown tokens
                processed_tokens.append(f"¿{token}?")
        
        # Reconstruct text
        parsed_text = ''.join(processed_tokens)
        outfile.write(parsed_text)

def main():
    input_path = '/Users/benedikt/Documents/Uni/S4/PP/Projekt/programmierpraktikum/Benedikt/text1000.txt'
    output_path = '/Users/benedikt/Documents/Uni/S4/PP/Projekt/programmierpraktikum/Benedikt/parsed.txt'
    dict_path = '/Users/benedikt/Documents/Uni/S4/PP/Projekt/programmierpraktikum/words.csv'
    
    word_to_index = load_dictionary(dict_path)
    parse_text(input_path, output_path, word_to_index)

if __name__ == "__main__":
    main()