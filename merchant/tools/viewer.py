"""Bundle the offline model viewer with Three.js from the game build."""
from pathlib import Path
import base64, os, subprocess, sys
pkg=Path(__file__).resolve().parents[1]
modules=pkg.parent/'game/node_modules'
esbuild=modules/'.bin/esbuild'
if not esbuild.exists():
    modules=pkg.parent/'tmp/pip/node_modules'
    esbuild=modules.parent/'bin/esbuild'
tools=pkg/'tools'
source=(tools/'view.js').read_text()
dst=pkg/'Merchant.html'
if '--test' in sys.argv:
    dst=pkg.parent/'tmp/merchant/Merchant.html'
    dst.parent.mkdir(exist_ok=True,parents=True)
    source=source.replace('/* TEST_HOOK */','window.testM={T,model,mixer,animations};')
raw=subprocess.check_output([esbuild,'--bundle','--minify','--legal-comments=none'],input=source.encode(),env={**os.environ,'NODE_PATH':str(modules)})
data=base64.b64encode((pkg/'Merchant.glb').read_bytes()).decode()
html=(tools/'view.html').read_text().replace('GLB_BYTES',data).replace('VIEWER_JS',raw.decode().replace('</script','<\\/script'))
dst.write_text(html+'\n<!-- Three.js and loaders\n'+(modules/'three/LICENSE').read_text()+'-->\n')
