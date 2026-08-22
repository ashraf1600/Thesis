import sys
import subprocess
try:
    import markdown
except ImportError:
    subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'markdown'])
    import markdown

md_path = r'C:\Users\ashra\.gemini\antigravity\brain\45fee564-5ea6-4de2-b16c-81d064b7f6f3\implementation_plan.md'
doc_path = r'd:\Semester_4_1\Thesis\Thesis_resources\BondhuAI_Final_Thesis_Proposal.doc'

with open(md_path, 'r', encoding='utf-8') as f:
    text = f.read()

# Make sure mermaid blocks are preserved as text if Word can't render them, or leave them for the user to replace with the image.
html_body = markdown.markdown(text, extensions=['tables', 'fenced_code'])

html_content = f'''<html xmlns:o="urn:schemas-microsoft-com:office:office"
      xmlns:w="urn:schemas-microsoft-com:office:word"
      xmlns="http://www.w3.org/TR/REC-html40">
<head>
<meta charset="utf-8">
<title>BondhuAI-BN Final Thesis Proposal</title>
<style>
@page {{
    size: 8.5in 11in;
    margin: 1in;
}}
body {{ 
    font-family: 'Times New Roman', serif; 
    line-height: 2.0; /* Double spacing for thesis */
    padding: 20px; 
    font-size: 14pt; /* Larger font for readability */
    color: #000; 
    text-align: justify;
}}
h1 {{ 
    font-size: 22pt; 
    font-weight: bold;
    text-align: center;
    border-bottom: 2px solid #000; 
    padding-bottom: 10px; 
    margin-bottom: 40px;
    page-break-before: always;
}}
h2 {{ 
    font-size: 18pt; 
    font-weight: bold;
    border-bottom: 1px solid #aaa; 
    padding-bottom: 5px; 
    margin-top: 40px; 
    margin-bottom: 20px;
    page-break-before: always; /* Each section on a new page */
}}
h3 {{ 
    font-size: 15pt; 
    font-weight: bold;
    margin-top: 25px; 
    margin-bottom: 15px;
}}
p {{
    margin-bottom: 20px;
}}
table {{ 
    border-collapse: collapse; 
    width: 100%; 
    margin-top: 20px; 
    margin-bottom: 30px; 
    page-break-inside: avoid;
}}
th, td {{ 
    border: 1px solid black; 
    padding: 12px; 
    text-align: left; 
}}
th {{ 
    background-color: #f2f2f2; 
    font-weight: bold;
}}
ul, ol {{
    margin-bottom: 20px;
}}
li {{
    margin-bottom: 10px;
}}
pre {{
    background-color: #f8f8f8;
    padding: 15px;
    border: 1px solid #ddd;
    page-break-inside: avoid;
}}
</style>
</head>
<body>
<div style="text-align: center; margin-top: 100px; page-break-after: always;">
    <h1 style="border: none;">Thesis Proposal</h1>
    <h2 style="border: none; margin-top: 50px;">Neuro-Symbolic Reasoning for Culturally-Grounded Mental Health Support: Integrating Dual-Stream Extraction with Sociocultural Knowledge Graphs in Bangladesh</h2>
    <p style="margin-top: 50px; font-size: 16pt;"><strong>BondhuAI-BN Architecture Implementation Plan</strong></p>
</div>
{html_body}
</body>
</html>
'''

with open(doc_path, 'w', encoding='utf-8') as f:
    f.write(html_content)

print('Successfully generated the final thesis proposal doc!')
