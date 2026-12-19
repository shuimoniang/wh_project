from pathlib import Path
import re,html,base64
d=Path('report')
o=['''<!doctype html><html lang=zh-CN><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>三种新势的锂扩散评测</title><style>body{max-width:960px;margin:auto;padding:4%;color:#163047;font:17px/1.8 sans-serif}h1,h2,h3{line-height:1.4}h2{margin-top:2em;border-top:1px solid #cdc;padding-top:1em}h3,a{color:#006c61}table{width:100%;border-collapse:collapse}td,th{padding:8px;border-bottom:1px solid #ddd;text-align:right}td:first-child,th:first-child{text-align:left}th{background:#e3f3ed}img{width:100%;height:auto}section{break-inside:avoid;margin-top:3em}@media print{body{font-size:11pt}}</style><body>''']
table=False;section=False
for line in (d/'summary.md').read_text().splitlines():
 if line.startswith('|'):
  if line.startswith('|---'):continue
  tag='td' if table else 'th'
  if not table:o.append('<table>');table=True
  o.append('<tr>'+''.join('<'+tag+'>'+html.escape(v.strip())+'</'+tag+'>' for v in line.strip('|').split('|'))+'</tr>');continue
 if table:o.append('</table>');table=False
 if not line:continue
 if line.startswith('#'):
  if section:o.append('</section>');section=False
  n=line.index(' ')
  if n==3:o.append('<section>');section=True
  o.append(f'<h{n}>{html.escape(line[n+1:])}</h{n}>')
 elif line.startswith('!'):
  alt,path=re.fullmatch(r'!\[(.*)\]\((.*)\)',line).groups()
  o.append('<img alt="'+alt+'" src="data:image/svg+xml;base64,'+base64.b64encode((d/path).read_bytes()).decode()+'">')
 else:
  t=re.sub(r'\*\*(.*?)\*\*',r'<strong>\1</strong>',html.escape(line))
  t=re.sub(r'\[(.*?)\]\((https://.*?)\)',r'<a href="\2">\1</a>',t)
  o.append('<p>'+t+'</p>')
o.append('</body></html>')
assert sum(x.startswith('<img') for x in o)==9
(d/'summary.html').write_text('\n'.join(o))
