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
    """
    cleans text, removes stop words and punctuation as well as whitespace
    input: list of tokens
    output: cleaned list of tokens with each token being a word
    """
    cleaned = []
    for token in tokens:
        # spacy has predefined stopwords in english, one can add custom ones
        if not token.is_stop:
            # this function is designed to clean seperate sentences, so removing . is not a problem
            if not token.is_punct:
                # removes tabs and newlines
                if not token.text.isspace():
                    # removes short words
                    if len(token.text) >= 2:
                        cleaned.append(token)
    return cleaned

def lemmatize(tokens):
    """
    reduces each word to its root word
    input: list of tokens with each token being a word
    output:" list of lemmatized lowercased strings
    """
    lemmaed = [token.lemma_.lower() for token in tokens]
    # .lemma_ is a predefined spacy funtion, reducing words to their root words
    # this is useful so e.g. words and their respective plurals are not seen as different words
    return lemmaed

def count(words):
    """
    counts word occurences
    input: list of cleaned and lemmatized strings
    output: dictionary with key being a word and its value the amount of occurences
    """
    return dict(Counter(words))

def split_sentences(text):
    """
    splits text into sentences for further use
    input: spacy doc
    output: list of spacy sentence objects
    """
    sentences = list(text.sents)
    return sentences


def sentiment_analysis(sentences, wordset, clean_sentences):
    """
    Enhanced sentiment analysis for texts using ensemble methods
    output: dictionary {word: [polarity, subjectivity, normalized_score]}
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
            
        # Normalize for academic text type (less extreme scores)
        normalized_score = np.tanh(combined_score * 0.6)
        
        # Store for each word
        for word in set(clean_sent):
            if word in wordset:
                sentiment_dict[word].append(normalized_score)
    
    # Average scores per word
    return {word: np.mean(scores) if scores else 0 
            for word, scores in sentiment_dict.items()}

""" Determines how often words occur together in the same sentence
and returns for each word a list of (other_word, count) tuple where count >= threshold.
Iterates over each sentence's token list, removes duplicate tokens in the same sentence, 
conversion to list (again) to index by position 
increment count for both directions to make lookups later simpler when treating undirected co-occurrences
Args:
    clean_sentences (List[List[str]]): Each sentence as a list of lemmatized tokens.
    wordset (Set[str]): The set of all unique tokens in the document.
    threshold (int): Minimum co‑occurrence count to include a pair
Returns:
    dict: Mapping (word1, word2) → co‑occurrence count. """
def sentence_analysis(clean_sentences, wordset, threshold):
    #TODO: (isa) adjust function so amount of co_occurences will be returned as well, adjusting threshold
    """
    determines how often words occur in the same sentence together
    input: list of cleaned sentences, set of words occuring in the text
    output: dictionary with key being each word of the wordset and value being a list of 
            tuples with words and the number of co_occurrences
    """
    # initialise all counts to zero
    #count_dict = {(x,y): 0 for x in wordset for y in wordset}
    count_dict = defaultdict(int)

    # go through each sentence
    for sentence in clean_sentences:

        # go through each pair of words in current sentence
        words_in_sentence = set(sentence)
        word_list = list(words_in_sentence)
        for i in range(len(word_list)): 
            for j in range(len(word_list)): 
                x = word_list[i]
                y = word_list[j]
                count_dict[(x,y)] += 1
                count_dict[(y,x)] += 1
        
        
        #for x in words_in_sentence:
            #for y in words_in_sentence:

                # increase counter for current pair of words (as long as the words are not the same)
                #if x != y:
                    #count_dict[(x,y)] += 1
    #analysis_dict = {x: [(y, count_dict[(x,y)]) for y in wordset if count_dict[(x,y)] >= threshold] for x in wordset}
    for x in wordset:
        pairs = []
        for y in wordset:
            if x == y: 
                continue    # skip pairing a word with itself
            count = count_dict.get((x,y), 0)    # Retrieve count, default 0 if pair never occurred
            if count >= threshold:
                pairs.append((y, count))
        analysis_dict[x] = pairs
    return analysis_dict

''' Assigns each lemma in wordset its most frequent Part‑Of‑Speech tag based on the tokens in the SpaCy Doc.
Args:
    doc (spacy.tokens.Doc): Parsed document with token attributes.
    wordset (Set[str]): Set of lemmatized, lowercase words to label.
Returns:
    Dict[str, str]: Mapping lemma → POS tag (e.g., "NOUN", "VERB"). '''
def label_mapping(doc, wordset):    # 1) for each lemma: collect all POS tags
    lemma_pos = defaultdict(list)   # starts each new key with an empty list
    for token in doc:
        if not token.is_punct and not token.is_space:
            lemma = token.lemma_.lower()
            if lemma in wordset:        # only lemmas from "wordset"
                lemma_pos[lemma].append(token.pos_)
    
    pos_labels = {}                 # 2) reduce each lemma's list of tags to its single most common tag
    for lemma, tags in lemma_pos.items():
        if tags:
            pos_counter = Counter(tags)         # count frequencies of each POS tag in tags list
            most_common = pos_counter.most_common(1)[0][0]      # most_common(1) returns [(tag, count)]; takes most common tag
            pos_labels[lemma] = most_common
        else:
            pos_labels[lemma] = "X"         # if no tag assigned, assign "X" as default fallback
    return pos_labels

'''Returns a list of unique WordNet synonyms for a given word
Args:
    word (str): Target word (case-insensitive).
Returns:
    List[str]: Alphabetically sorted list of synonyms (without the original word) '''
def get_synonyms_nltk(word):
    """Gibt eindeutige WordNet-Synonyme für ein Wort zurück."""
    synsets = wn.synsets(word)      # retrieve all synsets (sense clusters) for "word" from WordNet (NLTK Corpus)
    lemmas = set()                  # set to collect synonyms (to avoid duplicates)
    for syn in synsets:
        if syn is not None:
            for lemma in syn.lemmas():      # for each synset: iterate through its lemma objects
                name = lemma.name().replace("_", " ")
                if name.lower() != word.lower():        # exclude original word 
                    lemmas.add(name)
    return sorted(lemmas)           # returns a sorted list of the collected synonyms