import sys
import subprocess
try:
    import markdown
except ImportError:
    subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'markdown'])
    import markdown

md_path = r'C:\Users\ashra\.gemini\antigravity\brain\45fee564-5ea6-4de2-b16c-81d064b7f6f3\Research_Grade_Proposal.md'
doc_path = r'd:\Semester_4_1\Thesis\Thesis_resources\Research_Grade_Proposal.doc'

with open(md_path, 'r', encoding='utf-8') as f:
    text = f.read()

html_body = markdown.markdown(text, extensions=['tables', 'fenced_code'])

html_content = f'''<html xmlns:o="urn:schemas-microsoft-com:office:office"
      xmlns:w="urn:schemas-microsoft-com:office:word"
      xmlns="http://www.w3.org/TR/REC-html40">
<head>
<meta charset="utf-8">
<title>Research Grade Proposal</title>
<style>
body {{ font-family: 'Times New Roman', serif; line-height: 1.6; padding: 40px; font-size: 12pt; }}
h1 {{ color: #000000; margin-top: 24px; text-align: center; font-size: 18pt; }}
h2 {{ color: #000000; margin-top: 20px; border-bottom: 1px solid #000; padding-bottom: 5px; font-size: 14pt; }}
h3 {{ color: #000000; margin-top: 15px; font-size: 12pt; font-style: italic; }}
ul, ol {{ margin-bottom: 15px; }}
li {{ margin-bottom: 5px; }}
</style>
</head>
<body>
{html_body}
</body>
</html>
'''

with open(doc_path, 'w', encoding='utf-8') as f:
    f.write(html_content)

print(f'Successfully generated doc file!')
