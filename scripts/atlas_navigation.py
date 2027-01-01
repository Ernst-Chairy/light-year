"""Navigation-only opt-in shared by the Solar and historical atlases."""
from pathlib import Path
import hashlib

ROOT=Path(__file__).resolve().parents[1]

def navigation_assets(*, solar=False):
    def version(path):
        return path+'?v='+hashlib.sha256((ROOT/path[1:]).read_bytes()).hexdigest()[:12]
    # Local layout differs from the other portals; do not style breadcrumbs.
    css="""<style id="atlas-poetic-layout">
html body header[data-poetic-navigation="atlas"][data-poetic-navigation] :is(.site-header,.site-nav){border:0!important;background:transparent!important;box-shadow:none!important}
html body header[data-poetic-navigation="atlas"][data-poetic-navigation].mast{border:0!important;background:transparent!important;box-shadow:none!important}
html:root body header[data-poetic-navigation="atlas"][data-poetic-navigation] nav[aria-label] a{min-height:44px!important;padding:2px 0 8px;justify-content:center;font-family:"Light Year Navigation Tangerine",Georgia,serif!important;font-size:30px!important;font-weight:700;line-height:1.12;letter-spacing:.012em;text-decoration:none!important;white-space:nowrap}
html:root:lang(zh) body header[data-poetic-navigation="atlas"][data-poetic-navigation] nav[aria-label] a{font-family:"Light Year Navigation Brush","KaiTi",serif!important;font-size:25px!important;font-weight:400;line-height:1.2;letter-spacing:.055em}
html:root body header[data-poetic-navigation="atlas"][data-poetic-navigation] nav[aria-label] a[aria-current]{color:#efd2a4!important;text-decoration:none!important}
html:root body header[data-poetic-navigation="atlas"][data-poetic-navigation] nav[aria-label] a:hover{color:#f5dfba!important;text-decoration:none!important}
html body header[data-poetic-navigation="atlas"][data-poetic-navigation] #language{border:0!important;box-shadow:none!important;background:transparent!important;min-height:44px;color:inherit}
html body header[data-poetic-navigation="atlas"][data-poetic-navigation] nav{overflow:visible;flex-wrap:wrap!important}
html body header[data-poetic-navigation="atlas"][data-poetic-navigation] .site-nav{display:flex;justify-content:center;gap:0 clamp(12px,3vw,36px);padding-block:0 5px}
html body header[data-poetic-navigation="atlas"][data-poetic-navigation].mast nav{gap:0 clamp(9px,1.8vw,24px);margin:0}
@media(max-width:1024px){
 html:root body header[data-poetic-navigation="atlas"][data-poetic-navigation] nav[aria-label] a{font-size:27px!important}
 html:root:lang(zh) body header[data-poetic-navigation="atlas"][data-poetic-navigation] nav[aria-label] a{font-size:24px!important}
}
@media(max-width:800px){
 html body header[data-poetic-navigation="atlas"][data-poetic-navigation].mast{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:0 8px;padding-block:7px 3px}
 html body header[data-poetic-navigation="atlas"][data-poetic-navigation].mast nav{grid-area:2/1/3/3;justify-content:center!important;gap:0 clamp(10px,3vw,22px)}
 html body header[data-poetic-navigation="atlas"][data-poetic-navigation].mast #language{grid-area:1/2}
}
@media(max-width:560px){
 html body header[data-poetic-navigation="atlas"][data-poetic-navigation] .site-nav{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:0 4px}
 html body header[data-poetic-navigation="atlas"][data-poetic-navigation] .site-nav[aria-label="Atlas navigation"]{grid-template-columns:repeat(2,minmax(0,1fr))}
 html:root body header[data-poetic-navigation="atlas"][data-poetic-navigation] nav[aria-label] a{font-size:25px!important}
 html:root:lang(zh) body header[data-poetic-navigation="atlas"][data-poetic-navigation] nav[aria-label] a{font-size:22px!important;letter-spacing:.02em}
 html body header[data-poetic-navigation="atlas"][data-poetic-navigation].mast nav{display:flex!important;justify-content:center!important;gap:0 6px!important}
 html:root body header[data-poetic-navigation="atlas"][data-poetic-navigation].mast nav[aria-label] a{flex:0 0 calc((100% - 12px)/3);max-width:calc((100% - 12px)/3)}
}
@media(max-width:360px){
 html:root body header[data-poetic-navigation="atlas"][data-poetic-navigation] nav[aria-label] a{font-size:23px!important}
 html:root:lang(zh) body header[data-poetic-navigation="atlas"][data-poetic-navigation] nav[aria-label] a{font-size:21px!important}
}
</style>"""
    if solar:
        anchor=' html:root body header[data-poetic-navigation="atlas"][data-poetic-navigation] nav[aria-label] a{font-size:25px!important}'
        fallback=""" /* The decorative webfonts can arrive late or be unavailable. Keep the
    same grid, but allow a wider fallback typeface to wrap within its cell. */
 html:root body header[data-poetic-navigation="atlas"][data-poetic-navigation] .site-nav{min-width:0}
 html:root body header[data-poetic-navigation="atlas"][data-poetic-navigation] .site-nav a{
   min-width:0;max-width:100%;white-space:normal!important;text-align:center;overflow-wrap:anywhere;
 }
 html:root body header[data-poetic-navigation="atlas"][data-poetic-navigation] .site-nav a span{
   min-width:0;max-width:100%;white-space:normal!important;overflow-wrap:anywhere;
 }
"""
        css=css.replace(anchor, fallback+anchor, 1)
    return f'<link rel="stylesheet" href="{version("/home/poetic-navigation.css")}"><script defer src="{version("/home/poetic-navigation.js")}"></script>'+css
