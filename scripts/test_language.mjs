import assert from 'node:assert/strict';
import vm from 'node:vm';
import fs from 'node:fs';
const source=fs.readFileSync(new URL('../home/language.js',import.meta.url),'utf8');
function env(locale, initial={}, cookie='', publicHost=true, blocked=false){
 const values={...initial};
 const document={cookie};
 const location={hostname:publicHost?'learn.light-year.space':'unrelated.example',protocol:'https:'};
 const localStorage={getItem(k){if(blocked)throw Error('blocked');return values[k]},setItem(k,v){if(blocked)throw Error('blocked');values[k]=v}};
 const box={document,location,localStorage,navigator:{languages:locale?[locale]:[],language:locale}};
 vm.runInNewContext(source,box);
 return {api:box.LightYearLanguage,document,values};
}
for(const tag of ['zh-CN','zh-Hant-TW','ZH','zh-HK']) assert.equal(env(tag).api.read(),'zh-CN');
for(const tag of ['en-US','ja-JP','fr-FR','',undefined]) assert.equal(env(tag).api.read(),'en');
assert.equal(env('en-US',{'light-year.language':'zh-CN'}).api.read(),'zh-CN');
assert.equal(env('zh-CN',{'light-year.language':'zh-CN'},'ly_language=en').api.read(),'en');
assert.equal(env('en-US',{},'ly_language=invalid').api.read(),'en');
assert.equal(env('zh-CN',{},'ly_language=en',false).api.read(),'zh-CN');
assert.equal(env('ja-JP',{},'',true,true).api.read(),'en');
const a=env('zh-CN');a.api.read();assert.equal(a.document.cookie,'');assert.deepEqual(a.values,{});
a.api.remember('en');assert.equal(a.values['light-year.language'],'en');assert.match(a.document.cookie,/Domain=light-year\.space; Path=\/; Max-Age=31536000; SameSite=Lax; Secure/);
a.api.remember('javascript:alert(1)');assert.equal(a.values['light-year.language'],'en');
const b=env('en-US',{},'',false);b.api.remember('zh-CN');assert.equal(b.document.cookie,'');assert.equal(b.api.read(),'zh-CN');
console.log('Device defaults, legacy choices, cross-host cookie priority, invalid and unavailable storage passed.');
