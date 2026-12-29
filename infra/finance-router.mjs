// Dedicated read-only route to the independent public GitHub Pages project.
// No bindings, no credential forwarding, no access to other repos or hosts.
const HOST = 'finance.light-year.space';
const ORIGIN = 'https://ernst-chairy.github.io/market-atlas';
const pages = new Set(['/', '/flows/', '/methodology/']);
const assets = new Set(['/assets/site.css','/assets/lang.mjs','/assets/flows.mjs','/assets/flow-ui.mjs']);
const response = (message, status) => new Response(message,{status,headers:{'content-type':'text/plain; charset=utf-8','cache-control':'no-store'}});
export function publicPath(path) {
  if (/%|\\|\.\./.test(path)) return null;
  if (assets.has(path)) return path;
  const canonical=path.replace(/\/index\.html$/, '/').replace(/([^/])$/, '$1/');
  return pages.has(canonical)?canonical:null;
}
export default {async fetch(request) {
  const url = new URL(request.url);
  if (url.hostname!==HOST) return response('Not found',404);
  if (!['GET','HEAD'].includes(request.method)) return response('Method not allowed',405);
  const path=publicPath(url.pathname);
  if (!path) return response('Not found',404);
  if (url.protocol!=='https:' || url.pathname!==path) {
    url.protocol='https:';url.pathname=path;
    return Response.redirect(url.href,308);
  }
  const headers=new Headers();
  for(const name of ['accept','if-none-match','if-modified-since']) {
    const value=request.headers.get(name);if(value)headers.set(name,value);
  }
  let result;
  try {result=await fetch(ORIGIN+path,{method:request.method,headers,redirect:'manual'});}
  catch {return response('Market Atlas origin unavailable',502);}
  if(result.status>=300&&result.status<400&&result.status!==304) return response('Unexpected origin redirect',502);
  const safe = new Response(result.body,result);
  safe.headers.delete('set-cookie');
  safe.headers.delete('location');
  safe.headers.set('X-Light-Year-Subdomain','finance');
  safe.headers.set('X-Content-Type-Options','nosniff');
  safe.headers.set('Referrer-Policy','strict-origin-when-cross-origin');
  safe.headers.set('Content-Security-Policy',"default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'none'");
  return safe;
}};
