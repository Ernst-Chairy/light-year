// Active host-retaining static router. GitHub Pages remains the only origin.
// A route must be configured for an exact host before this router is used.
const DOMAIN = "light-year.space";
const ORIGIN = "https://www." + DOMAIN;
export const destinations = {
  journal: "/blog/", explore: "/explore/", projects: "/projects/",
  learn: "/learn/", universe: "/universe/", epoch: "/epoch/", career: "/career/"
};
const shared = /^\/(?:home|lab|css|js|fancybox|favicon\.ico)\//;
// The seven public navigation assets are also explicitly available in the
// restrictive Career host. Do not expand its private route surface.
const poeticNavigationAssets = new Set(["/home/poetic-navigation.css","/home/poetic-navigation.js","/home/type/navigation-brush.woff","/home/type/navigation-tangerine.woff2","/home/type/navigation-brush-OFL.txt","/home/type/navigation-tangerine-OFL.txt","/home/type/navigation-font-NOTICE.txt"]);
const journalPaths = /^\/(?:20\d\d\/|archives\/|tags\/|second-page\/)/;
const explorePaths = /^\/(?:orrery|harbor|postcards)\//;
// Matchday is a closed, public-only room, with two genuine native editions.
const matchdayPages = new Set(["/matchday/","/matchday/zh/","/matchday/calendar/","/matchday/zh/calendar/","/matchday/season/","/matchday/zh/season/","/matchday/archive/","/matchday/zh/archive/","/matchday/city/","/matchday/zh/city/","/matchday/united/","/matchday/zh/united/"]);
const matchdayPaths = new Set([...matchdayPages,...[...matchdayPages].map(p=>p+"index.html"),"/matchday/stadium.webp","/matchday/city.webp","/matchday/united.webp","/matchday/fixtures.json","/matchday/match-details.json","/matchday/style.css","/matchday/app.js","/matchday/records.js","/matchday/calendar.svg","/matchday/season.svg","/matchday/archive.svg","/matchday/calendar.webp","/matchday/calendar-lights.webp","/matchday/season.webp","/matchday/archive.webp","/matchday/archive-memory.webp","/matchday/home-dual-lights.webp","/matchday/type/matchday-title-brush.woff","/matchday/type/ZhiMangXing-OFL.txt","/matchday/type/NOTICE.txt","/matchday/club-names.zh-CN.js"]);
const learnOriginPaths = /^\/learn\/(?:index\.html|portal\.css|portal\.js|learn\.css|learn\.js|(?:non-life|japanese|english)(?:\/(?:index\.html|course\.css|course\.js)?)?)?$/;
const learnCoursePaths = /^\/(?:non-life|japanese|english)(?:\/(?:index\.html|course\.css|course\.js)?)?$/;

// The non-life course is now a fixed hierarchy, not an open directory proxy.
// Exact published pages only, including their slashless and index aliases.
const nonLifePages = new Set([
  "/non-life/models/", "/non-life/models/frequency/", "/non-life/models/severity/",
  "/non-life/models/contract/", "/non-life/models/aggregate/", "/non-life/models/simulation/",
  "/non-life/inference/", "/non-life/inference/mle/", "/non-life/inference/fit/",
  "/non-life/inference/bayes/", "/non-life/ratemaking/", "/non-life/ratemaking/utility/",
  "/non-life/ratemaking/rating/", "/non-life/credibility/", "/non-life/credibility/limited/",
  "/non-life/credibility/buhlmann/", "/non-life/practice/", "/non-life/tools/", "/non-life/revision/"
]);
nonLifePages.add("/non-life/chapters/");
nonLifePages.add("/non-life/credibility/buhlmann/formulas/");
nonLifePages.add("/non-life/credibility/buhlmann/practice/");
nonLifePages.add("/non-life/credibility/limited/formulas/");
nonLifePages.add("/non-life/credibility/limited/lab/");
nonLifePages.add("/non-life/credibility/limited/practice/");
nonLifePages.add("/non-life/inference/bayes/formulas/");
nonLifePages.add("/non-life/inference/bayes/lab/");
nonLifePages.add("/non-life/inference/bayes/practice/");
nonLifePages.add("/non-life/inference/bayes/prediction/");
nonLifePages.add("/non-life/inference/fit/formulas/");
nonLifePages.add("/non-life/inference/fit/lab/");
nonLifePages.add("/non-life/inference/fit/practice/");
nonLifePages.add("/non-life/inference/mle/formulas/");
nonLifePages.add("/non-life/inference/mle/practice/");
nonLifePages.add("/non-life/models/aggregate/formulas/");
nonLifePages.add("/non-life/models/aggregate/practice/");
nonLifePages.add("/non-life/models/contract/formulas/");
nonLifePages.add("/non-life/models/contract/lab/");
nonLifePages.add("/non-life/models/contract/practice/");
nonLifePages.add("/non-life/models/frequency/formulas/");
nonLifePages.add("/non-life/models/frequency/lab/");
nonLifePages.add("/non-life/models/frequency/practice/");
nonLifePages.add("/non-life/models/severity/formulas/");
nonLifePages.add("/non-life/models/severity/lab/");
nonLifePages.add("/non-life/models/severity/normal/");
nonLifePages.add("/non-life/models/severity/practice/");
nonLifePages.add("/non-life/models/simulation/formulas/");
nonLifePages.add("/non-life/models/simulation/practice/");
nonLifePages.add("/non-life/ratemaking/rating/formulas/");
nonLifePages.add("/non-life/ratemaking/rating/practice/");
nonLifePages.add("/non-life/ratemaking/rating/rate-level/");
nonLifePages.add("/non-life/ratemaking/utility/formulas/");
nonLifePages.add("/non-life/ratemaking/utility/practice/");
const nonLifeAssets = new Set(["/non-life/math.woff2", "/non-life/math-font-LICENSE.txt",
  "/non-life/katex/LICENSE.txt",
  "/non-life/katex/FONT-LICENSE.txt",
  "/non-life/katex/fonts/KaTeX_AMS-Regular.woff2",
  "/non-life/katex/fonts/KaTeX_Caligraphic-Bold.woff2",
  "/non-life/katex/fonts/KaTeX_Caligraphic-Regular.woff2",
  "/non-life/katex/fonts/KaTeX_Fraktur-Bold.woff2",
  "/non-life/katex/fonts/KaTeX_Fraktur-Regular.woff2",
  "/non-life/katex/fonts/KaTeX_Main-Bold.woff2",
  "/non-life/katex/fonts/KaTeX_Main-BoldItalic.woff2",
  "/non-life/katex/fonts/KaTeX_Main-Italic.woff2",
  "/non-life/katex/fonts/KaTeX_Main-Regular.woff2",
  "/non-life/katex/fonts/KaTeX_Math-BoldItalic.woff2",
  "/non-life/katex/fonts/KaTeX_Math-Italic.woff2",
  "/non-life/katex/fonts/KaTeX_SansSerif-Bold.woff2",
  "/non-life/katex/fonts/KaTeX_SansSerif-Italic.woff2",
  "/non-life/katex/fonts/KaTeX_SansSerif-Regular.woff2",
  "/non-life/katex/fonts/KaTeX_Script-Regular.woff2",
  "/non-life/katex/fonts/KaTeX_Size1-Regular.woff2",
  "/non-life/katex/fonts/KaTeX_Size2-Regular.woff2",
  "/non-life/katex/fonts/KaTeX_Size3-Regular.woff2",
  "/non-life/katex/fonts/KaTeX_Size4-Regular.woff2",
  "/non-life/katex/fonts/KaTeX_Typewriter-Regular.woff2",
  "/non-life/katex/katex.min.css"
]);
function nonLifePath(pathname) {
  const publicPath=pathname.startsWith("/learn/") ? pathname.slice("/learn".length) : pathname;
  if (nonLifeAssets.has(publicPath)) return publicPath;
  const page=publicPath.replace(/\/index\.html$/, "/").replace(/([^/])$/, "$1/");
  return nonLifePages.has(page)?page:null;
}

// Japanese study rooms are explicit exact routes, not an open directory proxy.
const japanesePages = new Set([
  "/japanese/kana/", "/japanese/lessons/", "/japanese/lessons/greetings/",
  "/japanese/lessons/introductions/", "/japanese/lessons/clarification/",
  "/japanese/lessons/particles/", "/japanese/lessons/verbs/", "/japanese/lessons/daily-schedule/", "/japanese/lessons/directions/", "/japanese/lessons/appointments/",
  "/japanese/practice/", "/japanese/practice/grammar/", "/japanese/roadmap/"
]);
const japaneseDirectionsAssets = new Set(["/japanese/lessons/directions/directions.css","/japanese/lessons/directions/directions.js"]);
function japanesePath(pathname) {
  const publicPath=pathname.startsWith("/learn/") ? pathname.slice("/learn".length) : pathname;
  if (japaneseDirectionsAssets.has(publicPath)) return publicPath;
  const page=publicPath.replace(/\/index\.html$/, "/").replace(/([^/])$/, "$1/");
  return japanesePages.has(page)?page:null;
}

// English reading rooms are exact public routes.
const englishPages = new Set([
  "/english/lessons/", "/english/lessons/introduction/", "/english/lessons/opinion/",
  "/english/lessons/project-update/", "/english/lessons/data-brief/", "/english/lessons/listen-retell/", "/english/lessons/interview/",
  "/english/practice/", "/english/roadmap/"
]);
const englishListenAssets = new Set(["/english/lessons/listen-retell/listen-retell.css","/english/lessons/listen-retell/listen-retell.js"]);
function englishPath(pathname) {
  const publicPath=pathname.startsWith("/learn/") ? pathname.slice("/learn".length) : pathname;
  if (englishListenAssets.has(publicPath)) return publicPath;
  const page=publicPath.replace(/\/index\.html$/, "/").replace(/([^/])$/, "$1/");
  return englishPages.has(page)?page:null;
}

// Explicit spreadsheet lessons and fictional CSV downloads.
const excelPages=new Set(["/excel/","/excel/cleaning/","/excel/analysis/","/excel/resources/","/excel/market/"]);
const excelAssets=new Set(["/excel/course.css","/excel/course.js","/excel/folio.css","/excel/folio.js","/excel/files/orders.csv","/excel/files/products.csv","/excel/files/commercial-excel-practice.xlsx","/excel/files/commercial-excel-reference.xlsx","/excel/files/market-excel-practice.xlsx","/excel/files/market-excel-reference.xlsx"]);
function excelPath(pathname){
  const publicPath=pathname.startsWith("/learn/") ? pathname.slice("/learn".length) : pathname;
  if(excelAssets.has(publicPath))return publicPath;
  const page=publicPath.replace(/\/index\.html$/,"/").replace(/([^/])$/,"$1/");
  return excelPages.has(page)?page:null;
}
// Exact public project management lessons and fictional practice data.
const pmPages=new Set(["/project-management/","/project-management/planning/","/project-management/control/","/project-management/evidence/"]);
const pmAssets=new Set(["/project-management/course.css","/project-management/course.js","/project-management/files/tasks.csv","/project-management/files/budget.csv","/project-management/files/expenses.csv","/project-management/files/risks.csv","/project-management/files/pm-evidence-practice.xlsx","/project-management/files/pm-evidence-reference.xlsx"]);
function pmPath(pathname){
  const publicPath=pathname.startsWith("/learn/") ? pathname.slice("/learn".length) : pathname;
  if(pmAssets.has(publicPath))return publicPath;
  const page=publicPath.replace(/\/index\.html$/,"/").replace(/([^/])$/,"$1/");
  return pmPages.has(page)?page:null;
}
// Exact SQL lesson pages and local, synthetic practice downloads.
const sqlPages=new Set(["/sql/","/sql/basics/","/sql/joins/","/sql/analysis/","/sql/quarterly/","/sql/market/"]);
const sqlAssets=new Set(["/sql/course.css","/sql/course.js","/sql/files/rollout.sql","/sql/files/answers.sql","/sql/files/run_sql.py","/sql/files/quarterly.sql","/sql/files/quarterly-answers.sql","/sql/files/quarterly-brief.md","/sql/files/market.sql","/sql/files/market-answers.sql"]);
function sqlPath(pathname){
  const publicPath=pathname.startsWith("/learn/") ? pathname.slice("/learn".length) : pathname;
  if(sqlAssets.has(publicPath))return publicPath;
  const page=publicPath.replace(/\/index\.html$/,"/").replace(/([^/])$/,"$1/");
  return sqlPages.has(page)?page:null;
}
// Exact Python teaching pages; the archive contains only synthetic sample files and code.
const pythonPages=new Set(["/python/","/python/basics/","/python/quality/","/python/report/","/python/market/"]);
const pythonAssets=new Set(["/python/course.css","/python/course.js","/python/files/python-practice.zip","/python/files/python-market-evidence.zip"]);
function pythonPath(pathname){
 const publicPath=pathname.startsWith("/learn/")?pathname.slice("/learn".length):pathname;
 if(pythonAssets.has(publicPath))return publicPath;
 const page=publicPath.replace(/\/index\.html$/,"/").replace(/([^/])$/,"$1/");
 return pythonPages.has(page)?page:null;
}
// Exact Power BI teaching pages; the archive contains only synthetic sample files and code.
const powerbiPages=new Set(["/power-bi/","/power-bi/model/","/power-bi/measures/","/power-bi/dashboard/","/power-bi/quarterly/"]);
const powerbiAssets=new Set(["/power-bi/course.css","/power-bi/course.js","/power-bi/files/powerbi-practice.zip","/power-bi/files/powerbi-quarterly.zip","/power-bi/quarterly.css","/power-bi/quarterly.js"]);
function powerbiPath(pathname){
 const publicPath=pathname.startsWith("/learn/")?pathname.slice("/learn".length):pathname;
 if(powerbiAssets.has(publicPath))return publicPath;
 const page=publicPath.replace(/\/index\.html$/,"/").replace(/([^/])$/,"$1/");
 return powerbiPages.has(page)?page:null;
}
// Market evidence lab, exact pages and licensed public WDI practice package only.
const marketEntryPages=new Set(["/market-entry/","/market-entry/macro/","/market-entry/trade/","/market-entry/financial-model/","/market-entry/working-capital/"]);
const marketEntryAssets=new Set(["/market-entry/course.css","/market-entry/course.js","/market-entry/files/market-entry-practice.zip","/market-entry/files/working-capital-reference.csv"]);
function marketEntryPath(pathname){
 const publicPath=pathname.startsWith("/learn/")?pathname.slice("/learn".length):pathname;
 if(marketEntryAssets.has(publicPath))return publicPath;
 const page=publicPath.replace(/\/index\.html$/,"/").replace(/([^/])$/,"$1/");
 return marketEntryPages.has(page)?page:null;
}
// Independent, read-only career skill roadmap (not a calendar or applicant tracker).
const roadmapPages=new Set(["/career-roadmap/","/career-roadmap/week-1/","/career-roadmap/week-2/","/career-roadmap/week-3/","/career-roadmap/week-4/"]);
const roadmapAssets=new Set(["/career-roadmap/roadmap.css","/career-roadmap/roadmap.js"]);
function roadmapPath(pathname){
 const publicPath=pathname.startsWith("/learn/")?pathname.slice("/learn".length):pathname;
 if(roadmapAssets.has(publicPath))return publicPath;
 const page=publicPath.replace(/\/index\.html$/,"/").replace(/([^/])$/,"$1/");
 return roadmapPages.has(page)?page:null;
}
const careerOriginPaths = new Set(["/career/","/career","/career/index.html","/career/career.css","/career/career.js"]);

// Public practice materials only. Unknown paths must not reach the origin.
const careerPages = new Set(["/paths/","/projects/","/projects/profile/","/cases/","/paths/project/","/paths/management/","/paths/bi/","/paths/finance/","/paths/market-development/","/cases/rollout/","/cases/margin/","/cases/global-e-bridge/","/cases/sea-market-screen/","/cases/business-performance/","/cases/market-entry-project/","/evidence/","/jobs/","/jobs/briefings/","/jobs/discover/"]);
const careerFiles = new Set(["/cases/global-e-bridge/bridge.css","/cases/global-e-bridge/bridge.js","/cases/sea-market-screen/screen.css","/cases/sea-market-screen/screen.js","/files/channel-ledger.csv","/files/rollout-tasks.csv","/files/reconcile.sql","/files/decision-note.md","/files/analysis-brief.md","/files/evidence-brief.md","/files/market-discovery-brief.md","/jobs/jobs.css","/jobs/jobs.js","/jobs/discover/discover.css","/jobs/discover/discover.js","/media/career-night-lighthouse.webp","/media/voyage-home.js","/media/career-directories.css","/cases/business-performance/README.md","/cases/business-performance/analyze.py","/cases/business-performance/annual-sec-facts.csv","/cases/business-performance/business-performance.xlsx","/cases/business-performance/company-annual.csv","/cases/business-performance/company-kpis.csv","/cases/business-performance/company-period-extra.csv","/cases/business-performance/company-quarter.csv","/cases/business-performance/company-ytd.csv","/cases/business-performance/europe-demand.csv","/cases/business-performance/growth-bridges.csv","/cases/business-performance/market-coverage.csv","/cases/business-performance/market-screen.csv","/cases/business-performance/queries.sql","/cases/business-performance/report.md","/cases/business-performance/source-audit.json","/cases/business-performance/summary.json","/cases/market-entry-project/analysis.sql","/cases/market-entry-project/case.css","/cases/market-entry-project/executive-brief.md","/cases/market-entry-project/growth-volatility.png","/cases/market-entry-project/growth-volatility.svg","/cases/market-entry-project/lpi-data.csv","/cases/market-entry-project/manufacturing-trend.png","/cases/market-entry-project/manufacturing-trend.svg","/cases/market-entry-project/market-data.csv","/cases/market-entry-project/market-entry-review.pptx","/cases/market-entry-project/market-frontier.png","/cases/market-entry-project/market-frontier.svg","/cases/market-entry-project/market-model.xlsx","/cases/market-entry-project/market-summary.csv","/cases/market-entry-project/milestones.csv","/cases/market-entry-project/port-traffic.png","/cases/market-entry-project/port-traffic.svg","/cases/market-entry-project/project-evidence.csv","/cases/market-entry-project/reproduce.py","/cases/market-entry-project/research-pack.zip","/cases/market-entry-project/sector-analysis.csv","/cases/market-entry-project/sector-evidence.csv","/cases/market-entry-project/vietnam-sector.png","/cases/market-entry-project/vietnam-sector.svg"]);
function careerResource(path) {
  const part = path.startsWith("/career/") ? path.slice("/career".length) : path;
  if (careerFiles.has(part)) return part;
  const normalized = part.replace(/\/index\.html$/, "/").replace(/([^/])$/, "$1/");
  // The shared Chinese navigation helper treats /projects/ as a portal root.
  // On Career this is the bilingual project gallery, not the Projects subdomain.
  // Keep the exact legacy alias valid without exposing any other nested resources.
  if (normalized === "/projects/zh/") return "/projects/";
  return careerPages.has(normalized) || /^\/jobs\/briefings\/20\d{2}-\d{2}-\d{2}\/$/.test(normalized) ? normalized : null;
}
// Exact public Solar Atlas hierarchy; never expose scripts, source fragments or arbitrary paths.
const universePages = new Set(["/", "/scale/", "/planets/", "/planets/mercury/", "/planets/venus/", "/planets/earth/", "/planets/mars/", "/planets/jupiter/", "/planets/saturn/", "/planets/uranus/", "/planets/neptune/", "/planets/compare/", "/planets/energy-balance/", "/planets/seasons/", "/worlds/", "/worlds/moons/", "/worlds/moons/resonance/", "/worlds/ocean-worlds/", "/worlds/sun-weather/", "/spaceflight/", "/spaceflight/updates/", "/spaceflight/launchers/", "/spaceflight/missions/", "/spaceflight/history/", "/settlement/", "/settlement/environments/", "/settlement/water-loop/", "/sources/", "/light-time/"]);
const universeAssets = new Set(["/atlas.css","/atlas.js","/atlas-legacy.js","/light-time/light-time.css","/light-time/light-time.js","/sun-weather.css","/sun-weather.js","/planets/seasons/seasons.css","/planets/seasons/seasons.js","/worlds/moons/resonance/resonance.css","/worlds/moons/resonance/resonance.js"]);
// Exact published Solar Atlas scenery, observational plates and page exhibits.
// The earlier Pages-origin assets were omitted from the edge allowlist;
// retain the fixed public files, never grant a whole directory or source path.
const universeArtAssets = new Set([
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
]);
function universeResource(path) {
  const part = path.startsWith("/universe/") ? path.slice("/universe".length) : path;
  if (universeAssets.has(part) || universeArtAssets.has(part)) return part;
  const normalized = part.replace(/\/index\.html$/, "/").replace(/([^/])$/, "$1/");
  return universePages.has(normalized) ? normalized : null;
}
const epochPages = new Set(["/", "/chronicle/", "/chronicle/fragile-peace/", "/chronicle/global-capital/", "/chronicle/great-war/", "/chronicle/nations/", "/chronicle/restoration/", "/chronicle/revolution/", "/dossiers/", "/dossiers/citizenship/", "/dossiers/east-asia/", "/dossiers/fiscal-power/", "/dossiers/infrastructure-and-empire/", "/dossiers/institutions-of-peace/", "/dossiers/labor-and-insurance/", "/dossiers/parliamentary-power/", "/dossiers/haiti-sovereignty/", "/dossiers/zollverein/", "/dossiers/meiji-land-tax/", "/dossiers/postal-union/", "/method/", "/sources/"]);
const epochAssets = new Set(["/atlas.css","/atlas.js","/atlas-legacy.js"]);
function epochResource(path) {
  const part=path.startsWith("/epoch/")?path.slice("/epoch".length):path;
  if (epochAssets.has(part)) return part;
  const normalized=part.replace(/\/index\.html$/, "/").replace(/([^/])$/, "$1/");
  return epochPages.has(normalized)?normalized:null;
}
function hostKey(host) {
  return Object.keys(destinations).find(key => host === key + "." + DOMAIN);
}
function allowedPagePath(key, path) {
  if (path === destinations[key]+"zh/" || path === destinations[key]+"zh/index.html") return true;
  if (key === "learn") return learnOriginPaths.test(path) || (path.startsWith("/learn/") && (nonLifePath(path)!==null || japanesePath(path)!==null || englishPath(path)!==null || excelPath(path)!==null || pmPath(path)!==null || sqlPath(path)!==null || pythonPath(path)!==null || powerbiPath(path)!==null || marketEntryPath(path)!==null || roadmapPath(path)!==null));
  if (key === "career") return careerOriginPaths.has(path) || (path.startsWith("/career/") && careerResource(path)!==null);
  if (key === "universe") return path.startsWith("/universe/") && universeResource(path)!==null;
  if (key === "epoch") return path.startsWith("/epoch/") && epochResource(path)!==null;
  return path.startsWith(destinations[key]) ||
    (key === "journal" && (journalPaths.test(path) || path === "/atom.xml")) ||
    (key === "explore" && (explorePaths.test(path) || matchdayPaths.has(path)));
}
export function originPath(key, pathname) {
  if (!Object.hasOwn(destinations,key)) return null;
  if (/%(?:2e|2f|5c)/i.test(pathname)) return null;
  if (poeticNavigationAssets.has(pathname) || pathname === "/home/copyright.js") return pathname;
  if (pathname === "/") return destinations[key];
  if (["/zh","/zh/","/zh/index.html", destinations[key]+"zh/",destinations[key]+"zh/index.html"].includes(pathname))
    return destinations[key] + "zh/";
  if (pathname === destinations[key].slice(0,-1)) return destinations[key];
  if (key === "explore" && matchdayPages.has(pathname + "/")) return pathname + "/";
  if (key === "career") {
    // The new subdomain is an exact public guide, never a private workbench.
    if (["/home/star.svg","/home/design.css","/home/type/cormorant.woff","/home/secondary-gateway.js","/home/exhibits.css"].includes(pathname)) return pathname;
    const resource = careerResource(pathname);
    if (resource) return "/career"+resource;
    if (careerOriginPaths.has(pathname)) return pathname;
    if (["/index.html","/career.css","/career.js"].includes(pathname)) return "/career" + pathname;
    return null;
  }
  if (key === "universe") {
    if (shared.test(pathname)) return pathname;
    const resource=universeResource(pathname);
    return resource ? "/universe"+resource : null;
  }
  if (key === "epoch") {
    if (shared.test(pathname)) return pathname;
    const resource=epochResource(pathname);
    return resource?"/epoch"+resource:null;
  }
  if (shared.test(pathname)) return pathname;
  if (key === "learn") {
    // Only the published portal and exact public course assets are routed.
    // Existing /learn/ paths remain valid; public pretty paths are /non-life/, /japanese/ and /english/.
    const nonLife=nonLifePath(pathname);
    if (nonLife) return "/learn"+nonLife;
    const japanese=japanesePath(pathname);
    if (japanese) return "/learn"+japanese;
    const english=englishPath(pathname);
    if (english) return "/learn"+english;
    const excel=excelPath(pathname);
    if (excel) return "/learn"+excel;
    const pm=pmPath(pathname);
    if (pm) return "/learn"+pm;
    const sql=sqlPath(pathname);
    if (sql) return "/learn"+sql;
    const python=pythonPath(pathname);
    if (python) return "/learn"+python;
    const bi=powerbiPath(pathname);
    if (bi) return "/learn"+bi;
    const marketEntry=marketEntryPath(pathname);
    if (marketEntry) return "/learn"+marketEntry;
    const roadmap=roadmapPath(pathname);
    if (roadmap) return "/learn"+roadmap;
    if (learnCoursePaths.test(pathname)) return "/learn" + (["/non-life","/japanese","/english"].includes(pathname) ? pathname+"/" : pathname);
    if (learnOriginPaths.test(pathname)) return ["/learn/non-life","/learn/japanese","/learn/english"].includes(pathname) ? pathname+"/" : pathname;
    if (["/portal.css","/portal.js","/learn.css","/learn.js"].includes(pathname)) return "/learn" + pathname;
    return null;
  }
  // Collection landing pages share exactly these two public UI assets.
  if ((key === "explore" || key === "projects") && ["/blog/blog.css","/blog/blog.js"].includes(pathname)) return pathname;
  if (allowedPagePath(key, pathname)) {
    // Do not publish internal raw content source or metadata on journal host.
    if (pathname.startsWith("/blog/content/") || pathname === "/blog/posts.json") return null;
    return pathname;
  }
  // Relative references loaded from a subdomain's root (e.g. atlas.css).
  // Limit to simple static filenames; no arbitrary repository-path proxying.
  if (/^\/[a-zA-Z0-9_-]+\.(?:css|js|mjs|svg|png|webp|jpg|jpeg|woff2?|json)$/.test(pathname))
    return destinations[key] + pathname.slice(1);
  return null;
}
export function visitorUrl(value, originBase) {
  if (!value || value.startsWith("#") || /^(?:mailto|tel|javascript|data):/i.test(value)) return null;
  let link;
  try { link = new URL(value, originBase); } catch { return null; }
  if (![DOMAIN, "www." + DOMAIN].includes(link.hostname) || link.protocol !== "https:") return null;
  const key = Object.keys(destinations).find(k => allowedPagePath(k, link.pathname));
  if (key) {
    link.hostname = key + "." + DOMAIN;
    if (link.pathname === destinations[key]+"zh/" || link.pathname === destinations[key]+"zh/index.html") link.pathname = "/zh/";
    else if (link.pathname === destinations[key] || (key === "learn" && link.pathname === "/learn/index.html") || (key === "career" && ["/career","/career/index.html"].includes(link.pathname))) link.pathname = "/";
    else if (key === "career" && careerResource(link.pathname)) link.pathname = careerResource(link.pathname);
    else if (key === "universe" && universeResource(link.pathname)) link.pathname = universeResource(link.pathname);
    else if (key === "epoch" && epochResource(link.pathname)) link.pathname = epochResource(link.pathname);
    else if (key === "learn" && /^\/learn\/(?:non-life|japanese|english|excel|project-management|sql|python|power-bi|market-entry|career-roadmap)(?:\/|$)/.test(link.pathname)) {
      link.pathname = nonLifePath(link.pathname) || japanesePath(link.pathname) || englishPath(link.pathname) || excelPath(link.pathname) || pmPath(link.pathname) || sqlPath(link.pathname) || pythonPath(link.pathname) || powerbiPath(link.pathname) || marketEntryPath(link.pathname) || roadmapPath(link.pathname) || link.pathname.slice("/learn".length);
      if (["/non-life","/non-life/index.html","/japanese","/japanese/index.html","/english","/english/index.html"].includes(link.pathname)) link.pathname = link.pathname.replace(/\/index\.html$/,"/").replace(/([^/])$/,"$1/");
    }
  } else link.hostname = "www." + DOMAIN;
  return link.href;
}
function response(text, status) {
  return new Response(text, {status, headers:{"content-type":"text/plain; charset=utf-8","cache-control":"no-store"}});
}
export default {
  async fetch(request) {
    const incoming = new URL(request.url);
    const key = hostKey(incoming.hostname);
    if (!key) return response("Not found",404);
    if (!["GET","HEAD"].includes(request.method)) return response("Method not allowed",405);
    if (incoming.protocol !== "https:") { incoming.protocol="https:"; return Response.redirect(incoming.href,308); }
    const path = originPath(key,incoming.pathname);
    if (!path) return response("Not found",404);
    const target = new URL(ORIGIN);
    target.pathname = path; target.search = incoming.search;
    // Avoid forwarding credentials or user cookies; this is public static content.
    const headers = new Headers();
    for (const name of ["accept","accept-language","range","if-none-match","if-modified-since"]) {
      const val = request.headers.get(name); if (val) headers.set(name,val);
    }
    const result = await fetch(target.href,{method:request.method,headers,redirect:"manual"});
    if (result.status >= 300 && result.status < 400 && result.status !== 304) {
      const location = result.headers.get("location");
      if (!location) return response("Origin redirect without location",502);
      const mapped = visitorUrl(location,target.href);
      if (!mapped) return response("Unexpected origin redirect",502);
      // A self redirect indicates an incorrect origin deployment, not a loop.
      if (mapped === incoming.href) return response("Origin redirect loop",502);
      return Response.redirect(mapped,result.status);
    }
    const safe = new Response(result.body,result);
    safe.headers.delete("set-cookie");
    safe.headers.set("X-Light-Year-Subdomain",key);
    // Serve the exact new public practice archive as an attachment, even when
    // a browser handles an intercepted download as a normal navigation.
    if(key==="learn" && path==="/learn/python/files/python-market-evidence.zip" && result.status===200){
      safe.headers.set("Content-Disposition",'attachment; filename="python-market-evidence.zip"');
    }

    if (request.method==="HEAD" || result.status!==200 || !result.headers.get("content-type")?.includes("text/html")) return safe;
    // Links to other collections move to their own verified domains; shared
    // static assets keep same-origin paths and are served above.
    const linkRewrite = { element(el) {
      const href = el.getAttribute("href"); const next = visitorUrl(href,target.href);
      if (next) el.setAttribute("href",next);
    }};
    const assetRewrite = attr => ({element(el) {
      const src=el.getAttribute(attr);
      if (!src || /^(#|data:|https?:|\/\/)/i.test(src)) return;
      // Resolve page-relative files at the GitHub Pages path.
      try { const u=new URL(src,target.href); el.setAttribute(attr,u.pathname+u.search+u.hash); } catch {}
    }});
    return new HTMLRewriter()
      .on("a[href]",linkRewrite)
      .on("link[rel=canonical]",linkRewrite)
      .on("link[rel=alternate]",linkRewrite)
      .on("link[rel=stylesheet]",assetRewrite("href"))
      .on("script[src]",assetRewrite("src"))
      .on("img[src]",assetRewrite("src"))
      .transform(safe);
  }
};
