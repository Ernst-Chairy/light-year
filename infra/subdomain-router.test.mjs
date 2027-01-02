import assert from 'node:assert/strict';
import {readFileSync,readdirSync} from 'node:fs';
import {createHash} from 'node:crypto';
const hashedQuery=path=>'?v='+createHash('sha256').update(readFileSync(new URL('..'+path,import.meta.url))).digest('hex').slice(0,12);
import router,{destinations,originPath,visitorUrl} from './subdomain-router.mjs';
for (const [key, path] of Object.entries(destinations)) {
  assert.equal(originPath(key,'/'),path);
  assert.equal(visitorUrl(path,'https://www.light-year.space/'),'https://'+key+'.light-year.space/');
  assert.equal(originPath(key,'/home/star.svg'),'/home/star.svg');
}
// Shared poetic chrome is public by exact filename on every configured host.
for(const key of Object.keys(destinations)){
  for(const asset of ["/home/poetic-navigation.css","/home/poetic-navigation.js","/home/type/navigation-brush.woff","/home/type/navigation-tangerine.woff2","/home/type/navigation-brush-OFL.txt","/home/type/navigation-tangerine-OFL.txt","/home/type/navigation-font-NOTICE.txt"]) assert.equal(originPath(key,asset),asset);
  assert.equal(originPath(key,"/home/copyright.js"),"/home/copyright.js");
  assert.equal(originPath(key,"/home/%2e%2e/copyright.js"),null);
  assert.equal(originPath(key,"/home/type/%2e%2e/navigation-brush.woff"),null);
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

// Career routes are explicit, not a generic path proxy or a private tracker.
for (const path of ['/career/','/career/index.html','/career/career.css','/career/career.js'])
  assert.equal(originPath('career',path),path);
assert.equal(originPath('career','/career'),'/career/');
for (const asset of ['/home/design.css','/home/type/cormorant.woff']) assert.equal(originPath('career',asset),asset);
assert.equal(originPath('career','/home/type/private.woff'),null);
assert.equal(originPath('career','/career.css'),'/career/career.css');
assert.equal(originPath('career','/career.js'),'/career/career.js');
assert.equal(originPath('career','/index.html'),'/career/index.html');
for (const path of ['/career/private.json','/career/resumes/','/secret.js','/home/art/light-year.webp','/blog/posts.json','/lab/shared.js','/learn/','/.github/workflows/worker-deploy.yml','/career/%2e%2e/'])
  assert.equal(originPath('career',path),null,path);
assert.equal(visitorUrl('/career/#evidence','https://www.light-year.space/'),'https://career.light-year.space/#evidence');
assert.equal(visitorUrl('/career/index.html','https://www.light-year.space/'),'https://career.light-year.space/');
assert.equal(visitorUrl('/career','https://www.light-year.space/'),'https://career.light-year.space/');
for (const key of ['journal','explore','projects','universe','epoch','learn'])
  assert.equal(originPath(key,'/career/'),null);

// New exact non-life hierarchy: aliases normalize to a directory, no open proxy.
const courseGroups = {
  models:["frequency","severity","contract","aggregate","simulation"],
  inference:["mle","fit","bayes"],
  ratemaking:["utility","rating"],
  credibility:["limited","buhlmann"]
};
const bases=Object.entries(courseGroups).flatMap(([group,lessons])=>lessons.map(lesson=>group+"/"+lesson));
const pages=["chapters","practice","tools","revision",...Object.keys(courseGroups),...bases.flatMap(b=>[b,b+"/formulas",b+"/practice"]),...["models/frequency","models/severity","models/contract","inference/fit","inference/bayes","credibility/limited"].map(b=>b+"/lab"),"models/severity/normal","inference/bayes/prediction","ratemaking/rating/rate-level"];
assert.equal(pages.length,53);
for(const page of pages){
  const route="/non-life/"+page+"/";
  for(const base of ["","/learn"]) {
    for(const alias of [route,route.slice(0,-1),route+"index.html"]) assert.equal(originPath("learn",base+alias),"/learn"+route,base+alias);
  }
  assert.equal(visitorUrl("/learn"+route+"index.html#practice","https://www.light-year.space/"),"https://learn.light-year.space"+route+"#practice");
  for (const key of ["journal","projects","explore","universe","epoch","career"]) assert.equal(originPath(key,route),null);
}
for(const asset of ["math.woff2","math-font-LICENSE.txt","katex/LICENSE.txt","katex/FONT-LICENSE.txt","katex/katex.min.css","katex/fonts/KaTeX_Main-Regular.woff2","katex/fonts/KaTeX_Math-Italic.woff2"]) {
 const path="/non-life/"+asset;
 assert.equal(originPath("learn",path),"/learn"+path);
 assert.equal(originPath("learn","/learn"+path),"/learn"+path);
}
for(const path of ["/non-life/inference/bayes/lab/private/","/non-life/katex/fonts/private.woff2","/non-life/inference/private/","/non-life/models/severity/private.json","/non-life/inference/bayes/data.js","/non-life/models/bayes/","/non-life/models/%2e%2e/","/non-life/math-private.woff2","/learn/non-life/secret.txt","/non-life/inference/index.html/"]) {
 assert.equal(originPath("learn",path),null,path);
}
console.log("All 53 explicit non-life page paths, aliases, math assets and deny paths passed.");
// Public Career deep links, aliases and original downloadable worksheets only.
for(const sub of ['paths','projects','projects/profile','cases','paths/project','paths/management','paths/bi','paths/finance','paths/market-development','cases/rollout','cases/margin','cases/global-e-bridge','cases/sea-market-screen','cases/business-performance','cases/market-entry-project','evidence']){
  const route='/'+sub+'/';
  for(const p of [route,route.slice(0,-1),route+'index.html','/career'+route,'/career'+route+'index.html'])
    assert.equal(originPath('career',p),'/career'+route,p);
  assert.equal(visitorUrl('/career'+route+'?mode=example#main','https://www.light-year.space/'),'https://career.light-year.space'+route+'?mode=example#main');
}
for(const path of ['/media/career-directories.css','/career/media/career-directories.css'])assert.equal(originPath('career',path),'/career/media/career-directories.css');
for(const path of ['/projects/zh','/projects/zh/','/projects/zh/index.html','/career/projects/zh/']) {
  assert.equal(originPath('career',path),'/career/projects/',path);
}
assert.equal(visitorUrl('/career/projects/zh/','https://www.light-year.space/'),'https://career.light-year.space/projects/');
assert.equal(originPath('career','/projects/zh/private/'),null);
assert.equal(originPath('career','/paths/market-development/private/'),null);
assert.equal(originPath('career','/files/market-discovery-brief-private.md'),null);
assert.equal(originPath('career','/projects/private/'),null);
assert.equal(originPath('career','/projects/profile/private/'),null);
assert.equal(originPath('career','/projects/profile/resume.pdf'),null);
for(const file of ['channel-ledger.csv','rollout-tasks.csv','reconcile.sql','analysis-brief.md','decision-note.md','evidence-brief.md','market-discovery-brief.md']){
  const path='/files/'+file;
  assert.equal(originPath('career',path),'/career'+path);
  assert.equal(visitorUrl('/career'+path,'https://www.light-year.space/'),'https://career.light-year.space'+path);
}
for(const p of ['/files/private.csv','/files/','/paths/unknown/','/cases/margin/private.md','/cases/global-e-bridge/private.json','/cases/global-e-bridge/bridge.js.bak','/cases/sea-market-screen/private.json','/cases/sea-market-screen/screen.js.bak','/career/files/other.sql','/cases/rollout/index.html/extra','/files/%2e%2e/','/career/files/resume.md','/cases/business-performance/private.csv','/cases/market-entry-project/private.md'])assert.equal(originPath('career',p),null,p);
// Exact portfolio artifacts: the raw source workbook, account records and any unlisted paths remain unavailable.
for(const path of ["/cases/business-performance/README.md","/cases/business-performance/analyze.py","/cases/business-performance/annual-sec-facts.csv","/cases/business-performance/business-performance.xlsx","/cases/business-performance/company-annual.csv","/cases/business-performance/company-kpis.csv","/cases/business-performance/company-period-extra.csv","/cases/business-performance/company-quarter.csv","/cases/business-performance/company-ytd.csv","/cases/business-performance/europe-demand.csv","/cases/business-performance/growth-bridges.csv","/cases/business-performance/market-coverage.csv","/cases/business-performance/market-screen.csv","/cases/business-performance/queries.sql","/cases/business-performance/report.md","/cases/business-performance/source-audit.json","/cases/business-performance/summary.json","/cases/market-entry-project/analysis.sql","/cases/market-entry-project/case.css","/cases/market-entry-project/executive-brief.md","/cases/market-entry-project/growth-volatility.png","/cases/market-entry-project/growth-volatility.svg","/cases/market-entry-project/lpi-data.csv","/cases/market-entry-project/manufacturing-trend.png","/cases/market-entry-project/manufacturing-trend.svg","/cases/market-entry-project/market-data.csv","/cases/market-entry-project/market-entry-review.pptx","/cases/market-entry-project/market-frontier.png","/cases/market-entry-project/market-frontier.svg","/cases/market-entry-project/market-model.xlsx","/cases/market-entry-project/market-summary.csv","/cases/market-entry-project/milestones.csv","/cases/market-entry-project/port-traffic.png","/cases/market-entry-project/port-traffic.svg","/cases/market-entry-project/project-evidence.csv","/cases/market-entry-project/reproduce.py","/cases/market-entry-project/research-pack.zip","/cases/market-entry-project/sector-analysis.csv","/cases/market-entry-project/sector-evidence.csv","/cases/market-entry-project/vietnam-sector.png","/cases/market-entry-project/vietnam-sector.svg"]){
 assert.equal(originPath('career',path),'/career'+path,path);
 assert.equal(originPath('career','/career'+path),'/career'+path,path);
 assert.equal(visitorUrl('/career'+path,'https://www.light-year.space/'),'https://career.light-year.space'+path);
 for(const host of ['journal','explore','learn','universe','epoch','projects']) assert.equal(originPath(host,path),null,path);
}
for(const p of ['/cases/business-performance/country-month.csv','/cases/business-performance/build_page.py','/cases/market-entry-project/private.zip','/cases/market-entry-project/project-notes.txt']) assert.equal(originPath('career',p),null,p);
console.log('Career exact public paths, downloads and unknown-resource denials passed.');

for (const path of ["/light-time","/light-time/","/light-time/index.html","/universe/light-time/"]) assert.equal(originPath("universe",path),"/universe/light-time/");
for(const path of ["/light-time/light-time.css","/light-time/light-time.js"]) assert.equal(originPath("universe",path),"/universe"+path);
assert.equal(originPath("universe","/light-time/unknown.txt"),null);
for(const host of ["journal","explore","projects","learn","epoch","career"]) assert.equal(originPath(host,"/light-time/"),null);

// Explicit pretty paths, legacy origin paths and deny examples for the atlas.
for (const route of ["/", "/scale/", "/planets/", "/planets/mercury/", "/planets/venus/", "/planets/earth/", "/planets/mars/", "/planets/jupiter/", "/planets/saturn/", "/planets/uranus/", "/planets/neptune/", "/planets/compare/", "/planets/energy-balance/", "/planets/seasons/", "/worlds/", "/worlds/moons/", "/worlds/moons/resonance/", "/worlds/ocean-worlds/", "/worlds/sun-weather/", "/spaceflight/", "/spaceflight/updates/", "/spaceflight/launchers/", "/spaceflight/missions/", "/spaceflight/history/", "/settlement/", "/settlement/environments/", "/settlement/water-loop/", "/sources/", "/light-time/"]) {
  assert.equal(originPath('universe',route),'/universe'+route,route);
  assert.equal(originPath('universe','/universe'+route),'/universe'+route);
  assert.equal(originPath('universe',route+'index.html'),'/universe'+route);
  assert.equal(visitorUrl('/universe'+route+'?lang=en#main','https://www.light-year.space/'),'https://universe.light-year.space'+route+'?lang=en#main');
}
for (const asset of ['/sun-weather.css','/sun-weather.js','/planets/seasons/seasons.css','/planets/seasons/seasons.js','/worlds/moons/resonance/resonance.css','/worlds/moons/resonance/resonance.js']) {
  assert.equal(originPath('universe',asset),'/universe'+asset);
  assert.equal(originPath('universe','/universe'+asset),'/universe'+asset);
  assert.equal(originPath('epoch',asset),null);
}
assert.equal(originPath('universe','/worlds/sun-weather/private.txt'),null);
assert.equal(originPath("universe","/planets/seasons/private.txt"),null);
assert.equal(originPath("universe","/planets/seasons/seasons.js.bak"),null);
for (const host of ["journal","projects","explore","learn","epoch","career"]) for (const path of ["/planets/seasons/","/planets/seasons/seasons.js","/planets/seasons/seasons.css"]) assert.equal(originPath(host,path),null);
for (const path of ['/universe-src/manifest.json','/universe/test_atlas_browser.py','/universe/content/private.txt','/planets/unknown/','/spaceflight/secret.js','/universe/atlas-private.js'])
  assert.equal(originPath('universe',path),null,path);
for (const key of ['journal','explore','projects','learn','epoch','career']) assert.equal(originPath(key,'/planets/mars/'),null);
console.log('Solar Atlas independent chapter routes and restrictions passed.');

for (const route of ["/", "/chronicle/", "/chronicle/fragile-peace/", "/chronicle/global-capital/", "/chronicle/great-war/", "/chronicle/nations/", "/chronicle/restoration/", "/chronicle/revolution/", "/dossiers/", "/dossiers/citizenship/", "/dossiers/east-asia/", "/dossiers/fiscal-power/", "/dossiers/infrastructure-and-empire/", "/dossiers/institutions-of-peace/", "/dossiers/labor-and-insurance/", "/dossiers/parliamentary-power/", "/dossiers/haiti-sovereignty/", "/dossiers/zollverein/", "/dossiers/meiji-land-tax/", "/dossiers/postal-union/", "/method/", "/sources/"]) {
 assert.equal(originPath('epoch',route),'/epoch'+route);
 assert.equal(originPath('epoch','/epoch'+route),'/epoch'+route);
 assert.equal(originPath('epoch',route+'index.html'),'/epoch'+route);
 assert.equal(visitorUrl('/epoch'+route+'#main','https://www.light-year.space/'),'https://epoch.light-year.space'+route+'#main');
}
for (const path of ['/epoch-src/manifest.json','/epoch/test_atlas.py','/chronicle/unknown/','/dossiers/private/','/dossiers/postal-union/private.json','/epoch-src/dossiers-postal-union.fragment']) assert.equal(originPath('epoch',path),null,path);
for (const host of ['journal','explore','projects','learn','universe','career']) assert.equal(originPath(host,'/chronicle/revolution/'),null);

for(const suffix of ["kana","lessons","lessons/greetings","lessons/introductions","lessons/clarification","lessons/particles","lessons/verbs","lessons/daily-schedule","lessons/directions","lessons/appointments","practice","practice/grammar","roadmap"]){
 const path="/japanese/"+suffix+"/";
 for(const prefix of ["","/learn"])for(const alias of [path,path.slice(0,-1),path+"index.html"])
  assert.equal(originPath("learn",prefix+alias),"/learn"+path,prefix+alias);
 assert.equal(visitorUrl("/learn"+path+"index.html#main","https://www.light-year.space/"),"https://learn.light-year.space"+path+"#main");
 for(const key of ["journal","projects","explore","universe","epoch","career"])assert.equal(originPath(key,path),null,key+path);
}
for (const path of ["/japanese/lessons/unknown/","/japanese/practice/private.json","/japanese/lessons/particles/course.js","/japanese-src/particles.html","/japanese-src/appointments.html","/japanese/lessons/appointments/private.json","/learn/japanese/test_course.py","/japanese/lessons/%2e%2e/"])assert.equal(originPath("learn",path),null,path);
console.log("Thirteen Japanese child routes, aliases, and explicit unknown-resource denials passed.");

for(const suffix of ["lessons","lessons/introduction","lessons/opinion","lessons/project-update","lessons/data-brief","lessons/listen-retell","lessons/interview","practice","roadmap"]){
 const path="/english/"+suffix+"/";
 for(const prefix of ["","/learn"])for(const alias of [path,path.slice(0,-1),path+"index.html"])
  assert.equal(originPath("learn",prefix+alias),"/learn"+path,prefix+alias);
 assert.equal(visitorUrl("/learn"+path+"index.html#main","https://www.light-year.space/"),"https://learn.light-year.space"+path+"#main");
 for(const key of ["journal","projects","explore","universe","epoch","career"])assert.equal(originPath(key,path),null,key+path);
}
for(const path of ["/english/lessons/unknown/","/english/practice/private.json","/english/lessons/data-brief/course.js","/english-src/data-brief.html","/english-src/interview.html","/english/lessons/interview/private.json","/learn/english/test_course.py","/english/lessons/%2e%2e/"])assert.equal(originPath("learn",path),null,path);
console.log("Nine English child routes, aliases and explicit unknown-resource denials passed.");
for(const route of ['/jobs/','/jobs/discover/','/jobs/briefings/','/jobs/briefings/2026-12-29/']){
 for(const p of [route,route.slice(0,-1),route+'index.html','/career'+route,'/career'+route+'index.html'])assert.equal(originPath('career',p),'/career'+route,p);
 assert.equal(visitorUrl('/career'+route,'https://www.light-year.space/'),'https://career.light-year.space'+route);
}
for(const p of ['/jobs/jobs.js','/jobs/jobs.css','/jobs/discover/discover.js','/jobs/discover/discover.css'])assert.equal(originPath('career',p),'/career'+p);
for(const p of ['/jobs/jobs.json','/career-src/jobs.json','/jobs/briefings/private/','/jobs/briefings/2026-12-29/private.html','/jobs/files/resume.pdf','/jobs/discover/private.json','/jobs/discover/discover.css.bak','/jobs/discover/unknown/','/jobs/%2e%2e/'])assert.equal(originPath('career',p),null,p);
for(const key of ['journal','explore','projects','learn','epoch','universe'])assert.equal(originPath(key,'/jobs/'),null,key);
console.log('Career job radar, date-only briefing index aliases and blocked private paths passed.');

for(const route of ["/excel/","/excel/cleaning/","/excel/analysis/","/excel/resources/","/excel/market/"]){
 for(const prefix of ["","/learn"]) for(const alias of [route,route.slice(0,-1),route+"index.html"])
  assert.equal(originPath("learn",prefix+alias),"/learn"+route,prefix+alias);
 assert.equal(visitorUrl("/learn"+route+"index.html#main","https://www.light-year.space/"),"https://learn.light-year.space"+route+"#main");
 for(const key of ["journal","projects","explore","universe","epoch","career"])assert.equal(originPath(key,route),null);
}
for(const path of ["/excel/course.css","/excel/course.js","/excel/folio.css","/excel/folio.js","/excel/files/orders.csv","/excel/files/products.csv","/excel/files/commercial-excel-practice.xlsx","/excel/files/commercial-excel-reference.xlsx","/excel/files/market-excel-practice.xlsx","/excel/files/market-excel-reference.xlsx"]){
 assert.equal(originPath("learn",path),"/learn"+path);
 assert.equal(originPath("learn","/learn"+path),"/learn"+path);
 assert.equal(visitorUrl("/learn"+path,"https://www.light-year.space/"),"https://learn.light-year.space"+path);
}
for(const path of ["/excel/files/private.csv","/excel/files/private.xlsx","/excel-src/requirements.txt","/excel/files/","/excel-src/orders.csv","/learn/excel/something.txt","/excel/unknown/","/excel/analysis/private.json","/excel/resources/private.xlsx","/excel/market/private.xlsx","/excel/files/market-excel-reference.xlsx.bak","/excel/folio-private.js","/learn/excel/folio.css.bak","/excel/folio.js/private","/sql/folio.js"]) assert.equal(originPath("learn",path),null);
console.log("Excel independent rooms, exact CSV/XLSX downloads, legacy links and private path denials passed.");

for(const route of ["/career-roadmap/","/career-roadmap/week-1/","/career-roadmap/week-2/","/career-roadmap/week-3/","/career-roadmap/week-4/"]){
 for(const prefix of ["","/learn"]) for(const alias of [route,route.slice(0,-1),route+"index.html"])
  assert.equal(originPath("learn",prefix+alias),"/learn"+route);
 assert.equal(visitorUrl("/learn"+route+"index.html#main","https://www.light-year.space/"),"https://learn.light-year.space"+route+"#main");
 for(const h of ["journal","projects","explore","universe","epoch","career"])assert.equal(originPath(h,route),null);
}
for(const asset of ["/career-roadmap/roadmap.css","/career-roadmap/roadmap.js"])assert.equal(originPath("learn",asset),"/learn"+asset);
for(const path of ["/career-roadmap/week-5/","/career-roadmap/private.json","/roadmap-src/career.py","/career-roadmap/week-1/calendar.ics"])assert.equal(originPath("learn",path),null);
console.log("Four-week learning roadmap: exact aliases and rejected private paths passed.");

// Project delivery rooms preserve old aliases; do not route arbitrary files.
for(const route of ["/project-management/","/project-management/planning/","/project-management/control/","/project-management/evidence/"]){
 assert.equal(originPath("learn",route),"/learn"+route);
 assert.equal(originPath("learn",route.slice(0,-1)),"/learn"+route);
 assert.equal(originPath("learn","/learn"+route+"index.html"),"/learn"+route);
}
for(const path of ["/project-management/course.css","/project-management/course.js","/project-management/files/tasks.csv","/project-management/files/budget.csv","/project-management/files/expenses.csv","/project-management/files/risks.csv","/project-management/files/pm-evidence-practice.xlsx","/project-management/files/pm-evidence-reference.xlsx"])assert.equal(originPath("learn",path),"/learn"+path);
for(const path of ["/project-management/files/private.csv","/project-management/files/pm-evidence-reference.xlsx.bak","/project-management/evidence/private.xlsx","/pm-src/tasks.csv","/project-management/unknown/","/learn/project-management/private.json","/project-management/files/"])assert.equal(originPath("learn",path),null);
console.log("Project delivery rooms, assets, exact aliases and denied private paths passed.");

for(const route of ["/sql/","/sql/basics/","/sql/joins/","/sql/analysis/","/sql/quarterly/","/sql/market/"]){
 assert.equal(originPath("learn",route),"/learn"+route);
 assert.equal(originPath("learn",route.slice(0,-1)),"/learn"+route);
 assert.equal(originPath("learn","/learn"+route+"index.html"),"/learn"+route);
}
for(const path of ["/sql/course.css","/sql/course.js","/sql/files/rollout.sql","/sql/files/answers.sql","/sql/files/run_sql.py","/sql/files/quarterly.sql","/sql/files/quarterly-answers.sql","/sql/files/quarterly-brief.md","/sql/files/market.sql","/sql/files/market-answers.sql"])assert.equal(originPath("learn",path),"/learn"+path);
for(const path of ["/sql/files/private.sql","/sql-src/queries.py","/sql-src/quarterly.py","/sql/unknown/","/learn/sql/private.csv","/sql/files/","/sql/quarterly/private.csv","/sql/files/quarterly.sql.bak","/sql/files/quarterly-brief.md/private"])assert.equal(originPath("learn",path),null);
console.log("SQL course, local practice downloads, exact aliases and denied private paths passed.");

for(const route of ["/python/","/python/basics/","/python/quality/","/python/report/","/python/market/"]){
 assert.equal(originPath("learn",route),"/learn"+route);
 assert.equal(originPath("learn",route.slice(0,-1)),"/learn"+route);
 assert.equal(originPath("learn","/learn"+route+"index.html"),"/learn"+route);
}
for(const path of ["/python/course.css","/python/course.js","/python/files/python-practice.zip","/python/files/python-market-evidence.zip"])assert.equal(originPath("learn",path),"/learn"+path);
for(const path of ["/python/files/private.csv","/python-src/solution.py","/python/unknown/","/learn/python/private.json","/python/files/","/python/market/private.csv","/python/files/python-market-evidence.zip.bak","/python-src/market-solution.py"])assert.equal(originPath("learn",path),null);
console.log("Python course rooms and practice archive exact paths and deny paths passed.");

for(const route of ["/market-entry/","/market-entry/macro/","/market-entry/trade/","/market-entry/financial-model/","/market-entry/working-capital/"]){
 assert.equal(originPath("learn",route),"/learn"+route);
 assert.equal(originPath("learn",route.slice(0,-1)),"/learn"+route);
 assert.equal(originPath("learn","/learn"+route+"index.html"),"/learn"+route);
}
for(const p of ["/market-entry/course.css","/market-entry/course.js","/market-entry/files/market-entry-practice.zip","/market-entry/files/working-capital-reference.csv"])assert.equal(originPath("learn",p),"/learn"+p);
for(const p of ["/market-entry/files/trade.csv","/market-entry/unknown/","/market-entry-src/wdi_snapshot.json","/learn/market-entry/private.json","/market-entry/files/"])assert.equal(originPath("learn",p),null);
console.log("Market evidence lab exact pages and asset allowlist pass.");

for(const route of ["/power-bi/","/power-bi/model/","/power-bi/measures/","/power-bi/dashboard/","/power-bi/quarterly/"]){
 assert.equal(originPath("learn",route),"/learn"+route);
 assert.equal(originPath("learn",route.slice(0,-1)),"/learn"+route);
 assert.equal(originPath("learn","/learn"+route+"index.html"),"/learn"+route);
}
for(const path of ["/power-bi/course.css","/power-bi/course.js","/power-bi/files/powerbi-practice.zip","/power-bi/files/powerbi-quarterly.zip","/power-bi/quarterly.css","/power-bi/quarterly.js"])assert.equal(originPath("learn",path),"/learn"+path);
for(const path of ["/power-bi/files/private.csv","/powerbi-src/check.py","/power-bi/unknown/","/learn/power-bi/private.json","/power-bi/files/"])assert.equal(originPath("learn",path),null);
for (const host of ['projects','explore']) {
  assert.equal(originPath(host,'/zh/'),'/'+host+'/zh/');
  assert.equal(originPath(host,'/zh/draft.txt'),null);
  assert.equal(originPath(host,'/home/edition.css'),'/home/edition.css');
}

for(const key of ["journal","explore","projects","learn","career","epoch","universe"]){
 const section=key==="journal"?"blog":key;
 assert.equal(originPath(key,"/zh/"),"/"+section+"/zh/");
 assert.equal(originPath(key,"/zh/index.html"),"/"+section+"/zh/");
 assert.equal(visitorUrl("/"+section+"/zh/","https://www.light-year.space/"),"https://"+key+".light-year.space/zh/");
}

// Public course asset release gate: a repo-relative browser preview cannot
// establish that an asset is served by the strict edge router. Every newly
// published course asset must be tested in both canonical /learn/... and
// pretty /... forms, with the cache query as generated by the real HTML.
// Do not expand the directory allowlist; all other hosts and unknown paths deny.
const excelAssetNames=["folio.css","folio.js"];
const expectedExcelAssets=new Map(excelAssetNames.map(name=>{
  const path="/learn/excel/"+name;
  return [path,{body:readFileSync(new URL(".."+path,import.meta.url)),
    type:name.endsWith(".css")?"text/css; charset=utf-8":"application/javascript; charset=utf-8"}];
}));
for(const lesson of ["","cleaning/","analysis/","resources/"]){
  const markup=readFileSync(new URL("../learn/excel/"+lesson+"index.html",import.meta.url),"utf8");
  const references=[...markup.matchAll(/<(?:link\b[^>]*\brel="stylesheet"[^>]*\bhref|script\b[^>]*\bsrc)="([^"]+)"/g)].map(m=>m[1]);
  // Match the assetRewrite calculation in the actual Worker, not a permissive
  // preview filesystem. All existing local CSS/JS and the new two assets
  // must map to an explicit origin path when requested on learn.light-year.space.
  for(const ref of references){
    const canonical=new URL(ref,"https://www.light-year.space/learn/excel/"+lesson);
    if(canonical.hostname!=="www.light-year.space")continue;
    assert.equal(originPath("learn",canonical.pathname),canonical.pathname,lesson+ref);
  }
  for(const name of excelAssetNames){
    const path="/learn/excel/"+name;
    assert.ok(references.includes(path+"?v=1"),lesson+path);
    assert.equal(visitorUrl(path+"?v=1","https://www.light-year.space/learn/excel/"+lesson),
      "https://learn.light-year.space/excel/"+name+"?v=1");
  }
}
const observedExcelRequests=[];
const savedFetch=globalThis.fetch;
globalThis.fetch=async (target,options)=>{
  const url=new URL(target), asset=expectedExcelAssets.get(url.pathname);
  assert.equal(url.origin,"https://www.light-year.space");
  assert.equal(url.search,"?v=1");
  assert.ok(asset,"Unexpected origin fetch "+target);
  assert.equal(options.redirect,"manual");
  observedExcelRequests.push([url.pathname,options.method]);
  return new Response(options.method==="HEAD"?null:asset.body,{status:200,headers:{"content-type":asset.type}});
};
try{
  for(const [name,asset] of expectedExcelAssets){
    for(const requestPath of [name,name.slice("/learn".length)]){
      for(const method of ["GET","HEAD"]){
        const result=await router.fetch(new Request("https://learn.light-year.space"+requestPath+"?v=1",{method}));
        assert.equal(result.status,200,requestPath);
        assert.equal(result.headers.get("x-light-year-subdomain"),"learn");
        assert.equal(result.headers.get("content-type"),asset.type);
        if(method==="GET")assert.deepEqual(Buffer.from(await result.arrayBuffer()),asset.body);
        else assert.equal((await result.arrayBuffer()).byteLength,0);
      }
      for(const key of ["journal","projects","explore","universe","epoch","career"]){
        const denied=await router.fetch(new Request("https://"+key+".light-year.space"+requestPath+"?v=1"));
        assert.equal(denied.status,404,key+requestPath);
      }
    }
  }
  for(const path of ["/excel/folio-private.js","/learn/excel/folio.css.bak","/excel/folio.js/private","/sql/folio.js"]){
    assert.equal((await router.fetch(new Request("https://learn.light-year.space"+path+"?v=1"))).status,404,path);
  }
  assert.equal(observedExcelRequests.length,8,"Denied paths must not fetch the origin");
}finally{globalThis.fetch=savedFetch;}
console.log("Excel release assets: actual Worker GET/HEAD, version query, both aliases, origin bytes, all four HTML references and strict host/unknown denials passed.");

// Existing SQL assets receive versioned references; keep production routing verified.
const sqlAssetNames=["course.css","course.js"];
const expectedSQLAssets=new Map(sqlAssetNames.map(name=>{
  const path="/learn/sql/"+name;
  return [path,{body:readFileSync(new URL(".."+path,import.meta.url)),
    type:name.endsWith(".css")?"text/css; charset=utf-8":"application/javascript; charset=utf-8"}];
}));
for(const lesson of ["","basics/","joins/","analysis/","quarterly/"]){
  const markup=readFileSync(new URL("../learn/sql/"+lesson+"index.html",import.meta.url),"utf8");
  const references=[...markup.matchAll(/<(?:link\b[^>]*\brel="stylesheet"[^>]*\bhref|script\b[^>]*\bsrc)="([^"]+)"/g)].map(m=>m[1]);
  // Match the assetRewrite calculation in the actual Worker, not a permissive
  // preview filesystem. All existing local CSS/JS and the new two assets
  // must map to an explicit origin path when requested on learn.light-year.space.
  for(const ref of references){
    const canonical=new URL(ref,"https://www.light-year.space/learn/sql/"+lesson);
    if(canonical.hostname!=="www.light-year.space")continue;
    assert.equal(originPath("learn",canonical.pathname),canonical.pathname,lesson+ref);
  }
  for(const name of sqlAssetNames){
    const path="/learn/sql/"+name;
    assert.ok(references.includes(path+"?v=library-2"),lesson+path);
    assert.equal(visitorUrl(path+"?v=library-2","https://www.light-year.space/learn/sql/"+lesson),
      "https://learn.light-year.space/sql/"+name+"?v=library-2");
  }
}
const observedSQLRequests=[];
const savedSQLFetch=globalThis.fetch;
globalThis.fetch=async (target,options)=>{
  const url=new URL(target), asset=expectedSQLAssets.get(url.pathname);
  assert.equal(url.origin,"https://www.light-year.space");
  assert.equal(url.search,"?v=library-2");
  assert.ok(asset,"Unexpected origin fetch "+target);
  assert.equal(options.redirect,"manual");
  observedSQLRequests.push([url.pathname,options.method]);
  return new Response(options.method==="HEAD"?null:asset.body,{status:200,headers:{"content-type":asset.type}});
};
try{
  for(const [name,asset] of expectedSQLAssets){
    for(const requestPath of [name,name.slice("/learn".length)]){
      for(const method of ["GET","HEAD"]){
        const result=await router.fetch(new Request("https://learn.light-year.space"+requestPath+"?v=library-2",{method}));
        assert.equal(result.status,200,requestPath);
        assert.equal(result.headers.get("x-light-year-subdomain"),"learn");
        assert.equal(result.headers.get("content-type"),asset.type);
        if(method==="GET")assert.deepEqual(Buffer.from(await result.arrayBuffer()),asset.body);
        else assert.equal((await result.arrayBuffer()).byteLength,0);
      }
      for(const key of ["journal","projects","explore","universe","epoch","career"]){
        const denied=await router.fetch(new Request("https://"+key+".light-year.space"+requestPath+"?v=library-2"));
        assert.equal(denied.status,404,key+requestPath);
      }
    }
  }
  for(const path of ["/sql/course-private.js","/learn/sql/course.css.bak","/sql/course.js/private","/sql/folio.js"]){
    assert.equal((await router.fetch(new Request("https://learn.light-year.space"+path+"?v=library-2"))).status,404,path);
  }
  assert.equal(observedSQLRequests.length,8,"Denied paths must not fetch the origin");
}finally{globalThis.fetch=savedSQLFetch;}
console.log("SQL release assets: actual Worker GET/HEAD, version query, both aliases, origin bytes, all five HTML references and strict host/unknown denials passed.");

// Reuse verified public asset check for independent Python and Power BI rooms.
for(const [course,lessons] of [["python",["","basics/","quality/","report/"]],["power-bi",["","model/","measures/","dashboard/","quarterly/"]]]){
const assetNames=["course.css","course.js"];
const expectedCourseAssets=new Map(assetNames.map(name=>{
  const path="/learn/"+course+"/"+name;
  return [path,{body:readFileSync(new URL(".."+path,import.meta.url)),
    type:name.endsWith(".css")?"text/css; charset=utf-8":"application/javascript; charset=utf-8"}];
}));
for(const lesson of lessons){
  const markup=readFileSync(new URL("../learn/"+course+"/"+lesson+"index.html",import.meta.url),"utf8");
  const references=[...markup.matchAll(/<(?:link\b[^>]*\brel="stylesheet"[^>]*\bhref|script\b[^>]*\bsrc)="([^"]+)"/g)].map(m=>m[1]);
  // Match the assetRewrite calculation in the actual Worker, not a permissive
  // preview filesystem. All existing local CSS/JS and the new two assets
  // must map to an explicit origin path when requested on learn.light-year.space.
  for(const ref of references){
    const canonical=new URL(ref,"https://www.light-year.space/learn/"+course+"/"+lesson);
    if(canonical.hostname!=="www.light-year.space")continue;
    assert.equal(originPath("learn",canonical.pathname),canonical.pathname,lesson+ref);
  }
  for(const name of assetNames){
    const path="/learn/"+course+"/"+name;
    assert.ok(references.includes(path+"?v=library-2"),lesson+path);
    assert.equal(visitorUrl(path+"?v=library-2","https://www.light-year.space/learn/"+course+"/"+lesson),
      "https://learn.light-year.space/"+course+"/"+name+"?v=library-2");
  }
}
const observedRequests=[];
const savedCourseFetch=globalThis.fetch;
globalThis.fetch=async (target,options)=>{
  const url=new URL(target), asset=expectedCourseAssets.get(url.pathname);
  assert.equal(url.origin,"https://www.light-year.space");
  assert.equal(url.search,"?v=library-2");
  assert.ok(asset,"Unexpected origin fetch "+target);
  assert.equal(options.redirect,"manual");
  observedRequests.push([url.pathname,options.method]);
  return new Response(options.method==="HEAD"?null:asset.body,{status:200,headers:{"content-type":asset.type}});
};
try{
  for(const [name,asset] of expectedCourseAssets){
    for(const requestPath of [name,name.slice("/learn".length)]){
      for(const method of ["GET","HEAD"]){
        const result=await router.fetch(new Request("https://learn.light-year.space"+requestPath+"?v=library-2",{method}));
        assert.equal(result.status,200,requestPath);
        assert.equal(result.headers.get("x-light-year-subdomain"),"learn");
        assert.equal(result.headers.get("content-type"),asset.type);
        if(method==="GET")assert.deepEqual(Buffer.from(await result.arrayBuffer()),asset.body);
        else assert.equal((await result.arrayBuffer()).byteLength,0);
      }
      for(const key of ["journal","projects","explore","universe","epoch","career"]){
        const denied=await router.fetch(new Request("https://"+key+".light-year.space"+requestPath+"?v=library-2"));
        assert.equal(denied.status,404,key+requestPath);
      }
    }
  }
  for(const path of ["/"+course+"/course-private.js","/learn/"+course+"/course.css.bak","/"+course+"/course.js/private","/"+course+"/folio.js"]){
    assert.equal((await router.fetch(new Request("https://learn.light-year.space"+path+"?v=library-2"))).status,404,path);
  }
  assert.equal(observedRequests.length,8,"Denied paths must not fetch the origin");
}finally{globalThis.fetch=savedCourseFetch;}
console.log(course+" release assets: actual Worker GET/HEAD, version query, both aliases, origin bytes, all four HTML references and strict host/unknown denials passed.");

}

// Reuse verified public asset check for independent project management and market entry rooms.
for(const [course,lessons] of [["project-management",["","planning/","control/","evidence/"]],["market-entry",["","macro/","trade/","financial-model/","working-capital/"]]]){
const assetNames=["course.css","course.js"];
const expectedCourseAssets=new Map(assetNames.map(name=>{
  const path="/learn/"+course+"/"+name;
  return [path,{body:readFileSync(new URL(".."+path,import.meta.url)),
    type:name.endsWith(".css")?"text/css; charset=utf-8":"application/javascript; charset=utf-8"}];
}));
for(const lesson of lessons){
  const markup=readFileSync(new URL("../learn/"+course+"/"+lesson+"index.html",import.meta.url),"utf8");
  const references=[...markup.matchAll(/<(?:link\b[^>]*\brel="stylesheet"[^>]*\bhref|script\b[^>]*\bsrc)="([^"]+)"/g)].map(m=>m[1]);
  // Match the assetRewrite calculation in the actual Worker, not a permissive
  // preview filesystem. All existing local CSS/JS and the new two assets
  // must map to an explicit origin path when requested on learn.light-year.space.
  for(const ref of references){
    const canonical=new URL(ref,"https://www.light-year.space/learn/"+course+"/"+lesson);
    if(canonical.hostname!=="www.light-year.space")continue;
    assert.equal(originPath("learn",canonical.pathname),canonical.pathname,lesson+ref);
  }
  for(const name of assetNames){
    const path="/learn/"+course+"/"+name;
    assert.ok(references.includes(path+"?v=library-2"),lesson+path);
    assert.equal(visitorUrl(path+"?v=library-2","https://www.light-year.space/learn/"+course+"/"+lesson),
      "https://learn.light-year.space/"+course+"/"+name+"?v=library-2");
  }
}
const observedRequests=[];
const savedCourseFetch=globalThis.fetch;
globalThis.fetch=async (target,options)=>{
  const url=new URL(target), asset=expectedCourseAssets.get(url.pathname);
  assert.equal(url.origin,"https://www.light-year.space");
  assert.equal(url.search,"?v=library-2");
  assert.ok(asset,"Unexpected origin fetch "+target);
  assert.equal(options.redirect,"manual");
  observedRequests.push([url.pathname,options.method]);
  return new Response(options.method==="HEAD"?null:asset.body,{status:200,headers:{"content-type":asset.type}});
};
try{
  for(const [name,asset] of expectedCourseAssets){
    for(const requestPath of [name,name.slice("/learn".length)]){
      for(const method of ["GET","HEAD"]){
        const result=await router.fetch(new Request("https://learn.light-year.space"+requestPath+"?v=library-2",{method}));
        assert.equal(result.status,200,requestPath);
        assert.equal(result.headers.get("x-light-year-subdomain"),"learn");
        assert.equal(result.headers.get("content-type"),asset.type);
        if(method==="GET")assert.deepEqual(Buffer.from(await result.arrayBuffer()),asset.body);
        else assert.equal((await result.arrayBuffer()).byteLength,0);
      }
      for(const key of ["journal","projects","explore","universe","epoch","career"]){
        const denied=await router.fetch(new Request("https://"+key+".light-year.space"+requestPath+"?v=library-2"));
        assert.equal(denied.status,404,key+requestPath);
      }
    }
  }
  for(const path of ["/"+course+"/course-private.js","/learn/"+course+"/course.css.bak","/"+course+"/course.js/private","/"+course+"/folio.js"]){
    assert.equal((await router.fetch(new Request("https://learn.light-year.space"+path+"?v=library-2"))).status,404,path);
  }
  assert.equal(observedRequests.length,8,"Denied paths must not fetch the origin");
}finally{globalThis.fetch=savedCourseFetch;}
console.log(course+" release assets: actual Worker GET/HEAD, version query, both aliases, origin bytes, all four HTML references and strict host/unknown denials passed.");

}

// Reuse verified public asset check for independent English and Japanese rooms.
for(const [course,lessons] of [["english",["","lessons/data-brief/","lessons/","lessons/introduction/","lessons/opinion/","lessons/project-update/","practice/","roadmap/"]],["japanese",["","kana/","lessons/clarification/","lessons/daily-schedule/","lessons/appointments/","lessons/greetings/","lessons/","lessons/introductions/","lessons/particles/","lessons/verbs/","practice/grammar/","practice/","roadmap/"]]]){
const assetNames=["course.css","course.js"];
const expectedCourseAssets=new Map(assetNames.map(name=>{
  const path="/learn/"+course+"/"+name;
  return [path,{body:readFileSync(new URL(".."+path,import.meta.url)),
    type:name.endsWith(".css")?"text/css; charset=utf-8":"application/javascript; charset=utf-8"}];
}));
for(const lesson of lessons){
  const markup=readFileSync(new URL("../learn/"+course+"/"+lesson+"index.html",import.meta.url),"utf8");
  const references=[...markup.matchAll(/<(?:link\b[^>]*\brel="stylesheet"[^>]*\bhref|script\b[^>]*\bsrc)="([^"]+)"/g)].map(m=>m[1]);
  // Match the assetRewrite calculation in the actual Worker, not a permissive
  // preview filesystem. All existing local CSS/JS and the new two assets
  // must map to an explicit origin path when requested on learn.light-year.space.
  for(const ref of references){
    const canonical=new URL(ref,"https://www.light-year.space/learn/"+course+"/"+lesson);
    if(canonical.hostname!=="www.light-year.space")continue;
    assert.equal(originPath("learn",canonical.pathname),canonical.pathname,lesson+ref);
  }
  for(const name of assetNames){
    const path="/learn/"+course+"/"+name;
    assert.ok(references.includes(path+"?v=library-2"),lesson+path);
    assert.equal(visitorUrl(path+"?v=library-2","https://www.light-year.space/learn/"+course+"/"+lesson),
      "https://learn.light-year.space/"+course+"/"+name+"?v=library-2");
  }
}
const observedRequests=[];
const savedCourseFetch=globalThis.fetch;
globalThis.fetch=async (target,options)=>{
  const url=new URL(target), asset=expectedCourseAssets.get(url.pathname);
  assert.equal(url.origin,"https://www.light-year.space");
  assert.equal(url.search,"?v=library-2");
  assert.ok(asset,"Unexpected origin fetch "+target);
  assert.equal(options.redirect,"manual");
  observedRequests.push([url.pathname,options.method]);
  return new Response(options.method==="HEAD"?null:asset.body,{status:200,headers:{"content-type":asset.type}});
};
try{
  for(const [name,asset] of expectedCourseAssets){
    for(const requestPath of [name,name.slice("/learn".length)]){
      for(const method of ["GET","HEAD"]){
        const result=await router.fetch(new Request("https://learn.light-year.space"+requestPath+"?v=library-2",{method}));
        assert.equal(result.status,200,requestPath);
        assert.equal(result.headers.get("x-light-year-subdomain"),"learn");
        assert.equal(result.headers.get("content-type"),asset.type);
        if(method==="GET")assert.deepEqual(Buffer.from(await result.arrayBuffer()),asset.body);
        else assert.equal((await result.arrayBuffer()).byteLength,0);
      }
      for(const key of ["journal","projects","explore","universe","epoch","career"]){
        const denied=await router.fetch(new Request("https://"+key+".light-year.space"+requestPath+"?v=library-2"));
        assert.equal(denied.status,404,key+requestPath);
      }
    }
  }
  for(const path of ["/"+course+"/course-private.js","/learn/"+course+"/course.css.bak","/"+course+"/course.js/private","/"+course+"/folio.js"]){
    assert.equal((await router.fetch(new Request("https://learn.light-year.space"+path+"?v=library-2"))).status,404,path);
  }
  assert.equal(observedRequests.length,8,"Denied paths must not fetch the origin");
}finally{globalThis.fetch=savedCourseFetch;}
console.log(course+" release assets: actual Worker GET/HEAD, version query, both aliases, origin bytes, all four HTML references and strict host/unknown denials passed.");

}

// The approved Career lighthouse is a public asset, not a media directory
// permission. Test real Worker routing instead of a permissive preview server.
const voyageAssets=new Map([
 ["/career/media/career-night-lighthouse.webp",["image/webp",""]],
 ["/career/media/voyage-home.js",["application/javascript; charset=utf-8",hashedQuery("/career/media/voyage-home.js")]]
].map(([path,[type,query]])=>[path,{type,query,body:readFileSync(new URL(".."+path,import.meta.url))}]));
for(const lesson of ["","zh/"]){
 const markup=readFileSync(new URL("../career/"+lesson+"index.html",import.meta.url),"utf8");
 const references=[...markup.matchAll(/<(?:link\b[^>]*\brel="stylesheet"[^>]*\bhref|script\b[^>]*\bsrc)="([^"]+)"/g)].map(m=>m[1]);
 for(const ref of references){
  const url=new URL(ref,"https://www.light-year.space/career/"+lesson);
  if(url.hostname!=="www.light-year.space")continue;
  assert.equal(originPath("career",url.pathname),url.pathname,lesson+ref);
 }
 assert.ok(references.includes("/career/media/voyage-home.js"+hashedQuery("/career/media/voyage-home.js")));
 assert.ok(markup.includes("url('/career/media/career-night-lighthouse.webp')"));
 for(const [path,asset] of voyageAssets){
  assert.equal(visitorUrl(path+asset.query,"https://www.light-year.space/career/"+lesson),"https://career.light-year.space"+path.slice("/career".length)+asset.query);
 }
}
const voyageFetch=globalThis.fetch, voyageRequests=[];
globalThis.fetch=async (target,options)=>{
 const url=new URL(target),asset=voyageAssets.get(url.pathname);
 assert.equal(url.origin,"https://www.light-year.space");
 assert.ok(asset,"Unexpected origin fetch "+target);
 assert.equal(url.search,asset.query);assert.equal(options.redirect,"manual");
 voyageRequests.push([url.pathname,options.method]);
 return new Response(options.method==="HEAD"?null:asset.body,{status:200,headers:{"content-type":asset.type}});
};
try{
 for(const [path,asset] of voyageAssets){
  for(const alias of [path,path.slice("/career".length)]){
   for(const method of ["GET","HEAD"]){
    const res=await router.fetch(new Request("https://career.light-year.space"+alias+asset.query,{method}));
    assert.equal(res.status,200,alias);assert.equal(res.headers.get("x-light-year-subdomain"),"career");
    assert.equal(res.headers.get("content-type"),asset.type);
    if(method==="GET")assert.deepEqual(Buffer.from(await res.arrayBuffer()),asset.body);
    else assert.equal((await res.arrayBuffer()).byteLength,0);
   }
   for(const key of ["journal","projects","explore","learn","universe","epoch"]){
    assert.equal((await router.fetch(new Request("https://"+key+".light-year.space"+alias+asset.query))).status,404,key+alias);
   }
  }
 }
 for(const alias of ["/media/private.webp","/career/media/career-night-lighthouse.webp.bak","/media/","/career/media/private.json","/home/art/library-nebula.webp","/home/private.js"]){
  assert.equal((await router.fetch(new Request("https://career.light-year.space"+alias))).status,404,alias);
 }
 assert.equal(voyageRequests.length,8,"Denied paths must not reach origin");
}finally{globalThis.fetch=voyageFetch;}
console.log("Career voyage exact public assets: Worker GET/HEAD, origin bytes and MIME, versioned JS, both aliases, both HTML editions and strict other host/unknown denial passed.");

// Radar's existing public CSS and shared opt-in voyage controller are
// versioned; retain both true Worker aliases and reject unknown media.
const radarPublicAssets=new Map([
 ["/career/jobs/jobs.css",["text/css; charset=utf-8",hashedQuery("/career/jobs/jobs.css")]],
 ["/career/jobs/jobs.js",["application/javascript; charset=utf-8",hashedQuery("/career/jobs/jobs.js")]],
 ["/career/media/voyage-home.js",["application/javascript; charset=utf-8",hashedQuery("/career/media/voyage-home.js")]]
].map(([path,[type,query]])=>[path,{type,query,body:readFileSync(new URL(".."+path,import.meta.url))}]));
const radarBriefDates=readdirSync(new URL("../career/jobs/briefings/",import.meta.url),{withFileTypes:true}).filter(e=>e.isDirectory()&&/^20\d{2}-\d{2}-\d{2}$/.test(e.name)).map(e=>e.name).sort();
for(const lesson of ["","discover/","briefings/",...radarBriefDates.map(day=>"briefings/"+day+"/")]){
 const markup=readFileSync(new URL("../career/jobs/"+lesson+"index.html",import.meta.url),"utf8");
 const links=[...markup.matchAll(/<(?:link\b[^>]*\brel="stylesheet"[^>]*\bhref|script\b[^>]*\bsrc)="([^"]+)"/g)].map(m=>m[1]);
 for(const ref of links){
  const url=new URL(ref,"https://www.light-year.space/career/jobs/"+lesson);
  assert.equal(originPath("career",url.pathname),url.pathname,lesson+ref);
 }
 for(const [path,asset] of radarPublicAssets){
  // Only the radar listing has personal workspace controls. Dated briefings
  // retain their historical references and do not load application logic.
  if(lesson && path.endsWith("/jobs.js")){assert.ok(!links.some(ref=>ref.startsWith(path)));continue;}
  const query=lesson && path.endsWith("/jobs.css")?"?v=night-2":asset.query;
  assert.ok(links.includes(path+query),lesson+path+query);
  assert.equal(visitorUrl(path+query,"https://www.light-year.space/career/jobs/"+lesson),"https://career.light-year.space"+path.slice("/career".length)+query);
 }
}
const radarFetch=globalThis.fetch,radarRequests=[];
globalThis.fetch=async (target,options)=>{
 const url=new URL(target),asset=radarPublicAssets.get(url.pathname);
 assert.equal(url.origin,"https://www.light-year.space");assert.ok(asset);
 assert.ok(url.search===asset.query || (url.pathname==="/career/jobs/jobs.css" && url.search==="?v=night-2"));assert.equal(options.redirect,"manual");
 radarRequests.push([url.pathname,options.method]);
 return new Response(options.method==="HEAD"?null:asset.body,{status:200,headers:{"content-type":asset.type}});
};
try{
 for(const [path,asset] of radarPublicAssets){
  for(const alias of [path,path.slice("/career".length)]){
   for(const query of (path.endsWith("/jobs.css")?[asset.query,"?v=night-2"]:[asset.query]))for(const method of ["GET","HEAD"]){
    const res=await router.fetch(new Request("https://career.light-year.space"+alias+query,{method}));
    assert.equal(res.status,200,alias);assert.equal(res.headers.get("x-light-year-subdomain"),"career");
    assert.equal(res.headers.get("content-type"),asset.type);
    if(method==="GET")assert.deepEqual(Buffer.from(await res.arrayBuffer()),asset.body);
    else assert.equal((await res.arrayBuffer()).byteLength,0);
   }
   for(const key of ["journal","projects","explore","learn","universe","epoch"]){
    assert.equal((await router.fetch(new Request("https://"+key+".light-year.space"+alias+asset.query))).status,404,key+alias);
   }
  }
 }
 for(const alias of ["/jobs/private.json","/career/jobs/jobs.css.bak","/career/media/private.js","/media/private.webp"]){
  assert.equal((await router.fetch(new Request("https://career.light-year.space"+alias))).status,404,alias);
 }
 assert.equal(radarRequests.length,16);
}finally{globalThis.fetch=radarFetch;}
console.log("Radar versioned public CSS, workspace script and controller: Worker GET/HEAD exact origin bytes, MIME/version, both aliases and host/unknown denial.");
const discoveryAssets=new Map([
 ["/career/jobs/discover/discover.css","text/css; charset=utf-8"],
 ["/career/jobs/discover/discover.js","application/javascript; charset=utf-8"]
].map(([path,type])=>[path,{type,query:hashedQuery(path),body:readFileSync(new URL(".."+path,import.meta.url))}]));
const discoveryHtml=readFileSync(new URL("../career/jobs/discover/index.html",import.meta.url),"utf8");
for(const [path,entry] of discoveryAssets){
 assert.ok(discoveryHtml.includes(path+entry.query));
 assert.equal(visitorUrl(path+entry.query,"https://www.light-year.space/career/jobs/discover/"),"https://career.light-year.space"+path.slice("/career".length)+entry.query);
}
const discoveryFetch=globalThis.fetch,discoveryRequests=[];
globalThis.fetch=async(target,options)=>{
 const url=new URL(target),asset=discoveryAssets.get(url.pathname);
 assert.equal(url.origin,"https://www.light-year.space");assert.ok(asset);assert.equal(url.search,asset.query);
 discoveryRequests.push([url.pathname,options.method]);return new Response(options.method==="HEAD"?null:asset.body,{status:200,headers:{"content-type":asset.type}});
};
try{
 for(const [path,asset] of discoveryAssets) for(const alias of [path,path.slice("/career".length)]){
  for(const method of ["GET","HEAD"]){
   const res=await router.fetch(new Request("https://career.light-year.space"+alias+asset.query,{method}));
   assert.equal(res.status,200);assert.equal(res.headers.get("content-type"),asset.type);
   if(method==="GET")assert.deepEqual(Buffer.from(await res.arrayBuffer()),asset.body);else assert.equal((await res.arrayBuffer()).byteLength,0);
  }
  for(const host of ["journal","explore","projects","learn","epoch","universe"])assert.equal((await router.fetch(new Request("https://"+host+".light-year.space"+alias+asset.query))).status,404);
 }
 for(const path of ["/jobs/discover/private.json","/jobs/discover/discover.js.bak","/jobs/discover/unknown/"])assert.equal((await router.fetch(new Request("https://career.light-year.space"+path))).status,404);
 assert.equal(discoveryRequests.length,8);
}finally{globalThis.fetch=discoveryFetch;}
console.log("Discovery exact assets: content hashes, actual Worker GET/HEAD, MIME/bytes, aliases, other host and private-path rejection passed.");


// Existing Career stylesheet and explicit opt-in controller are versioned
// for the four pathways. No public allowlist expands in this change.
const pathPublicAssets=new Map([
 ["/career/career.css",["text/css; charset=utf-8",hashedQuery("/career/career.css")]],
 ["/career/media/voyage-home.js",["application/javascript; charset=utf-8",hashedQuery("/career/media/voyage-home.js")]]
].map(([path,[type,query]])=>[path,{type,query,body:readFileSync(new URL(".."+path,import.meta.url))}]));
for(const lesson of ["project","management","bi","finance"]){
 const markup=readFileSync(new URL("../career/paths/"+lesson+"/index.html",import.meta.url),"utf8");
 const links=[...markup.matchAll(/<(?:link\b[^>]*\brel="stylesheet"[^>]*\bhref|script\b[^>]*\bsrc)="([^"]+)"/g)].map(m=>m[1]);
 for(const ref of links){
  const url=new URL(ref,"https://www.light-year.space/career/paths/"+lesson+"/");
  assert.equal(originPath("career",url.pathname),url.pathname,lesson+ref);
 }
 for(const [path,asset] of pathPublicAssets)assert.ok(links.includes(path+asset.query));
}
const pathFetch=globalThis.fetch,pathRequests=[];
globalThis.fetch=async (target,options)=>{
 const url=new URL(target),asset=pathPublicAssets.get(url.pathname);
 assert.equal(url.origin,"https://www.light-year.space");
 if(!asset){assert.ok(!url.pathname.startsWith("/career/"),"Unrelated request reached Career origin");return new Response("Not found",{status:404});}
 assert.equal(url.search,asset.query);assert.equal(options.redirect,"manual");
 pathRequests.push([url.pathname,options.method]);
 return new Response(options.method==="HEAD"?null:asset.body,{status:200,headers:{"content-type":asset.type}});
};
try{
 for(const [path,asset] of pathPublicAssets){
  for(const alias of [path,path.slice("/career".length)]){
   for(const method of ["GET","HEAD"]){
    const res=await router.fetch(new Request("https://career.light-year.space"+alias+asset.query,{method}));
    assert.equal(res.status,200,alias);assert.equal(res.headers.get("x-light-year-subdomain"),"career");
    assert.equal(res.headers.get("content-type"),asset.type);
    if(method==="GET")assert.deepEqual(Buffer.from(await res.arrayBuffer()),asset.body);
    else assert.equal((await res.arrayBuffer()).byteLength,0);
   }
   for(const key of ["journal","projects","explore","learn","universe","epoch"]){
    assert.notEqual(originPath(key,alias),path,key+alias);
    assert.equal((await router.fetch(new Request("https://"+key+".light-year.space"+alias+asset.query))).status,404,key+alias);
   }
  }
 }
 for(const alias of ["/career/career.css.bak","/career/media/private.js","/paths/private.json","/media/private.webp"]){
  assert.equal((await router.fetch(new Request("https://career.light-year.space"+alias))).status,404,alias);
 }
 assert.equal(pathRequests.length,8);
}finally{globalThis.fetch=pathFetch;}
console.log("Career pathways versioned public CSS/controller: actual Worker GET/HEAD exact origin bytes, MIME/version, both aliases and host/unknown denial.");

// Existing Career stylesheet and explicit opt-in controller are versioned
// for cases and evidence. No public allowlist expands in this change.
const casePublicAssets=new Map([
 ["/career/career.css",["text/css; charset=utf-8",hashedQuery("/career/career.css")]],
 ["/career/media/voyage-home.js",["application/javascript; charset=utf-8",hashedQuery("/career/media/voyage-home.js")]]
].map(([path,[type,query]])=>[path,{type,query,body:readFileSync(new URL(".."+path,import.meta.url))}]));
for(const lesson of ["cases/rollout","cases/margin","evidence"]){
 const markup=readFileSync(new URL("../career/"+lesson+"/index.html",import.meta.url),"utf8");
 const links=[...markup.matchAll(/<(?:link\b[^>]*\brel="stylesheet"[^>]*\bhref|script\b[^>]*\bsrc)="([^"]+)"/g)].map(m=>m[1]);
 for(const ref of links){
  const url=new URL(ref,"https://www.light-year.space/career/"+lesson+"/");
  assert.equal(originPath("career",url.pathname),url.pathname,lesson+ref);
 }
 for(const [path,asset] of casePublicAssets)assert.ok(links.includes(path+asset.query));
}
const caseFetch=globalThis.fetch,caseRequests=[];
globalThis.fetch=async (target,options)=>{
 const url=new URL(target),asset=casePublicAssets.get(url.pathname);
 assert.equal(url.origin,"https://www.light-year.space");
 if(!asset){assert.ok(!url.pathname.startsWith("/career/"),"Unrelated request reached Career origin");return new Response("Not found",{status:404});}
 assert.equal(url.search,asset.query);assert.equal(options.redirect,"manual");
 caseRequests.push([url.pathname,options.method]);
 return new Response(options.method==="HEAD"?null:asset.body,{status:200,headers:{"content-type":asset.type}});
};
try{
 for(const [path,asset] of casePublicAssets){
  for(const alias of [path,path.slice("/career".length)]){
   for(const method of ["GET","HEAD"]){
    const res=await router.fetch(new Request("https://career.light-year.space"+alias+asset.query,{method}));
    assert.equal(res.status,200,alias);assert.equal(res.headers.get("x-light-year-subdomain"),"career");
    assert.equal(res.headers.get("content-type"),asset.type);
    if(method==="GET")assert.deepEqual(Buffer.from(await res.arrayBuffer()),asset.body);
    else assert.equal((await res.arrayBuffer()).byteLength,0);
   }
   for(const key of ["journal","projects","explore","learn","universe","epoch"]){
    assert.notEqual(originPath(key,alias),path,key+alias);
    assert.equal((await router.fetch(new Request("https://"+key+".light-year.space"+alias+asset.query))).status,404,key+alias);
   }
  }
 }
 for(const alias of ["/career/career.css.bak","/career/media/private.js","/paths/private.json","/media/private.webp"]){
  assert.equal((await router.fetch(new Request("https://career.light-year.space"+alias))).status,404,alias);
 }
 assert.equal(caseRequests.length,8);
}finally{globalThis.fetch=caseFetch;}
console.log("Career cases/evidence versioned public CSS/controller: actual Worker GET/HEAD exact origin bytes, MIME/version, both aliases and host/unknown denial.");

// Real-data practice page and its two content-hashed assets are exact public resources.
const realCaseAssets=new Map([
 ["/career/cases/global-e-bridge/bridge.css","text/css; charset=utf-8"],
 ["/career/cases/global-e-bridge/bridge.js","application/javascript; charset=utf-8"],
 ["/career/cases/sea-market-screen/screen.css","text/css; charset=utf-8"],
 ["/career/cases/sea-market-screen/screen.js","application/javascript; charset=utf-8"],
].map(([path,type])=>[path,{type,query:hashedQuery(path),body:readFileSync(new URL(".."+path,import.meta.url))}]));
const realMarkup=["global-e-bridge","sea-market-screen"].map(name=>readFileSync(new URL("../career/cases/"+name+"/index.html",import.meta.url),"utf8"));
const realFetch=globalThis.fetch,realRequests=[];
globalThis.fetch=async(target,options)=>{
 const url=new URL(target),asset=realCaseAssets.get(url.pathname);
 assert.equal(url.origin,"https://www.light-year.space");
 assert.ok(asset,"Non-allowlisted real exercise asset reached origin: "+url.pathname);
 assert.equal(url.search,asset.query);realRequests.push([url.pathname,options.method]);
 return new Response(options.method==="HEAD"?null:asset.body,{status:200,headers:{"content-type":asset.type}});
};
try{
 for(const [path,asset] of realCaseAssets){
  assert.ok(realMarkup.some(markup=>markup.includes(path+asset.query)));
  for(const alias of [path,path.slice("/career".length)]){
   assert.equal(originPath("career",alias),path);
   for(const method of ["GET","HEAD"]){
    const res=await router.fetch(new Request("https://career.light-year.space"+alias+asset.query,{method}));
    assert.equal(res.status,200);assert.equal(res.headers.get("content-type"),asset.type);
    assert.deepEqual(Buffer.from(await res.arrayBuffer()),method==="GET"?asset.body:Buffer.alloc(0));
   }
   for(const key of ["journal","projects","explore","learn","universe","epoch"]){
    assert.equal(originPath(key,alias),null);
    assert.equal((await router.fetch(new Request("https://"+key+".light-year.space"+alias+asset.query))).status,404);
   }
  }
 }
 for(const path of ["/cases/global-e-bridge/secret.json","/career/cases/global-e-bridge/bridge.js.bak","/cases/sea-market-screen/private.json","/career/cases/sea-market-screen/screen.js.bak"]){
  assert.equal((await router.fetch(new Request("https://career.light-year.space"+path))).status,404);
 }
 assert.equal(realRequests.length,16);
}finally{globalThis.fetch=realFetch;}
console.log("Real-data exercise exact page aliases, content-hashed CSS/JS GET and HEAD, other-host and private-file denial passed.");

// Matchday exposes only the reviewed edition routes, illustration and factual data.
for (const path of ['/matchday/','/matchday/index.html','/matchday/zh/','/matchday/zh/index.html','/matchday/stadium.webp','/matchday/city.webp','/matchday/united.webp','/matchday/fixtures.json','/matchday/match-details.json','/matchday/style.css','/matchday/app.js','/matchday/records.js','/matchday/calendar.svg','/matchday/season.svg','/matchday/archive.svg','/matchday/calendar.webp','/matchday/calendar-lights.webp','/matchday/season.webp','/matchday/archive.webp','/matchday/archive-memory.webp','/matchday/home-dual-lights.webp','/matchday/type/matchday-title-brush.woff','/matchday/type/ZhiMangXing-OFL.txt','/matchday/type/NOTICE.txt','/matchday/club-names.zh-CN.js']) {
  assert.equal(originPath('explore',path),path);
  for (const other of ['journal','projects','universe','epoch','career','learn']) assert.equal(originPath(other,path),null);
}
for (const path of ['/matchday/private.json','/matchday/zh/secret.html','/matchday/%2e%2e/','/matchday/build.py']) assert.equal(originPath('explore',path),null);
assert.equal(originPath('explore','/matchday'),'/matchday/');
assert.equal(originPath('explore','/matchday/zh'),'/matchday/zh/');
for(const p of ['/matchday/calendar/','/matchday/season/','/matchday/archive/','/matchday/zh/calendar/','/matchday/zh/season/','/matchday/zh/archive/','/matchday/city/','/matchday/united/','/matchday/zh/city/','/matchday/zh/united/']){
  assert.equal(originPath('explore',p),p);
  assert.equal(originPath('explore',p.slice(0,-1)),p);
  assert.equal(originPath('explore',p+'index.html'),p+'index.html');
  for(const other of ['journal','projects','universe','epoch','career','learn']) assert.equal(originPath(other,p),null);
  assert.equal(originPath('explore',p+'private.json'),null);
}

// Copyright helper is the exact public resource; its year uses local time only.
assert.equal(originPath("career","/home/copyright-private.js"),null);
assert.equal(originPath("unknown","/home/copyright.js"),null);
const copyrightBody=readFileSync(new URL("../home/copyright.js",import.meta.url));
const copyrightVersion=hashedQuery("/home/copyright.js");
const copyrightFetch=globalThis.fetch;
globalThis.fetch=async(target,options)=>{
 const url=new URL(target);assert.equal(url.origin,"https://www.light-year.space");
 assert.equal(url.pathname,"/home/copyright.js");assert.equal(url.search,copyrightVersion);
 return new Response(options.method==="HEAD"?null:copyrightBody,{status:200,headers:{"content-type":"application/javascript"}});
};
try {
 for(const key of Object.keys(destinations))for(const method of ["GET","HEAD"]){
  const r=await router.fetch(new Request("https://"+key+".light-year.space/home/copyright.js"+copyrightVersion,{method}));
  assert.equal(r.status,200);assert.equal(r.headers.get("content-type"),"application/javascript");
  const bytes=Buffer.from(await r.arrayBuffer());if(method==="GET")assert.deepEqual(bytes,copyrightBody);else assert.equal(bytes.length,0);
 }
}finally{globalThis.fetch=copyrightFetch;}
console.log("Exact copyright helper: GET/HEAD, real bytes, MIME, version and original route scope passed.");

// Seasons uses only an exact new public chapter and two content-addressed assets.
const seasonAssets=new Map([
 ["/universe/planets/seasons/seasons.css","text/css; charset=utf-8"],
 ["/universe/planets/seasons/seasons.js","application/javascript; charset=utf-8"]
].map(([path,type])=>[path,{type,query:hashedQuery(path),body:readFileSync(new URL(".."+path,import.meta.url))}]));
const seasonHtml=readFileSync(new URL("../universe/planets/seasons/index.html",import.meta.url),"utf8");
for(const [path,entry] of seasonAssets){
 assert.ok(seasonHtml.includes(path+entry.query));
 assert.equal(visitorUrl(path+entry.query,"https://www.light-year.space/universe/planets/seasons/"),"https://universe.light-year.space"+path.slice("/universe".length)+entry.query);
}
const seasonFetch=globalThis.fetch,seasonRequests=[];
globalThis.fetch=async(target,options)=>{
 const url=new URL(target),asset=seasonAssets.get(url.pathname);
 assert.equal(url.origin,"https://www.light-year.space");assert.ok(asset);assert.equal(url.search,asset.query);
 seasonRequests.push([url.pathname,options.method]);return new Response(options.method==="HEAD"?null:asset.body,{status:200,headers:{"content-type":asset.type}});
};
try{
 for(const [path,asset] of seasonAssets) for(const alias of [path,path.slice("/universe".length)]){
  for(const method of ["GET","HEAD"]){
   const res=await router.fetch(new Request("https://universe.light-year.space"+alias+asset.query,{method}));
   assert.equal(res.status,200);assert.equal(res.headers.get("content-type"),asset.type);
   if(method==="GET")assert.deepEqual(Buffer.from(await res.arrayBuffer()),asset.body);else assert.equal((await res.arrayBuffer()).byteLength,0);
  }
  for(const host of ["journal","explore","projects","learn","epoch","career"])assert.equal((await router.fetch(new Request("https://"+host+".light-year.space"+alias+asset.query))).status,404);
 }
 for(const path of ["/planets/seasons/private.json","/planets/seasons/seasons.js.bak","/planets/seasons/unknown/"])assert.equal((await router.fetch(new Request("https://universe.light-year.space"+path))).status,404);
 assert.equal(seasonRequests.length,8);
}finally{globalThis.fetch=seasonFetch;}
console.log("Solar seasons exact assets: content hashes, actual Worker GET/HEAD, aliases, MIME/bytes and host/private denials passed.");

// Listening room: exact page and two content-addressed local-only assets.
const retellAssets=new Map([
 ["/learn/english/lessons/listen-retell/listen-retell.css","text/css; charset=utf-8"],
 ["/learn/english/lessons/listen-retell/listen-retell.js","application/javascript; charset=utf-8"]
].map(([path,type])=>[path,{type,query:hashedQuery(path),body:readFileSync(new URL(".."+path,import.meta.url))}]));
const retellHtml=readFileSync(new URL("../learn/english/lessons/listen-retell/index.html",import.meta.url),"utf8");
for(const [path,entry] of retellAssets){
 assert.ok(retellHtml.includes(path+entry.query));
 assert.equal(visitorUrl(path+entry.query,"https://www.light-year.space/learn/english/lessons/listen-retell/"),"https://learn.light-year.space"+path.slice("/learn".length)+entry.query);
}
const retellFetch=globalThis.fetch,retellRequests=[];
globalThis.fetch=async(target,options)=>{
 const url=new URL(target),asset=retellAssets.get(url.pathname);
 assert.equal(url.origin,"https://www.light-year.space");assert.ok(asset);assert.equal(url.search,asset.query);
 retellRequests.push([url.pathname,options.method]);return new Response(options.method==="HEAD"?null:asset.body,{status:200,headers:{"content-type":asset.type}});
};
try{
 for(const [path,asset] of retellAssets) for(const alias of [path,path.slice("/learn".length)]){
  for(const method of ["GET","HEAD"]){
   const res=await router.fetch(new Request("https://learn.light-year.space"+alias+asset.query,{method}));
   assert.equal(res.status,200);assert.equal(res.headers.get("content-type"),asset.type);
   if(method==="GET")assert.deepEqual(Buffer.from(await res.arrayBuffer()),asset.body);else assert.equal((await res.arrayBuffer()).byteLength,0);
  }
  for(const host of ["journal","explore","projects","universe","epoch","career"])assert.equal((await router.fetch(new Request("https://"+host+".light-year.space"+alias+asset.query))).status,404);
 }
 for(const path of ["/english/lessons/listen-retell/private.json","/english/lessons/listen-retell/listen-retell.js.bak","/learn/english/lessons/listen-retell/unknown/"])assert.equal((await router.fetch(new Request("https://learn.light-year.space"+path))).status,404);
 assert.equal(retellRequests.length,8);
}finally{globalThis.fetch=retellFetch;}
console.log("English listen–retell assets: actual GET/HEAD, versioned bytes, aliases, MIME and strict other-host/private denials passed.");

// Directions uses the exact seventh lesson and two content-versioned local assets.
const directionsAssets=new Map([
 ["/learn/japanese/lessons/directions/directions.css","text/css; charset=utf-8"],
 ["/learn/japanese/lessons/directions/directions.js","application/javascript; charset=utf-8"]
].map(([path,type])=>[path,{type,query:hashedQuery(path),body:readFileSync(new URL(".."+path,import.meta.url))}]));
const directionsHtml=readFileSync(new URL("../learn/japanese/lessons/directions/index.html",import.meta.url),"utf8");
for(const [path,entry] of directionsAssets){
 assert.ok(directionsHtml.includes(path+entry.query));
 assert.equal(visitorUrl(path+entry.query,"https://www.light-year.space/learn/japanese/lessons/directions/"),"https://learn.light-year.space"+path.slice("/learn".length)+entry.query);
}
const directionsFetch=globalThis.fetch,directionsRequests=[];
globalThis.fetch=async(target,options)=>{
 const url=new URL(target),asset=directionsAssets.get(url.pathname);
 assert.equal(url.origin,"https://www.light-year.space");assert.ok(asset);assert.equal(url.search,asset.query);
 directionsRequests.push([url.pathname,options.method]);return new Response(options.method==="HEAD"?null:asset.body,{status:200,headers:{"content-type":asset.type}});
};
try{
 for(const [path,asset] of directionsAssets) for(const alias of [path,path.slice("/learn".length)]){
  for(const method of ["GET","HEAD"]){
   const res=await router.fetch(new Request("https://learn.light-year.space"+alias+asset.query,{method}));
   assert.equal(res.status,200);assert.equal(res.headers.get("content-type"),asset.type);
   if(method==="GET")assert.deepEqual(Buffer.from(await res.arrayBuffer()),asset.body);else assert.equal((await res.arrayBuffer()).byteLength,0);
  }
  for(const host of ["journal","explore","projects","universe","epoch","career"])assert.equal((await router.fetch(new Request("https://"+host+".light-year.space"+alias+asset.query))).status,404);
 }
 for(const path of ["/japanese/lessons/directions/private.json","/japanese/lessons/directions/directions.js.bak","/learn/japanese/lessons/directions/unknown/"])assert.equal((await router.fetch(new Request("https://learn.light-year.space"+path))).status,404);
 assert.equal(directionsRequests.length,8);
}finally{globalThis.fetch=directionsFetch;}
console.log("Japanese directions exact assets: actual GET/HEAD, versioned bytes, aliases, MIME and strict other-host/private denials passed.");


// Public quarterly financial lesson downloads, never source internals/private paths.
const quarterDownloads=new Map(["quarterly.sql","quarterly-answers.sql","quarterly-brief.md","market.sql","market-answers.sql"].map(name=>{
  const path="/learn/sql/files/"+name;
  return [path,readFileSync(new URL(".."+path,import.meta.url))];
}));
const oldQuarterDownloadFetch=globalThis.fetch;
let quarterDownloadFetches=0;
globalThis.fetch=async(target,options)=>{
  const url=new URL(target),body=quarterDownloads.get(url.pathname);
  assert.equal(url.origin,"https://www.light-year.space");
  assert.ok(body,"unexpected source path "+target);
  quarterDownloadFetches++;
  return new Response(options.method==="HEAD"?null:body,{status:200,headers:{"content-type":"text/plain; charset=utf-8"}});
};
try{
  for(const [path,body] of quarterDownloads){
    for(const alias of [path,path.slice("/learn".length)]){
      for(const method of ["GET","HEAD"]){
        const response=await router.fetch(new Request("https://learn.light-year.space"+alias,{method}));
        assert.equal(response.status,200,alias);
        assert.equal(response.headers.get("content-type"),"text/plain; charset=utf-8");
        if(method==="GET")assert.deepEqual(Buffer.from(await response.arrayBuffer()),body);
        else assert.equal((await response.arrayBuffer()).byteLength,0);
      }
      for(const host of ["journal","projects","explore","universe","epoch","career"]){
        assert.equal((await router.fetch(new Request("https://"+host+".light-year.space"+alias))).status,404,host+alias);
      }
    }
  }
  for(const path of ["/sql-src/quarterly.py","/sql/files/quarterly.sql.bak","/sql/files/quarterly-brief.md/private","/sql/quarterly/private.csv","/sql-src/market.py","/sql/files/market.sql.bak","/sql/market/private.csv"]){
    assert.equal((await router.fetch(new Request("https://learn.light-year.space"+path))).status,404,path);
  }
  assert.equal(quarterDownloadFetches,20);
}finally{globalThis.fetch=oldQuarterDownloadFetch;}
console.log("SQL quarterly exact public downloads, GET/HEAD, aliases, worker scope and private-path denials passed.");

// Excel real WDI lesson: two distinct public offline workbooks, exact bytes.
const marketExcelMime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet";
const marketExcelAssets=new Map(["market-excel-practice.xlsx","market-excel-reference.xlsx"].map(name=>{
  const path="/learn/excel/files/"+name;
  return [path,readFileSync(new URL(".."+path,import.meta.url))];
}));
const marketExcelHtml=readFileSync(new URL("../learn/excel/market/index.html",import.meta.url),"utf8");
const marketExcelFetch=globalThis.fetch;let marketExcelRequests=0;
globalThis.fetch=async(target,options)=>{
  const u=new URL(target),body=marketExcelAssets.get(u.pathname);
  assert.equal(u.origin,"https://www.light-year.space");assert.ok(body);
  marketExcelRequests++;return new Response(options.method==="HEAD"?null:body,{status:200,headers:{"content-type":marketExcelMime}});
};
try{
 for(const [path,body] of marketExcelAssets){
  assert.ok(marketExcelHtml.includes(path));
  for(const alias of [path,path.slice("/learn".length)]){
   for(const method of ["GET","HEAD"]){
    const response=await router.fetch(new Request("https://learn.light-year.space"+alias,{method}));
    assert.equal(response.status,200);assert.equal(response.headers.get("content-type"),marketExcelMime);
    if(method==="GET")assert.deepEqual(Buffer.from(await response.arrayBuffer()),body);
    else assert.equal((await response.arrayBuffer()).byteLength,0);
   }
   for(const host of ["journal","projects","explore","universe","epoch","career"])assert.equal((await router.fetch(new Request("https://"+host+".light-year.space"+alias))).status,404);
  }
 }
 for(const path of ["/excel/market/private.csv","/excel/files/market-excel-reference.xlsx.bak","/excel-src/market.py","/scripts/build_excel_market_workbooks.py"])assert.equal((await router.fetch(new Request("https://learn.light-year.space"+path))).status,404);
 assert.equal(marketExcelRequests,8);
}finally{globalThis.fetch=marketExcelFetch;}
console.log("Excel real WDI workbooks: exact GET/HEAD, aliases, MIME, bytes and private/host denials passed.");

// Project evidence lesson: two distinct public offline workbooks, exact bytes.
const projectEvidenceMime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet";
const projectEvidenceAssets=new Map(["pm-evidence-practice.xlsx","pm-evidence-reference.xlsx"].map(name=>{
  const path="/learn/project-management/files/"+name;
  return [path,readFileSync(new URL(".."+path,import.meta.url))];
}));
const projectEvidenceHtml=readFileSync(new URL("../learn/project-management/evidence/index.html",import.meta.url),"utf8");
const projectEvidenceFetch=globalThis.fetch;let projectEvidenceRequests=0;
globalThis.fetch=async(target,options)=>{
  const u=new URL(target),body=projectEvidenceAssets.get(u.pathname);
  assert.equal(u.origin,"https://www.light-year.space");assert.ok(body);
  projectEvidenceRequests++;return new Response(options.method==="HEAD"?null:body,{status:200,headers:{"content-type":projectEvidenceMime}});
};
try{
 for(const [path,body] of projectEvidenceAssets){
  assert.ok(projectEvidenceHtml.includes(path));
  for(const alias of [path,path.slice("/learn".length)]){
   for(const method of ["GET","HEAD"]){
    const response=await router.fetch(new Request("https://learn.light-year.space"+alias,{method}));
    assert.equal(response.status,200);assert.equal(response.headers.get("content-type"),projectEvidenceMime);
    if(method==="GET")assert.deepEqual(Buffer.from(await response.arrayBuffer()),body);
    else assert.equal((await response.arrayBuffer()).byteLength,0);
   }
   for(const host of ["journal","projects","explore","universe","epoch","career"])assert.equal((await router.fetch(new Request("https://"+host+".light-year.space"+alias))).status,404);
  }
 }
 for(const path of ["/project-management/evidence/private.csv","/project-management/files/pm-evidence-reference.xlsx.bak","/pm-src/private.py","/scripts/build_pm_evidence_workbooks.py"])assert.equal((await router.fetch(new Request("https://learn.light-year.space"+path))).status,404);
 assert.equal(projectEvidenceRequests,8);
}finally{globalThis.fetch=projectEvidenceFetch;}
console.log("Project evidence workbooks: exact GET/HEAD, aliases, MIME, bytes and private/host denials passed.");

// Power BI quarterly pack and its two exact new public visual resources.
const biQuarterBase="/learn/power-bi/";
const biQuarterAssets=new Map([["quarterly.css","text/css; charset=utf-8"],["quarterly.js","application/javascript; charset=utf-8"],["files/powerbi-quarterly.zip","application/zip"]].map(([name,type])=>{
 const path=biQuarterBase+name;return [path,{type,body:readFileSync(new URL(".."+path,import.meta.url))}];
}));
const biQuarterHtml=readFileSync(new URL("../learn/power-bi/quarterly/index.html",import.meta.url),"utf8");
const biQuarterFetch=globalThis.fetch;let biQuarterRequests=0;
globalThis.fetch=async(target,options)=>{
 const u=new URL(target),item=biQuarterAssets.get(u.pathname);
 assert.equal(u.origin,"https://www.light-year.space");assert.ok(item);
 biQuarterRequests++;return new Response(options.method==="HEAD"?null:item.body,{status:200,headers:{"content-type":item.type}});
};
try{
 for(const [path,{type,body}] of biQuarterAssets){
  assert.ok(biQuarterHtml.includes(path));
  for(const alias of [path,path.slice("/learn".length)]){
   for(const method of ["GET","HEAD"]){
    const response=await router.fetch(new Request("https://learn.light-year.space"+alias,{method}));
    assert.equal(response.status,200);assert.equal(response.headers.get("content-type"),type);
    if(method==="GET")assert.deepEqual(Buffer.from(await response.arrayBuffer()),body);
    else assert.equal((await response.arrayBuffer()).byteLength,0);
   }
   for(const host of ["journal","projects","explore","universe","epoch","career"])assert.equal((await router.fetch(new Request("https://"+host+".light-year.space"+alias))).status,404);
  }
 }
 for(const path of ["/power-bi/quarterly/private.csv","/power-bi/files/powerbi-quarterly.zip.bak","/powerbi-src/quarterly-check.py","/scripts/powerbi_quarterly.py"])assert.equal((await router.fetch(new Request("https://learn.light-year.space"+path))).status,404);
 assert.equal(biQuarterRequests,12);
}finally{globalThis.fetch=biQuarterFetch;}
console.log("Power BI quarterly exact archive/CSS/JS, GET/HEAD, aliases, MIME, bytes and private/host denials passed.");

// Exact new real-data Python archive (public only through the explicit allowlist).
const pythonMarketPath="/learn/python/files/python-market-evidence.zip";
const pythonMarketBytes=readFileSync(new URL(".."+pythonMarketPath,import.meta.url));
const pythonMarketFetch=globalThis.fetch;let pythonMarketRequests=0;
globalThis.fetch=async(target,options)=>{
 const u=new URL(target);assert.equal(u.origin,"https://www.light-year.space");assert.equal(u.pathname,pythonMarketPath);
 pythonMarketRequests++;return new Response(options.method==="HEAD"?null:pythonMarketBytes,{status:200,headers:{"content-type":"application/zip"}});
};
try{
 for(const alias of [pythonMarketPath,pythonMarketPath.slice("/learn".length)]){
  for(const method of ["GET","HEAD"]){
   const response=await router.fetch(new Request("https://learn.light-year.space"+alias,{method}));
   assert.equal(response.status,200);assert.equal(response.headers.get("content-type"),"application/zip");
   assert.equal(response.headers.get("content-disposition"),'attachment; filename="python-market-evidence.zip"');
   if(method==="GET")assert.deepEqual(Buffer.from(await response.arrayBuffer()),pythonMarketBytes);
   else assert.equal((await response.arrayBuffer()).byteLength,0);
  }
  for(const host of ["journal","projects","explore","universe","epoch","career"])assert.equal((await router.fetch(new Request("https://"+host+".light-year.space"+alias))).status,404);
 }
 for(const path of ["/python/market/private.csv","/python/files/python-market-evidence.zip.bak","/python-src/market-solution.py","/scripts/python_market.py"])assert.equal((await router.fetch(new Request("https://learn.light-year.space"+path))).status,404);
 assert.equal(pythonMarketRequests,4);
}finally{globalThis.fetch=pythonMarketFetch;}
console.log("Python market evidence archive: exact GET/HEAD, aliases, MIME, bytes and private/host denials passed.");

// Galilean resonance: exact new public chapter and two content-addressed assets.
const resonanceAssets=new Map([
 ["/universe/worlds/moons/resonance/resonance.css","text/css; charset=utf-8"],
 ["/universe/worlds/moons/resonance/resonance.js","application/javascript; charset=utf-8"]
].map(([path,type])=>[path,{type,query:hashedQuery(path),body:readFileSync(new URL(".."+path,import.meta.url))}]));
const resonanceHtml=readFileSync(new URL("../universe/worlds/moons/resonance/index.html",import.meta.url),"utf8");
for(const [path,entry] of resonanceAssets){
 assert.ok(resonanceHtml.includes(path+entry.query));
 assert.equal(visitorUrl(path+entry.query,"https://www.light-year.space/universe/worlds/moons/resonance/"),"https://universe.light-year.space"+path.slice("/universe".length)+entry.query);
}
const resonanceFetch=globalThis.fetch;let resonanceRequests=0;
globalThis.fetch=async(target,options)=>{
 const url=new URL(target),asset=resonanceAssets.get(url.pathname);
 assert.equal(url.origin,"https://www.light-year.space");assert.ok(asset);assert.equal(url.search,asset.query);
 resonanceRequests++;return new Response(options.method==="HEAD"?null:asset.body,{status:200,headers:{"content-type":asset.type}});
};
try{
 for(const [path,asset] of resonanceAssets) for(const alias of [path,path.slice("/universe".length)]){
  for(const method of ["GET","HEAD"]){
   const res=await router.fetch(new Request("https://universe.light-year.space"+alias+asset.query,{method}));
   assert.equal(res.status,200);assert.equal(res.headers.get("content-type"),asset.type);
   if(method==="GET")assert.deepEqual(Buffer.from(await res.arrayBuffer()),asset.body);else assert.equal((await res.arrayBuffer()).byteLength,0);
  }
  for(const host of ["journal","explore","projects","learn","epoch","career"])assert.equal((await router.fetch(new Request("https://"+host+".light-year.space"+alias+asset.query))).status,404);
 }
 for(const path of ["/worlds/moons/resonance/private.json","/worlds/moons/resonance/resonance.js.bak","/worlds/moons/resonance/unknown/","/universe-src/worlds-resonance.fragment"])assert.equal((await router.fetch(new Request("https://universe.light-year.space"+path))).status,404);
 assert.equal(resonanceRequests,8);
}finally{globalThis.fetch=resonanceFetch;}
console.log("Galilean resonance exact assets: versioned GET/HEAD, bytes, MIME and route restrictions passed.");

// English interview lesson: public origin and HEAD through both route spellings.
// GET HTML is rewritten by Cloudflare's runtime HTMLRewriter, which Node does
// not provide; authored HTML is checked separately and live GET after deploy.
const interviewPath="/learn/english/lessons/interview/";
const interviewBytes=readFileSync(new URL(".."+interviewPath+"index.html",import.meta.url));
assert.ok(interviewBytes.includes('class="interview-followup"'));
const interviewFetch=globalThis.fetch;let interviewRequests=0;
globalThis.fetch=async(target,options)=>{
 const u=new URL(target);assert.equal(u.origin,"https://www.light-year.space");assert.equal(u.pathname,interviewPath);
 assert.equal(options.method,"HEAD");interviewRequests++;return new Response(null,{status:200,headers:{"content-type":"text/html; charset=utf-8","content-length":String(interviewBytes.length)}});
};
try{
 for(const alias of [interviewPath,interviewPath.slice("/learn".length)]){
  const r=await router.fetch(new Request("https://learn.light-year.space"+alias,{method:"HEAD"}));
  assert.equal(r.status,200);assert.equal(r.headers.get("content-type"),"text/html; charset=utf-8");
  assert.equal(r.headers.get("content-length"),String(interviewBytes.length));assert.equal((await r.arrayBuffer()).byteLength,0);
  for(const host of ["journal","explore","universe","career","epoch","projects"])assert.equal((await router.fetch(new Request("https://"+host+".light-year.space"+alias))).status,404);
 }
 for(const path of ["/english/lessons/interview/private.json","/english/lessons/interview/unknown/","/english-src/interview.html"])assert.equal((await router.fetch(new Request("https://learn.light-year.space"+path))).status,404);
 assert.equal(interviewRequests,2);
}finally{globalThis.fetch=interviewFetch;}
console.log("English interview HEAD, public aliases and private-source denials passed.");

// New SQL market room follows the same public HEAD contract; source internals stay private.
const sqlMarketPath="/learn/sql/market/";
const sqlMarketBytes=readFileSync(new URL(".."+sqlMarketPath+"index.html",import.meta.url));
assert.ok(sqlMarketBytes.includes('id="market-common"'));
const sqlMarketFetch=globalThis.fetch;let marketHeadRequests=0;
globalThis.fetch=async(target,options)=>{
 const u=new URL(target);assert.equal(u.origin,"https://www.light-year.space");assert.equal(u.pathname,sqlMarketPath);
 assert.equal(options.method,"HEAD");marketHeadRequests++;return new Response(null,{status:200,headers:{"content-type":"text/html; charset=utf-8","content-length":String(sqlMarketBytes.length)}});
};
try{
 for(const alias of [sqlMarketPath,sqlMarketPath.slice("/learn".length)]){
  const r=await router.fetch(new Request("https://learn.light-year.space"+alias,{method:"HEAD"}));
  assert.equal(r.status,200);assert.equal(r.headers.get("content-type"),"text/html; charset=utf-8");
  assert.equal(r.headers.get("content-length"),String(sqlMarketBytes.length));assert.equal((await r.arrayBuffer()).byteLength,0);
  for(const host of ["journal","explore","universe","career","epoch","projects"])assert.equal((await router.fetch(new Request("https://"+host+".light-year.space"+alias))).status,404);
 }
 for(const path of ["/sql/market/private.json","/sql/market/unknown/","/sql-src/market.py"])assert.equal((await router.fetch(new Request("https://learn.light-year.space"+path))).status,404);
 assert.equal(marketHeadRequests,2);
}finally{globalThis.fetch=sqlMarketFetch;}
console.log("SQL market public HEAD aliases and private-source denials passed.");

// Market-development path and public blank template: exact GET/HEAD, aliases, other-host and private denials.
const marketPath='/paths/market-development/';
const marketBrief='/files/market-discovery-brief.md';
for(const host of ['journal','explore','learn','universe','epoch','projects']){
 for(const path of [marketPath,marketBrief])assert.equal(originPath(host,path),null);
}
assert.equal(originPath('career','/career'+marketBrief),'/career'+marketBrief);
assert.equal(originPath('career','/career'+marketPath+'index.html'),'/career'+marketPath);
const marketCareerAssets=new Map([
 ['/career'+marketPath,{body:readFileSync(new URL('../career'+marketPath+'index.html',import.meta.url)),type:'text/html; charset=utf-8',methods:['HEAD']}],
 ['/career'+marketBrief,{body:readFileSync(new URL('../career'+marketBrief,import.meta.url)),type:'text/plain; charset=utf-8',methods:['GET','HEAD']}]
]);
const careerMarketFetch=globalThis.fetch;
let careerMarketRequests=0;
globalThis.fetch=async(target,options)=>{
 const u=new URL(target),asset=marketCareerAssets.get(u.pathname);
 assert.equal(u.origin,'https://www.light-year.space');assert.ok(asset);
 assert.ok(asset.methods.includes(options.method));careerMarketRequests++;
 return new Response(options.method==='HEAD'?null:asset.body,{status:200,headers:{'content-type':asset.type,'content-length':String(asset.body.length)}});
};
try{
 for(const [path,asset] of marketCareerAssets) for(const alias of [path,path.slice('/career'.length)]) {
  for(const method of asset.methods) {
   const res=await router.fetch(new Request('https://career.light-year.space'+alias,{method}));
   assert.equal(res.status,200);assert.equal(res.headers.get('content-length'),String(asset.body.length));
   if(method==='GET')assert.deepEqual(Buffer.from(await res.arrayBuffer()),asset.body);
   else assert.equal((await res.arrayBuffer()).byteLength,0);
  }
  for(const host of ['journal','explore','learn','universe','epoch','projects'])assert.equal((await router.fetch(new Request('https://'+host+'.light-year.space'+alias))).status,404);
 }
 assert.equal(careerMarketRequests,6);
}finally{globalThis.fetch=careerMarketFetch;}
console.log('Market development public route and brief GET/HEAD bytes, aliases and privacy passed.');


// Solar Atlas: the old exact edge allowlist missed published observational
// plates and atmospheric/exhibit assets. Exercise both public URL spellings,
// versioned requests, byte identity, content type and strict host/filename scope.
const solarArtPaths = [
  "/sky/observatory.css",
  "/sky/observatory.js",
  "/sky/solar-brush.woff",
  "/sky/FONT-NOTICE.txt",
  "/sky/archives.svg",
  "/sky/distance.svg",
  "/sky/exploration.svg",
  "/sky/observatory.svg",
  "/sky/other-worlds.svg",
  "/sky/planet-earth.svg",
  "/sky/planet-jupiter.svg",
  "/sky/planet-mars.svg",
  "/sky/planet-mercury.svg",
  "/sky/planet-neptune.svg",
  "/sky/planet-saturn.svg",
  "/sky/planet-uranus.svg",
  "/sky/planet-venus.svg",
  "/sky/planetary.svg",
  "/sky/settlement.svg",
  "/sky/world-oceans.svg",
  "/sky/world-rhythm.svg",
  "/sky/world-solar.svg",
  "/plates/observations.css",
  "/plates/earth-thumb.webp",
  "/plates/earth.webp",
  "/plates/jupiter-thumb.webp",
  "/plates/jupiter.webp",
  "/plates/mars-thumb.webp",
  "/plates/mars.webp",
  "/plates/mercury-thumb.webp",
  "/plates/mercury.webp",
  "/plates/neptune-thumb.webp",
  "/plates/neptune.webp",
  "/plates/saturn-thumb.webp",
  "/plates/saturn.webp",
  "/plates/uranus-thumb.webp",
  "/plates/uranus.webp",
  "/plates/venus-thumb.webp",
  "/plates/venus.webp",
  "/worlds/ocean-worlds/exhibit.css",
  "/worlds/ocean-worlds/art/hidden-sea-landscape.webp",
  "/worlds/ocean-worlds/art/hidden-sea-portrait.webp",
  "/settlement/water-loop/exhibit.css",
  "/settlement/water-loop/art/second-life-landscape.webp",
  "/settlement/water-loop/art/second-life-portrait.webp",
  "/planets/energy-balance/exhibit.css",
  "/planets/energy-balance/art/sunlight-ledger-landscape.webp",
  "/planets/energy-balance/art/sunlight-ledger-portrait.webp",
  "/spaceflight/missions/exhibit.css",
  "/spaceflight/missions/art/letters-to-stars-landscape.webp",
  "/spaceflight/missions/art/letters-to-stars-portrait.webp",
];
const solarTypes={css:"text/css; charset=utf-8",js:"application/javascript; charset=utf-8",woff:"font/woff",svg:"image/svg+xml",webp:"image/webp",txt:"text/plain; charset=utf-8"};
const solarFiles=new Map(solarArtPaths.map(path=>{
 const full="/universe"+path,body=readFileSync(new URL(".."+full,import.meta.url));
 return [full,{body,type:solarTypes[path.split(".").at(-1)],query:hashedQuery(full)}];
}));
assert.equal(solarFiles.size,51);
// The actual generated entry and stylesheet references must be admitted,
// not just an abstract mock list. The four scene CSS files and both artwork
// orientations are addressed with their original content-derived versions.
const sceneRooms=[
 ["worlds/ocean-worlds","hidden-sea"],
 ["settlement/water-loop","second-life"],
 ["planets/energy-balance","sunlight-ledger"],
 ["spaceflight/missions","letters-to-stars"]
];
for(const [room,image] of sceneRooms){
 const base="/universe/"+room;
 const html=readFileSync(new URL(".."+base+"/index.html",import.meta.url),"utf8");
 const css=readFileSync(new URL(".."+base+"/exhibit.css",import.meta.url),"utf8");
 assert.ok(html.includes(base+"/exhibit.css"+hashedQuery(base+"/exhibit.css")));
 for(const mode of ["landscape","portrait"]){
  const asset=base+"/art/"+image+"-"+mode+".webp";
  const version=hashedQuery(asset);
  assert.ok(html.includes(asset+version),asset);
  assert.ok(css.includes(asset+version),asset);
 }
}
const solarRoot=readFileSync(new URL("../universe/index.html",import.meta.url),"utf8");
for(const path of ["/universe/sky/observatory.css","/universe/sky/observatory.js"])assert.ok(solarRoot.includes(path+hashedQuery(path)));
const skyStyle=readFileSync(new URL("../universe/sky/observatory.css",import.meta.url),"utf8");
for(const path of solarArtPaths.filter(x=>x.endsWith(".svg")||x.endsWith(".woff")))assert.ok(skyStyle.includes("/universe"+path+hashedQuery("/universe"+path)),path);
for(const name of ["mercury","venus","earth","mars","jupiter","saturn","uranus","neptune"]){
 const html=readFileSync(new URL("../universe/planets/"+name+"/index.html",import.meta.url),"utf8");
 const directory=readFileSync(new URL("../universe/planets/index.html",import.meta.url),"utf8");
 const full="/universe/plates/"+name+".webp",thumb="/universe/plates/"+name+"-thumb.webp";
 assert.ok(html.includes(full+hashedQuery(full)));
 assert.ok(directory.includes(thumb+hashedQuery(thumb)));
}
const solarAssetFetch=globalThis.fetch;
let solarCalls=0;
globalThis.fetch=async(target,options)=>{
 const u=new URL(target),asset=solarFiles.get(u.pathname);
 assert.equal(u.origin,"https://www.light-year.space");assert.ok(asset,u.pathname);
 assert.equal(u.search,asset.query);assert.ok(["GET","HEAD"].includes(options.method));
 solarCalls++;
 return new Response(options.method==="HEAD"?null:asset.body,{status:200,headers:{"content-type":asset.type,"content-length":String(asset.body.length)}});
};
try{
 for(const [full,asset] of solarFiles){
  const pretty=full.slice("/universe".length);
  assert.equal(originPath("universe",full),full);assert.equal(originPath("universe",pretty),full);
  assert.equal(visitorUrl(full+asset.query,"https://www.light-year.space/universe/"),"https://universe.light-year.space"+pretty+asset.query);
  for(const alias of [full,pretty])for(const method of ["GET","HEAD"]){
   const response=await router.fetch(new Request("https://universe.light-year.space"+alias+asset.query,{method}));
   assert.equal(response.status,200,alias);assert.equal(response.headers.get("content-type"),asset.type,alias);
   assert.equal(response.headers.get("content-length"),String(asset.body.length),alias);
   assert.equal(response.headers.get("x-light-year-subdomain"),"universe",alias);
   if(method==="GET")assert.deepEqual(Buffer.from(await response.arrayBuffer()),asset.body,alias);
   else assert.equal((await response.arrayBuffer()).byteLength,0,alias);
  }
  for(const host of ["journal","explore","projects","learn","epoch","career"])
   for(const alias of [full,pretty])assert.equal((await router.fetch(new Request("https://"+host+".light-year.space"+alias+asset.query))).status,404,host+alias);
 }
 for(const path of [
  "/sky/","/sky/private.txt","/sky/observatory.js.bak","/sky/%2e%2e/private.txt",
  "/plates/","/plates/earth.png","/plates/private.json",
  "/worlds/ocean-worlds/art/","/worlds/ocean-worlds/art/README.md","/worlds/ocean-worlds/art/hidden-sea-landscape.png",
  "/settlement/water-loop/art/private.png","/planets/energy-balance/exhibit.css.bak",
  "/spaceflight/missions/art/","/spaceflight/missions/art/README.md","/spaceflight/missions/art/letters-to-stars-landscape.png",
  "/spaceflight/missions/art/letters-to-stars-test.webp","/universe-src/spaceflight-missions.fragment","/universe/test_atlas_browser.py",
  "/atlas/author/","/lost-land-miracles/","/universe/sky/secret.svg"
 ]){
  assert.equal(originPath("universe",path),null,path);
  assert.equal((await router.fetch(new Request("https://universe.light-year.space"+path))).status,404,path);
 }
 assert.equal(solarCalls,solarFiles.size*4);
}finally{globalThis.fetch=solarAssetFetch;}
console.log("Solar Atlas exact 51 artwork, font, observation and exhibit assets: 204 versioned GET/HEAD byte/MIME/length checks, aliases, other-host and private-source denials passed.");
