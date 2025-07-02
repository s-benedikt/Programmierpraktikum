#preprocessing

#imports
import spacy
from collections import Counter
from nltk.sentiment.vader import SentimentIntensityAnalyzer
from collections import defaultdict
from nltk.corpus import wordnet as wn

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
    """determines sentiment of every word of wordset by analyzing sentence sentiments; each word has 3 values (pos, neu, neg)"""
    analyzer = SentimentIntensityAnalyzer()
    sentiments = []
    for sent in sentences:
        sentence = " ".join([token.text for token in sent])
        sentiment_dict = analyzer.polarity_scores(sentence)
        sentiments.append([sentiment_dict["pos"], sentiment_dict["neu"], sentiment_dict["neg"]])
    temp_word_dict = {}
    for word in wordset:
        temp_word_dict[word] = [sentiments[sent] for sent in range(0, len(clean_sentences)) if word in clean_sentences[sent]]
    word_dict = {}
    for word in temp_word_dict:
        sum_pos = 0
        sum_neu = 0
        sum_neg = 0
        for con in temp_word_dict[word]:
            sum_pos += con[0]
            sum_neu += con[1]
            sum_neg += con[2]
        word_dict[word] = [round(sum_pos/len(temp_word_dict[word]), 3), round(sum_neu/len(temp_word_dict[word]), 3), round(sum_neg/len(temp_word_dict[word]), 3)]
    return word_dict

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
    """Gibt eindeutige WordNet‑Synonyme für ein Wort zurück."""
    synsets = wn.synsets(word)
    lemmas = set()
    for syn in synsets:
        if syn is not None:
            for lemma in syn.lemmas():
                name = lemma.name().replace("_", " ")
                if name.lower() != word.lower():
                    lemmas.add(name)
    return sorted(lemmas)