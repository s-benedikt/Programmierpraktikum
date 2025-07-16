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

nlp = spacy.load("en_core_web_lg")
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
    
    ''' Synonym analysis: 
    First: Initializes an empty dictionary for storing the synonyms for each word from wordset (cleaned text)
    Loops through each word in the given set "wordset" and gets a list of synonyms for a word using a function from processing_functions.py module
    valid_syns: Filter the synonyms i.e. they have to be present in "wordset" + exclude the word itself
    Finally: Stores the filtered list of synonyms in dictionary under the current word
    key: word from wordset; value: list of its synonyms (NLTK based, but must also appear in wordset, excluding self-matching)'''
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
        node_dict[word].append(location_dict.get(word, []))
        
        # Create node with all properties
        nodes.append([
            node_id,                # :ID
            word,                   # text
            count_dict[word],       # count
            sentiment_dict[word],
            pos_labels.get(word, "Other"), # type
            #"",                     # chapter
            #"",                     # preprocessed
            ";".join(map(str, location_dict[word])) # location: ;-separated sentence index
            pos_labels.get(word, "Other"), # :LABEL (intentionally same as "type" for downstream processing compatibility)
        ])
        id += 1

    ''' Prepares edges for graph database neo4j 
    Initialises an empty list to collect edges between word nodes based on co-occurrence in a sentence 
    Iterates over each word in the given set of words "sentence_dict"
    In this loop if the co-occurrence is stored as a tuple:
    case a (standard): tuple contains: other word, weight
    case b (elif): tuple has 3 or more items - only first two will be used, rest is ignored
    case c (else): malformed or empty tuples are skipped 
    weight (on edge CO_OCCURRENCE): represents how often two connected words appear together in the same sentence
    i.e. higher weight indicates stronger association of two words in the text '''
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
                # Handle non-tuple entries (likely )
                word2 = co_occurrence
                weight = 1
            edges.append([
                node_dict[word][0],     # source node ID
                node_dict[word2][0],    # target node ID
                weight,                 # weight of the co-occurrence ()
                "CO_OCCURRENCE"])       # label / type of the edge (relationship)
        
        ''' Synonym edges: 
        synonym_dict[word] is a list of words that are synonyms of "word" (also appear in the text)
        Creates an edge [source_id, target_id, weight, type] for each synonym pair.'''
        for word2 in synonym_dict.get(word, []):
            edges.append([
                node_dict[word][0],     # :START_ID - unique numeric ID of the source word node
                node_dict[word2][0],    # :END_ID - unique numeric ID of the target (synonym) node
                1,                      # weight - assign default weight 1 to synonym links
                "SYNONYM_OF"])          # relationship type label, indicates synonym relationship

    # Write nodes.csv with updated header
    with open(os.path.join(output_path, "nodes.csv"), mode="w", newline="", encoding='utf-8') as file:
        writer = csv.writer(file)
        # Updated header with additional columns
        writer.writerow([":ID", "text", "count", "sentiment", "type", "location", ":LABEL"])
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