"""Build self-contained HTML preview from the shared interface."""
from pathlib import Path
import re
import urllib.parse
root=Path(__file__).resolve().parents[1]
front=root/'frontend'
app=(front/'src/app.js').read_text()
app=re.sub(r'^import .*;\s*$', '', app, flags=re.M)
old="let resp=await fetch(OPTIMIZE_URL,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});let data=await resp.json();if(!resp.ok)throw Error(data.error||'Optimization failed');"
new="await new Promise(requestAnimationFrame);let data=previewSolve(payload);"
assert old in app, 'Backend call changed; update preview builder'
app=app.replace(old,new).replace('SEATING WORKSPACE','OFFLINE PREVIEW').replace('Saved locally','Local preview').replace("const save=()=>localStorage.setItem('shaadisync-v1',JSON.stringify(state));","const save=()=>{try{localStorage.setItem('shaadisync-preview-v1',JSON.stringify(state))}catch{}};").replace("getItem('shaadisync-v1')","getItem('shaadisync-preview-v1')").replace("'shaadisync-v1'","'shaadisync-preview-v1'").replace('crypto.randomUUID()','makeId()').replace('href="sample-guests.csv"','href="data:text/csv;charset=utf-8,'+urllib.parse.quote((front/'sample-guests.csv').read_text())+'"')
demo=(front/'src/demo.js').read_text().replace('export function','function')
solver=(front/'src/preview-solver.js').read_text().replace('export function','function')
css=(front/'style.css').read_text()
js="const makeId=()=>globalThis.crypto?.randomUUID?.()||Date.now().toString(36)+'-'+Math.random().toString(36).slice(2);\n"+demo+'\n'+solver+'\n'+app
html='<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>ShaadiSync | Offline Preview</title><style>'+css+'</style></head><body><div id="app"></div><script>'+js.replace('</script','<\\/script')+'</script></body></html>'
(root/'ShaadiSync-preview.html').write_text(html)
print('Built ShaadiSync-preview.html')
