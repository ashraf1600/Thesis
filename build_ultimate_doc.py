import sys
import subprocess
try:
    import markdown
except ImportError:
    subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'markdown'])
    import markdown

md_path = r'BondhuAI_Ultimate_Proposal.md'
doc_path = r'd:\Semester_4_1\Thesis\Thesis_resources\BondhuAI_Ultimate_Master_Proposal.doc'

with open(md_path, 'r', encoding='utf-8') as f:
    text = f.read()

html_body = markdown.markdown(text, extensions=['tables', 'fenced_code'])

html_content = f'''<html xmlns:o="urn:schemas-microsoft-com:office:office"
      xmlns:w="urn:schemas-microsoft-com:office:word"
      xmlns="http://www.w3.org/TR/REC-html40">
<head>
<meta charset="utf-8">
<title>BondhuAI-BN Ultimate Master Proposal</title>
<style>
body {{ 
    font-family: 'Times New Roman', serif; 
    line-height: 1.5; 
    padding: 40px; 
    font-size: 12pt; 
    color: #000; 
    text-align: justify;
}}
h1 {{ 
    color: #000; 
    margin-top: 24px; 
    text-align: center; 
    font-size: 18pt; 
    font-weight: bold;
    border-bottom: 2px solid #000; 
    padding-bottom: 10px; 
    margin-bottom: 30px;
}}
h2 {{ 
    color: #000; 
    margin-top: 30px; 
    border-bottom: 1px solid #aaa; 
    padding-bottom: 5px; 
    font-size: 14pt; 
    font-weight: bold;
}}
h3 {{ 
    color: #000; 
    margin-top: 20px; 
    font-size: 12pt; 
    font-weight: bold;
}}
p {{
    margin-bottom: 15px;
}}
table {{ 
    border-collapse: collapse; 
    width: 100%; 
    margin-top: 15px; 
    margin-bottom: 15px; 
}}
th, td {{ 
    border: 1px solid black; 
    padding: 10px; 
    text-align: left; 
}}
th {{ 
    background-color: #f2f2f2; 
    font-weight: bold;
}}
ul, ol {{
    margin-bottom: 15px;
}}
li {{
    margin-bottom: 8px;
}}
</style>
</head>
<body>
{html_body}
</body>
</html>
'''

with open(doc_path, 'w', encoding='utf-8') as f:
    f.write(html_content)

print('Successfully generated Ultimate Master Proposal doc file!')
