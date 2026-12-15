"""Create a noindex visual QA harness in the separate GitHub Pages preview."""
from pathlib import Path
target=Path('_site/__qa/layout.html')
target.parent.mkdir(parents=True,exist_ok=True)
target.write_text('''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><title>RT bilingual layout review</title>
<style>body{margin:16px;font:16px Arial;background:#ddd;color:#111}header{position:sticky;top:0;padding:12px;background:white;z-index:2}select{font:inherit;padding:8px}main{display:flex;gap:20px;align-items:start}iframe{width:390px;height:940px;border:1px solid #888;background:white}section{flex:none}h2{font-size:18px}</style>
<header><label>Viewport <select id="width"><option>320</option><option selected>390</option><option>768</option><option>1024</option><option>1440</option></select></label> <label>Page <select id="page"><option value="">Home</option><option value="products/">Catalogue</option><option value="contact/">Contact</option></select></label></header>
<main><section><h2>Arabic · RTL</h2><iframe id="ar" title="Arabic preview" src="/Rt/"></iframe></section><section><h2>English · LTR</h2><iframe id="en" title="English preview" src="/Rt/en/"></iframe></section></main>
<script>document.querySelector('#width').onchange=e=>document.querySelectorAll('iframe').forEach(f=>f.style.width=e.target.value+'px');document.querySelector('#page').onchange=e=>{document.querySelector('#ar').src='/Rt/'+e.target.value;document.querySelector('#en').src='/Rt/en/'+e.target.value};</script></html>''')
