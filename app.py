import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="愛刀 ぼっさん丸", layout="centered", initial_sidebar_state="collapsed")
st.markdown("<style>#MainMenu,header,footer{visibility:hidden;}.block-container{padding:0;max-width:100%;}</style>", unsafe_allow_html=True)

html = """<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">
<style>
*{box-sizing:border-box;user-select:none;-webkit-user-select:none;touch-action:manipulation;}
body{margin:0;background:#111;display:flex;justify-content:center;align-items:center;height:100vh;overflow:hidden;font-family:sans-serif;}
#box{position:relative;width:100%;max-width:400px;height:100vh;max-height:700px;background:#3b4d3b;overflow:hidden;}
canvas{width:100%;height:100%;display:block;}
#scr,#over{position:absolute;inset:0;background:rgba(0,0,0,.85);display:flex;flex-direction:column;justify-content:center;align-items:center;color:#fff;z-index:10;}
#over{display:none;z-index:20;}
button{padding:15px 45px;font-size:22px;font-weight:bold;color:#fff;background:#d32f2f;border:3px solid #fff;border-radius:50px;}
#ctrls{position:absolute;bottom:20px;left:0;width:100%;height:90px;display:flex;justify-content:space-between;align-items:center;padding:0 20px;z-index:5;pointer-events:none;}
.btn{pointer-events:auto;background:rgba(255,255,255,.25);border:3px solid #fff;color:#fff;font-weight:bold;font-size:22px;display:flex;justify-content:center;align-items:center;}
#lr{width:160px;height:75px;border-radius:20px;}
#atk{width:85px;height:85px;border-radius:50%;background:rgba(255,82,82,.7);}
</style></head><body>
<div id="box"><canvas id="c"></canvas>
<div id="scr"><h1 style="color:#ff5252">⚔️ 愛刀 ぼっさん丸 ⚔️</h1><button onclick="start()">START</button></div>
<div id="over"><h1 style="color:#ff5252">GAME OVER</h1><p id="res" style="font-size:20px;text-align:center"></p><button onclick="start()">もう一度遊ぶ</button></div>
<div id="ctrls"><div id="lr" class="btn">◀　｜　▶</div><div id="atk" class="btn">ATK</div></div></div>
<script>
const c=document.getElementById('c'),ctx=c.getContext('2d'),box=document.getElementById('box');
function rsz(){c.width=box.clientWidth;c.height=box.clientHeight;}window.onresize=rsz;rsz();
let st='T',sc=0,cn=0,lv=3,fr=0,bg=0,ens=[],efs=[],sl=null;
const p={x:c.width/2,y:c.height-170,sp:5.5,dir:0,at:0,att:0,inv:0};
const lr=document.getElementById('lr'),atk=document.getElementById('atk');
function mv(e){e.preventDefault();if(st!=='P')return;const r=lr.getBoundingClientRect(),x=e.touches?e.touches[0].clientX:e.clientX;p.dir=(x-r.left<r.width/2)?-1:1;}
function stp(e){e.preventDefault();p.dir=0;}
lr.addEventListener('touchstart',mv,{passive:false});lr.addEventListener('touchmove',mv,{passive:false});lr.addEventListener('touchend',stp,{passive:false});
lr.onmousedown=mv;lr.onmouseup=stp;
function doAtk(e){e.preventDefault();if(st==='P'&&p.at===0){p.at=1;p.att=0;}}
atk.addEventListener('touchstart',doAtk,{passive:false});atk.onmousedown=doAtk;
function start(){document.getElementById('scr').style.display='none';document.getElementById('over').style.display='none';sc=0;cn=0;lv=3;ens=[];efs=[];p.x=c.width/2;p.y=c.height-170;p.at=0;p.inv=0;st='P';}
function dmg(){if(p.inv>0)return;lv--;p.inv=60;if(lv<=0){st='O';document.getElementById('res').innerHTML='SCORE: '+sc+'<br>COINS: '+cn+'枚';document.getElementById('over').style.display='flex';}}
function loop(){
  requestAnimationFrame(loop);if(st!=='P')return;fr++;bg=(bg+3)%40;
  p.x=Math.max(30,Math.min(c.width-30,p.x+p.dir*p.sp));if(p.inv>0)p.inv--;
  if(p.at>0){p.att++;if(p.at===1&&p.att>=4){p.at=2;p.att=0;}else if(p.at===2&&p.att>=5){p.at=3;p.att=0;sl={x:p.x,y:p.y-45,t:8};for(let i=ens.length-1;i>=0;i--){let e=ens[i];if(Math.abs(e.x-p.x)<65+e.r&&Math.abs(e.y-(p.y-45))<60+e.r){e.hp--;e.fl=6;if(e.hp<=0){sc+=e.h?300:100;let g=e.h?3:1;cn+=g;efs.push({x:e.x,y:e.y,tx:'+'+g+'🪙',t:30});ens.splice(i,1);}else{e.vy=-10;efs.push({x:e.x,y:e.y-20,tx:'HIT!',t:15});}}}}else if(p.at===3&&p.att>=9){p.at=0;p.att=0;}}
  if(fr%Math.max(35,80-Math.floor(sc/500)*5)===0){let h=Math.random()<0.3,r=h?28:22;ens.push({x:r+Math.random()*(c.width-r*2),y:-30,r:r,hp:h?3:1,mhp:h?3:1,sp:h?1.6:2.5,vy:0,h:h,fl:0});}
  for(let i=ens.length-1;i>=0;i--){let e=ens[i];if(e.fl>0)e.fl--;if(e.vy<0){e.y+=e.vy;e.vy+=0.8;}else{e.y+=e.sp;}if(Math.hypot(e.x-p.x,e.y-p.y)<e.r+25||e.y>c.height-90){dmg();ens.splice(i,1);}}
  ctx.clearRect(0,0,c.width,c.height);ctx.fillStyle='#3b4d3b';ctx.fillRect(0,0,c.width,c.height);ctx.fillStyle='#4a614a';for(let y=bg-40;y<c.height;y+=40)ctx.fillRect(20,y,c.width-40,20);
  ens.forEach(e=>{ctx.save();ctx.translate(e.x,e.y);ctx.fillStyle=e.fl>0?'#fff':(e.h?'#ff6b81':'#48dbfb');ctx.beginPath();ctx.arc(0,0,e.r,0,Math.PI*2);ctx.fill();if(e.h){ctx.fillStyle='#333';ctx.fillRect(-18,-e.r-10,36,5);ctx.fillStyle='#2ed573';ctx.fillRect(-18,-e.r-10,36*(e.hp/e.mhp),5);}ctx.fillStyle='#222';ctx.beginPath();ctx.arc(-7,-2,3,0,Math.PI*2);ctx.arc(7,-2,3,0,Math.PI*2);ctx.fill();ctx.restore();});
  if(p.inv%6<3){ctx.save();ctx.translate(p.x,p.y);ctx.fillStyle='#e53935';let sw=Math.sin(fr*0.2)*4;ctx.beginPath();ctx.ellipse(-24,-10+sw,9,24,0.3,0,Math.PI*2);ctx.fill();ctx.beginPath();ctx.ellipse(24,-10-sw,9,24,-0.3,0,Math.PI*2);ctx.fill();ctx.fillStyle='#ffe0b2';ctx.beginPath();ctx.arc(0,-15,18,0,Math.PI*2);ctx.fill();ctx.fillStyle='#e53935';ctx.beginPath();ctx.arc(0,-18,19,Math.PI,0);ctx.fill();ctx.fillStyle='#3949ab';ctx.fillRect(-14,2,28,28);ctx.strokeStyle='#8d6e63';ctx.lineWidth=6;ctx.lineCap='round';ctx.beginPath();if(p.at===0){ctx.moveTo(15,10);ctx.lineTo(28,-15);}else if(p.at===1){ctx.moveTo(15,10);ctx.lineTo(35,10);}else if(p.at===2){ctx.moveTo(10,5);ctx.lineTo(5,-45);}else{ctx.moveTo(0,5);ctx.lineTo(-25,-45);}ctx.stroke();ctx.restore();}
  if(sl&&sl.t>0){sl.t--;ctx.strokeStyle='rgba(255,255,255,.9)';ctx.lineWidth=6;ctx.beginPath();ctx.arc(sl.x,sl.y+15,55,Math.PI*1.15,Math.PI*1.85);ctx.stroke();}
  for(let i=efs.length-1;i>=0;i--){let f=efs[i];f.y--;f.t--;ctx.font='bold 18px sans-serif';ctx.fillStyle='#ffd32a';ctx.textAlign='center';ctx.fillText(f.tx,f.x,f.y);if(f.t<=0)efs.splice(i,1);}
  ctx.fillStyle='rgba(0,0,0,.6)';ctx.fillRect(0,0,c.width,45);ctx.font='bold 18px sans-serif';ctx.fillStyle='#fff';ctx.textAlign='left';ctx.fillText('❤️'.repeat(Math.max(0,lv))+'🖤'.repeat(Math.max(0,3-lv)),12,29);ctx.textAlign='center';ctx.fillText('SCORE: '+sc,c.width/2+10,29);ctx.textAlign='right';ctx.fillStyle='#ffd32a';ctx.fillText('🪙 '+cn,c.width-12,29);
}
loop();
</script></body></html>"""

components.html(html, height=700, scrolling=False)
