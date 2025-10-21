# -----------------------------------------
# Task 1: Extract Text from PDF and Store in CSV
# Data Engineer Assignment
# work done by : Bali Reddy


import csv
from pdfminer.high_level import extract_text


# we need two file names
PDF_FILE = "VisionIAS_Oct2024.pdf.pdf"
CSV_FILE = "articles.csv"


# here we extract text from the local PDF
def extract_pdf_text(pdf_file):
    try:
        print("Extracting text from PDF...")
        text = extract_text(pdf_file)
        print("Text extraction completed successfully.")
        return text
    except Exception as e:
        print("Error extracting text:", e)
        return ""


# now we will split extracted text into articles
def split_articles(text):
    print("Splitting PDF content into articles...")
    lines = [line.strip() for line in text.split("\n") if line.strip()]
    articles = []
    s_no = 1
    title, body = "", ""

    for line in lines:
        # we just assume that uppercase lines with short length are article titles
        if line.isupper() and len(line.split()) <= 8:
            if title and body:
                articles.append((s_no, title, body.strip()))
                s_no += 1
            title = line
            body = ""
        else:
            body += " " + line

    # now we are adding the last article
    if title and body:
        articles.append((s_no, title, body.strip()))

    print(f"Total {len(articles)} articles found.")
    return articles


# we are writing the extracted data to CSV
def save_to_csv(articles, csv_file):
    try:
        with open(csv_file, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f, quoting=csv.QUOTE_ALL)
            writer.writerow(["s_no", "article_title", "article_body"])
            writer.writerows(articles)
        print(f"CSV file created successfully: {csv_file}")
    except Exception as e:
        print("Error writing CSV:", e)


# Main Program to start the requirement
if __name__ == "__main__":
    text = extract_pdf_text(PDF_FILE)
    if text:
        articles = split_articles(text)
        if articles:
            save_to_csv(articles, CSV_FILE)
        else:
            print("No articles found.")
