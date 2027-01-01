// Rounded NASA NSSDCA source inputs are kept in the readable reference table.
// Model: frozen solar declination; point Sun and spherical geometric horizon.
(() => {
  "use strict";
  const $ = id => document.getElementById(id);
  const root = $("seasons");
  if (!root) return;
  const world = $("season-world"), latitude = $("season-lat"), angle = $("season-angle");
  const rows = [...root.querySelectorAll("[data-season-world]")];
  const worlds = Object.fromEntries(rows.map(row => [row.dataset.seasonWorld, {
    tilt: Number(row.dataset.tilt), solarDay: Number(row.dataset.solarDay),
    year: Number(row.dataset.year), kind: row.dataset.kind
  }]));
  const R = Math.PI / 180, EPS = 1e-12;
  const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));
  const geometricTilt = tilt => Math.min(tilt, 180 - tilt);
  const declination = (tilt, ls) => Math.asin(Math.sin(geometricTilt(tilt) * R) * Math.sin(ls * R));
  function daylight(tilt, phi, ls) {
    const delta = declination(tilt, ls);
    // sin(h) = a+b cos(H).  This form remains stable at exact geographic poles.
    const a = Math.sin(phi * R) * Math.sin(delta);
    const b = Math.cos(phi * R) * Math.cos(delta);
    if (Math.abs(b) <= EPS) {
      if (Math.abs(a) <= EPS) return {delta, fraction: null, state: "horizon"};
      return {delta, fraction: a > 0 ? 1 : 0, state: a > 0 ? "light" : "dark"};
    }
    const x = -a / b;
    if (Math.abs(x + 1) <= EPS) return {delta, fraction: 1, state: "grazingLight"};
    if (Math.abs(x - 1) <= EPS) return {delta, fraction: 0, state: "grazingDark"};
    if (x < -1) return {delta, fraction: 1, state: "light"};
    if (x > 1) return {delta, fraction: 0, state: "dark"};
    return {delta, fraction: Math.acos(clamp(x, -1, 1)) / Math.PI, state: "crossing"};
  }
  const text = (zh, en) => document.documentElement.lang.startsWith("zh") ? zh : en;
  const fmt = (value, digits) => Number(value).toLocaleString("en-US", {minimumFractionDigits: digits, maximumFractionDigits: digits});
  const degrees = value => fmt(Math.abs(value) < 5e-10 ? 0 : value, Math.abs(value) > 1e-8 && Math.abs(value) < 1 ? 3 : 1) + "°";
  function seasonName(ls) {
    const k = ls === 360 ? 0 : ls;
    if (k === 0) return text("春分", "Vernal equinox");
    if (k === 90) return text("夏至", "Summer solstice");
    if (k === 180) return text("秋分", "Autumn equinox");
    if (k === 270) return text("冬至", "Winter solstice");
    if (k < 90) return text("春季", "Model spring");
    if (k < 180) return text("夏季", "Model summer");
    if (k < 270) return text("秋季", "Model autumn");
    return text("冬季", "Model winter");
  }
  function condition(state) {
    return ({
      crossing: text("有日升日落", "Sunrise and sunset"),
      light: text("持续日照（极昼）", "Continuous illumination (polar day)"),
      dark: text("持续黑暗（极夜）", "Continuous darkness (polar night)"),
      grazingLight: text("持续日照，地平线临界相切", "Daylight, with grazing horizon contact"),
      grazingDark: text("持续黑暗，地平线临界相切", "Darkness, with grazing horizon contact"),
      horizon: text("太阳中心全天在地平线上", "Solar centre on the horizon throughout")
    })[state];
  }
  function draw(w, phi, ls, result) {
    const items = [];
    let open = false;
    for (let l = 0; l <= 360; l += 2) {
      const f = daylight(w.tilt, phi, l).fraction;
      if (f === null) { open = false; continue; }
      items.push(`${open ? "L" : "M"}${(42 + 1.1 * l).toFixed(1)} ${(152 - 116 * f).toFixed(2)}`);
      open = true;
    }
    $("season-curve").setAttribute("d", items.join(" "));
    const x = (42 + 1.1 * ls).toFixed(1);
    $("season-cursor").setAttribute("x1", x);
    $("season-cursor").setAttribute("x2", x);
    const dot = $("season-dot");
    dot.setAttribute("cx", x);
    dot.style.display = result.fraction === null ? "none" : "";
    if (result.fraction !== null) dot.setAttribute("cy", (152 - 116 * result.fraction).toFixed(2));
    $("season-curve-title").textContent = text("全年理想日照比例曲线", "Ideal daylight fraction through the seasons");
    $("season-curve-desc").textContent = `${world.selectedOptions[0].textContent}, ${$("season-lat-value").textContent}, ${seasonName(ls)}, ${$("season-fraction").textContent}, ${condition(result.state)}.`;
  }
  function render() {
    for (const opt of world.options) opt.textContent = text(opt.dataset.zh, opt.dataset.en);
    const w = worlds[world.value], phi = clamp(Number(latitude.value), -90, 90), ls = clamp(Number(angle.value), 0, 360);
    if (!w) return;
    const result = daylight(w.tilt, phi, ls);
    const {delta, fraction, state} = result;
    $("season-lat-value").textContent = phi === 0 ? text("0° 赤道", "0° equator") :
      text(`${phi > 0 ? "北纬" : "南纬"} ${Math.abs(phi)}°`, `${Math.abs(phi)}° ${phi > 0 ? "N" : "S"}`);
    $("season-angle-value").textContent = ls + "°";
    $("season-fraction").textContent = fraction === null ? text("不定义", "Undefined") : fmt(100 * fraction, 1) + "%";
    $("season-condition").textContent = seasonName(ls) + " · " + condition(state);
    $("season-daybar").classList.toggle("season-horizon", fraction === null);
    $("season-light-bar").style.width = fraction === null ? "0%" : (100 * fraction) + "%";
    const d = delta / R;
    $("season-declination").textContent = (d > 1e-9 ? "+" : "") + degrees(d);
    $("season-tilt").textContent = degrees(geometricTilt(w.tilt));
    $("season-hours").textContent = fraction === null || w.kind === "slow" ? "—" : fmt(fraction * w.solarDay, 1) + " h";
    $("season-quarter").textContent = fmt(w.year / 4, 2) + " d";
    let warning = text("估算采用平均太阳日和近似不变的太阳赤纬，忽略大气折射和日面尺寸。", "Estimate assumes the mean solar day and nearly fixed declination; refraction and solar-disc size are ignored.");
    if (w.kind === "slow") warning = text("冻结赤纬的比例不是实际日照时数；这颗行星的太阳日相对回归年太长，已停用时数换算。", "Frozen-declination fraction is not actual daylight hours. This world's solar day is too long relative to its year; hour conversion is disabled.");
    else if (w.kind === "giant") warning = text("巨行星没有固体地表；时长仅是参考转动层的球面几何近似，并非大气真实日照。", "A giant planet has no solid surface: hours are a geometrical approximation at a reference rotation level, not actual atmospheric illumination.");
    if (fraction === null) warning += " " + text("精确极点的分点没有通常的日出或日落；比例与时数均不定义。", "At an exact pole at equinox, there is no ordinary rising or setting; both fraction and hours are undefined.");
    $("season-warning").textContent = warning;
    root.querySelectorAll("[data-season-angle]").forEach(button => button.setAttribute("aria-pressed", String(Number(button.dataset.seasonAngle) === (ls === 360 ? 0 : ls))));
    draw(w, phi, ls, result);
  }
  world.addEventListener("change", render);
  [latitude, angle].forEach(input => input.addEventListener("input", render));
  root.querySelectorAll("[data-season-angle]").forEach(button => button.addEventListener("click", () => { angle.value = button.dataset.seasonAngle; render(); }));
  $("season-reset").addEventListener("click", () => { world.value = "earth"; latitude.value = 45; angle.value = 90; render(); });
  root.querySelectorAll(".season-case").forEach(button => button.addEventListener("click", () => {
    world.value = button.dataset.planet; latitude.value = button.dataset.lat; angle.value = button.dataset.angle;
    render(); world.focus({preventScroll:true}); root.querySelector(".season-instrument").scrollIntoView({block:"start", behavior:"auto"});
  }));
  new MutationObserver(render).observe(document.documentElement, {attributes:true, attributeFilter:["lang"]});
  render();
})();
