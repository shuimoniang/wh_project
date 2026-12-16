"""Export the current Chinese summary with offline SVGs using markdown-it-py."""
import base64
from html import escape
from pathlib import Path
from urllib.parse import unquote
from xml.etree import ElementTree

from markdown_it import MarkdownIt


def main():
    source = Path("report/summary.md")
    md = MarkdownIt("commonmark", {"html": False}).enable("table")
    tokens = md.parse(source.read_text())
    links = []
    images = 0
    for index, token in enumerate(tokens):
        if token.type == "heading_open" and token.tag == "h2":
            anchor = f"section-{len(links)+1}"
            token.attrSet("id", anchor)
            links.append(f'<a href="#{anchor}">{escape(tokens[index+1].content)}</a>')
        for child in token.children or []:
            if child.type not in ("image", "link_open"):
                continue
            key = "src" if child.type == "image" else "href"
            url = child.attrGet(key)
            if key == "href" and url.startswith("https://"):
                continue
            path = source.parent / unquote(url.split("#")[0])
            if not path.is_file():
                raise FileNotFoundError(path)
            if key == "src":
                raw = path.read_bytes()
                assert ElementTree.fromstring(raw).tag.endswith("}svg")
                child.attrSet(key, "data:image/svg+xml;base64," + base64.b64encode(raw).decode())
                images += 1
    style = """
    body{max-width:980px;margin:auto;padding:3vw;color:#183340;font:17px/1.8 system-ui,sans-serif}
    nav{display:flex;gap:1em;flex-wrap:wrap;font-size:14px;padding:1em;background:#eef6f6}
    h1{font-size:clamp(24px,4vw,36px);line-height:1.4}h2{margin-top:2em;border-top:2px solid #157673;padding-top:.6em}
    h2,h3{break-after:avoid}a{color:#08696b;text-underline-offset:.2em}
    table{display:block;overflow:auto;border-collapse:collapse;width:100%;font-size:15px}
    table,img,tr{break-inside:avoid}td,th{padding:.55em .8em;border-bottom:1px solid #cbdade}
    th{background:#164651;color:white}tr:nth-child(even){background:#f1f6f7}
    img{width:100%;max-height:80vh;object-fit:contain}pre{padding:1em;background:#f0f4f5;white-space:pre-wrap}
    code{overflow-wrap:anywhere}footer{font-size:14px;color:#4b616a} @media print{
    body{font-size:11pt;padding:0}nav{display:none}table{display:table;font-size:9pt}th{color:black}img{max-height:65vh}}
    """
    body = md.renderer.render(tokens, md.options, {})
    html = ('<!doctype html><html lang="zh-CN"><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            '<title>固态电解质锂扩散基准研究</title>'
            f'<style>{style}</style><body><nav>{"".join(links)}</nav><main>{body}</main>'
            '<footer>图表已嵌入。查看原始数据和复核记录需保留项目目录结构，文献链接需联网。</footer></body></html>')
    source.with_suffix(".html").write_text(html)
    print(images, "embedded images,", body.count("<table>"), "tables,", len(links), "sections")


if __name__ == "__main__":
    main()
