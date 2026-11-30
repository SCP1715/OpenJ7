#!/usr/bin/env python3
"""Проверяет Mermaid-источники в памяти, не выдавая аудит за визуальную проверку."""

import argparse
import json
from pathlib import Path

from playwright.sync_api import sync_playwright


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    sources = sorted((args.root / 'docs/chm/generated').glob('*.mmd'))
    results = []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.set_default_timeout(20000)
        page.set_content('<html><body><div id="host"></div></body></html>')
        page.add_script_tag(path=str(args.root / 'docs/chm/assets/mermaid.min.js'))
        page.evaluate("mermaid.initialize({startOnLoad:false,securityLevel:'strict',flowchart:{htmlLabels:false,useMaxWidth:false}})")
        for source in sources:
            try:
                result = page.evaluate('''async ({id,source}) => {
                    const rendered=await mermaid.render(id,source);
                    document.querySelector('#host').innerHTML=rendered.svg;
                    const svg=document.querySelector('#host svg');
                    const nodes=Array.from(svg.querySelectorAll('g.node')).map(n=>({id:n.id,r:n.getBoundingClientRect()}));
                    const overlaps=[];
                    for(let i=0;i<nodes.length;i++) for(let j=i+1;j<nodes.length;j++) {
                        const a=nodes[i].r,b=nodes[j].r;
                        if(Math.min(a.right,b.right)-Math.max(a.left,b.left)>1 &&
                           Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>1)
                            overlaps.push([nodes[i].id,nodes[j].id]);
                    }
                    const edges=Array.from(svg.querySelectorAll('path.flowchart-link'));
                    return {nodes:nodes.length,edges:edges.length,node_overlaps:overlaps,
                            curved_edges:edges.filter(p=>/[CQ]/i.test(p.getAttribute('d')||'')).length};
                }''', {'id': 'audit_' + source.stem.replace('-', '_'),
                        'source': source.read_text(encoding='utf-8')})
                results.append({'id': source.stem, **result})
            except Exception as exc:
                results.append({'id': source.stem, 'error': str(exc)})
            print(source.stem, flush=True)
        browser.close()
    args.output.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f'{len(results)} sources; errors={sum("error" in r for r in results)}; '
          f'node overlaps={sum(bool(r.get("node_overlaps")) for r in results)}; '
          f'curved edges={sum(bool(r.get("curved_edges")) for r in results)}')


if __name__ == '__main__':
    main()
