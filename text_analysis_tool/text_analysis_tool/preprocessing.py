import docx
import spacy
from spacy.tokens import Span
from spacy import displacy
import networkx as nx
from nltk.stem.snowball import EnglishStemmer
import nltk
from nltk.tokenize import sent_tokenize
from py2neo import Graph, Node, Relationship
import csv
from ast import literal_eval
import csv
import sys
import os

def __init__(input_path, output_path):
    # Do something and call other functions
    print("This is a placeholder for the __init__ function. Please implement the logic here.")




# --- Olde code ---
# csv.field_size_limit(sys.maxsize)

# # Laden des englischen Sprachmodells für spaCy
# nlp = spacy.load("en_core_web_sm")

# # Initialisieren des Stemmers
# stemmer = EnglishStemmer()

# # Initialisieren des Graphen
# G = nx.MultiDiGraph()
# current_dir = os.path.dirname(os.path.abspath(__file__))

# def preprocess_text(text):
#     """Textvorverarbeitung: Tokenisierung und Stammformreduktion"""
#     doc = nlp(text)
#     stems = [stemmer.stem(token.text) for token in doc]
#     return " ".join(stems)

# def process_paragraph(paragraph_text, paragraph_id, chapter_title):
#     """Verarbeitet einen Absatz und fügt die Informationen dem Graphen hinzu"""
#     # Vorverarbeitung
#     preprocessed_text = preprocess_text(paragraph_text)
    
#     # NLP-Verarbeitung
#     doc = nlp(paragraph_text)
    
#     # Absatz zum Graphen hinzufügen
#     G.add_node(paragraph_id, 
#                id=paragraph_id, 
#                type="paragraph", 
#                text=paragraph_text, 
#                preprocessed=preprocessed_text,
#                chapter=chapter_title)
    
#     # Satzzerlegung und Verarbeitung
#     sentences = list(doc.sents)
#     for i, sent in enumerate(sentences):
#         sent_id = f"{paragraph_id}_sentence_{i}"
#         G.add_node(sent_id, type="sentence", text=sent.text)
#         G.add_edge(paragraph_id, sent_id, relationship="contains")
        
#         # Tokenverarbeitung
#         for token in sent:
#             token_id = f"{sent_id}_token_{token.i}"
#             G.add_node(token_id, 
#                        id=token_id, 
#                        type="token", 
#                        text=token.text, 
#                        lemma=token.lemma_,
#                        pos=token.pos_,
#                        dep=token.dep_)
#             G.add_edge(sent_id, token_id, relationship="contains")
            
#             # Dependency-Parsing-Beziehungen hinzufügen
#             if token.dep_ != "ROOT":
#                 head_id = f"{sent_id}_token_{token.head.i}"
#                 G.add_edge(token_id, head_id, relationship=token.dep_)
    
#     # Named Entity Recognition
#     for ent in doc.ents:
#         ent_id = f"{paragraph_id}_entity_{ent.start}"
#         G.add_node(ent_id, 
#                    id=ent_id,
#                    type="entity", 
#                    text=ent.text, 
#                    label=ent.label_)
#         G.add_edge(paragraph_id, ent_id, relationship="contains_entity")
        
#         # Verknüpfung der Entitäten mit ihren Tokens
#         for token in ent:
#             token_id = f"{sent_id}_token_{token.i}" # type: ignore
#             if token_id in G:
#                 G.add_edge(ent_id, token_id, relationship="consists_of")

# def process_word_document(doc_path):
#     """Hauptfunktion zur Verarbeitung des Word-Dokuments"""
#     doc = docx.Document(doc_path)
    
#     current_chapter = "Unknown"
#     paragraph_count = 0
    
#     for para in doc.paragraphs:
#         text = para.text.strip()
#         if not text:
#             continue
            
#         # Kapitelerkennung (einfache Heuristik)
#         if para.style.name.startswith('Heading'): # type: ignore
#             current_chapter = text
#             G.add_node(current_chapter, type="chapter")
#             continue
            
#         # Absatzverarbeitung
#         paragraph_id = f"para_{paragraph_count}"
#         process_paragraph(text, paragraph_id, current_chapter)
#         G.add_edge(current_chapter, paragraph_id, relationship="contains")
#         paragraph_count += 1

# def export_graph(output_path):
#     # Nodes CSV
#     with open(os.path.join(output_path, "nodes.csv"), "w", encoding="utf-8", newline='') as f:
#         writer = csv.writer(f)
#         writer.writerow([":ID", "text", "type", "chapter", "preprocessed", ":LABEL"])
#         for node_id, attrs in G.nodes(data=True):
#             text = attrs.get("text", "").replace("\n", " ")
#             type_ = attrs.get("type", "Unknown")
#             chapter = attrs.get("chapter", "")
#             preproc = attrs.get("preprocessed", "")
#             label = type_.capitalize()
#             writer.writerow([node_id, text, type_, chapter, preproc, label])

#     # Edges CSV
#     with open(os.path.join(output_path, "edges.csv"), "w", encoding="utf-8", newline='') as f:
#         writer = csv.writer(f)
#         writer.writerow([":START_ID", ":END_ID", ":TYPE"])
#         for source, target, data in G.edges(data=True):
#             rel_type = data.get("relationship", "RELATED_TO").upper()
#             writer.writerow([source, target, rel_type])

# # if __name__ == "__main__":
# #     # NLTK-Daten herunterladen (für Satztokenisierung)
# #     nltk.download('punkt')
    
# #     # Pfad zum Word-Dokument
# #     input_doc = os.path.normpath(os.path.join(current_dir, "../contents/input/input.docx"))
# #     output_path = os.path.normpath(os.path.join(current_dir, "../contents/output/graph"))

# #     # Dokument verarbeiten
# #     process_word_document(input_doc)
    
# #     # Graphen exportieren
# #     export_graph(output_path)
    
# #     print(f"Graph wurde erfolgreich erstellt und nach {output_path}.* exportiert.")
# #     print(f"Anzahl Knoten: {len(G.nodes())}")
# #     print(f"Anzahl Kanten: {len(G.edges())}")
# import csv
# import sys

# def clean_csv_file():
#     """Reinigt die CSV-Datei, um Probleme mit zu langen Feldern zu vermeiden."""
#     csv.field_size_limit(sys.maxsize)

#     with open(os.path.normpath(os.path.join(current_dir, "../contents/output/graph_nodes.csv")), newline='', encoding='utf-8') as infile, \
#         open(os.path.normpath(os.path.join(current_dir, "../contents/output/graph_nodes_clean.csv")), "w", newline='', encoding='utf-8') as outfile:

#         reader = csv.reader(infile)
#         writer = csv.writer(outfile)
#         for i, row in enumerate(reader, start=1):
#             try:
#                 writer.writerow(row)
#             except Exception as e:
#                 print(f"Skipping line {i}: {e}")
