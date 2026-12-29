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
assert.equal(originPath('learn','/non-life'),'/learn/non-life/');
assert.equal(originPath('learn','/non-life/'),'/learn/non-life/');
assert.equal(originPath('learn','/non-life/course.css'),'/learn/non-life/course.css');
assert.equal(originPath('learn','/non-life/course.js'),'/learn/non-life/course.js');
assert.equal(originPath('learn','/learn/non-life/course.js'),'/learn/non-life/course.js');
assert.equal(originPath('learn','/learn/non-life/'),'/learn/non-life/');
assert.equal(originPath('learn','/portal.css'),'/learn/portal.css');
assert.equal(originPath('learn','/portal.js'),'/learn/portal.js');
assert.equal(originPath('learn','/learn/portal.js'),'/learn/portal.js');
for (const path of ['/english/private.html','/learn/english/secret.json','/unknown.js','/learn/non-life/secret.json','/non-life/private.html','/non-life/%2e%2e/','/blog/','/learn/private/'])
  assert.equal(originPath('learn',path),null,path);
for (const key of ['journal','projects','explore','universe','epoch']) {
  assert.equal(originPath(key,'/non-life/'),null);
  assert.equal(originPath(key,'/learn/non-life/'),null);
}
assert.equal(visitorUrl('/learn/non-life/#modules','https://www.light-year.space/learn/'),'https://learn.light-year.space/non-life/#modules');
assert.equal(visitorUrl('/learn/non-life?unit=3#modules','https://www.light-year.space/learn/'),'https://learn.light-year.space/non-life/?unit=3#modules');
assert.equal(visitorUrl('/learn/non-life/index.html','https://www.light-year.space/'),'https://learn.light-year.space/non-life/');
assert.equal(visitorUrl('/learn/non-life/course.js','https://www.light-year.space/'),'https://learn.light-year.space/non-life/course.js');
assert.equal(originPath('universe','/atlas.css'),'/universe/atlas.css');
assert.equal(originPath('epoch','/atlas.js'),'/epoch/atlas.js');
assert.equal(originPath('universe','/../.github/workflows/pages.yml'),null);
assert.equal(originPath('unknown','/'),null);
assert.equal(visitorUrl('/blog/?topic=History#main','https://www.light-year.space/projects/'),'https://journal.light-year.space/?topic=History#main');
assert.equal(visitorUrl('/#about','https://www.light-year.space/blog/'),'https://www.light-year.space/#about');
assert.equal(visitorUrl('#main','https://www.light-year.space/blog/'),null);
assert.equal(visitorUrl('https://github.com/Ernst-Chairy','https://www.light-year.space/blog/'),null);
for (const path of ['/japanese/','/japanese/course.css','/japanese/course.js','/japanese/index.html']) {
  assert.equal(originPath('learn',path),'/learn'+path);
  assert.equal(originPath('learn','/learn'+path),'/learn'+path);
}
assert.equal(originPath('learn','/japanese'),'/learn/japanese/');
assert.equal(originPath('learn','/learn/japanese'),'/learn/japanese/');
assert.equal(visitorUrl('/learn/japanese/index.html','https://www.light-year.space/'),'https://learn.light-year.space/japanese/');
assert.equal(visitorUrl('/learn/japanese/#practice','https://www.light-year.space/'),'https://learn.light-year.space/japanese/#practice');
assert.equal(originPath('learn','/japanese/private.json'),null);
assert.equal(originPath('learn','/japanese/%2e%2e/'),null);
for (const key of ['journal','projects','explore','universe','epoch']) assert.equal(originPath(key,'/japanese/'),null);
console.log('All subdomain routing, path restrictions and cross-collection link tests passed.');

for (const path of ['/english/','/english/course.css','/english/course.js','/english/index.html']) {
  assert.equal(originPath('learn',path),'/learn'+path);
  assert.equal(originPath('learn','/learn'+path),'/learn'+path);
}
assert.equal(originPath('learn','/english'),'/learn/english/');
assert.equal(originPath('learn','/learn/english'),'/learn/english/');
assert.equal(visitorUrl('/learn/english/index.html','https://www.light-year.space/'),'https://learn.light-year.space/english/');
assert.equal(visitorUrl('/learn/english/#practice','https://www.light-year.space/'),'https://learn.light-year.space/english/#practice');
assert.equal(originPath('learn','/english/%2e%2e/'),null);
for (const key of ['journal','projects','explore','universe','epoch']) assert.equal(originPath(key,'/english/'),null);
