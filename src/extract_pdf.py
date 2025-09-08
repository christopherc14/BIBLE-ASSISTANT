from pypdf import PdfReader

def extract_pdf_text(pdf_path, output_txt="raw_bible.txt"):
    try:
        # Open PDF
        reader = PdfReader(pdf_path)
        total_pages = len(reader.pages)
        print(f"Total pages in PDF: {total_pages}")
        text = ""
        
        # Extract text page-by-page
        for i, page in enumerate(reader.pages, 1):
            try:
                page_text = page.extract_text()
                if page_text:
                    text += f"\n--- Page {i} ---\n" + page_text
                else:
                    print(f"Page {i} empty or unreadable")
            except Exception as e:
                print(f"Error on page {i}: {e}")
                continue
        
        # Save to file
        with open(output_txt, "w", encoding="utf-8") as f:
            f.write(text)
        
        print(f"Extracted {len(text)} characters to {output_txt}")
        return text

    except Exception as e:
        print(f"Error extracting PDF: {e}")
        return None

if __name__ == "__main__":
    pdf_path = "/home/christopher/Documents/BIBLE_ASSISTANCE/The King James Holy Bible - The-Holy-Bible-King-James-Version.pdf"
    extract_pdf_text(pdf_path)