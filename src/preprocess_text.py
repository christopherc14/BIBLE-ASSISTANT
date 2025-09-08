import re
import pandas as pd
import uuid

def preprocess_text(raw_text, version="KJV"):
    chunks = []
    current_book = ""  # Track current book from headers
    parent_id = str(uuid.uuid4())  # Update per book/chapter later if needed
    
    # Split text into lines
    lines = raw_text.split("\n")
    
    # Unwanted patterns (add noise like download links)
    unwanted_patterns = [
        r"Downloaded from",  # Noise lines
        r"Copyright.*",  # Copyright notices
        r"^\s*$"  # Empty lines
    ]
    
    # Header patterns to detect book (e.g., "Deuteronomy Page 122" or "Page 123 Deuteronomy")
    header_pattern1 = r"(\w+)\s+Page\s+\d+"  # Book first
    header_pattern2 = r"Page\s+\d+\s+(\w+)"  # Page first
    book_start_pattern = r"The Book of (\w+)"  # For "The Book of Joshua"
    
    # Verse pattern for "{chapter:verse} Text"
    verse_pattern = r"\{(\d+):(\d+)\}\s*(.+)"
    
    for line in lines:
        stripped_line = line.strip()
        
        # Skip pure unwanted noise
        if any(re.search(pattern, stripped_line, re.IGNORECASE) for pattern in unwanted_patterns):
            print(f"Skipped (unwanted): {stripped_line}")
            continue
        
        # Detect book from header type 1
        header_match1 = re.match(header_pattern1, stripped_line, re.IGNORECASE)
        if header_match1:
            current_book = header_match1.group(1)
            print(f"Detected book from header1: {current_book}")
            continue  # Don't process as verse
        
        # Detect book from header type 2
        header_match2 = re.match(header_pattern2, stripped_line, re.IGNORECASE)
        if header_match2:
            current_book = header_match2.group(1)
            print(f"Detected book from header2: {current_book}")
            continue
        
        # Detect book start like "The Book of Joshua"
        book_start_match = re.match(book_start_pattern, stripped_line, re.IGNORECASE)
        if book_start_match:
            current_book = book_start_match.group(1)
            print(f"Detected book start: {current_book}")
            continue
        
        # Match verse (only if book is set)
        verse_match = re.match(verse_pattern, stripped_line, re.IGNORECASE)
        if verse_match and current_book:
            chapter, verse, text = verse_match.groups()
            chunk = {
                "book": current_book,
                "chapter": int(chapter),
                "start_verse": int(verse),
                "end_verse": int(verse),  # One verse per chunk
                "version": version,
                "parent_document_id": parent_id,
                "chunk_text": text.strip(),
                "tags": []  # Empty for now
            }
            chunks.append(chunk)
        else:
            print(f"Unmatched: {stripped_line}")
    
    # Save to CSV
    df = pd.DataFrame(chunks)
    output_csv = "clean_bible.csv"
    df.to_csv(output_csv, index=False)
    print(f"Saved {len(chunks)} chunks to {output_csv}")
    return chunks

if __name__ == "__main__":
    with open("raw_bible.txt", "r", encoding="utf-8") as f:
        raw_text = f.read()
    chunks = preprocess_text(raw_text)
    print(chunks[:2])  # Check first two chunks