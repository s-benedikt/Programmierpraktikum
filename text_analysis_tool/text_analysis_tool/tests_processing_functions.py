# tests
import processing_functions as pf
import spacy
from collections import Counter
from nltk.sentiment.vader import SentimentIntensityAnalyzer
from collections import defaultdict
from nltk.corpus import wordnet as wn
from textblob import TextBlob
import spacy
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
import numpy as np
nlp = spacy.load("en_core_web_sm")

# test text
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

doc2 = nlp("The war was horrifying. People were thrilled and happy")

def test_pf_main():
    #clean:
    cleaned = pf.clean(doc)
    #print(pf.clean(doc))

    # lemmatize
    lemmatized = pf.lemmatize(cleaned)
    #print(lemmatized)

    # count
    counted = pf.count(lemmatized)
    #print(counted)

    # split sentences
    split_sents = pf.split_sentences(doc)
    #print(split_sents)

    # sentiment_analysis
    doc2sents = pf.split_sentences(doc2)
    doc2wordset = set(pf.lemmatize(pf.clean(doc2)))
    doc2cleansents = []
    for sent in doc2sents: 
        lem = pf.lemmatize(pf.clean(sent))
        doc2cleansents.append(lem)
    sentiment = pf.sentiment_analysis(doc2sents, doc2wordset, doc2cleansents)
    #print(sentiment)

    # sentence analysis
    wordset = set(lemmatized)
    cleansents = []
    for sent in split_sents: 
        lem = pf.lemmatize(pf.clean(sent))
        cleansents.append(lem)
    co_occurrences = pf.sentence_analysis(cleansents, wordset, 2)
    #print(co_occurrences)

    # label mapping
    labels = pf.label_mapping(doc, wordset)
    #print(labels)

    # synonym analysis
    synonyms = {}
    for word in wordset:
        syns = pf.get_synonyms_nltk(word)
        valid_syns = [syn for syn in syns if syn in wordset and syn != word]
        synonyms[word] = valid_syns
    #print(synonyms)

test_pf_main()