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
    
    # Prepare word set and sentence list, track word in sentences
    clean_text = pf.lemmatize(pf.clean(doc))
    wordset = set(clean_text)
    location_dict = {w: [] for w in wordset}
    sentences = pf.split_sentences(doc)
    clean_sentences = []
    for idx, sent in enumerate(sentences): 
        lem = pf.lemmatize(pf.clean(sent))
        clean_sentences.append(lem)
        for w in set(lem): 
            location_dict[w].append(idx)
    
    # Sentiment and sentence analysis
    node_dict = {}
    id = 0
    count_dict = pf.count(clean_text)
    sentiment_dict = pf.sentiment_analysis(sentences, wordset, clean_sentences)
    sentence_dict = pf.sentence_analysis(clean_sentences, wordset, 10) #test tomorrow! else 1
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
            sentiment_dict[word],   # sentiment
            ";".join(map(str, location_dict[word])) # location: ;-separated sentence index
        ])
        id += 1

    # Prepare edges
    edges = []
    for word in wordset:
        # Co-Occurrence edges
        for co_occurrence in sentence_dict[word]: 
            if isinstance(co_occurrence, tuple):
                if len(co_occurrence) == 2:
                    word2, weight = co_occurrence
                elif len(co_occurrence) >= 3:
                    # Extract first two elements if tuple has more than 2 items
                    word2, weight = co_occurrence[:2]
                else:
                    # Skip malformed tuples
                    continue
            else:
                # Handle non-tuple entries
                word2 = co_occurrence
                weight = 1
            edges.append([node_dict[word][0], node_dict[word2][0], weight, "CO_OCCURRENCE"])
        # Synonym edges
        for word2 in synonym_dict.get(word, []):
            edges.append([node_dict[word][0], node_dict[word2][0], 1, "SYNONYM_OF"])

    # Write nodes.csv with updated header
    with open(os.path.join(output_path, "nodes.csv"), mode="w", newline="", encoding='utf-8') as file:
        writer = csv.writer(file)
        # Updated header with additional columns
        writer.writerow([":ID", "text", "type", "chapter", "preprocessed", ":LABEL", "count", "sentiment", "location"])
        writer.writerows(nodes)

    # Write edges.csv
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