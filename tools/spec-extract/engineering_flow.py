#!/usr/bin/env python3
"""Интерактивные схемы C-функций OpenJ7 и графов эталонного BIN.

HTML Help использует старый движок MSHTML. Для C-схем применяется та же
модель, что в референсной справке: растровое изображение с HTML image map.
Каждая область ведёт к операции или вызываемой функции; SVG сохраняется рядом
как дополнительный исходник. Графы BIN представлены HTML-блоками и ссылками.
"""

from __future__ import annotations

import csv
import html
import json
import re
import struct
import zlib
from collections import defaultdict
from pathlib import Path

from pycparser import c_ast, c_generator, c_parser


def esc(value):
    return html.escape(str(value), quote=True)


ORTHOGONALIZE = r"""(svg, horizontal) => {
    function distance(p,a,b) {
        const dx=b.x-a.x,dy=b.y-a.y,den=Math.hypot(dx,dy);
        return den ? Math.abs(dy*p.x-dx*p.y+b.x*a.y-b.y*a.x)/den : Math.hypot(p.x-a.x,p.y-a.y);
    }
    function simplify(points) {
        if(points.length<3) return points;
        let max=0,at=0;
        for(let i=1;i<points.length-1;i++){const d=distance(points[i],points[0],points[points.length-1]);if(d>max){max=d;at=i;}}
        if(max<=10) return [points[0],points[points.length-1]];
        return simplify(points.slice(0,at+1)).slice(0,-1).concat(simplify(points.slice(at)));
    }
    for(const path of svg.querySelectorAll('path.flowchart-link')) {
        const points=[];
        for(const segment of path.getAttribute('d').matchAll(/([MLC])([^MLC]*)/ig)) {
            const n=(segment[2].match(/-?\d+(?:\.\d+)?/g)||[]).map(Number);
            if(n.length>=2) points.push({x:n[n.length-2],y:n[n.length-1]});
        }
        if(points.length<2) continue;
        const route=simplify(points); let x=route[0].x,y=route[0].y,d=`M${x},${y}`;
        for(const p of route.slice(1)) {
            if(Math.abs(p.x-x)<1 || Math.abs(p.y-y)<1) d+=` L${p.x},${p.y}`;
            else if(horizontal) {const mid=(x+p.x)/2;d+=` L${mid},${y} L${mid},${p.y} L${p.x},${p.y}`;}
            else {const mid=(y+p.y)/2;d+=` L${x},${mid} L${p.x},${mid} L${p.x},${p.y}`;}
            x=p.x;y=p.y;
        }
        // Длинная ветвь GLOBAL обходит дерево PER_CYLINDER слева. Опорные
        // координаты берутся из маршрута Mermaid, а не из размеров картинки.
        if (path.id === 'L_GLOBAL_ALL_0') {
            const start=route[0], end=route[route.length-1];
            const left=Math.min(...points.map(p=>p.x));
            const upper=start.y+Math.min(64,(end.y-start.y)/4);
            const lower=end.y-Math.min(45,(end.y-start.y)/4);
            d=`M${start.x},${start.y} L${start.x},${upper} L${left},${upper} L${left},${lower} L${end.x},${lower} L${end.x},${end.y}`;
        }
        path.setAttribute('d',d);
    }
}"""


def write_cp1251(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("cp1251", errors="xmlcharrefreplace"))


def diamond_png(path):
    """Одна общая подложка решения для старого движка HTML Help."""
    width, height = 420, 82
    rows = []
    for y in range(height):
        row = bytearray([255] * (width * 3))
        distance = min(y, height - 1 - y)
        half = round((width // 2 - 2) * distance / (height // 2))
        for x in (width // 2 - half, width // 2 + half):
            for dx in (-1, 0, 1):
                if 0 <= x + dx < width:
                    row[(x + dx) * 3:(x + dx) * 3 + 3] = b"\x22\x22\x22"
        rows.append(b"\0" + row)
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xffffffff)
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(b"".join(rows))) + chunk(b"IEND", b""))
    path.write_bytes(png)


REFERENCE_STYLE = """<style type="text/css">
.ref-block{margin:16px 0 28px;padding:8px;border:1px solid #aaa;width:640px}
.ref-flow{border-collapse:collapse;margin:0 auto;width:620px}
.ref-flow td{border:0;text-align:center;vertical-align:middle;padding:0}
.ref-entry,.ref-exit{border:1px solid #333!important;background:#eee;padding:7px!important}
.ref-op{border:1px solid #333!important;background:#f8f8f8;padding:8px!important}
.ref-call{border:3px double #333!important;background:#eaf3fa;padding:7px!important}
.ref-decision{width:420px;height:82px;background:url('../diagrams/decision.png') no-repeat center center}
.ref-decision a{display:block;width:270px;margin:0 auto}
.ref-wire{font-family:Arial,sans-serif;font-size:19px;line-height:20px;height:20px}
.ref-branches{width:100%;border-collapse:collapse;margin:0}
.ref-branches td{width:50%;padding:6px!important;border-top:1px solid #333!important;vertical-align:top}
.ref-branches td:first-child{border-right:1px solid #333!important}
.ref-detail{font:9pt Consolas,monospace}
</style>"""


def read_disassembly(path):
    with path.open(encoding="utf-8", newline="") as stream:
        rows = (line for line in stream if not line.startswith("#"))
        return {int(row["address"], 16): row for row in csv.DictReader(rows, delimiter="\t")}


def _addr(value):
    return int(value, 16) if isinstance(value, str) else int(value)


def _name(function, names):
    return names.get(function["id"], {}).get("name") or function["id"]


def render_reference_pages(site, items, cfg, disassembly, names, header, languages=("ru", "en")):
    """Страницы CFG основаны на reference BIN, не выдаются за исходный C OpenJ7."""
    functions = cfg["functions"]
    by_entry = {_addr(f["entry"]): f for f in functions}
    by_id = {f["id"]: f for f in functions}
    per_page = 35
    locations = {}
    for function in functions:
        entry = _addr(function["entry"])
        for index, block in enumerate(function["blocks"]):
            locations[(function["id"], _addr(block["start"]))] = (entry, index // per_page)
    topics = defaultdict(list)
    for item in items:
        if item.metadata.get("openj7_name") in by_id:
            topics[item.metadata["openj7_name"]].append(item)
    callers = defaultdict(set)
    for edge in cfg.get("call_graph", {}).get("edges", []):
        if edge.get("from") in by_id and edge.get("to") in by_id:
            callers[edge["to"]].add(edge["from"])
    diamond_png(site / "diagrams" / "decision.png")

    def filename(entry, page=0):
        return f"ref-{entry:04X}-{page:03d}.html"

    def target(function, address):
        loc = locations.get((function["id"], address))
        if loc:
            return f"{filename(*loc)}#bb-{address:04X}"
        other = by_entry.get(address)
        if other:
            return filename(address) + f"#bb-{address:04X}"
        return None

    for lang in languages:
        folder = site / lang
        index_rows = []
        for function in functions:
            entry = _addr(function["entry"])
            display_name = _name(function, names)
            index_rows.append(f'<li><a href="{filename(entry)}">{esc(display_name)} — 0x{entry:04X}</a></li>')
            blocks = function["blocks"]
            pages = max(1, (len(blocks) + per_page - 1) // per_page)
            for page_number in range(pages):
                page_blocks = blocks[page_number * per_page:(page_number + 1) * per_page]
                title = f"{display_name} — граф эталонного BIN, часть {page_number + 1}/{pages}"
                page = header(title) + REFERENCE_STYLE + f"<h1>{esc(title)}</h1>"
                page += ('<p>Операции и переходы получены из CFG и дизассемблирования J7ESA reference BIN. '
                         'Это не утверждение о тождественности исходному C-коду OpenJ7. '
                         'Нажмите операцию для её записи, вызов — для перехода к вызываемой функции.</p>')
                page += '<p><a href="reference-functions.html">Все эталонные функции</a>'
                if page_number:
                    page += f' | <a href="{filename(entry, page_number - 1)}">Предыдущая часть</a>'
                if page_number + 1 < pages:
                    page += f' | <a href="{filename(entry, page_number + 1)}">Следующая часть</a>'
                page += '</p>'
                related = topics.get(function["id"], [])
                if related:
                    page += '<p>Контракты: ' + ' · '.join(f'<a href="{esc(i.item_id)}.html">{esc(i.item_id)}</a>' for i in related) + '</p>'
                sources = sorted(callers.get(function["id"], set()))
                if sources:
                    page += '<p>Вызывающие функции: ' + ' · '.join(
                        f'<a href="{filename(_addr(by_id[s]["entry"]))}">{esc(_name(by_id[s], names))}</a>' for s in sources) + '</p>'
                details = []
                for block in page_blocks:
                    start = _addr(block["start"])
                    page += f'<div class="ref-block" id="bb-{start:04X}"><table class="ref-flow">'
                    page += f'<tr><td class="ref-entry">Вход в базовый блок 0x{start:04X}</td></tr>'
                    for address_text in block["instructions"]:
                        address = _addr(address_text)
                        row = disassembly.get(address)
                        if not row:
                            page += f'<tr><td class="ref-wire">&#8595;</td></tr><tr><td class="ref-op">0x{address:04X}: инструкция не декодирована</td></tr>'
                            continue
                        mnemonic = row["mnemonic"].upper()
                        label = f"0x{address:04X}: {mnemonic} {row['operands']}".rstrip()
                        flow = row["flow"]
                        targets = json.loads(row["targets"] or "[]")
                        call_target = targets[0] if targets and flow == "call" else None
                        link = filename(call_target) if call_target in by_entry else f"#detail-{address:04X}"
                        kind = "ref-decision" if flow == "conditional" else ("ref-call" if flow == "call" else "ref-op")
                        page += f'<tr><td class="ref-wire">&#8595;</td></tr><tr><td class="{kind}"><a href="{esc(link)}">{esc(label)}</a></td></tr>'
                        access = row.get("direct_access", "[]")
                        details.append(f'<tr id="detail-{address:04X}"><td>0x{address:04X}</td><td>{esc(row["bytes"])}</td><td>{esc(label)}</td><td>{esc(access)}</td></tr>')
                    successors = [s for s in block["successors"] if s["kind"] != "call"]
                    if successors:
                        page += '<tr><td class="ref-wire">&#8595;</td></tr><tr><td><table class="ref-branches"><tr>'
                        for successor in successors:
                            dest = _addr(successor["to"])
                            link = target(function, dest)
                            labels = {"branch": "Переход по условию", "fallthrough": "Продолжение",
                                      "jump": "Переход", "tail-call": "Переход в функцию"}
                            description = f'{labels.get(successor["kind"], successor["kind"])} → 0x{dest:04X}'
                            if link:
                                page += f'<td><a href="{esc(link)}">{esc(description)}</a></td>'
                            else:
                                page += f'<td>{esc(description)}<br>Цель вне установленного графа</td>'
                        page += '</tr></table></td></tr>'
                    else:
                        last = disassembly.get(_addr(block["instructions"][-1])) if block["instructions"] else None
                        terminal = ('Возврат согласно последней инструкции' if last and last["flow"] == "return"
                                    else 'Продолжение вне установленного CFG; цель не определена')
                        page += f'<tr><td class="ref-wire">&#8595;</td></tr><tr><td class="ref-exit">{esc(terminal)}</td></tr>'
                    page += '</table></div>'
                page += '<h2>Операции и доступы</h2><table class="ref-detail"><tr><th>Адрес</th><th>Байты</th><th>Операция</th><th>Прямые доступы</th></tr>' + ''.join(details) + '</table></body></html>'
                write_cp1251(folder / filename(entry, page_number), page)
        index = header("Эталонные функции J7ESA") + '<h1>Эталонные функции J7ESA</h1><p>Графы приведены по reference BIN; это не исходники OpenJ7.</p><ul>' + ''.join(index_rows) + '</ul></body></html>'
        write_cp1251(folder / "reference-functions.html", index)
    function_pages = {f["id"]: filename(_addr(f["entry"])) for f in functions}
    item_pages = {}
    for item in items:
        function = by_id.get(item.metadata.get("openj7_name"))
        if not function:
            continue
        scope = re.search(r'CFG branch scope:\s*`?(0x[0-9a-f]+)', item.body, re.I)
        address = int(scope.group(1), 16) if scope else _addr(function["entry"])
        selected = next((block for block in function["blocks"]
                         if _addr(block["start"]) <= address < _addr(block["end_exclusive"])), None)
        if selected:
            start = _addr(selected["start"])
            item_pages[item.item_id] = target(function, start)
        else:
            item_pages[item.item_id] = function_pages[function["id"]]
    return function_pages, item_pages


class CFlow:
    """Явные операции AST для поддержанного подмножества C без переупорядочивания."""
    def __init__(self, function, source_name, line_offset):
        self.function = function
        self.source_name = source_name
        self.line_offset = line_offset
        self.gen = c_generator.CGenerator()
        self.nodes = []
        self.edges = []
        self.temporary = 0

    def node(self, kind, label, incoming, ast_node=None, call=None):
        identifier = f"N{len(self.nodes)}"
        line = max(1, ast_node.coord.line - self.line_offset) if ast_node is not None and ast_node.coord else None
        self.nodes.append({"id": identifier, "kind": kind, "label": label, "line": line, "call": call})
        for previous, edge_label in incoming:
            self.edges.append((previous, identifier, edge_label))
        return [(identifier, "")]

    def temp(self):
        self.temporary += 1
        return f"t{self.temporary}"

    def expr(self, expr, incoming):
        if isinstance(expr, (c_ast.ID, c_ast.Constant)):
            return self.gen.visit(expr), incoming
        if isinstance(expr, c_ast.BinaryOp):
            if expr.op in ("&&", "||"):
                raise ValueError("short-circuit expression требует отдельного графа")
            left, incoming = self.expr(expr.left, incoming)
            right, incoming = self.expr(expr.right, incoming)
            temp = self.temp()
            return temp, self.node("operation", f"{temp} = {left} {expr.op} {right}", incoming, expr)
        if isinstance(expr, c_ast.UnaryOp):
            value, incoming = self.expr(expr.expr, incoming)
            temp = self.temp()
            return temp, self.node("operation", f"{temp} = {expr.op}{value}", incoming, expr)
        if isinstance(expr, c_ast.Cast):
            value, incoming = self.expr(expr.expr, incoming)
            temp = self.temp()
            return temp, self.node("operation", f"{temp} = ({self.gen.visit(expr.to_type)}) {value}", incoming, expr)
        if isinstance(expr, c_ast.FuncCall):
            arguments = []
            for argument in expr.args.exprs if expr.args else []:
                value, incoming = self.expr(argument, incoming)
                arguments.append(value)
            name = self.gen.visit(expr.name)
            temp = self.temp()
            return temp, self.node("call", f"{temp} = {name}({', '.join(arguments)})", incoming, expr, name)
        if isinstance(expr, c_ast.TernaryOp):
            condition, incoming = self.expr(expr.cond, incoming)
            decision = self.node("decision", condition + " ?", incoming, expr.cond)[0][0]
            yes, yes_out = self.expr(expr.iftrue, [(decision, "Да")])
            no, no_out = self.expr(expr.iffalse, [(decision, "Нет")])
            temp = self.temp()
            return temp, self.node("operation", f"{temp}: да → {yes}; нет → {no}", yes_out + no_out, expr)
        raise ValueError(f"неподдержанное C-выражение: {type(expr).__name__}")

    def statement(self, statement, incoming):
        if isinstance(statement, c_ast.Compound):
            for child in statement.block_items or []:
                if incoming:
                    incoming = self.statement(child, incoming)
            return incoming
        if isinstance(statement, c_ast.Decl):
            if statement.init is None:
                return incoming
            value, incoming = self.expr(statement.init, incoming)
            return self.node("operation", f"{statement.name} = {value}", incoming, statement)
        if isinstance(statement, c_ast.Assignment):
            value, incoming = self.expr(statement.rvalue, incoming)
            return self.node("operation", f"{self.gen.visit(statement.lvalue)} {statement.op} {value}", incoming, statement)
        if isinstance(statement, c_ast.If):
            condition, incoming = self.expr(statement.cond, incoming)
            decision = self.node("decision", condition + " ?", incoming, statement.cond)[0][0]
            yes = self.statement(statement.iftrue, [(decision, "Да")])
            no = self.statement(statement.iffalse, [(decision, "Нет")]) if statement.iffalse else [(decision, "Нет")]
            return yes + no
        if isinstance(statement, c_ast.Return):
            value, incoming = self.expr(statement.expr, incoming) if statement.expr else ("", incoming)
            self.node("result", "return " + value, incoming, statement)
            return []
        raise ValueError(f"неподдержанный C-оператор: {type(statement).__name__}")

    def build(self):
        start = self.node("start", self.function.decl.name, [], self.function.decl)
        self.statement(self.function.body, start)
        return self

    def mermaid(self):
        def label(value):
            return (value.replace("#", "#35;").replace('"', "'")
                    .replace("<", "&lt;").replace(">", "&gt;"))
        lines = ["flowchart TD"]
        for node in self.nodes:
            text = label(node["label"])
            kind = node["kind"]
            shape = (f'{{"{text}"}}' if kind == "decision" else
                     f'[["{text}"]]' if kind == "call" else
                     f'(["{text}"])' if kind in ("start", "result") else f'["{text}"]')
            lines.append(f'    {node["id"]}{shape}')
            lines.append(f'    class {node["id"]} node_{kind};')
        for source, target, edge_label in self.edges:
            lines.append(f'    {source} -->' + (f'|"{edge_label}"|' if edge_label else '') + f' {target}')
        lines += ["    classDef node_operation fill:#ffffff,stroke:#222,color:#111;",
                  "    classDef node_decision fill:#ffffff,stroke:#222,color:#111;",
                  "    classDef node_call fill:#eaf3fa,stroke:#222,color:#111;",
                  "    classDef node_start fill:#eeeeee,stroke:#222,color:#111;",
                  "    classDef node_result fill:#eeeeee,stroke:#222,color:#111;"]
        return "\n".join(lines)


def read_math_flows(root):
    source = root / "src" / "math_primitives.c"
    text = source.read_text(encoding="utf-8")
    text = re.sub(r'^\s*#include[^\n]*$', '', text, flags=re.M)
    prefix = "typedef unsigned char uint8_t;\ntypedef unsigned short uint16_t;\ntypedef unsigned long uint32_t;\ntypedef long int32_t;\n"
    tree = c_parser.CParser().parse(prefix + text, filename="src/math_primitives.c")
    flows = []
    for node in tree.ext:
        if isinstance(node, c_ast.FuncDef):
            flows.append(CFlow(node, "src/math_primitives.c", prefix.count("\n")).build())
    return flows


def render_math_pages(root, site, header, languages=("ru", "en")):
    """Генерирует PNG+image-map и SVG для реальных C-функций OpenJ7."""
    from playwright.sync_api import sync_playwright

    flows = read_math_flows(root)
    known = {flow.function.decl.name for flow in flows}
    callers = defaultdict(set)
    for flow in flows:
        for node in flow.nodes:
            if node["call"] in known:
                callers[node["call"]].add(flow.function.decl.name)
    diagrams = site / "diagrams"
    bundle = root / "docs/chm/assets/mermaid.min.js"
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        browser_page = browser.new_page(device_scale_factor=1, viewport={"width": 1600, "height": 1200})
        browser_page.set_content('<html><head><style>body{margin:0;background:white} svg{max-width:none!important;height:auto!important}</style></head><body><div id="host"></div></body></html>')
        browser_page.add_script_tag(path=str(bundle))
        browser_page.evaluate("mermaid.initialize({startOnLoad:false,securityLevel:'strict',theme:'base',flowchart:{htmlLabels:false,useMaxWidth:false},themeVariables:{fontFamily:'Arial',fontSize:'14px',lineColor:'#222',edgeLabelBackground:'#fff'}})")
        for flow in flows:
            name = flow.function.decl.name
            diagram_id = "diagram_" + name
            browser_page.evaluate("""async ({id, source}) => { const result=await mermaid.render(id, source); document.querySelector('#host').innerHTML=result.svg; }""",
                                  {"id": diagram_id, "source": flow.mermaid()})
            browser_page.locator("#host svg").evaluate(ORTHOGONALIZE, False)
            browser_page.evaluate("document.fonts.ready")
            geometry = browser_page.evaluate("""() => { const svg=document.querySelector('#host svg'); const r=svg.getBoundingClientRect(); return {width:r.width,height:r.height,nodes:Array.from(svg.querySelectorAll('g.node')).map(n=>{const b=n.getBoundingClientRect(); const match=n.id.match(/flowchart-(N[0-9]+)-/); return {id:n.getAttribute('data-id') || (match && match[1]) || n.id,left:b.left-r.left,top:b.top-r.top,right:b.right-r.left,bottom:b.bottom-r.top}})} }""")
            if not geometry["nodes"]:
                raise RuntimeError(f"{name}: Mermaid не вернул интерактивные узлы")
            browser_page.locator("#host svg").screenshot(path=str(diagrams / f"c-{name}.png"))
            by_id = {node["id"]: node for node in flow.nodes}
            areas = []
            for box in geometry["nodes"]:
                node = by_id.get(box["id"])
                if node is None:
                    raise RuntimeError(f'{name}: неизвестный узел {box["id"]}')
                call = node["call"]
                href = f"c-{call}.html" if call in known else f'#node-{node["id"]}'
                coords = ','.join(str(round(box[key])) for key in ("left", "top", "right", "bottom"))
                areas.append(f'<area shape="rect" coords="{coords}" href="{esc(href)}" alt="{esc(node["label"])}" title="{esc(node["label"])}">')
            if len(areas) != len(flow.nodes):
                raise RuntimeError(f"{name}: интерактивных областей {len(areas)}/{len(flow.nodes)}")
            svg_links = {node["id"]: (f'../ru/c-{node["call"]}.html' if node["call"] in known
                                      else f'../ru/c-{name}.html#node-{node["id"]}') for node in flow.nodes}
            svg = browser_page.locator("#host svg").evaluate("""(svg, links) => {
                svg.setAttributeNS('http://www.w3.org/2000/xmlns/','xmlns:xlink','http://www.w3.org/1999/xlink');
                for (const node of svg.querySelectorAll('g.node')) {
                    const match=node.id.match(/flowchart-(N[0-9]+)-/); const id=node.getAttribute('data-id') || (match && match[1]);
                    if (!id || !links[id]) continue;
                    const a=document.createElementNS('http://www.w3.org/2000/svg','a');
                    a.setAttribute('href',links[id]); a.setAttributeNS('http://www.w3.org/1999/xlink','xlink:href',links[id]);
                    node.parentNode.insertBefore(a,node); a.appendChild(node);
                }
                return new XMLSerializer().serializeToString(svg);
            }""", svg_links)
            (diagrams / f"c-{name}.svg").write_text(svg, encoding="utf-8")
            for lang in languages:
                folder = site / lang
                title = f"OpenJ7 C: {name}"
                page = header(title) + f'<h1>{esc(title)}</h1><p><a href="openj7-c-functions.html">Все исследуемые C-функции</a></p>'
                if callers[name]:
                    page += '<p>Вызывающие функции: ' + ' · '.join(f'<a href="c-{esc(caller)}.html">{esc(caller)}</a>' for caller in sorted(callers[name])) + '</p>'
                page += '<p>Схема получена из AST исходного C. Каждый блок ведёт к операции или вызываемой функции; порядок зависит от явно показанных ветвей.</p>'
                page += f'<h2>Блок-схема</h2><img class="diagram" src="../diagrams/c-{esc(name)}.png" usemap="#flowmap" alt="{esc(name)}"><map name="flowmap">' + ''.join(areas) + '</map>'
                page += '<h2>Операции и исходный код</h2><table><tr><th>Узел</th><th>Операция</th><th>Исходник</th></tr>'
                for node in flow.nodes:
                    where = f'{flow.source_name}:{node["line"]}' if node["line"] else flow.source_name
                    page += f'<tr id="node-{node["id"]}"><td>{esc(node["id"])}</td><td>{esc(node["label"])}</td><td>{esc(where)}</td></tr>'
                page += '</table><h2>Функция на C</h2><pre>' + esc(flow.gen.visit(flow.function)) + '</pre></body></html>'
                write_cp1251(folder / f"c-{name}.html", page)
        browser.close()
    for lang in languages:
        index = header("Функции OpenJ7 на C") + '<h1>Функции OpenJ7 на C</h1><p>Схемы построены по исходникам и показывают отдельные операции.</p><ul>'
        index += ''.join(f'<li><a href="c-{esc(f.function.decl.name)}.html">{esc(f.function.decl.name)}</a></li>' for f in flows)
        write_cp1251(site / lang / "openj7-c-functions.html", index + '</ul></body></html>')
    return flows


def render_functional_maps(root, site, reference_pages, names):
    """Статические схемы с интерактивными областями для MSHTML/HTML Help."""
    from playwright.sync_api import sync_playwright

    function_targets = {}
    permitted_names = ("RESET_0", "GET_2D_INTERPOLATION", "READ_DIAG_DA10", "DIAG_DEVICE", "SET_OUT_PIN_STATE", "OUT_PIN_PROCESS")
    for entry in names.values():
        for symbol in permitted_names:
            if entry.get("name") == symbol and entry.get("id") in reference_pages:
                function_targets[symbol] = reference_pages[entry["id"]]
    fragments = {}
    diagrams = site / "diagrams"
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page(device_scale_factor=1, viewport={"width": 1600, "height": 1200})
        page.set_content('<html><head><style>body{margin:0;background:white} svg{max-width:none!important;height:auto!important}</style></head><body><div id="host"></div></body></html>')
        page.add_script_tag(path=str(root / "docs/chm/assets/mermaid.min.js"))
        page.evaluate("mermaid.initialize({startOnLoad:false,securityLevel:'strict',theme:'base',flowchart:{htmlLabels:false,useMaxWidth:false},themeVariables:{fontFamily:'Arial',fontSize:'14px',lineColor:'#222',edgeLabelBackground:'#fff'}})")
        for slug in ("cutoff-j7esa", "cutoff-scope", "cutoff-cylinder", "upstream-heater", "calc-alf-logical", "signed-byte-boundary", "startup-variant"):
            source_path = root / "docs/chm/functional" / f"{slug}.mmd"
            if not source_path.is_file():
                continue
            source = source_path.read_text(encoding="utf-8")
            source = re.sub(r'^\s*classDef\s+.*$', '', source, flags=re.M)
            source += "\nclassDef decision fill:#ffffff,stroke:#222,color:#111;\nclassDef action fill:#ffffff,stroke:#222,color:#111;\nclassDef input fill:#eeeeee,stroke:#222,color:#111;\nclassDef logic fill:#ffffff,stroke:#222,color:#111;\nclassDef flag fill:#ffffff,stroke:#222,color:#111;\n"
            page.evaluate("""async ({id,source}) => { const result=await mermaid.render(id,source); document.querySelector('#host').innerHTML=result.svg; }""", {"id": "manual_" + slug.replace("-", "_"), "source": source})
            page.locator('#host svg').evaluate(ORTHOGONALIZE, bool(re.search(r'flowchart\s+LR', source)))
            page.evaluate("document.fonts.ready")
            geometry = page.evaluate("""() => {const svg=document.querySelector('#host svg'),r=svg.getBoundingClientRect();return Array.from(svg.querySelectorAll('g.node')).map(n=>{const b=n.getBoundingClientRect(),m=n.id.match(/flowchart-(.+)-[0-9]+$/);return {id:n.getAttribute('data-id')||(m&&m[1])||n.id,label:n.textContent.trim(),left:b.left-r.left,top:b.top-r.top,right:b.right-r.left,bottom:b.bottom-r.top}})}""")
            if not geometry:
                raise RuntimeError(f"{slug}: Mermaid не вернул узлы")
            page.locator("#host svg").screenshot(path=str(diagrams / f"interactive-{slug}.png"))
            areas, rows, svg_links = [], [], {}
            for node in geometry:
                candidates = [symbol for symbol in function_targets if re.search(r'(?<![A-Za-z0-9_])' + re.escape(symbol) + r'(?![A-Za-z0-9_])', node["label"])]
                href = function_targets[candidates[0]] if len(candidates) == 1 else f'#manual-node-{node["id"]}'
                coords = ','.join(str(round(node[key])) for key in ("left", "top", "right", "bottom"))
                areas.append(f'<area shape="rect" coords="{coords}" href="{esc(href)}" alt="{esc(node["label"])}" title="{esc(node["label"])}">')
                rows.append(f'<tr id="manual-node-{esc(node["id"])}"><td>{esc(node["id"])}</td><td>{esc(node["label"])}</td><td><a href="#contract">Контракт</a></td></tr>')
                svg_links[node["id"]] = '../ru/' + (href if not href.startswith('#') else slug + '.html' + href)
            svg = page.locator('#host svg').evaluate("""(svg,links)=>{svg.setAttributeNS('http://www.w3.org/2000/xmlns/','xmlns:xlink','http://www.w3.org/1999/xlink');for(const node of svg.querySelectorAll('g.node')){const m=node.id.match(/flowchart-(.+)-[0-9]+$/),id=node.getAttribute('data-id')||(m&&m[1]);if(!id||!links[id])continue;const a=document.createElementNS('http://www.w3.org/2000/svg','a');a.setAttribute('href',links[id]);a.setAttributeNS('http://www.w3.org/1999/xlink','xlink:href',links[id]);node.parentNode.insertBefore(a,node);a.appendChild(node)}return new XMLSerializer().serializeToString(svg)}""", svg_links)
            (diagrams / f"interactive-{slug}.svg").write_text(svg, encoding="utf-8")
            fragments[slug] = (f'<img class="diagram" src="../diagrams/interactive-{esc(slug)}.png" usemap="#manual-map" alt="{esc(slug)}">'
                               '<map name="manual-map">' + ''.join(areas) + '</map>'
                               '<h2>Элементы схемы</h2><table><tr><th>ID</th><th>Операция или условие</th><th>Описание</th></tr>' + ''.join(rows) + '</table>')
        browser.close()
    return fragments
