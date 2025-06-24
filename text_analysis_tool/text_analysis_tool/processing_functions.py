#preprocessing

#imports
import spacy
from collections import Counter
from nltk.sentiment.vader import SentimentIntensityAnalyzer

nlp = spacy.load("en_core_web_sm")

def clean(tokens):
    """cleans text, returns list of strings(words)"""
    cleaned = []
    for token in tokens:
        if not token.is_stop:
            #spacy has predefined stopwords in english, one can add custom ones
            if not token.is_punct:
                #this function is designed to clean seperate sentences, so removing . is not a problem
                if not token.text == "\n":
                    cleaned.append(token.text.lower()) #lowercase for simpler text analysis
    return cleaned

def lemmatize(strings):
    """takes list of strings(words), returns list of lemmatized strings(words)"""
    lemmaed = []
    tokens = nlp(" ".join(strings))
    for token in tokens:
        lemmaed.append(token.lemma_)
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
        temp_word_dict[word] = []
        for sent in range(0, len(clean_sentences)):
            if word in clean_sentences[sent]:
                temp_word_dict[word].append(sentiments[sent])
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
    count_dict = {}
    for x in wordset:
        for y in wordset:
            count_dict[(x,y)] = 0
            if x == y:
                continue
            else:
                for sentence in clean_sentences:
                    if x in sentence and y in sentence:
                        count_dict[(x,y)] += 1
    analysis_dict = {}
    for x in wordset:
        analysis_dict[x] = []
        for y in wordset:
            if count_dict[(x,y)] >= threshold:
                analysis_dict[x].append(y)
    return analysis_dict

#todo: def synonym_analysis; def label_mapping