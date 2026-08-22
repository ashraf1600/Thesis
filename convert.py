import sys
import subprocess
try:
    import markdown
except ImportError:
    subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'markdown'])
    import markdown

md_path = r'C:\Users\ashra\.gemini\antigravity\brain\45fee564-5ea6-4de2-b16c-81d064b7f6f3\Research_Grade_Architecture.md'
doc_path = r'd:\Semester_4_1\Thesis\Thesis_resources\Research_Grade_Architecture.doc'

with open(md_path, 'r', encoding='utf-8') as f:
    text = f.read()

html_body = markdown.markdown(text, extensions=['tables', 'fenced_code'])

html_content = f'''<html xmlns:o="urn:schemas-microsoft-com:office:office"
      xmlns:w="urn:schemas-microsoft-com:office:word"
      xmlns="http://www.w3.org/TR/REC-html40">
<head>
<meta charset="utf-8">
<title>Research Grade Architecture</title>
<style>
body {{ font-family: 'Calibri', sans-serif; line-height: 1.6; padding: 20px; }}
h1, h2, h3 {{ color: #2C3E50; margin-top: 24px; }}
table {{ border-collapse: collapse; width: 100%; margin-bottom: 20px; }}
th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
th {{ background-color: #f2f2f2; }}
pre {{ background-color: #f8f9fa; padding: 15px; border: 1px solid #ddd; border-radius: 5px; white-space: pre-wrap; }}
code {{ font-family: Consolas, monospace; }}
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
