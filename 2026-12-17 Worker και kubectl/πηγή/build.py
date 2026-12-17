# Φτιάχνει το PDF από το guide.md. Χρήση: python build.py guide.md out.pdf
import re, sys
import markdown, weasyprint
TAG = {'laptop': ('LAPTOP', 'lap'), 'rpi': ('RPI', 'rpi'), 'minipc': ('MINI PC', 'nuc')}

def where(m):
    name, css = TAG[m[1]]
    text = markdown.markdown(m[2])[3:-4] if m[2] else ''
    return f'<p class="where"><span class="tag {css}">{name}</span> {text}</p>\n'

src = open(sys.argv[1], encoding='utf8').read()
src = re.sub(r'^@(laptop|rpi|minipc) ?(.*)$', where, src, flags=re.M)
src = src.replace('✓', ' <span class="ok">Έγινε</span>').replace('◌', ' <span class="todo">Μένει</span>')
body = markdown.markdown(src, extensions=['tables', 'fenced_code', 'admonition', 'sane_lists', 'md_in_html'])
body = re.sub(r'<pre><code class="language-(\w+)">', r'<pre class="\1"><code>', body)
css = open('style.css', encoding='utf8').read()
page = f'<html lang="el"><head><meta charset="utf8"><title>K3s cluster: 17 Δεκεμβρίου 2026</title><style>{css}</style></head><body>{body}</body></html>'
weasyprint.HTML(string=page, base_url='.').write_pdf(sys.argv[2])
