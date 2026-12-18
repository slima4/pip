"""Pack the Three.js inspection scene as a local, self-contained HTML file."""
from pathlib import Path
import base64, os, subprocess
tools=Path(__file__).resolve().parent
pkg=tools.parent
repo=pkg.parent
modules=repo/'game/node_modules'
esbuild=modules/'.bin/esbuild'
if not esbuild.exists():
    modules=repo/'tmp/pip/node_modules'
    esbuild=modules.parent/'bin/esbuild'
bundle=subprocess.check_output([esbuild,tools/'view.js','--bundle','--minify','--legal-comments=none'],env={**os.environ,'NODE_PATH':str(modules)})
html=(tools/'view.html').read_text()
for tag,file in [('STALL',pkg/'Memory-Stall.glb'),('DEALER',repo/'merchant/Merchant.glb'),('PIP',repo/'pip/Pip.glb')]:
    html=html.replace(tag+'_B64',base64.b64encode(file.read_bytes()).decode())
html=html.replace('VIEWER_JS',bundle.decode().replace('</script','<\\/script'))
(pkg/'Memory-Stall.html').write_text(html+'\n<!-- Three.js and loaders\n'+(modules/'three/LICENSE').read_text()+'-->\n')
