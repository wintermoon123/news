#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把时政周报 Markdown 渲染为自包含静态 HTML（无外部依赖），供 GitHub Pages 使用。"""

import html
import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else BASE / "时政周报（2026.11.23-2026.11.29）.md"
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else SRC.with_suffix(".html")

CSS = """
:root{--ink:#1c1c1a;--ink2:#4a4a46;--muted:#7c7c76;--paper:#faf9f6;--card:#fff;
--line:#e5e3dc;--accent:#a8342a;--soft:#f6ebe8;--blue:#2c4a6e;--bluesoft:#eaf0f6;
--amber:#8a6415;--ambersoft:#faf2dd;--green:#38684c;--greensoft:#eaf2ec}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--paper);color:var(--ink);font-size:15px;line-height:1.8;
font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;
-webkit-font-smoothing:antialiased}
a{color:var(--blue);text-decoration:none}
a:hover{text-decoration:underline}
#bar{position:fixed;top:0;left:0;height:3px;width:0;background:var(--accent);z-index:99}
.top{max-width:1180px;margin:0 auto;padding:0 28px}
header{padding:60px 0 30px;border-bottom:1px solid var(--line);margin-bottom:30px}
.kicker{font-size:12px;letter-spacing:.18em;color:var(--accent);font-weight:700;margin-bottom:14px}
h1{font-family:"Songti SC","Noto Serif SC",serif;font-size:34px;line-height:1.35;margin:0 0 12px;letter-spacing:-.01em}
.sub{color:var(--ink2);font-size:14px;margin:0}
.meta{display:flex;flex-wrap:wrap;gap:8px;margin-top:18px}
.tag{font-size:12px;padding:4px 11px;border:1px solid var(--line);border-radius:2px;color:var(--ink2);background:var(--card)}
.tag.hl{border-color:var(--accent);color:var(--accent);background:var(--soft)}
.note-box{border-left:3px solid var(--blue);background:var(--bluesoft);padding:14px 18px;margin:0 0 26px;border-radius:0 2px 2px 0;font-size:13px;color:var(--ink2)}
.note-box p{margin:0 0 5px}.note-box p:last-child{margin:0}
.layout{display:grid;grid-template-columns:220px minmax(0,1fr);gap:38px;max-width:1180px;margin:0 auto;padding:0 28px 90px}
nav{position:sticky;top:22px;align-self:start;max-height:calc(100vh - 44px);overflow-y:auto}
.nav-title{font-size:11px;letter-spacing:.16em;color:var(--muted);font-weight:700;margin-bottom:10px}
nav a{display:block;font-size:13px;color:var(--ink2);padding:5px 0 5px 10px;border-left:2px solid var(--line);line-height:1.5}
nav a:hover{border-left-color:var(--accent);color:var(--accent);text-decoration:none}
nav a.sub{padding-left:22px;font-size:12px;color:var(--muted)}
.tools{display:flex;flex-wrap:wrap;gap:8px;margin:18px 0 0}
#search{flex:1;min-width:150px;padding:8px 10px;border:1px solid var(--line);border-radius:2px;background:var(--card);color:var(--ink);font-size:13px;font-family:inherit}
.btn{padding:7px 11px;border:1px solid var(--line);border-radius:2px;background:var(--card);color:var(--ink2);font-size:12px;cursor:pointer;font-family:inherit}
.btn:hover{border-color:var(--accent);color:var(--accent)}
#count{font-size:12px;color:var(--muted);margin-top:9px}
main{min-width:0}
section{margin:0 0 46px;scroll-margin-top:24px}
h2{font-family:"Songti SC","Noto Serif SC",serif;font-size:21px;margin:0 0 18px;padding-bottom:10px;border-bottom:1px solid var(--line)}
h2 .num{color:var(--accent);margin-right:10px;font-variant-numeric:tabular-nums}
h3.group{font-size:14px;margin:28px 0 12px;padding:7px 12px;background:var(--bluesoft);color:var(--blue);border-radius:2px;scroll-margin-top:24px}
.card{background:var(--card);border:1px solid var(--line);border-radius:2px;padding:16px 18px;margin:0 0 12px;break-inside:avoid}
.card-top{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:7px}
.card-top .n{font-size:11px;font-weight:700;color:var(--accent);background:var(--soft);border-radius:2px;padding:2px 7px;font-variant-numeric:tabular-nums}
.card-top .date{font-size:12px;color:var(--blue);font-weight:600;letter-spacing:.02em}
.card h3.title{font-size:15px;line-height:1.6;margin:0 0 12px}
.field{display:grid;grid-template-columns:64px minmax(0,1fr);gap:10px;padding:8px 0;border-top:1px dashed var(--line)}
.field .lb{font-size:12px;font-weight:700;color:var(--blue);padding-top:2px}
.field.tip .lb{color:var(--accent)}
.field p{margin:0;font-size:14px;color:var(--ink2);line-height:1.75}
.field.tip{background:var(--ambersoft);margin:0 -8px;padding:8px;border-radius:2px;border-top-color:transparent}
.field.tip p{color:var(--ink)}
strong{font-weight:700;color:var(--accent)}
.field.fact strong,.note-box strong,.callout strong,.quiz strong,.plain strong{color:var(--blue)}
.src{font-size:12px;color:var(--muted);padding-top:9px;border-top:1px dashed var(--line);margin-top:2px}
.callout{border-left:3px solid var(--amber);background:var(--ambersoft);padding:12px 16px;margin:14px 0;border-radius:0 2px 2px 0;font-size:13px}
.callout .label{font-size:11px;font-weight:700;letter-spacing:.12em;color:var(--amber);margin-bottom:4px}
.scroll{overflow-x:auto;margin:0 0 18px}
table{width:100%;border-collapse:collapse;font-size:13px;background:var(--card);margin:0}
th{text-align:left;font-weight:700;background:#f3f1eb;padding:9px 12px;border-bottom:1px solid var(--line);color:var(--ink)}
td{padding:9px 12px;border-bottom:1px solid var(--line);vertical-align:top;color:var(--ink2)}
tr:last-child td{border-bottom:none}
td:first-child{font-weight:600;white-space:nowrap}
ol,ul{margin:0 0 16px;padding-left:22px}
li{margin:7px 0;color:var(--ink2)}
li strong{color:var(--ink)}
p.plain{margin:0 0 12px;color:var(--ink2)}
.quiz{background:var(--card);border:1px solid var(--line);border-radius:2px;padding:14px 18px;margin:0 0 12px}
.qhead{font-size:12px;font-weight:700;color:var(--accent);margin-bottom:5px}
.qtext{margin:0 0 10px;font-size:14px}
.opts{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:6px}
.opts span{font-size:13px;color:var(--ink2);background:var(--paper);border:1px solid var(--line);border-radius:2px;padding:6px 10px}
.opts b{color:var(--blue);margin-right:6px}
.answers{margin-top:18px;border:1px solid var(--line);border-radius:2px;background:var(--card);padding:12px 16px}
.answers summary{cursor:pointer;font-weight:700;color:var(--blue);font-size:14px}
.answers ol{margin:12px 0 0;font-size:13px}
footer{border-top:1px solid var(--line);padding:18px 0 40px;color:var(--muted);font-size:12px}
#top{position:fixed;right:20px;bottom:20px;display:none;z-index:20}
@media(max-width:820px){
  .layout{grid-template-columns:1fr;gap:0;padding:0 18px 70px}
  nav{position:static;max-height:none;display:flex;gap:6px;overflow-x:auto;padding:8px 0 14px;white-space:nowrap}
  .nav-title,#count{display:none}
  nav a,nav a.sub{border-left:none;border:1px solid var(--line);border-radius:2px;padding:5px 9px;display:inline-block}
  .tools{margin:0 0 20px}
  h1{font-size:26px}
  .field{grid-template-columns:1fr;gap:2px}
}
@media print{
  nav,.tools,#bar,#top,footer{display:none}
  body{background:#fff;font-size:12px}
  .layout{display:block;padding:0;max-width:none}
  .top{padding:0}
  header{padding:0 0 16px}
  .card,.quiz{break-inside:avoid}
  section{break-inside:avoid}
}
@media(prefers-color-scheme:dark){
  :root{--ink:#eceae4;--ink2:#c2c0b9;--muted:#8e8c86;--paper:#17171a;--card:#1f1f23;
  --line:#35343a;--accent:#e08478;--soft:#332421;--blue:#96bce4;--bluesoft:#202c3a;
  --amber:#d8ad58;--ambersoft:#312a1c;--green:#7fbf9a;--greensoft:#203026}
  th{background:#26262b;color:var(--ink)}
  .opts span{background:#19191d}
  #search,.btn{color:var(--ink)}
  .tag.hl,.card-top .n{background:var(--soft)}
}
"""

JS = """
(function(){
  var bar=document.getElementById('bar');
  var top=document.getElementById('top');
  function onScroll(){
    var h=document.documentElement;
    var p=h.scrollTop/(h.scrollHeight-h.clientHeight)*100;
    bar.style.width=(isNaN(p)?0:p)+'%';
    top.style.display=h.scrollTop>500?'block':'none';
  }
  window.addEventListener('scroll',onScroll,{passive:true});onScroll();
  top.addEventListener('click',function(){window.scrollTo({top:0,behavior:'smooth'})});
  var input=document.getElementById('search');
  var cards=[].slice.call(document.querySelectorAll('.card'));
  var count=document.getElementById('count');
  function filter(){
    var q=input.value.trim().toLowerCase(),n=0;
    cards.forEach(function(c){
      var hit=!q||(c.getAttribute('data-search')||'').toLowerCase().indexOf(q)>-1;
      c.style.display=hit?'':'none';if(hit)n++;
    });
    count.textContent=q?('匹配 '+n+' / '+cards.length+' 条'):('共 '+cards.length+' 条考点');
  }
  input.addEventListener('input',filter);
  document.getElementById('reset').addEventListener('click',function(){input.value='';filter()});
  filter();
  document.getElementById('toggleAnswers').addEventListener('click',function(){
    var d=document.querySelector('.answers');d.open=!d.open;
    this.textContent=d.open?'收起答案':'展开答案';
  });
  document.getElementById('print').addEventListener('click',function(){window.print()});
  var details=document.querySelector('.answers'),wasOpen=false;
  window.addEventListener('beforeprint',function(){wasOpen=details.open;details.open=true});
  window.addEventListener('afterprint',function(){details.open=wasOpen});
})();
"""


def inline(s: str) -> str:
    s = html.escape(s.strip(), quote=False)
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)


def plain(s: str) -> str:
    return re.sub(r"\*\*", "", html.escape(s, quote=True))


def split_sections(lines):
    head, sections, cur_title, cur = [], [], None, []
    for line in lines:
        if line.startswith("## "):
            if cur_title is None:
                head = cur
            else:
                sections.append((cur_title, cur))
            cur_title, cur = line[3:].strip(), []
        else:
            cur.append(line)
    if cur_title:
        sections.append((cur_title, cur))
    return head, sections


def render_table(rows):
    cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
    head = cells[0]
    body = [r for r in cells[1:] if not all(set(c) <= set("-: ") for c in r)]
    out = ['<div class="scroll"><table><thead><tr>']
    out += ["<th>" + inline(c) + "</th>" for c in head]
    out.append("</tr></thead><tbody>")
    for r in body:
        out.append("<tr>" + "".join("<td>" + inline(c) + "</td>" for c in r) + "</tr>")
    out.append("</tbody></table></div>")
    return "".join(out)


def render_blocks(lines):
    out, i = [], 0
    while i < len(lines):
        line = lines[i].strip()
        if not line or line == "---":
            i += 1
            continue
        if line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(lines[i])
                i += 1
            out.append(render_table(rows))
            continue
        if line.startswith("### "):
            out.append("<h3>" + inline(line[4:]) + "</h3>")
            i += 1
            continue
        if line.startswith("> "):
            texts = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                texts.append(lines[i].strip().lstrip(">").strip())
                i += 1
            content = inline(" ".join(texts))
            out.append('<div class="callout"><div class="label">说明</div><p>' + content + "</p></div>")
            continue
        if re.match(r"^\d+\.\s", line):
            items = []
            while i < len(lines) and re.match(r"^\d+\.\s", lines[i].strip()):
                items.append(re.sub(r"^\d+\.\s*", "", lines[i].strip()))
                i += 1
            out.append("<ol class='plain'>" + "".join("<li>" + inline(t) + "</li>" for t in items) + "</ol>")
            continue
        if line.startswith("- "):
            items = []
            while i < len(lines) and lines[i].strip().startswith("- "):
                items.append(lines[i].strip()[2:])
                i += 1
            out.append("<ul>" + "".join("<li>" + inline(t) + "</li>" for t in items) + "</ul>")
            continue
        texts = [line]
        i += 1
        while i < len(lines) and lines[i].strip() and not re.match(r"^(#|\||>|\d+\.\s|- )", lines[i].strip()):
            texts.append(lines[i].strip())
            i += 1
        out.append('<p class="plain">' + inline(" ".join(texts)) + "</p>")
    return "\n".join(out)


def render_events(lines, nav, sec_idx):
    out, items, cur, group_no = [], [], None, 0

    def flush():
        if not cur:
            return
        fields = dict(cur["fields"])
        search = plain(" ".join([cur["date"], cur["title"]] + list(fields.values())))
        parts = [
            '<article class="card" data-search="' + search + '">',
            '<div class="card-top"><span class="n">' + cur["num"].zfill(2) +
            '</span><span class="date">' + html.escape(cur["date"]) + "</span></div>",
            '<h3 class="title">' + inline(cur["title"]) + "</h3>",
        ]
        for key, cls, label in (("核心事实", "fact", "核心事实"), ("考点提示", "tip", "考点提示")):
            if key in fields:
                parts.append('<div class="field ' + cls + '"><span class="lb">' + label +
                             "</span><p>" + inline(fields[key]) + "</p></div>")
        if "来源" in fields:
            parts.append('<div class="src">来源｜' + inline(fields["来源"]) + "</div>")
        parts.append("</article>")
        out.append("".join(parts))

    for line in lines:
        s = line.strip()
        if not s or s == "---":
            continue
        m = re.match(r"^\*\*(\d+)｜([^｜*]+)｜(.+?)\*\*$", s)
        if m:
            flush()
            cur = {"num": m.group(1), "date": m.group(2), "title": m.group(3), "fields": []}
            items.append(cur)
            continue
        mf = re.match(r"^- \*\*(核心事实|考点提示|来源)\*\*：(.*)$", s)
        if mf and cur:
            cur["fields"].append((mf.group(1), mf.group(2)))
            continue
        if s.startswith("### "):
            flush()
            cur = None
            group_no += 1
            gid = "g-%d-%d" % (sec_idx, group_no)
            out.append('<h3 class="group" id="' + gid + '">' + inline(s[4:]) + "</h3>")
            nav.append((gid, s[4:], True))
            continue
        if s.startswith("> "):
            flush()
            cur = None
            out.append('<div class="callout"><div class="label">说明</div><p>' +
                       inline(s[2:]) + "</p></div>")
            continue
        if cur and cur["fields"]:
            k, v = cur["fields"][-1]
            cur["fields"][-1] = (k, v + " " + s)
    flush()
    return "\n".join(out)


def render_quiz(lines):
    questions, answers, mode = [], [], None
    for line in lines:
        s = line.strip()
        if not s or s == "---":
            continue
        m = re.match(r"^\*\*(\d+)\.\*\*\s*(.*)$", s)
        if m:
            questions.append({"n": m.group(1), "q": m.group(2), "opts": []})
            mode = "q"
            continue
        if s == "**答案与速记**":
            mode = "a"
            continue
        if mode == "q" and questions:
            for part in re.split(r"[\u3000]+", s):
                part = part.strip()
                mo = re.match(r"^([A-D])\.\s*(.*)$", part)
                if mo:
                    questions[-1]["opts"].append((mo.group(1), mo.group(2)))
            continue
        if mode == "a":
            ma = re.match(r"^\d+\.\s*(.*)$", s)
            if ma:
                answers.append(ma.group(1))
    out = []
    for q in questions:
        out.append('<div class="quiz"><div class="qhead">第 ' + q["n"] + " 题</div>" +
                   '<p class="qtext">' + inline(q["q"]) + "</p>")
        if q["opts"]:
            out.append('<div class="opts">' + "".join(
                "<span><b>" + k + "</b>" + inline(v) + "</span>" for k, v in q["opts"]) + "</div>")
        out.append("</div>")
    if answers:
        out.append('<details class="answers" id="answers"><summary>展开答案与速记（5 题）</summary><ol>' +
                   "".join("<li>" + inline(a) + "</li>" for a in answers) + "</ol></details>")
    return "\n".join(out)


def build():
    lines = SRC.read_text(encoding="utf-8").splitlines()
    title = "时政周报（2026.11.23-2026.11.29）"
    head, sections = split_sections(lines)
    notes = [l.strip().lstrip(">").strip() for l in head if l.strip().startswith(">")]
    nav = []
    body = []
    for idx, (name, sec_lines) in enumerate(sections, 1):
        sid = "sec-%d" % idx
        nav.append((sid, name, False))
        num = re.match(r"^([一二三四五六七八九十]+)、", name)
        h2 = ('<h2><span class="num">' + num.group(1) + "</span>" + name.split("、", 1)[1]
              if num else "<h2>" + name)
        body.append('<section id="' + sid + '">' + h2 + "</h2>")
        if idx in (1, 2):
            body.append(render_events(sec_lines, nav, idx))
        elif idx == 5:
            body.append(render_quiz(sec_lines))
        else:
            body.append(render_blocks(sec_lines))
        body.append("</section>")

    nav_html = ['<div class="nav-title">目录 · CONTENTS</div>']
    for href, text, sub in nav:
        label = text.split("、", 1)[1] if "、" in text else text
        label = re.sub(r"（.*?）", "", label)
        nav_html.append('<a class="sub" href="#' + href + '">' + html.escape(label) + "</a>"
                        if sub else '<a href="#' + href + '">' + html.escape(label) + "</a>")

    tpl = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="description" content="导游资格证考试时事政治周报：2026年11月23日至11月29日国内外重要时事、考点提示与自测题。">
<title>__TITLE__｜导游资格证考试</title>
<style>__CSS__</style>
</head>
<body>
<div id="bar"></div>
<div class="top">
<header>
  <div class="kicker">GUIDE EXAM · CURRENT AFFAIRS WEEKLY</div>
  <h1>导游资格证考试 · 时事政治周报</h1>
  <p class="sub">覆盖 2026年11月23日（周一）— 11月29日（周日），共 7 天 · 国内 20 条 / 国际 9 条</p>
  <div class="meta">
    <span class="tag hl">2026.11.23 — 2026.11.29</span>
    <span class="tag">权威公开来源</span><span class="tag">29 条考点</span>
    <span class="tag">10 个高频关键词</span><span class="tag">5 道自测题</span>
    <span class="tag">可直接背诵</span>
  </div>
</header>
<div class="note-box">__NOTES__</div>
</div>
<div class="layout">
<nav>
__NAV__
<div class="tools">
  <input id="search" type="search" placeholder="搜索事件 / 关键词 / 人名" aria-label="搜索考点">
  <button class="btn" id="reset" type="button">重置</button>
  <button class="btn" id="toggleAnswers" type="button">展开答案</button>
  <button class="btn" id="print" type="button">打印</button>
</div>
<div id="count"></div>
</nav>
<main>
__BODY__
<footer>
  资料口径：新华社、人民日报、中国政府网、央视新闻、外交部、国务院新闻办及国家部委官方公开发布信息；仅陈述事实，不作评论与推测。<br>
  生成日期：2026-12-01 · 仓库：wintermoon123/news · 本页面为静态自包含网页，可离线保存与打印。
</footer>
</main>
</div>
<button class="btn" id="top" type="button">↑ 顶部</button>
<script>__JS__</script>
</body>
</html>
"""
    notes_html = "".join("<p>" + inline(n) + "</p>" for n in notes)
    result = (tpl.replace("__TITLE__", title)
                 .replace("__CSS__", CSS)
                 .replace("__NOTES__", notes_html)
                 .replace("__NAV__", "\n".join(nav_html))
                 .replace("__BODY__", "\n".join(body))
                 .replace("__JS__", JS))
    OUT.write_text(result, encoding="utf-8")
    print("written:", OUT)
    print("size:", OUT.stat().st_size, "bytes")
    print("sections:", len(sections), "| nav items:", len(nav))


if __name__ == "__main__":
    build()
