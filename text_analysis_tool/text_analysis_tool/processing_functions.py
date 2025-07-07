#preprocessing

#imports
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

def clean(tokens):
    """cleans text, returns list of tokens"""
    cleaned = []
    for token in tokens:
        if not token.is_stop:
            #spacy has predefined stopwords in english, one can add custom ones
            if not token.is_punct:
                #this function is designed to clean seperate sentences, so removing . is not a problem
                if not token.text.isspace(): #removes tabs and newlines
                    cleaned.append(token) #lowercase for simpler text analysis
    return cleaned

def lemmatize(tokens):
    """takes list of tokens, returns list of lemmatized strings(words)"""
    lemmaed = [token.lemma_ for token in tokens]
    return lemmaed

def count(words):
    """words is list of cleaned and lemmatized strings, counts word occurences"""
    return dict(Counter(words))

def split_sentences(text):
    """text is a spacy doc object, function splits text into sentences for further use"""
    sentences = list(text.sents)
    return sentences



def sentiment_analysis(sentences, wordset, clean_sentences):
    """
    Enhanced sentiment analysis for academic texts using ensemble methods
    Returns: dictionary {word: [polarity, subjectivity, normalized_score]}
    """
    nlp = spacy.load("en_core_web_sm")
    analyzer = SentimentIntensityAnalyzer()
    sentiment_dict = defaultdict(list)
    
    for sent, clean_sent in zip(sentences, clean_sentences):
        # TextBlob analysis
        tb = TextBlob(sent.text)
        
        # VADER analysis
        vs = analyzer.polarity_scores(sent.text)
        
        # SpaCy dependency parsing for context
        doc = nlp(sent.text)
        negation = any(token.dep_ == "neg" for token in doc)
        
        # Combine scores with weighting
        combined_score = 0.4*vs['compound'] + 0.3*tb.sentiment.polarity # type: ignore
        
        # Adjust for academic context
        if negation:
            combined_score *= -0.8
            
        # Normalize for academic text (less extreme scores)
        normalized_score = np.tanh(combined_score * 0.6)
        
        # Store for each word
        for word in set(clean_sent):
            if word in wordset:
                sentiment_dict[word].append(normalized_score)
    
    # Average scores per word
    return {word: np.mean(scores) if scores else 0 
            for word, scores in sentiment_dict.items()}
def sentence_analysis(clean_sentences, wordset, threshold):
    """determines how often words occur in the same sentence together"""
    count_dict = {(x,y): 0 for x in wordset for y in wordset}
    for sentence in clean_sentences:
        words_in_sentence = set(sentence)
        for x in words_in_sentence:
            for y in words_in_sentence:
                count_dict[(x,y)] += 1
    analysis_dict = {x: [y for y in wordset if count_dict[(x,y)] >= threshold] for x in wordset}
    return analysis_dict

def label_mapping(doc, wordset):
    lemma_pos = defaultdict(list)
    for token in doc:
        if not token.is_punct and not token.is_space:
            lemma = token.lemma_.lower()
            if lemma in wordset:
                lemma_pos[lemma].append(token.pos_)
    
    pos_labels = {}
    for lemma, tags in lemma_pos.items():
        if tags:
            pos_counter = Counter(tags)
            most_common = pos_counter.most_common(1)[0][0]
            pos_labels[lemma] = most_common
        else:
            pos_labels[lemma] = "X"
    return pos_labels

#todo: def synonym_analysis; def label_mapping

def get_synonyms_nltk(word):
    """Gibt eindeutige WordNet-Synonyme für ein Wort zurück."""
    synsets = wn.synsets(word)
    lemmas = set()
    for syn in synsets:
        if syn is not None:
            for lemma in syn.lemmas():
                name = lemma.name().replace("_", " ")
                if name.lower() != word.lower():
                    lemmas.add(name)
    return sorted(lemmas)