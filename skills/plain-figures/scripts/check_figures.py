"""Find cut, overlapping, crossed or too wide labels in the figures of built HTML pages, with a real browser.

Usage: python3 check_figures.py PAGE ... [--shots DIR]     (needs: pip install playwright; playwright install chromium)
Checks every page at 1200 and 390 px. --shots writes three pictures of each page (light, dark, phone): look at them.
A PAGE is an HTML file or an http:// address (needed for pages that load plainfig.js). A page without figures is an error.
Set CHROMIUM to use an installed browser. Exit code 0: nothing found. 1: something found.
"""
import argparse
import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

JS = """()=>{document.querySelectorAll('details').forEach(d=>d.open=true);const o=[];if(document.documentElement.scrollWidth>innerWidth+1)o.push('PAGE WIDE '+document.documentElement.scrollWidth);
document.querySelectorAll('figure.diagram svg').forEach(s=>{const v=s.viewBox.baseVal,id=(s.querySelector('title')||{}).id;const T=[...s.querySelectorAll('text')].filter(t=>!t.hasAttribute('transform')).map(t=>[t.textContent,t.getBBox()]).filter(t=>t[1].width);
const R=[...s.querySelectorAll('rect:not(.blank)')].map(r=>r.getBBox());
for(const[t,b]of T){if(b.x<v.x-1||b.y<v.y-1||b.x+b.width>v.x+v.width+1||b.y+b.height>v.y+v.height+1)o.push(id+' TEXT CUT '+t);
const cx=b.x+b.width/2,cy=b.y+b.height/2;const h=R.filter(r=>r.x<cx&&cx<r.x+r.width&&r.y<cy&&cy<r.y+r.height).sort((a,c)=>a.width*a.height-c.width*c.height)[0];if(h&&h.width>30&&(b.x<h.x+1||b.x+b.width>h.x+h.width-1))o.push(id+' TEXT WIDER THAN BOX '+t)}
for(let i=0;i<T.length;i++)for(let j=i+1;j<T.length;j++){const a=T[i][1],b=T[j][1];if(a.x+1<b.x+b.width&&b.x+1<a.x+a.width&&a.y+4<b.y+b.height-4&&b.y+4<a.y+a.height-4)o.push(id+' TEXT OVERLAP '+T[i][0]+' / '+T[j][0])}
const L=[...s.querySelectorAll('path,line')].filter(l=>/wave|axis|guide|dimline/.test(l.getAttribute('class')));
const K=[...s.querySelectorAll('text')].filter(t=>!t.hasAttribute('transform')).map(t=>[t.textContent,t.getBBox(),t.classList.contains('lab')]).filter(t=>t[1].width);
const B=[...s.querySelectorAll('rect.blank')].map(r=>[r,r.getBBox()]);      // a blank box hides what was drawn before it
for(const l of L){const C=B.filter(r=>l.compareDocumentPosition(r[0])&4).map(r=>r[1]),thin=!l.classList.contains('wave'),hit=new Set(),len=l.getTotalLength();for(let d=0;d<=len;d+=2){const q=l.getPointAtLength(d);if(C.some(r=>q.x>=r.x&&q.x<=r.x+r.width&&q.y>=r.y&&q.y<=r.y+r.height))continue;for(const[t,b,lab]of K)if(!(lab&&thin)&&q.x>b.x+1&&q.x<b.x+b.width-1&&q.y>b.y+5&&q.y<b.y+b.height-5)hit.add(t)}
for(const t of hit)o.push(id+' LINE THROUGH TEXT '+t)}});
return [document.querySelectorAll('figure.diagram').length,o]}"""

args = argparse.ArgumentParser()
args.add_argument("pages", nargs="+")
args.add_argument("--shots", type=Path)
args = args.parse_args()
found = 0
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=os.environ.get("CHROMIUM"))
    for name in args.pages:
        web = name.startswith(("http://", "https://"))
        file = Path(name.split("?")[0].split("#")[0].rstrip("/") if web else name)
        address = name if web else file.resolve().as_uri()
        for width in (1200, 390):
            page = browser.new_page(viewport={"width": width, "height": 850})
            page.goto(address)
            count, problems = page.evaluate(JS)
            if not count:
                problems.append("NO FIGURES: only inline <figure class=\"diagram\"> is checked, not images")
            found += len(problems)
            print(f"{file.name} at {width} px: {count} figures", *problems, sep="\n  ")
            page.close()
        for look, scheme, width in (("light", "light", 900), ("dark", "dark", 900), ("phone", "light", 390)) if args.shots else ():
            args.shots.mkdir(parents=True, exist_ok=True)
            page = browser.new_page(viewport={"width": width, "height": 850}, color_scheme=scheme)
            page.goto(address)
            shot = args.shots / f"{file.stem}-{look}.png"
            page.screenshot(path=shot, full_page=True)
            print("picture:", shot)
            page.close()
    browser.close()
sys.exit(1 if found else 0)
