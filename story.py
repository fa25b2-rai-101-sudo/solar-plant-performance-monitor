# FILE: story.py
# FRONTEND HELPER - builds the scroll-story ("a solar day") shown in the Story tab.
# It only formats numbers that the backend (Analyzer) already calculated.
import json

TEMPLATE = """
<!DOCTYPE html><html><head><meta charset="utf-8">
<style>
  @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;600&family=Playfair+Display:wght@600;800&display=swap');
  *{box-sizing:border-box;margin:0;padding:0}
  html,body{height:100%;overflow:hidden;font-family:'Playfair Display',Georgia,'Times New Roman',serif}
  #scroller{height:100vh;overflow-y:auto;scrollbar-width:thin}
  #track{height:600vh;position:relative}
  #stage{position:sticky;top:0;height:100vh;overflow:hidden;border-radius:24px}
  svg{position:absolute;inset:0;width:100%;height:100%}
  #text{position:absolute;left:4%;top:11%;width:42%}
  #kicker{font:600 13px/1 'DM Sans',Arial,sans-serif;letter-spacing:.18em;text-transform:uppercase;opacity:.75;margin-bottom:14px}
  #headline{font-weight:800;font-size:clamp(34px,5.4vw,70px);line-height:.98;text-transform:uppercase;white-space:pre-line}
  #sub{font:400 clamp(13px,1.4vw,17px)/1.5 'DM Sans',Arial,sans-serif;margin-top:16px;max-width:380px;opacity:.9}
  .in{animation:up .6s ease both}
  @keyframes up{from{opacity:0;transform:translateY(22px)}to{opacity:1;transform:none}}
  #chips{position:absolute;left:4%;bottom:9%;display:flex;gap:10px;flex-wrap:wrap}
  .chip{font:600 13px 'DM Sans',Arial,sans-serif;padding:9px 16px;border-radius:30px;background:rgba(255,255,255,.28);backdrop-filter:blur(4px)}
  #clock{position:absolute;right:4%;top:6%;font:800 clamp(26px,3.4vw,44px) 'Playfair Display',Georgia,serif}
  #hint{position:absolute;left:50%;bottom:3%;transform:translateX(-50%);font:600 12px 'DM Sans',Arial,sans-serif;
        letter-spacing:.15em;text-transform:uppercase;padding:8px 18px;border:1.5px solid currentColor;border-radius:30px;transition:opacity .4s}
</style></head><body>
<div id="scroller"><div id="track"><div id="stage">
  <svg id="svg" viewBox="0 0 1000 620" preserveAspectRatio="xMidYMid slice">
    <g id="stars"></g>
    <g id="sun"><circle r="46" fill="#FDE68A" opacity=".35"/><circle r="30" fill="#F59E0B"/></g>
    <rect x="0" y="292" width="1000" height="330" fill="#000" opacity=".10"/>
    <rect x="440" y="262" width="540" height="190" rx="16" fill="#fff" opacity=".18"/>
    <g id="grid"></g>
    <clipPath id="clip"><rect id="cliprect" x="470" y="240" width="0" height="230"/></clipPath>
    <path id="psolar" fill="none" stroke="__SOLAR__" stroke-width="4" stroke-linejoin="round" clip-path="url(#clip)"/>
    <path id="pcons" fill="none" stroke="__CONS__" stroke-width="4" stroke-linejoin="round" clip-path="url(#clip)"/>
    <circle id="dsolar" r="6" fill="__SOLAR__" stroke="#fff" stroke-width="2"/>
    <circle id="dcons" r="6" fill="__CONS__" stroke="#fff" stroke-width="2"/>
    <text x="456" y="282" font-family="Arial" font-size="13" font-weight="700" fill="__SOLAR__">Solar</text>
    <text x="510" y="282" font-family="Arial" font-size="13" font-weight="700" fill="__CONS__">Home use</text>
  </svg>
  <div id="clock">05:00</div>
  <div id="text"><div id="kicker"></div><div id="headline"></div><div id="sub"></div></div>
  <div id="chips"><div class="chip" id="c1"></div><div class="chip" id="c2"></div></div>
  <div id="hint">Scroll ↓ to start the day</div>
</div></div></div>
<script>
const D=__DATA__;
const H0=5,H1=22,X0=470,X1=950,YB=430,CH=130;
const maxv=Math.max(...D.solar,...D.cons)||1;
const hx=h=>X0+(h-H0)/(H1-H0)*(X1-X0), vy=v=>YB-v/maxv*CH;
const clamp=(x,a,b)=>Math.min(b,Math.max(a,x));
const hexToRgb=c=>[1,3,5].map(i=>parseInt(c.substr(i,2),16));
function lerpKeys(keys,h){
  if(h<=keys[0][0])return hexToRgb(keys[0][1]);
  for(let i=1;i<keys.length;i++){
    if(h<=keys[i][0]){const [a,ca]=keys[i-1],[b,cb]=keys[i],t=(h-a)/(b-a),A=hexToRgb(ca),B=hexToRgb(cb);
      return A.map((v,j)=>Math.round(v+(B[j]-v)*t));}}
  return hexToRgb(keys[keys.length-1][1]);
}
const rgb=a=>`rgb(${a[0]},${a[1]},${a[2]})`;
const SKY_TOP=[[5,"#312E81"],[7,"#7DD3FC"],[12,"#38BDF8"],[16,"#60A5FA"],[18.5,"#7C3AED"],[20,"#1E1B4B"],[22,"#0B1020"]];
const SKY_BOT=[[5,"#FDBA74"],[7,"#FDE68A"],[12,"#BAE6FD"],[16,"#FDE68A"],[18.5,"#FB923C"],[20,"#4C1D95"],[22,"#1E1B4B"]];
const INK=[[5,"#FFFFFF"],[7,"#1E293B"],[17,"#1E293B"],[19,"#FFFFFF"],[22,"#FFFFFF"]];
const pth=a=>{let d="";for(let h=H0;h<=H1;h++)d+=(h==H0?"M":"L")+hx(h).toFixed(1)+","+vy(a[h]).toFixed(1);return d;};
document.getElementById("psolar").setAttribute("d",pth(D.solar));
document.getElementById("pcons").setAttribute("d",pth(D.cons));
let g="";for(const h of [6,9,12,15,18,21])g+=`<text x="${hx(h)}" y="${YB+18}" text-anchor="middle" font-family="Arial" font-size="12" fill="currentColor" opacity=".7">${h}:00</text>`;
g+=`<line x1="${X0}" x2="${X1}" y1="${YB}" y2="${YB}" stroke="currentColor" opacity=".3"/>`;
document.getElementById("grid").innerHTML=g;
let st="";for(let i=0;i<26;i++){const x=(i*173)%1000,y=(i*89)%240+10;st+=`<circle class="star" cx="${x}" cy="${y}" r="${(i%3)+1}" fill="#fff" opacity="0"/>`;}
document.getElementById("stars").innerHTML=st;
const stage=document.getElementById("stage"),sc=document.getElementById("scroller");
let evIdx=-1;
function setEvent(i){
  const e=D.events[i];
  ["kicker","headline","sub"].forEach(id=>{const el=document.getElementById(id);el.classList.remove("in");void el.offsetWidth;el.classList.add("in");});
  document.getElementById("kicker").textContent=e.kicker;
  document.getElementById("headline").textContent=e.head;
  document.getElementById("sub").textContent=e.sub;
}
function at(arr,h){const a=Math.floor(h),b=Math.min(23,a+1),t=h-a;return arr[a]*(1-t)+arr[b]*t;}
function update(){
  const p=clamp(sc.scrollTop/(sc.scrollHeight-sc.clientHeight||1),0,1);
  const h=H0+p*(H1-H0);
  stage.style.background=`linear-gradient(180deg,${rgb(lerpKeys(SKY_TOP,h))},${rgb(lerpKeys(SKY_BOT,h))})`;
  const ink=rgb(lerpKeys(INK,h));stage.style.color=ink;
  document.getElementById("hint").style.opacity=p<0.02?1:0;
  // sun
  const t=(h-6)/12,inDay=h>=6&&h<=18;
  const sy=inDay?255-Math.sin(Math.PI*t)*150:255+(h<6?6-h:h-18)*60;
  document.getElementById("sun").setAttribute("transform",`translate(${hx(h)},${sy})`);
  document.getElementById("sun").setAttribute("opacity",sy>300?0:1);
  const so=clamp((h-18.5)/2,0,1);
  document.querySelectorAll(".star").forEach((s,i)=>s.setAttribute("opacity",so*(0.5+(i%3)*0.2)));
  // curves
  document.getElementById("cliprect").setAttribute("width",Math.max(0,hx(h)-X0+2));
  const sv=at(D.solar,h),cv=at(D.cons,h);
  const ds=document.getElementById("dsolar"),dc=document.getElementById("dcons");
  ds.setAttribute("cx",hx(h));ds.setAttribute("cy",vy(sv));dc.setAttribute("cx",hx(h));dc.setAttribute("cy",vy(cv));
  // texts
  const hh=Math.floor(h),mm=Math.floor((h-hh)*60);
  document.getElementById("clock").textContent=String(hh).padStart(2,"0")+":"+String(mm).padStart(2,"0");
  document.getElementById("c1").textContent="☀️ Solar  "+sv.toFixed(2)+" kWh";
  document.getElementById("c2").textContent="🏠 Home  "+cv.toFixed(2)+" kWh";
  let idx=0;D.events.forEach((e,i)=>{if(h>=e.hour)idx=i;});
  if(idx!==evIdx){evIdx=idx;setEvent(idx);}
}
sc.addEventListener("scroll",update);window.addEventListener("resize",update);update();
</script></body></html>
"""


def build_story(hourly, summary, solar_color="#C58A43", cons_color="#78816A"):
    """hourly: DataFrame (index = hour) from Analyzer.hourly_profile(); summary: Analyzer.summary()."""
    hourly = hourly.reindex(range(24)).fillna(0)
    solar = [round(float(v), 3) for v in hourly["solar_production_kwh"]]
    cons = [round(float(v), 3) for v in hourly["household_consumption_kwh"]]
    top = max(solar) or 1
    lit = [h for h in range(24) if solar[h] > 0.05 * top]
    sunrise, sunset = (lit[0], lit[-1] + 1) if lit else (6, 18)
    peak = solar.index(max(solar))
    cross = next((h for h in range(peak, 24) if cons[h] > solar[h]), sunset)
    pct = summary["solar_used_at_home_percent"]

    events = [
        (5, "Before sunrise", "THE HOME\nSLEEPS.", "No solar yet. The house runs quietly on the grid."),
        (sunrise, f"{sunrise}:00 · Sunrise", "THE SUN\nWAKES UP.", f"Solar production starts at about {sunrise}:00."),
        (peak, f"{peak}:00 · Peak", f"PEAK AT\n{peak}:00.", f"The best hour makes {max(solar):.2f} kWh on average."),
        (cross, f"{cross}:00 · Evening", "THE HOME\nTAKES OVER.", "Now the house uses more energy than the panels make."),
        (sunset, f"{sunset}:00 · Night", "NIGHT RUNS\nON THE GRID.",
         f"Overall, {pct}% of the solar energy is used at home. The rest goes to the grid."),
    ]
    clean = {}
    for hour, kicker, head, sub in events:
        clean[hour] = {"hour": hour, "kicker": kicker, "head": head, "sub": sub}  # later one wins on same hour
    data = {"solar": solar, "cons": cons, "events": sorted(clean.values(), key=lambda e: e["hour"])}
    html = TEMPLATE.replace("__DATA__", json.dumps(data))
    return html.replace("__SOLAR__", solar_color).replace("__CONS__", cons_color)
