import spacy
from Levenshtein import distance as levenshtein_distance
from docx import Document

# Load the English language model
nlp = spacy.load("en_core_web_lg")

# Configurable settings
MAX_PAGES_TO_PROCESS = 3  # Change this to test with fewer pages
PARAGRAPHS_PER_PAGE = 10   # Approximate paragraphs per page (adjust based on your document)

def get_best_replacement(word, vocab_words, max_distance=2):
    """Find the best replacement using Levenshtein distance."""
    best_word = word
    min_dist = float('inf')
    
    for vocab_word in vocab_words:
        if vocab_word == word:
            return word
        dist = levenshtein_distance(word.lower(), vocab_word.lower())
        if dist < min_dist and dist <= max_distance:
            min_dist = dist
            best_word = vocab_word
    return best_word if min_dist <= max_distance else word

def process_paragraph(text, vocab_words):
    doc = nlp(text)
    replacements = []

    for token in doc:
        if token.is_punct or token.is_space or token.is_stop:
            continue
            
        if (not token.has_vector or token.prob < -15) and token.is_alpha:
            original = token.text
            replacement = get_best_replacement(original, vocab_words)
            
            if replacement != original:
                replacements.append({
                    'start': token.idx,
                    'end': token.idx + len(original),
                    'original': original,
                    'replacement': replacement
                })

    modified_text = list(text)
    for rep in sorted(replacements, key=lambda x: -x['start']):
        modified_text[rep['start']:rep['end']] = rep['replacement']

    return ''.join(modified_text), replacements

def process_document(input_doc, max_pages=3):
    vocab_words = [word for word in nlp.vocab.strings if nlp.vocab.has_vector(word)]
    output_doc = Document()
    all_replacements = []
    
    processed_count = 0
    max_paragraphs = max_pages * PARAGRAPHS_PER_PAGE

    for para in input_doc.paragraphs:
        if processed_count >= max_paragraphs:
            break
            
        if para.text.strip():
            processed_text, replacements = process_paragraph(para.text, vocab_words)
            new_para = output_doc.add_paragraph()
            
            # Copy style and text
            new_para.style = para.style
            new_para.add_run(processed_text)
            
            # Copy paragraph formatting manually
            new_format = new_para.paragraph_format
            orig_format = para.paragraph_format
            
            # Copy relevant formatting properties
            new_format.alignment = orig_format.alignment
            new_format.line_spacing = orig_format.line_spacing
            new_format.space_before = orig_format.space_before
            new_format.space_after = orig_format.space_after
            new_format.left_indent = orig_format.left_indent
            new_format.right_indent = orig_format.right_indent
            new_format.first_line_indent = orig_format.first_line_indent
            
            all_replacements.extend(replacements)
            processed_count += 1

    return output_doc, all_replacements

def read_word_file(filename):
    try:
        return Document(filename)
    except FileNotFoundError:
        print(f"Error: File '{filename}' not found")
        return None

def write_word_file(filename, doc):
    doc.save(filename)

if __name__ == "__main__":
    input_file = "./Benedikt/input.docx"
    output_file = "./Benedikt/output.docx"
    report_file = "./Benedikt/replacements_report.txt"

    # Adjust these values for testing
    test_pages = 2  # Number of pages to process for testing
    paragraphs_per_page = 3  # Approximate paragraphs per page in your document

    input_doc = read_word_file(input_file)
    if input_doc:
        output_doc, replacements = process_document(input_doc, 
                                                  max_pages=test_pages)
        
        write_word_file(output_file, output_doc)
        print(f"Processed first {test_pages} pages (approx) written to {output_file}")
        
        report = f"Replacements made (first {test_pages} pages):\n"
        report += '\n'.join([f"{r['original']} -> {r['replacement']}" for r in replacements])
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(report)
        print(f"Partial replacement report written to {report_file}")