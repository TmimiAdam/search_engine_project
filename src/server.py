import socket
import os
import glob
import zipfile
import pandas as pd
from pypdf import PdfReader
from bs4 import BeautifulSoup

# --- CONSTANTS ---
SERVER_HOST = "127.0.0.1"
SERVER_PORT = 52300
BUFFER_SIZE = 4096  # Increased buffer for larger search results
ENDING_MSG = "q"
DATA_PATH = "../data"  # Relative path to files

def search_in_txt(filepath, keyword):
    """
    Search for a keyword in a .txt file.
    Returns a string with found lines and line numbers.
    """
    results = ""
    try:
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            lines = f.readlines()
            for i, line in enumerate(lines):
                if keyword.lower() in line.lower():
                    # Strip removes connection breaks for cleaner output
                    results += f"   Line {i + 1}: {line.strip()}\n"
    except Exception as e:
        print(f"[Error] Could not read TXT {filepath}: {e}")
    return results

def search_in_html(filepath, keyword):
    """
    Search for a keyword in an .html file using BeautifulSoup.
    """
    results = ""
    try:
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            soup = BeautifulSoup(f, 'html.parser')
            # Get all text and split by lines
            text_lines = soup.get_text().split('\n')
            for i, line in enumerate(text_lines):
                if keyword.lower() in line.lower() and line.strip():
                    results += f"   Line {i + 1} (Text): {line.strip()}\n"
    except Exception as e:
        print(f"[Error] Could not read HTML {filepath}: {e}")
    return results

def search_in_pdf(filepath, keyword):
    """
    Search for a keyword in a .pdf file page by page.
    """
    results = ""
    try:
        # Quick check: real PDF files start with '%PDF'
        with open(filepath, 'rb') as fh:
            header = fh.read(5)
        if not header.startswith(b'%PDF'):
            # Not a binary PDF: try a safe fallback by reading as text
            try:
                with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                    for i, line in enumerate(f, start=1):
                        if keyword.lower() in line.lower():
                            results += f"   Line {i}: {line.strip()} (file treated as text)\n"
                return results
            except Exception:
                print(f"[Error] File {filepath} doesn't look like a PDF and couldn't be read as text.")
                return results

        reader = PdfReader(filepath)
        for i, page in enumerate(reader.pages):
            text = page.extract_text()
            if text and keyword.lower() in text.lower():
                # We return the page number as lines are ambiguous in PDF
                results += f"   Page {i + 1}: Found match on this page.\n"
    except Exception as e:
        # Common error for invalid PDF-like files: EOF marker not found, etc.
        print(f"[Error] Could not read PDF {filepath}: {e}")
    return results

def search_in_excel(filepath, keyword):
    """
    Search for a keyword in an .xlsx file using Pandas.
    Returns row content where match is found.
    """
    results = ""
    try:
        # Ensure the file is a zip-based XLSX (avoid trying to parse placeholders)
        if not zipfile.is_zipfile(filepath):
            # Fallback: try to read as plain text (some placeholders may be plain text)
            try:
                with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                    for i, line in enumerate(f, start=1):
                        if keyword.lower() in line.lower():
                            results += f"   Line {i}: {line.strip()} (file treated as text)\n"
                return results
            except Exception:
                print(f"[Error] Excel file {filepath} is not a valid XLSX (not a zip archive). Skipping.")
                return results

        # Read the excel file using openpyxl engine to avoid ambiguous format errors
        df = pd.read_excel(filepath, engine='openpyxl')
        # Convert all data to string to search easily
        mask = df.apply(lambda row: row.astype(str).str.contains(keyword, case=False).any(), axis=1)
        matches = df[mask]
        
        if not matches.empty:
            for index, row in matches.iterrows():
                results += f"   Row {index}: {row.values}\n"
    except Exception as e:
        print(f"[Error] Could not read Excel {filepath}: {e}")
    return results

def perform_global_search(keyword):
    """
    Scans the DATA_PATH directory for all supported files and performs searches.
    """
    response = f"\n--- Search Results for '{keyword}' ---\n"
    found_any = False

    # support file extensions
    extensions = ['*.txt', '*.html', '*.pdf', '*.xlsx']
    
    for ext in extensions:
        # glob helps find files matching a pattern
        files = glob.glob(os.path.join(DATA_PATH, ext))
        
        for file_path in files:
            file_name = os.path.basename(file_path)
            file_results = ""
            
            if ext == '*.txt':
                file_results = search_in_txt(file_path, keyword)
            elif ext == '*.html':
                file_results = search_in_html(file_path, keyword)
            elif ext == '*.pdf':
                file_results = search_in_pdf(file_path, keyword)
            elif ext == '*.xlsx':
                file_results = search_in_excel(file_path, keyword)

            if file_results:
                response += f"\nFile: {file_name}\n{file_results}"
                found_any = True

    if not found_any:
        response += "No matches found in any file."
    
    return response

def start_server():
    """
    Initializes the TCP server and handles client connections.
    """
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        try:
            s.bind((SERVER_HOST, SERVER_PORT))
            print(f"[Server] Server running on {SERVER_HOST}:{SERVER_PORT}")
            print(f"[Server] Serving files from: {os.path.abspath(DATA_PATH)}")
            
            s.listen(1)
            
            while True:
                print("[Server] Waiting for client...")
                conn, addr = s.accept()
                with conn:
                    print(f"[Server] Connected by {addr}")
                    
                    welcome_msg = "Welcome! Enter a keyword to search (or 'q' to quit)."
                    conn.sendall(welcome_msg.encode('utf-8'))

                    while True:
                        try:
                            data = conn.recv(BUFFER_SIZE)
                            if not data:
                                break
                                
                            client_msg = data.decode('utf-8').strip()
                            
                            if client_msg.lower() == ENDING_MSG:
                                print(f"[Server] Client {addr} disconnected.")
                                break
                            
                            print(f"[Server] Searching for: {client_msg}")
                            
                            # Perform the search logic
                            search_result = perform_global_search(client_msg)
                            
                            # Send result back to client
                            # Adding a prompt for the next input
                            final_response = search_result + "\n[Server] Next keyword: "
                            conn.sendall(final_response.encode('utf-8'))
                            
                        except ConnectionResetError:
                            print("[Server] Connection lost.")
                            break
        except OSError as e:
            print(f"[Error] Server socket error: {e}")

if __name__ == "__main__":
    start_server()