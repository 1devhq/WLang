"""Regenerate static showcase pages from trusted, repository-owned examples."""
from html import escape
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from wlang.native import native_run

EXAMPLES=[
    ("WC","C","c","hello.wc","Native compiler · C17"),
    ("WCPP","C++","cpp","hello.wcpp","Native compiler · C++20"),
    ("WRS","Rust","rs","hello.wrs","Native compiler · Rust 2021"),
    ("WPY","Python","py","hello.wpy","Native interpreter · Python"),
    ("WLUA","Lua","lua","hello.wlua","Native interpreter · Lua"),
]
CSS="""*{box-sizing:border-box}html{color-scheme:dark}body{margin:0;background:#101310;color:#f4f5ee;font-family:system-ui,sans-serif;line-height:1.55}a{color:#d9fa79;text-decoration:none}a:hover{text-decoration:underline}a:focus-visible,button:focus-visible{outline:2px solid #d9fa79;outline-offset:4px}.wrap{max-width:1120px;width:calc(100% - 48px);margin:auto}nav{display:flex;justify-content:space-between;gap:16px;align-items:center;padding:22px 0;border-bottom:1px solid #343b31}nav a:first-child{font-size:24px;font-weight:800;letter-spacing:-.07em;color:#f4f5ee}nav div{display:flex;gap:18px;font-size:14px;flex-wrap:wrap}main{padding:60px 0 80px}h1{font-size:clamp(46px,7vw,82px);line-height:1;letter-spacing:-.07em;margin:12px 0 20px}h2{font-size:24px;letter-spacing:-.04em;margin-top:0}p{color:#a5ada0;margin:0 0 22px;max-width:720px}.eyebrow{font:12px ui-monospace,monospace;color:#d9fa79;letter-spacing:.1em}.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin:32px 0}.tile{display:flex;flex-direction:column;border:1px solid #343b31;background:#181d17;padding:22px;min-height:160px}.tile:hover{border-color:#d9fa79;text-decoration:none}.tile b{font:700 26px ui-monospace,monospace;letter-spacing:-.05em}.tile span{color:#f4f5ee}.tile small{color:#a5ada0;margin-top:auto;padding-top:14px}.panel{border:1px solid #343b31;background:#181d17;margin:24px 0}.panel-head{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:12px 16px;border-bottom:1px solid #343b31}.panel-head span{font:13px ui-monospace,monospace;color:#a5ada0}.panel-head a{font-size:13px}.panel pre{margin:0;padding:22px;overflow:auto;white-space:pre;tab-size:4;font:14px/1.65 ui-monospace,monospace;color:#f4f5ee}.preview{margin:24px 0 36px;border:1px solid #343b31;background:#181d17}.preview-body{min-height:280px;display:grid;place-items:center;text-align:center;padding:48px 24px}.preview-body h3{font-size:clamp(38px,7vw,86px);line-height:1.05;letter-spacing:-.065em;margin:0;white-space:pre-wrap;overflow-wrap:anywhere}.run-command{display:block;overflow:auto;padding:12px 16px;background:#181d17;border:1px solid #343b31;font:13px/1.6 ui-monospace,monospace}.action{display:inline-block;background:#d9fa79;color:#101310;font-weight:700;padding:12px 18px;margin-right:10px}.action:hover{background:#ecffa8;text-decoration:none}.notice{border-left:2px solid #d9fa79;padding:10px 14px;color:#a5ada0;margin:28px 0;max-width:none}.split{display:grid;grid-template-columns:1fr 1fr;gap:20px}.split>*{min-width:0}footer{border-top:1px solid #343b31;padding:25px 0;color:#a5ada0;font-size:13px}@media(max-width:750px){.grid{grid-template-columns:repeat(2,1fr)}.split{grid-template-columns:1fr}main{padding-top:40px}}@media(max-width:440px){.wrap{width:calc(100% - 28px)}nav{flex-wrap:wrap}.grid{grid-template-columns:1fr}.panel pre{font-size:12px;padding:14px}.tile{min-height:120px}}"""

def page(title,body,home,showcase):
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="theme-color" content="#101310"><title>{escape(title)} — WLang</title><style>{CSS}</style></head>
<body><div class="wrap"><nav aria-label="Navigation"><a href="{home}">WLang</a><div><a href="{showcase}">Showcase</a><a href="https://github.com/1devhq/WLang">GitHub ↗</a></div></nav>
<main>{body}</main><footer>WLang / 1dev · Experimental native runtime</footer></div></body></html>
"""

def panel(label,code,link=None):
    extra=f'<a href="{escape(link,quote=True)}">View repository source ↗</a>' if link else ""
    return f'<div class="panel"><div class="panel-head"><span>{escape(label)}</span>{extra}</div><pre><code>{escape(code)}</code></pre></div>'

def render_preview(name, output):
    # The native program provides text; the shared web template renders it.
    # Escape it rather than treating arbitrary stdout as executable HTML.
    return (f'<section class="preview" aria-label="{escape(name)} website preview">'
            f'<div class="panel-head"><span>{escape(name)} / Rendered preview</span></div>'
            f'<div class="preview-body"><h3>{escape(output.decode().rstrip(chr(10)))}</h3></div></section>')

def save(path,content):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(content,encoding="utf-8")

def main():
    tiles=[]
    for name,language,slug,filename,backend in EXAMPLES:
        rel=f"examples/hello-worlds/{filename}"
        source=ROOT/rel
        output,errors=native_run(name,source,trusted=True)
        if output!=b"Hello, world!\n" or errors:
            raise RuntimeError(f"unexpected {name} result: {output!r} {errors!r}")
        code=source.read_text()
        command=f"python3 -m wlang native-run {name} {rel} --trusted-local"
        github=f"https://github.com/1devhq/WLang/blob/main/{rel}"
        content=(f'<div class="eyebrow">{name} / HELLO WORLD</div>'
                 f'<h1>{escape(language)}.</h1><p>{escape(backend)}. A minimal program executed with the WLang trusted-local backend.</p>'
                 '<a href="../">← All languages</a><h2 style="margin-top:32px">Rendered website</h2>'
                 +render_preview(name,output)
                 +'<h2>Source code</h2>'+panel(filename,code,github)
                 +f'<details><summary>Run it locally</summary><code class="run-command">{escape(command)}</code></details>'
                 +f'<p class="notice">The preview renders the actual native program result with a shared HTML/CSS template at build time. The browser does not execute {escape(language)}.</p>')
        save(ROOT/f"docs/showcase/{slug}/index.html",page(f"{name} Hello World",content,"../../","../"))
        tiles.append(f'<a class="tile" href="{slug}/"><b>{name}</b><span>{escape(language)}</span><small>Rendered website &amp; source code →</small></a>')
        print(f"{name}: {output.decode().strip()}")

    overview=('<div class="eyebrow">WLANG / EXAMPLES</div><h1>Showcases.</h1>'
              '<p>Choose a language to see its Hello World result rendered as a website, alongside its original source code.</p>'
              '<div class="grid">'+''.join(tiles)+'</div>'
              '<p class="notice">All five previews are generated from real native execution at build time. GitHub Pages serves the resulting static HTML.</p>')
    save(ROOT/"docs/showcase/index.html",page("Showcase",overview,"../","./"))

if __name__=="__main__":
    main()
