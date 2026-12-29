import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
const html=fs.readFileSync(new URL('./index.html',import.meta.url),'utf8');
const script=fs.readFileSync(new URL('./atlas.js',import.meta.url),'utf8');
class Element {
  constructor(dataset={},text='',tagName='DIV') {
    this.dataset=dataset;this.textContent=text;this.tagName=tagName;this.hidden=false;this.open=false;this.value='all';this.listeners={};this.attrs={};this.classList={toggle:(key,val)=>{this.attrs[key]=val}};
  }
  addEventListener(k,fn){this.listeners[k]=fn}
  setAttribute(k,v){this.attrs[k]=v}
  trigger(k){this.listeners[k]()}
  querySelectorAll(q){return q==='.entry'?this.children||[]:q==='[data-en]'?this.trans||[]:[]}
  scrollIntoView(){this.scrolled=true}
}
const entries=[...html.matchAll(/<article class="entry" id="(.*?)" data-era="(.*?)" data-theme="(.*?)" data-regions="(.*?)">([\s\S]*?)<\/article>/g)].map(m=>new Element({id:m[1],era:m[2],theme:m[3],regions:m[4]},m[5]));
const sections=Array.from({length:6},(_,i)=>{const e=new Element();e.children=entries.filter(x=>Number(x.dataset.era)===i);return e});
const buttons=['all','0','1','2','3','4','5'].map(era=>new Element({era}));
const dossiers=[...html.matchAll(/<details class="dossier" id="(d\d+)"/g)].map(m=>new Element({id:m[1]},'', 'DETAILS'));
const trans=[new Element({en:'All'},'全部')];
const controls={};for(const id of ['search','region','theme','result','empty','language','reset'])controls['#'+id]=new Element();controls['#search'].value='';
const document={querySelector:q=>controls[q],querySelectorAll:q=>({'.entry':entries,'.era':sections,'.era-btn':buttons,'[data-en]':trans})[q],documentElement:{lang:'zh-CN'},getElementById:id=>[...entries,...dossiers].find(e=>e.dataset.id===id)};
const location={hash:''},listeners={},storage={};const localStorage={getItem:k=>storage[k],setItem:(k,v)=>storage[k]=v};const window={addEventListener:(k,f)=>listeners[k]=f};
vm.runInNewContext(script,{document,location,localStorage,window});
const visible=()=>entries.filter(e=>!e.hidden).length;
assert.equal(visible(),entries.length);
buttons[1].trigger('click');
assert.equal(visible(),entries.filter(e=>e.dataset.era==='0').length);
controls['#region'].value='britain';controls['#region'].trigger('change');assert.equal(visible(),1);
controls['#theme'].value='economy';controls['#theme'].trigger('change');assert.equal(visible(),0);assert.equal(controls['#empty'].hidden,false);
controls['#reset'].trigger('click');assert.equal(visible(),entries.length);
controls['#search'].value='Meiji';controls['#search'].trigger('input');assert(visible()>0&&visible()<entries.length);
controls['#language'].trigger('click');assert.equal(document.documentElement.lang,'en');assert.equal(trans[0].textContent,'All');assert.equal(storage['light-year.language'],'en');
location.hash='#d03';listeners.hashchange();assert(dossiers.find(x=>x.dataset.id==='d03').open);
location.hash='#d07';listeners.hashchange();assert(dossiers.find(x=>x.dataset.id==='d07').open);
controls['#search'].value='People’s Budget';controls['#search'].trigger('input');assert.equal(visible(),1);
location.hash='#e59';listeners.hashchange();assert.equal(visible(),entries.length);assert(entries.find(x=>x.dataset.id==='e59').scrolled);
location.hash='#e47';listeners.hashchange();assert.equal(visible(),entries.length);assert(entries.find(x=>x.dataset.id==='e47').scrolled);
console.log('Filter intersection, search, locale persistence, dossier disclosure, and related timeline navigation passed.');
