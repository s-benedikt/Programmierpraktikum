import pdfplumber
import re

# Chapter titles dictionary
chapter_titles = {
    "1": "THE GEOGRAPHICAL AND ETHNOGRAPHICAL BACKGROUND",
    "2": "THE SLAVS AND THEIR NEIGHBORS",
    "3": "TOWARD POLITICAL ORGANIZATION",
    "4": "THE HERITAGE OF THE TENTH CENTURY",
    "5": "INTERNAL DISINTEGRATION AND FOREIGN PENETRATION",
    "6": "THE HERITAGE OF THE THIRTEENTH CENTURY",
    "7": "THE NEW FORCES OF THE FOURTEENTH CENTURY",
    "8": "THE TIMES OF WLADYSLAW JAGIELLO AND SIGISMUND OF LUXEMBURG",
    "9": "THE LATER FIFTEENTH CENTURY",
    "10": "FROM THE FIRST CONGRESS OF VIENNA TO THE UNION OF LUBLIN",
    "11": "THE LATER SIXTEENTH CENTURY THE STRUGGLE FOR THE DOMINIUM MARIS BALTICI",
    "12": "THE FIRST HALF OF THE SEVENTEENTH CENTURY",
    "13": "THE SECOND HALF OF THE SEVENTEENTH CENTURY",
    "14": "THE END OF THE ANCIEN REGIME",
    "15": "THE PARTITIONS OF POLAND AND THE EASTERN QUESTION",
    "16": "THE NAPOLEONIC PERIOD",
    "17": "REVOLUTIONARY MOVEMENTS UNTIL 1848",
    "18": "FROM THE CRIMEAN WAR TO THE CONGRESS OF BERLIN",
    "19": "TOWARD WORLD WAR I",
    "20": "THE CONSEQUENCES OF WORLD WAR I",
    "21": "THE PEOPLES OF EAST CENTRAL EUROPE BETWEEN THE WARS",
    "22": "INTERNATIONAL RELATIONS BETWEEN THE WARS",
    "23": "HITLER’S WAR",
    "24": "STALIN’S PEACE",
}

def is_all_caps(s: str) -> bool:
    return s == s.upper() and any(c.isalpha() for c in s)

def merge_all_caps_lines(lines):
    merged, buf = [], ""
    for l in lines:
        if is_all_caps(l.strip()):
            buf += (" " if buf else "") + l.strip()
        else:
            if buf:
                merged.append(buf)
                buf = ""
            merged.append(l.strip())
    if buf:
        merged.append(buf)
    return merged

def tag_chapters_and_subchapters(lines):
    out = []
    for l in lines:
        m = re.match(r"^(\d{1,2})\s+(.*)$", l)
        if m and m.group(1) in chapter_titles:
            num = m.group(1)
            out.append(f"CHAPTER {num} {chapter_titles[num]}") #Schreibt CHAPTER vor jedes Kapitel, das im Dictionary vorkommt
        else:
            out.append(l)
    return out

def split_sentences(text): #Verhindert Splitten trotz "." - sollte man aber lieber mit SpaCy / NLTK o.ä. lösen
    pattern = re.compile(
        r'(?<![1-31]\.)'
        r'(?<!Dr\.)'
        r'(?<!St\.)'      # negative lookbehind: "St."
        r'(?<![A-Z]\.)'   # negative lookbehind: "A.", "B.", …, "Z."
        r'(?<=[.!?])\s+'  # positive lookbehind: ., ! or ? gefolgt von Leerzeichen
    )
    parts = pattern.split(text.strip())
    return [p.strip() for p in parts if p.strip()]

def clean_text_preserving_structure(text):
    # 1) split, skip pre‑chapter until first chapter
    lines = text.splitlines()
    for i, l in enumerate(lines):
        if re.match(r"^\d{1,2}\s+[A-Z ]+$", l):
            lines = lines[i:]
            break

    # 2) merge broken ALL‑CAP titles, tag chapters
    lines = merge_all_caps_lines(lines)
    lines = tag_chapters_and_subchapters(lines)

    # 3) rebuild paragraphs & rejoin broken sentences across pages
    cleaned, buf = [], ""
    for l in lines:
        s = l.strip()
        if not s or re.fullmatch(r"\d{1,4}", s):
            continue
        if s.startswith("CHAPTER") or is_all_caps(s):
            if buf:
                cleaned.extend(split_sentences(buf))
                buf = ""
            cleaned.append(s)
        else:
            if not s.endswith(('.', '!', '?')):
                buf += (" " if buf else "") + s
            else:
                sentence = buf + (" " if buf else "") + s
                cleaned.extend(split_sentences(sentence))
                buf = ""
    if buf:
        cleaned.extend(split_sentences(buf))

    return "\n".join(cleaned)

# hard coded input und output: 
pdf_path    = "C:\\Users\\olii\\Desktop\\B.Sc\\4. Semester\\INF-BSc-P15 - Programmierpraktikum\\Halecki_A_History_of_East_Central_Europe_OCR.pdf"
output_path = "output4.txt"

def extract_and_clean_pdf(pdf_path, output_path):
    raw = []  # will hold every page's text, in order
    with pdfplumber.open(pdf_path) as pdf:
        total = len(pdf.pages)
        for i, page in enumerate(pdf.pages):
            raw.append(page.extract_text() or "")
            print(f"Processed page {i+1} / {total}") # Man sieht den Fortschritt beim Ausführen :)
    full_text = "\n".join(raw)
    
    cleaned = clean_text_preserving_structure(full_text)

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(cleaned)

if __name__ == "__main__":
    extract_and_clean_pdf(pdf_path, output_path)
    print(f"\nOK Done: cleaned text written to {output_path}")