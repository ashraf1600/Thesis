import sys
import subprocess
try:
    import markdown
except ImportError:
    subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'markdown'])
    import markdown

md_path = r'C:\Users\ashra\.gemini\antigravity\brain\45fee564-5ea6-4de2-b16c-81d064b7f6f3\Component_Explanation_Bangla.md'
doc_path = r'd:\Semester_4_1\Thesis\Thesis_resources\Research_Grade_Explanations_Bangla.doc'

with open(md_path, 'r', encoding='utf-8') as f:
    text = f.read()

html_body = markdown.markdown(text, extensions=['tables', 'fenced_code'])

html_content = f'''<html xmlns:o="urn:schemas-microsoft-com:office:office"
      xmlns:w="urn:schemas-microsoft-com:office:word"
      xmlns="http://www.w3.org/TR/REC-html40">
<head>
<meta charset="utf-8">
<title>BondhuAI-BN Components Bangla Explanation</title>
<style>
body {{ font-family: 'Calibri', 'Siyam Rupali', 'Kalpurush', sans-serif; line-height: 1.6; padding: 30px; font-size: 12pt; }}
h1 {{ color: #2C3E50; margin-top: 24px; text-align: center; font-size: 18pt; border-bottom: 2px solid #2C3E50; padding-bottom: 10px; }}
h2 {{ color: #1A5276; margin-top: 25px; border-bottom: 1px solid #BDC3C7; padding-bottom: 5px; font-size: 15pt; }}
h3 {{ color: #2980B9; margin-top: 15px; font-size: 13pt; }}
ul, ol {{ margin-bottom: 15px; }}
li {{ margin-bottom: 8px; }}
strong {{ color: #212F3D; }}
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
