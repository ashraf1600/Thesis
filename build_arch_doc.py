import sys
import subprocess
try:
    import markdown
except ImportError:
    subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'markdown'])
    import markdown

md_path = r'C:\Users\ashra\.gemini\antigravity\brain\45fee564-5ea6-4de2-b16c-81d064b7f6f3\Research_Grade_Architecture.md'
doc_path = r'd:\Semester_4_1\Thesis\Thesis_resources\Research_Grade_Architecture_NeuroSymbolic.doc'

with open(md_path, 'r', encoding='utf-8') as f:
    text = f.read()

html_body = markdown.markdown(text, extensions=['tables', 'fenced_code'])

html_content = f'''<html xmlns:o="urn:schemas-microsoft-com:office:office"
      xmlns:w="urn:schemas-microsoft-com:office:word"
      xmlns="http://www.w3.org/TR/REC-html40">
<head>
<meta charset="utf-8">
<title>Research-Grade Architecture: Neuro-Symbolic Reasoning</title>
<style>
body {{ font-family: 'Times New Roman', serif; line-height: 1.6; padding: 40px; font-size: 12pt; color: #000; }}
h1 {{ color: #111; margin-top: 24px; text-align: center; font-size: 20pt; border-bottom: 2px solid #000; padding-bottom: 10px; }}
h2 {{ color: #222; margin-top: 25px; border-bottom: 1px solid #ccc; padding-bottom: 5px; font-size: 16pt; }}
table {{ border-collapse: collapse; width: 100%; margin-top: 15px; margin-bottom: 15px; }}
th, td {{ border: 1px solid black; padding: 8px; text-align: left; }}
th {{ background-color: #f2f2f2; }}
pre {{ background-color: #f4f4f4; padding: 10px; border: 1px solid #ddd; }}
</style>
</head>
<body>
{html_body}
</body>
</html>
'''

with open(doc_path, 'w', encoding='utf-8') as f:
    f.write(html_content)

print('Successfully generated doc file!')
