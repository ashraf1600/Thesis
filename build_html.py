import sys
import os
import subprocess
try:
    import markdown
except ImportError:
    subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'markdown'])
    import markdown

md_path = r'C:\Users\ashra\.gemini\antigravity\brain\45fee564-5ea6-4de2-b16c-81d064b7f6f3\implementation_plan.md'
html_path = r'd:\Semester_4_1\Thesis\Thesis_resources\implementation_plan_temp.html'

with open(md_path, 'r', encoding='utf-8') as f:
    text = f.read()

# Convert markdown to html
html_body = markdown.markdown(text, extensions=['tables', 'fenced_code'])

html_content = f'''<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>BondhuAI-BN Full Implementation Plan</title>
<style>
  body {{ font-family: 'Segoe UI', Arial, sans-serif; line-height: 1.6; color: #333; margin: 40px; font-size: 14px; }}
  h1, h2, h3, h4 {{ color: #2C3E50; }}
  h1 {{ border-bottom: 2px solid #2C3E50; padding-bottom: 5px; }}
  h2 {{ border-bottom: 1px solid #eee; padding-bottom: 5px; margin-top: 30px; }}
  table {{ border-collapse: collapse; width: 100%; margin: 20px 0; font-size: 13px; }}
  th, td {{ border: 1px solid #ddd; padding: 10px; text-align: left; }}
  th {{ background-color: #f8f9fa; font-weight: bold; }}
  pre {{ background-color: #f4f4f4; padding: 15px; border-radius: 5px; border: 1px solid #ccc; overflow-x: auto; font-size: 12px; page-break-inside: avoid; }}
  code {{ font-family: Consolas, monospace; }}
  blockquote {{ border-left: 4px solid #007bff; margin: 0; padding-left: 15px; color: #555; background-color: #f8f9fa; padding: 10px 15px; }}
  .mermaid {{ text-align: center; margin: 20px 0; page-break-inside: avoid; }}
  @media print {{
    pre, blockquote, table, img {{ page-break-inside: avoid; }}
    body {{ margin: 0; padding: 0; }}
  }}
</style>
<script type="module">
  import mermaid from 'https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.esm.min.mjs';
  mermaid.initialize({{ startOnLoad: true }});
  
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

print(html_path)
