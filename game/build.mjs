import {readFileSync as read, writeFileSync} from "node:fs";
import {execFileSync} from "node:child_process";
import {fileURLToPath} from "node:url";
import {existsSync} from "node:fs";
process.chdir(fileURLToPath(new URL(".",import.meta.url)));
const local=existsSync('node_modules/.bin/esbuild');
const lib=local?'node_modules':'../tmp/pip/node_modules';
const bundle=execFileSync(local?'node_modules/.bin/esbuild':'../tmp/pip/bin/esbuild',
 ['src/game.js','--bundle','--minify','--legal-comments=none','--target=es2022'],{env:{...process.env,NODE_PATH:lib},maxBuffer:8000000}).toString();
const html=read('src/index.html','utf8')
  .replace('__HERO__',read('../pip/Pip.glb').toString('base64'))
  .replace('__MARKET__',read('../kit/glb/Market_Street.glb').toString('base64'))
  .replace('__JS__',()=>bundle.replaceAll('</script','<\\/script'));
writeFileSync('index.html',html+'\n<!-- Three.js and loaders\n'+read(lib+'/three/LICENSE','utf8')+'-->\n');
