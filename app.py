import streamlit as st
import streamlit.components.v1 as components
import base64, glob

st.set_page_config(page_title="愛刀 ぼっさん丸", layout="centered", initial_sidebar_state="collapsed")
st.markdown("<style>#MainMenu,header,footer{visibility:hidden;}.block-container{padding:0;max-width:100%;}</style>", unsafe_allow_html=True)

def find_img(keywords):
    for kw in keywords:
        for f in glob.glob(f"*{kw}*"):
            if f.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
                mime = "image/jpeg" if f.lower().endswith((".jpg", ".jpeg")) else "image/png"
                with open(f, "rb") as file:
                    return f"data:{mime};base64," + base64.b64encode(file.read()).decode()
    return ""

imgs = {
    "title": find_img(["title", "タイトル", "1"]),
    "hero": find_img(["hero", "スタンド", "stand", "2"]),
    "walk_left": find_img(["walk_left", "left", "左", "3"]),
    "walk_right": find_img(["walk_right", "right", "右", "4"]),
    "atk_1": find_img(["atk_1", "5"]),
    "atk_2": find_img(["atk_2", "6"]),
    "atk_3": find_img(["atk_3", "7"]),
    "btn_lr": find_img(["btn_lr", "lr", "8"]),
    "btn_atk": find_img(["btn_atk", "atk.", "9"]),
}

html = f"""<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">
<style>
*{{box-sizing:border-box;user-select:none;-webkit-user-select:none;touch-action:manipulation;}}
body{{margin:0;background:#111;display:flex;justify-content:center;align-items:center;height:100vh;overflow:hidden;font-family:sans-serif;}}
#box{{position:relative;width:100%;max-width:400px;height:100vh;max-height:700px;background:#3b4d3b;overflow:hidden;}}
canvas{{width:100%;height:100%;display:block;}}
#scr,#over{{position:absolute;inset:0;background:rgba(0,0,0,.85);display:flex;flex-direction:column;justify-content:center;align-items:center;color:#fff;z-index:10;}}
#scr{{background-image:url('{imgs["title"]}');background-size:cover;background-position:center;justify-content:flex-end;padding-bottom:60px;}}
#over{{display:none;z-index:20;gap:15px;}}
button{{padding:14px 40px;font-size:20px;font-weight:bold;color:#fff;background:#d32f2f;border:3px solid #fff;border-radius:50px;cursor:pointer;}}
#ctrls{{position:absolute;bottom:20px;left:0;width:100%;height:90px;display:flex;justify-content:space-between;align-items:center;padding:0 20px;z-index:5;pointer-events:none;}}
.btn{{pointer-events:auto;display:flex;justify-content:center;align-items:center;}}
#lr{{width:155px;height:75px;}}
#atk{{width:85px;height:85px;}}
.fb{{background:rgba(255,255,255,.25);border:3px solid #fff;border-radius:20px;color:#fff;font-weight:bold;font-size:22px;width:100%;height:100%;display:flex;justify-content:center;align-items:center;}}
</style></head><body>
<div id="box"><canvas id="c"></canvas>
<div id="scr"><button onclick="start()">START</button></div>
<div id="over"><h1 style="color:#ff5252;margin:0">GAME OVER</h1><p id="res" style="font-size:20px;text-align:center;margin:5px 0"></p><button onclick="start()">もう一度遊ぶ</button><button style="background:#555" onclick="toTitle()">タイトルへ戻る</button></div>
<div id="ctrls"><div id="lr" class="btn"></div><div id="atk" class="btn"></div></div></div>
<script>
const c=document.getElementById('c'),ctx=c.getContext('2d'),box=document.getElementById('box');
function rsz(){{c.width=box.clientWidth;c.height=box.clientHeight;}}window.onresize=rsz;rsz();
const src={{hero:"{imgs['hero']}",wl:"{imgs['walk_left']}",wr:"{imgs['walk_right']}",a1:"{imgs['atk_1']}",a2:"{imgs['atk_2']}",a3:"{imgs['atk_3']}",blr:"{imgs['btn_lr']}",batk:"{imgs['btn_atk']}"}};
const im={{}};for(let k in src){{im[k]=new Image();im[k].src=src[k];}}
document.getElementById('lr').innerHTML=src.blr?`<img src="${{src.blr}}" style="width:100%">`:'<div class="fb">◀ ｜ ▶</div>';
document.getElementById('atk').innerHTML=src.batk?`<img src="${{src.batk}}" style="width:100%">`:'<div class="fb" style="border-radius:50%;background:rgba(255,82,82,.7)">ATK</div>';

let st='T',sc=0,cn=0,lv=3,fr=0,bg=0,ens=[],efs=[],sl=null;
const p={{lane:1,x:c.width/2,y:c.height-175,at:0,att:0,inv:0}};
function laneX(l){{return c.width*(0.2+l*0.3);}}

function tapLR(e){{
  e.preventDefault();if(st!=='P')return;
  const r=document.getElementById('lr').getBoundingClientRect(),x=e.touches?e.touches[0].clientX:e.clientX;
  if(x-r.left<r.width/2)p.lane=Math.max(0,p.lane-1);else p.lane=Math.min(2,p.lane+1);
}}
document.getElementById('lr').addEventListener('touchstart',tapLR,{{passive:false}});
document.getElementById('lr').onmousedown=tapLR;

function doAtk(e){{e.preventDefault();if(st==='P'&&p.at===0){{p.at=1;p.att=0;}}}}
document.getElementById('atk').addEventListener('touchstart',doAtk,{{passive:false}});
document.getElementById('atk').onmousedown=doAtk;

function start(){{document.getElementById('scr').style.display='none';document.getElementById('over').style.display='none';sc=0;cn=0;lv=3;ens=[];efs=[];p.lane=1;p.x=laneX(1);p.y=c.height-175;p.at=0;p.inv=0;st='P';}}
function toTitle(){{document.getElementById('over').style.display='none';document.getElementById('scr').style.display='flex';st='T';}}
function dmg(){{if(p.inv>0)return;lv--;p.inv=60;if(lv<=0){{st='O';document.getElementById('res').innerHTML='SCORE: '+sc+'<br>COINS: '+cn+'枚';document.getElementById('over').style.display='flex';}}}}

function loop(){{
  requestAnimationFrame(loop);if(st!=='P')return;fr++;bg=(bg+2)%40;
  let tx=laneX(p.lane);p.x+=(tx-p.x)*0.25;if(p.inv>0)p.inv--;
  if(p.at>0){{p.att++;if(p.at===1&&p.att>=4){{p.at=2;p.att=0;}}else if(p.at===2&&p.att>=5){{p.at=3;p.att=0;sl={{x:p.x,y:p.y-45,t:8}};for(let i=ens.length-1;i>=0;i--){{let e=ens[i];if(e.lane===p.lane&&Math.abs(e.y-(p.y-45))<75){{e.hp--;e.fl=6;if(e.hp<=0){{sc+=e.h?300:100;let g=e.h?3:1;cn+=g;efs.push({{x:e.x,y:e.y,tx:'+'+g+'🪙',t:30}});ens.splice(i,1);}}else{{e.vy=-9;efs.push({{x:e.x,y:e.y-20,tx:'HIT!',t:15}});}}}}}}}}else if(p.at===3&&p.att>=9){{p.at=0;p.att=0;}}}}
  if(fr%Math.max(65,115-Math.floor(sc/500)*5)===0){{let l=Math.floor(Math.random()*3),h=Math.random()<0.3,r=h?28:22;ens.push({{lane:l,x:laneX(l),y:-30,r:r,hp:h?3:1,mhp:h?3:1,sp:h?1.0:1.5,vy:0,h:h,fl:0}});}}
  for(let i=ens.length-1;i>=0;i--){{let e=ens[i];if(e.fl>0)e.fl--;if(e.vy<0){{e.y+=e.vy;e.vy+=0.7;}}else{{e.y+=e.sp;}}if((e.lane===p.lane&&Math.abs(e.y-p.y)<45)||e.y>c.height-95){{dmg();ens.splice(i,1);}}}}
  ctx.clearRect(0,0,c.width,c.height);ctx.fillStyle='#3b4d3b';ctx.fillRect(0,0,c.width,c.height);
  for(let l=0;l<3;l++){{ctx.fillStyle='rgba(255,255,255,.06)';ctx.fillRect(laneX(l)-35,0,70,c.height);}}
  ctx.fillStyle='#4a614a';for(let y=bg-40;y<c.height;y+=40)for(let l=0;l<3;l++)ctx.fillRect(laneX(l)-25,y,50,15);
  ens.forEach(e=>{{ctx.save();ctx.translate(e.x,e.y);ctx.fillStyle=e.fl>0?'#fff':(e.h?'#ff6b81':'#48dbfb');ctx.beginPath();ctx.arc(0,0,e.r,0,Math.PI*2);ctx.fill();if(e.h){{ctx.fillStyle='#333';ctx.fillRect(-18,-e.r-10,36,5);ctx.fillStyle='#2ed573';ctx.fillRect(-18,-e.r-10,36*(e.hp/e.mhp),5);}}ctx.fillStyle='#222';ctx.beginPath();ctx.arc(-7,-2,3,0,Math.PI*2);ctx.arc(7,-2,3,0,Math.PI*2);ctx.fill();ctx.restore();}});
  if(p.inv%6<3){{
    let cur=im.hero;
    if(p.at===1)cur=im.a1;else if(p.at===2)cur=im.a2;else if(p.at===3)cur=im.a3;
    else if(Math.abs(tx-p.x)>2)cur=(Math.floor(fr/6)%2===0)?im.wl:im.wr;
    if(cur&&cur.complete&&cur.naturalWidth>0){{ctx.drawImage(cur,p.x-40,p.y-50,80,100);}}
    else{{ctx.save();ctx.translate(p.x,p.y);ctx.fillStyle='#e53935';ctx.beginPath();ctx.arc(0,-15,18,0,Math.PI*2);ctx.fill();ctx.fillStyle='#3949ab';ctx.fillRect(-14,2,28,28);ctx.restore();}}
  }}
  if(sl&&sl.t>0){{sl.t--;ctx.strokeStyle='rgba(255,255,255,.9)';ctx.lineWidth=6;ctx.beginPath();ctx.arc(sl.x,sl.y+15,50,Math.PI*1.15,Math.PI*1.85);ctx.stroke();}}
  for(let i=efs.length-1;i>=0;i--){{let f=efs[i];f.y--;f.t--;ctx.font='bold 18px sans-serif';ctx.fillStyle='#ffd32a';ctx.textAlign='center';ctx.fillText(f.tx,f.x,f.y);if(f.t<=0)efs.splice(i,1);}}
  ctx.fillStyle='rgba(0,0,0,.6)';ctx.fillRect(0,0,c.width,45);ctx.font='bold 18px sans-serif';ctx.fillStyle='#fff';ctx.textAlign='left';ctx.fillText('❤️'.repeat(Math.max(0,lv))+'🖤'.repeat(Math.max(0,3-lv)),12,29);ctx.textAlign='center';ctx.fillText('SCORE: '+sc,c.width/2+10,29);ctx.textAlign='right';ctx.fillStyle='#ffd32a';ctx.fillText('🪙 '+cn,c.width-12,29);
}}
loop();
</script></body></html>"""

components.html(html, height=700, scrolling=False)
