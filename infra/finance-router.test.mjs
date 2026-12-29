import assert from 'node:assert/strict';
import router,{publicPath} from './finance-router.mjs';
for (const [input,expected] of [['/','/'],['/index.html','/'],['/flows','/flows/'],['/flows/index.html','/flows/'],['/methodology/','/methodology/'],['/assets/site.css','/assets/site.css']])assert.equal(publicPath(input),expected);
for (const path of ['/../','/%2e%2e/','/assets/.git/config','/README.md','/docs/','/flows/secret.json','/assets/unknown.js','/data/synthetic_flows.csv','/private','/assets%2fsite.css'])assert.equal(publicPath(path),null);
const url='https://finance.light-year.space';
let calls=[];
const nativeFetch=globalThis.fetch;
globalThis.fetch=async (input,init)=>{calls.push({input,init});return new Response('Market Atlas',{status:200,headers:{'content-type':'text/html','set-cookie':'no=private'}})};
try{
 let r=await router.fetch(new Request('https://www.light-year.space/'));assert.equal(r.status,404);
 r=await router.fetch(new Request(url+'/data/synthetic_flows.csv'));assert.equal(r.status,404);
 r=await router.fetch(new Request(url+'/',{method:'POST'}));assert.equal(r.status,405);
 r=await router.fetch(new Request(url+'/flows?demo=1'));assert.equal(r.status,308);assert.equal(r.headers.get('location'),url+'/flows/?demo=1');assert.equal(calls.length,0);
 r=await router.fetch(new Request(url+'/flows/?secret=demo',{headers:{Cookie:'secret=private',Authorization:'Bearer private',Accept:'text/html'}}));
 assert.equal(r.status,200);assert.equal(r.headers.get('x-light-year-subdomain'),'finance');assert.equal(r.headers.get('set-cookie'),null);assert.equal(calls[0].input,'https://ernst-chairy.github.io/market-atlas/flows/');assert.equal(calls[0].init.headers.get('authorization'),null);assert.equal(calls[0].init.headers.get('cookie'),null);
 assert.equal(await r.text(),'Market Atlas');
 globalThis.fetch=async()=>Response.redirect('https://example.com/');r=await router.fetch(new Request(url+'/'));assert.equal(r.status,502);
}finally{globalThis.fetch=nativeFetch}
console.log('Finance fixed-origin routes, redirect, rejection, and credential isolation passed.');
