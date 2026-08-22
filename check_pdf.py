import sys
import subprocess
try:
    import PyPDF2
except ImportError:
    subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'PyPDF2'])
    import PyPDF2

pdf_path = r'd:\Semester_4_1\Thesis\Thesis_resources\BondhuAI_Full_Implementation_Plan.pdf'

try:
    with open(pdf_path, 'rb') as f:
        reader = PyPDF2.PdfReader(f)
        num_pages = len(reader.pages)
        print(f"Total Pages: {num_pages}")
        
        # Extract first page text as a sample
        if num_pages > 0:
            print("\n--- SAMPLE TEXT (Page 1) ---")
            print(reader.pages[0].extract_text()[:500])
except Exception as e:
    print(f"Error reading PDF: {e}")
