import sys
import os
import subprocess
try:
    import markdown
except ImportError:
    subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'markdown'])
    import markdown

md_path = r'implementation_plan_extended.md'
html_path = r'implementation_plan_temp.html'

with open(md_path, 'r', encoding='utf-8') as f:
    text = f.read()

# Convert markdown to html with extended styling to increase page count and readability
html_body = markdown.markdown(text, extensions=['tables', 'fenced_code'])

html_content = f'''<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>BondhuAI-BN Full Implementation Plan</title>
<style>
  @page {{
    size: A4;
    margin: 2.54cm;
  }}
  body {{ 
    font-family: 'Times New Roman', Times, serif; 
    line-height: 2.0; 
    color: #000; 
    font-size: 14pt; 
    text-align: justify;
  }}
  h1 {{ 
    font-size: 24pt;
    font-weight: bold;
    text-align: center;
    border-bottom: 2px solid #000; 
    padding-bottom: 20px; 
    margin-bottom: 40px;
    page-break-after: avoid;
  }}
  h2 {{ 
    font-size: 18pt;
    font-weight: bold;
    border-bottom: 1px solid #aaa; 
    padding-bottom: 10px; 
    margin-top: 50px; 
    margin-bottom: 20px;
    page-break-before: always;
  }}
  h3 {{ 
    font-size: 16pt;
    font-weight: bold;
    margin-top: 30px;
    margin-bottom: 15px;
  }}
  p {{
    margin-bottom: 20px;
  }}
  table {{ 
    border-collapse: collapse; 
    width: 100%; 
    margin: 30px 0; 
    font-size: 13pt; 
    page-break-inside: avoid;
  }}
  th, td {{ 
    border: 1px solid #000; 
    padding: 15px; 
    text-align: left; 
  }}
  th {{ 
    background-color: #f0f0f0; 
    font-weight: bold; 
  }}
  pre {{ 
    background-color: #f8f8f8; 
    padding: 20px; 
    border: 1px solid #ccc; 
    font-size: 12pt; 
    page-break-inside: avoid; 
    white-space: pre-wrap;
  }}
  code {{ 
    font-family: 'Courier New', Courier, monospace; 
  }}
  ul, ol {{
    margin-bottom: 20px;
  }}
  li {{
    margin-bottom: 10px;
  }}
  .mermaid {{ 
    text-align: center; 
    margin: 40px 0; 
    page-break-inside: avoid; 
  }}
</style>
<script type="module">
  import mermaid from 'https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.esm.min.mjs';
  mermaid.initialize({{ startOnLoad: true, theme: 'neutral' }});
  
  document.addEventListener('DOMContentLoaded', () => {{
    const blocks = document.querySelectorAll('pre code.language-mermaid');
    blocks.forEach(block => {{
      const div = document.createElement('div');
      div.className = 'mermaid';
      div.textContent = block.textContent;
      block.parentNode.replaceWith(div);
    }});
  }});
</script>
</head>
<body>
{html_body}
</body>
</html>
'''

with open(html_path, 'w', encoding='utf-8') as f:
    f.write(html_content)
