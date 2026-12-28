import assert from 'node:assert/strict';
import {destinations,originPath,visitorUrl} from './subdomain-router.mjs';
for (const [key, path] of Object.entries(destinations)) {
  assert.equal(originPath(key,'/'),path);
  assert.equal(visitorUrl(path,'https://www.light-year.space/'),'https://'+key+'.light-year.space/');
  assert.equal(originPath(key,'/home/star.svg'),'/home/star.svg');
}
assert.equal(originPath('journal','/2024/06/27/the-tools-before-code/'),'/2024/06/27/the-tools-before-code/');
assert.equal(originPath('journal','/blog/posts.json'),null);
for (const key of ['explore','projects']) {
  assert.equal(originPath(key,'/blog/blog.css'),'/blog/blog.css');
  assert.equal(originPath(key,'/blog/blog.js'),'/blog/blog.js');
  assert.equal(originPath(key,'/blog/posts.json'),null);
  assert.equal(originPath(key,'/blog/content/private.html'),null);
  assert.equal(originPath(key,'/blog/'),null);
}
assert.equal(originPath('journal','/blog/content/private.html'),null);
assert.equal(originPath('learn','/2025/03/12/First-Day/'),null);
assert.equal(originPath('universe','/atlas.css'),'/universe/atlas.css');
assert.equal(originPath('epoch','/atlas.js'),'/epoch/atlas.js');
assert.equal(originPath('universe','/../.github/workflows/pages.yml'),null);
assert.equal(originPath('unknown','/'),null);
assert.equal(visitorUrl('/blog/?topic=History#main','https://www.light-year.space/projects/'),'https://journal.light-year.space/?topic=History#main');
assert.equal(visitorUrl('/#about','https://www.light-year.space/blog/'),'https://www.light-year.space/#about');
assert.equal(visitorUrl('#main','https://www.light-year.space/blog/'),null);
assert.equal(visitorUrl('https://github.com/Ernst-Chairy','https://www.light-year.space/blog/'),null);
console.log('All subdomain routing, path restrictions and cross-collection link tests passed.');
