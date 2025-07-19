#import docx
import spacy
from spacy.tokens import Span
from spacy import displacy
#import networkx as nx
from nltk.stem.snowball import EnglishStemmer
import nltk
from nltk.tokenize import sent_tokenize
#from py2neo import Graph, Node, Relationship
from ast import literal_eval
import csv
import sys
import os
import docx2txt
import processing_functions as pf
from nltk.corpus import wordnet as wn
from collections import defaultdict, Counter
import pathlib

nlp = spacy.load("en_core_web_sm")
nltk.download("wordnet", quiet=True)
nltk.download("omw-1.4")

doc = nlp("""This basic fact contributed, 
        of course, to the growing differentiation
        among the three main Slavic groups. But it also 
        created differences within the eastern group itself; 
        between those Antes who remained in the original Slavic 
        homeland in East Central Europe, where they constituted
        a numerous, native population and easily absorbed any 
        foreign element which passed through their territory, 
        and on the other hand, those Slavic pioneers who penetrated 
        beyond the Dnieper Basin into the vast intermediary region 
        which might be called Eastern Europe or Western Eurasia.""")

def test_preprocessing(doc):
    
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
    
    node_dict = {}
    id = 0
    count_dict = pf.count(clean_text)
    sentiment_dict = pf.sentiment_analysis(sentences, wordset, clean_sentences)
    sentence_dict = pf.sentence_analysis(clean_sentences, wordset, 2) 
    pos_labels = pf.label_mapping(doc, wordset)   

    synonym_dict = {}
    for word in wordset:
        syns = pf.get_synonyms_nltk(word)
        valid_syns = [syn for syn in syns if syn in wordset and syn != word]
        synonym_dict[word] = valid_syns

    nodes = []
    valid_node_ids = set()
    for word in wordset:
        node_id = id
        node_dict[word] = []
        node_dict[word].append(node_id)
        node_dict[word].append(word)
        node_dict[word].append(count_dict[word])
        node_dict[word].append(sentiment_dict[word])
        node_dict[word].append(pos_labels.get(word, "X"))
        node_dict[word].append(location_dict.get(word, []))
        
        if count_dict[word] > 1:
            nodes.append([
                node_id,                
                word,                   
                count_dict[word],       
                sentiment_dict[word],
                pos_labels.get(word, "Other"),
                ";".join(map(str, location_dict[word])), 
                pos_labels.get(word, "Other"), 
            ])
            valid_node_ids.add(node_id)
        id += 1

    edges = []
    for word in wordset:
        for word2, weight in sentence_dict[word]:
            src_id = node_dict[word][0]
            tgt_id = node_dict[word2][0]
            if src_id in valid_node_ids and tgt_id in valid_node_ids:
                edges.append([src_id, tgt_id, weight, "CO_OCCURRENCE"])
        
        for word2 in synonym_dict.get(word, []):
            src_id = node_dict[word][0] 
            tgt_id = node_dict[word2][0]       
            if src_id in valid_node_ids and tgt_id in valid_node_ids:  
                edges.append([src_id, tgt_id, 1, "SYNONYM_OF"]) 

    print("nodes: ", nodes)
    print("edges: ", edges)

test_preprocessing(doc)