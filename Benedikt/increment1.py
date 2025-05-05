import csv
import re

def load_dictionary(csv_path):
    """Load dictionary and create a word-to-index mapping"""
    with open(csv_path, 'r', encoding='utf-8') as file:
        reader = csv.reader(file)
        # Create both lowercase and original case mappings
        word_to_index = {}
        for idx, row in enumerate(reader):
            if row:
                word = row[1].strip()
                word_to_index[word.lower()] = str(idx)  # Lowercase for matching
                word_to_index[word] = str(idx)         # Original case
        return word_to_index

def parse_text(input_path, output_path, word_to_index):
    """Replace known words with indices, leave unknowns as-is"""
    with open(input_path, 'r', encoding='utf-8') as infile, \
         open(output_path, 'w', encoding='utf-8') as outfile:
        
        text = infile.read()
        
        # Tokenize while preserving all original characters
        tokens = re.findall(r'(\w+|\W)', text)
        
        processed_tokens = []
        
        for token in tokens:
            if token.strip() and re.match(r'^\w+$', token):  # Only process word tokens
                # Check both original case and lowercase
                replacement = word_to_index.get(token, word_to_index.get(token.lower(), token))
                processed_tokens.append(f"'{replacement}'")
            elif token.strip() == '' or token == ',' or token == '.' or token == '!' or token == '?' or token == ';' or token == ':' or token == '"' or token == "'" or token == '(' or token == ')' or token == '[' or token == ']' or token == '{' or token == '}' or token == '<' or token == '>' or token == '/' or token == '\\' or token == '-' or token == '“' or token == '‘' or token == '’' or token == '“' or token == '”':
                # Preserve punctuation and spaces
                processed_tokens.append(token)
            else:
                # Mark unknown tokens
                processed_tokens.append(f"¿{token}?")
        
        # Reconstruct text
        parsed_text = ''.join(processed_tokens)
        outfile.write(parsed_text)

def main():
    input_path = '/Users/benedikt/Documents/Uni/S4/PP/Projekt/programmierpraktikum/text.txt'
    output_path = '/Users/benedikt/Documents/Uni/S4/PP/Projekt/programmierpraktikum/Benedikt/parsed.txt'
    dict_path = '/Users/benedikt/Documents/Uni/S4/PP/Projekt/programmierpraktikum/words.csv'
    
    word_to_index = load_dictionary(dict_path)
    parse_text(input_path, output_path, word_to_index)
    print(f"Parsed text saved to: {output_path}")

if __name__ == "__main__":
    main()