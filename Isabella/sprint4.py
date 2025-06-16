import spacy
from collections import Counter
import Levenshtein
nlp = spacy.load("en_core_web_sm")
import nltk
from nltk.sentiment.vader import SentimentIntensityAnalyzer


doc = nlp("""The shortcomings of such a limited interpretation of Europe became evident
as soon as the process of liberation and reconstruction of East Central Europe
was almost completed after World War I. But even then the so-called “new”
nations of that whole region, most of them very old indeed, were usually
studied without sufficient consideration of their historical background. And,
both in Western Europe and in America, the realization of their importance in
the making and organizing of Europe had hardly started when the normal
development of that crucial region was once more interrupted by World War
II. In the unfinished peace settlement after the last war, all these nations were
sacrificed to another wave of imperialism in one of its contemporary
totalitarian forms.
No permanent peace will be established before their traditional place in the
European community, now enlarged as the Atlantic community, is restored.
Historical science can contribute to such a solution by promoting a better
understanding of the antecedents. But as a science, history will first have to
repair its own mistake in overlooking so large a territory near the very heart of
the European Continent. That territory, which never has been a historical
unit, in spite of so many experiences which all its peoples had in common, is
not a geographical unit either. And as it has happened with all historical
regions, it did not even have any permanent boundaries.
Hence the initial difficulty of giving to that part of Europe a truly fitting
name. The difficulty is increased by the artificial character of all the
conventional divisions of the Continent into a certain number of regions. If
only two of them, Western and Eastern Europe, are distinguished, it is
impossible to find a proper place for a territory which does not belong in toto
to either part. If the conception of a Central Europe is added, it must be
specified at once that there is an inherent dualism in that central region.
Leaving aside its western, homogeneously German section, only the eastern
section can be roughly identified with the “new” or “unknown” field of study
which is being introduced here into the general framework and pattern of
European history. For that very reason the name East Central Europe seems
most appropriate.
10
That means, of course, a geographical division of Europe, not into two or
three but into four basic regions . Western, West Central, East Central, and
Eastern. And such a division is clearly justified, so far as the main body of the
Continent is concerned. But the question arises as to how the great European
peninsulas fit into that division. In the case of East Central Europe, this is the
question of its relationship to the Balkan Peninsula.
The Balkans are not only geographically different from the Danubian lands,
but they differ even more from the great plain north of the Sudeten and
Carpathian mountains. In the days of the Mediterranean community which
preceded the European, the Balkan Peninsula, and particularly its Greek
extension—historically the oldest section of Europe—had been an integral
part of that earliest community, and eventually of the Roman Empire. That
Empire advanced to the Danube and even crossed it temporarily into Dacia.
But the main part of East Central Europe remained outside; it was not even
touched by Roman influence, as was West Central Europe up to the Elbe, and
it definitely belonged to the historically younger part of Europe which entered
the European community, and history in general, not before the centuries
which followed the fall of the Empire in the West. At the same time, some of
the peoples of East Central Europe invaded the European territory of the
Eastern Empire, that is, the Balkans. They penetrated even as far as Greece,
and definitely settled in most of the main northern section of the peninsula.
A large section of the original Eastern Europe was thus associated with East
Central Europe through a historical process which disregarded the
geographical factor as quite frequently happens. That very factor facilitated
the eastern expansion of other peoples of East Central Europe through an
early process of colonization; an advance through the practically unlimited
European Plain in the direction of Asia. It was only then that the large region,
which geographically is Eastern Europe, was also historically connected with
Europe proper. But without discussing here the highly controversial question
as to what extent that colonial area in the Volga Basin ever became fully
European in the historical sense, it must immediately be pointed out that it
always remained different from East Central Europe. The boundary between
the two regions, hardly a natural frontier, fluctuated back and forth of course.
11
""")

def clean(tokens):
    cleaned = []
    for token in tokens:
        if not token.is_stop:
            #spacy has predefined stopwords in english, one can add custom ones
            if not token.is_punct:
                #this function is designed to clean seperate sentences, so removing . is not a problem
                if not token.text == "\n":
                    cleaned.append(token.text.lower()) #lowercase for simpler text analysis
    return cleaned

def lemmatization(strings):
    lemmaed = []
    tokens = nlp(" ".join(strings))
    for token in tokens:
        lemmaed.append(token.lemma_)
    return lemmaed

def main(text):
    wordset = set(lemmatization(clean(text)))
    #list with sentences with each sentence being a list of cleaned tokens
    sentences = list(text.sents)
    #sentiments of a sentence
    analyzer = SentimentIntensityAnalyzer()
    sentiments = []
    for sent in sentences:
        sentence = " ".join([token.text for token in sent])
        sentiment_dict = analyzer.polarity_scores(sentence)
        sentiments.append([sentiment_dict["pos"], sentiment_dict["neu"], sentiment_dict["neg"]])
    cleanedsentences = []
    for sent in sentences:
        cleanedsentences.append(lemmatization(clean(sent)))
    temp_word_dict = {}
    for word in wordset:
        temp_word_dict[word] = []
        for sent in range(0, len(cleanedsentences)):
            if word in cleanedsentences[sent]:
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
        word_dict[word] = [sum_pos/len(temp_word_dict[word]), sum_neu/len(temp_word_dict[word]), sum_neg/len(temp_word_dict[word])]
    return word_dict

print(main(doc))