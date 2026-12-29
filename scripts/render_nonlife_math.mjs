// Build-time typesetting only. Run with KATEX_MODULE pointing to katex@0.19.4.
// Source is the application/x-tex annotation in each mathematical expression.
// The output is static visual HTML plus accessible MathML; no browser script.
import fs from 'node:fs';
import path from 'node:path';
import {createRequire} from 'node:module';
const require=createRequire(import.meta.url);
const katex=require(process.env.KATEX_MODULE||'katex');
if(katex.version!=='0.19.4') throw Error('Use pinned KaTeX 0.19.4');
const root=path.resolve('learn/non-life');
function walk(p){return fs.readdirSync(p,{withFileTypes:true}).flatMap(e=>e.isDirectory()?walk(path.join(p,e.name)):[path.join(p,e.name)]);}
function decode(s){return s.replace(/&(#x[\da-f]+|#\d+|amp|lt|gt|quot|apos);/gi,(_,a)=>a[0]==='#'?String.fromCodePoint(a[1]==='x'?parseInt(a.slice(2),16):parseInt(a.slice(1),10)):({amp:'&',lt:'<',gt:'>',quot:'"',apos:"'"})[a]);}
let count=0;
const changed=[];
for(const file of walk(root).filter(f=>f.endsWith('/index.html'))){
 const source=fs.readFileSync(file,'utf8');
 // Generated KaTeX blocks already include MathML and must not be nested.
 if(source.includes('class="katex"')) continue;
 const output=source.replace(/<math\b[^>]*>[\s\S]*?<\/math>/g,raw=>{
  const annotation=raw.match(/<annotation encoding="application\/x-tex">([\s\S]*?)<\/annotation>/);
  if(!annotation) throw Error('Missing TeX source in '+file);
  const tex=decode(annotation[1]);
  try{
   const result=katex.renderToString(tex,{displayMode:/display="block"/.test(raw),output:'htmlAndMathml',throwOnError:true,strict:'warn',trust:false});
   count++;return result;
  }catch(e){throw Error(file+' '+tex+' '+e.message);}
 });
 if(output!==source) changed.push([file,output]);
}
for(const [file,output] of changed)fs.writeFileSync(file,output);
console.log('Typeset '+count+' formulas across '+changed.length+' pages.');
