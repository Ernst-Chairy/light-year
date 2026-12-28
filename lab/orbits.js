// JPL Solar System Dynamics, approximate positions, Table 1 (1800–2050).
// https://ssd.jpl.nasa.gov/planets/approx_pos.html
// Each row: a, e, I, L, longitude of perihelion, node, then rates per Julian century.
// UTC approximates the ephemeris date. Earth is represented by the Earth–Moon barycenter.
(() => {
  const table = [
    [0.38709927,0.20563593,7.00497902,252.2503235,77.45779628,48.33076593,3.7e-7,0.00001906,-0.00594749,149472.67411175,0.16047689,-0.12534081],
    [0.72333566,0.00677672,3.39467605,181.9790995,131.60246718,76.67984255,0.0000039,-0.00004107,-0.0007889,58517.81538729,0.00268329,-0.27769418],
    [1.00000261,0.01671123,-0.00001531,100.46457166,102.93768193,0,0.00000562,-0.00004392,-0.01294668,35999.37244981,0.32327364,0],
    [1.52371034,0.0933941,1.84969142,-4.55343205,-23.94362959,49.55953891,0.00001847,0.00007882,-0.00813131,19140.30268499,0.44441088,-0.29257343],
    [5.202887,0.04838624,1.30439695,34.39644051,14.72847983,100.47390909,-0.00011607,-0.00013253,-0.00183714,3034.74612775,0.21252668,0.20469106],
    [9.53667594,0.05386179,2.48599187,49.95424423,92.59887831,113.66242448,-0.0012506,-0.00050991,0.00193609,1222.49362201,-0.41897216,-0.28867794],
    [19.18916464,0.04725744,0.77263783,313.23810451,170.9542763,74.01692503,-0.00196176,-0.00004397,-0.00242939,428.48202785,0.40805281,0.04240589],
    [30.06992276,0.00859048,1.77004347,-55.12002969,44.96476227,131.78422574,0.00026291,0.00005105,0.00035372,218.45945325,-0.32241464,-0.00508664]
  ];
  const {sin, cos, sqrt, PI, hypot} = Math;
  const rad = PI / 180;
  const DAY = 86400000;
  const min = Date.UTC(1800,0,1), max = Date.UTC(2050,11,31,23,59,59);
  const names = [
    ['水星','Mercury'],['金星','Venus'],['地球','Earth'],['火星','Mars'],
    ['木星','Jupiter'],['土星','Saturn'],['天王星','Uranus'],['海王星','Neptune']
  ];
  const colors = ['#d5bda9','#ffd294','#6daaff','#f1926e','#f1b887','#f7db9b','#8fe3ee','#6d92ff'];
  function elements(index, ms) {
    const t = (ms - Date.UTC(2000,0,1,12)) / DAY / 36525;
    const row = table[index];
    const [a,e,inc,L,p,node] = row.slice(0,6).map((v,i)=>v+t*row[i+6]);
    const N = node*rad, I = inc*rad, w = (p-node)*rad;
    const A = cos(w)*cos(N)-sin(w)*sin(N)*cos(I);
    const B = -sin(w)*cos(N)-cos(w)*sin(N)*cos(I);
    const C = cos(w)*sin(N)+sin(w)*cos(N)*cos(I);
    const D = -sin(w)*sin(N)+cos(w)*cos(N)*cos(I);
    const F = sin(w)*sin(I), G = cos(w)*sin(I);
    const M = ((L-p)%360)*rad;
    let E = M;
    for(let i=0;i<7;i++) E -= (E-e*sin(E)-M)/(1-e*cos(E));
    const b = a*sqrt(1-e*e);
    function position(angle) {
      const x = a*(cos(angle)-e), y = b*sin(angle);
      return [A*x+B*y,C*x+D*y,F*x+G*y];
    }
    return {a,position,xyz:position(E),period:360*36525/row[9]};
  }
  function distance(u,v=[0,0,0]) {return hypot(...u.map((x,i)=>x-v[i]));}
  function date(ms){return new Date(ms).toISOString().slice(0,10);}
  function parse(day) {
    const d = Date.parse(day + 'T12:00:00Z');
    return d>=min && d<=max && date(d)===day ? d : NaN;
  }
  // https://ssd.jpl.nasa.gov/astro_par.html
  const lightTime = au => au*499.004783836;
  window.Orbit = {names,colors,min,max,DAY,parse,date,elements,distance,lightTime};
})();
