"""Build only the public static assets in a new empty directory."""
import json, re, shutil, sys
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
OUT=Path(sys.argv[1]).resolve()
OUT.mkdir(parents=True,exist_ok=True)
if any(OUT.iterdir()):raise SystemExit('Use an empty output directory.')
cfg=json.loads((BASE/'.hf/space.json').read_text(encoding='utf8'))
for source,dest in cfg['files'].items():
 p=BASE/source
 if p.is_symlink() or BASE not in p.resolve().parents or not p.is_file():raise ValueError(source)
 q=OUT/dest
 if OUT not in q.resolve().parents:raise ValueError(dest)
 q.parent.mkdir(parents=True,exist_ok=True)
 shutil.copyfile(p,q)
page=OUT/'index.html'
html=page.read_text(encoding='utf8')
import hashlib
html=html.replace('</nav>', '<button id="localMetrics" style="font-size:12px;padding:4px 5px">统计</button></nav>',1).replace('</body>','<script src="counts.js"></script></body>')
html=html.replace('</head>', '<style>@media(max-width:600px){.top-in{flex-wrap:wrap;gap:3px}.brand strong{font-size:14px}.tnav{flex-wrap:wrap;gap:2px}.tnav button{padding:5px 6px}}</style></head>')
sw=OUT/'sw.js'
worker=sw.read_text(encoding='utf8').replace('const FILES = [','const FILES = ["./counts.js",',1)
digest=hashlib.sha256(html.encode())
for path in sorted(OUT.rglob('*')):
 if path.is_file() and path!=page:digest.update(path.read_bytes())
worker=re.sub(r"const V = '[^']+';", "const V = 'moti-hf-"+digest.hexdigest()[:14]+"';",worker)
sw.write_text(worker,encoding='utf8',newline='\n')

page.write_text(html,encoding='utf8',newline='\n')
if cfg['check'] not in html:raise ValueError('Missing application or consent UI')
for f in OUT.rglob('*'):
 if f.is_dir():continue
 if f.name.startswith('.') or f.suffix.lower() not in ['.css','.js','.html','.png','.md','.txt','.json','.webmanifest','.wasm','.zip'] and f.name!='LICENSE':
  raise ValueError(f.name)
 if f.suffix in ['.html','.js','.md','.txt','.css','.json']:
  data=f.read_text(encoding='utf8')
  if re.search(r'(?:gh[pousr]_[A-Za-z0-9]{30,}|hf_[A-Za-z0-9]{30,}|github_pat_[\w]{35,}|-----BEGIN [A-Z ]*PRIVATE KEY-----|[A-Za-z]:\\Users\\|[A-Za-z]:\\MovedFromC\\)',data):raise ValueError('Review '+f.name)
print('Static Space verified:',cfg['slug'],sum(f.is_file() for f in OUT.rglob('*')),'files')
