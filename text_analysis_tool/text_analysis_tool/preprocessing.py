import docx
import spacy
from spacy.tokens import Span
from spacy import displacy
import networkx as nx
from nltk.stem.snowball import EnglishStemmer
import nltk
from nltk.tokenize import sent_tokenize
from py2neo import Graph, Node, Relationship
from ast import literal_eval
import csv
import sys
import os
import docx2txt
from text_analysis_tool import processing_functions as pf
from nltk.corpus import wordnet as wn
from collections import defaultdict, Counter
import pathlib

nlp = spacy.load("en_core_web_sm")
nltk.download("wordnet", quiet=True)
nltk.download("omw-1.4")

def preprocessing(input_doc, output_path):
    text = docx2txt.process(input_doc)
    nlp.max_length = 1300000
    doc = nlp(text)
    
    # Prepare word set and sentence list
    clean_text = pf.lemmatize(pf.clean(doc))
    wordset = set(clean_text)
    sentences = pf.split_sentences(doc)
    clean_sentences = [pf.lemmatize(pf.clean(sent)) for sent in sentences]
    
    # Sentiment and sentence analysis
    node_dict = {}
    id = 0
    count_dict = pf.count(clean_text)
    sentiment_dict = pf.sentiment_analysis(sentences, wordset, clean_sentences)
    sentence_dict = pf.sentence_analysis(clean_sentences, wordset, 10)
    pos_labels = pf.label_mapping(doc, wordset)   
    
    # Synonym analysis
    synonym_dict = {}
    for word in wordset:
        syns = pf.get_synonyms_nltk(word)
        valid_syns = [syn for syn in syns if syn in wordset and syn != word]
        synonym_dict[word] = valid_syns

    # Prepare nodes with additional columns
    nodes = []
    for word in wordset:
        node_id = id
        node_dict[word] = []
        node_dict[word].append(node_id)
        node_dict[word].append(word)
        node_dict[word].append(count_dict[word])
        node_dict[word].append(sentiment_dict[word])
        node_dict[word].append(pos_labels.get(word, "X"))
        
        # Create node with all properties
        nodes.append([
            node_id,                # :ID
            word,                   # text
            pos_labels.get(word, "Other"), # type
            "",                     # chapter
            "",                     # preprocessed
            pos_labels.get(word, "Other"), # :LABEL (intentionally same as "type" for downstream processing compatibility)
            count_dict[word],       # count
            sentiment_dict[word]    # sentiment
        ])
        id += 1

    # Prepare edges
    edges = []
    for word in wordset:
        # Co-Occurrence edges
        for word2, weight in sentence_dict[word]:
            edges.append([node_dict[word][0], node_dict[word2][0], weight, "CO_OCCURRENCE"])
        # Synonym edges
        for word2 in synonym_dict.get(word, []):
            edges.append([node_dict[word][0], node_dict[word2][0], 1, "SYNONYM_OF"])

    # Write nodes.csv with updated header
    with open(os.path.join(output_path, "nodes.csv"), mode="w", newline="", encoding='utf-8') as file:
        writer = csv.writer(file)
        # Updated header with additional columns
        writer.writerow([":ID", "text", "type", "chapter", "preprocessed", ":LABEL", "count", "sentiment"])
        writer.writerows(nodes)

    # Write edges.csv (unchanged)
    with open(os.path.join(output_path, "edges.csv"), mode="w", newline="", encoding='utf-8') as file:
        writer = csv.writer(file)
        writer.writerow([":START_ID", ":END_ID", "weight", ":TYPE"])
        writer.writerows(edges)

def __init__(input_path, output_path):
    print("The __init__ function was called.")
    preprocessing(input_path, output_path)

if __name__ == "__main__":
    # Example usage
    base_dir = pathlib.Path(__file__).parent.parent
    input_doc = str((base_dir / "contents" / "input" / "input.docx").resolve())
    output_path = str((base_dir / "contents" / "output").resolve())
    __init__(input_doc, output_path)