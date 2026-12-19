import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="愛刀 ぼっさん丸", layout="centered", initial_sidebar_state="collapsed")

st.markdown("""
    <style>
        #MainMenu {visibility: hidden;}
        header {visibility: hidden;}
        footer {visibility: hidden;}
        .block-container { padding: 0rem; max-width: 100%; }
    </style>
""", unsafe_allow_html=True)

html_code = """
<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<style>
  * { box-sizing: border-box; user-select: none; -webkit-user-select: none; touch-action: manipulation; }
  body { margin: 0; padding: 0; background: #111; display: flex; justify-content: center; align-items: center; height: 100vh; overflow: hidden; font-family: sans-serif; }
  #game-container { position: relative; width: 100%; max-width: 400px; height: 100vh; max-height: 720px; background: #2b2b2b; overflow: hidden; }
  canvas { display: block; width: 100%; height: 100%; }
  #title-screen, #gameover-screen { position: absolute; top: 0; left: 0; width: 100%; height: 100%; background: rgba(0,0,0,0.85); display: flex; flex-direction: column; justify-content: center; align-items: center; color: white; z-index: 10; }
  #gameover-screen { display: none; z-index: 20; }
  h1 { font-size: 30px; color: #ff5252; margin-bottom: 20px; text-align: center; }
  button { padding: 15px 45px; font-size: 22px; font-weight: bold; color: #fff; background: #d32f2f; border: 3px solid #fff; border-radius: 50px; cursor: pointer; }
  #controls { position: absolute; bottom: 20px; left: 0; width: 100%; height: 90px; display: flex; justify-content: space-between; align-items: center; padding: 0 20px; z-index: 5; pointer-events: none; }
  .ctrl-btn { pointer-events: auto; background: rgba(255,255,255,0.25); border: 3px solid #fff; border-radius: 20px; color: white; font-weight: bold; font-size: 22px; display: flex; justify-content: center; align-items: center; }
  #btn-lr { width: 160px; height: 75px; }
  #btn-atk { width: 85px; height: 85px; border-radius: 50%; background: rgba(255, 82, 82, 0.7); }
  .pressed { transform: scale(0.92); background: rgba(255,255,255,0.5) !important; }
</style>
</head>
<body>
<div id="game-container">
  <canvas id="gameCanvas"></canvas>
  <div id="title-screen">
    <h1>⚔️ 愛刀 ぼっさん丸 ⚔️</h1>
    <button id="start-btn">START</button>
  </div>
  <div id="gameover-screen">
    <h1>GAME OVER</h1>
    <div id="final-score" style="font-size:20px; margin-bottom:25px; text-align:center;"></div>
    <button id="retry-btn">もう一度遊ぶ</button>
  </div>
  <div id="controls">
    <div id="btn-lr" class="ctrl-btn">◀　｜　▶</div>
    <div id="btn-atk" class="ctrl-btn">ATK</div>
  </div>
</div>
<script>
const canvas = document.getElementById('gameCanvas');
const ctx = canvas.getContext('2d');
const container = document.getElementById('game-container');
function resize() { canvas.width = container.clientWidth; canvas.height = container.clientHeight; }
window.addEventListener('resize', resize); resize();

let gameState = 'TITLE', score = 0, coins = 0, lives = 3, frameCount = 0, bgOffsetY = 0;
const player = { x: canvas.width / 2, y: canvas.height - 170, width: 60, height: 80, speed: 5.5, moveDir: 0, atkState: 0, atkTimer: 0, invincibleTimer: 0 };
let enemies = [], effects = [], slashEffect = null;

const btnLR = document.getElementById('btn-lr');
const btnAtk = document.getElementById('btn-atk');
function handleLR(e) {
  e.preventDefault(); if (gameState !== 'PLAYING') return;
  const rect = btnLR.getBoundingClientRect();
  let cx = e.touches ? e.touches[0].clientX : e.clientX;
  player.moveDir = (cx - rect.left < rect.width / 2) ? -1 : 1;
  btnLR.classList.add('pressed');
}
function stopLR(e) { e.preventDefault(); player.moveDir = 0; btnLR.classList.remove('pressed'); }
btnLR.addEventListener('touchstart', handleLR, {passive: false});
btnLR.addEventListener('touchmove', handleLR, {passive: false});
btnLR.addEventListener('touchend', stopLR, {passive: false});
btnLR.addEventListener('mousedown', handleLR); btnLR.addEventListener('mouseup', stopLR);

function triggerAttack(e) {
  e.preventDefault(); if (gameState !== 'PLAYING') return;
  if (player.atkState === 0) {
    player.atkState = 1; player.atkTimer = 0;
    btnAtk.classList.add('pressed'); setTimeout(() => btnAtk.classList.remove('pressed'), 100);
  }
}
btnAtk.addEventListener('touchstart', triggerAttack, {passive: false});
btnAtk.addEventListener('mousedown', triggerAttack);

document.getElementById('start-btn').addEventListener('click', startGame);
document.getElementById('retry-btn').addEventListener('click', startGame);

function startGame() {
  document.getElementById('title-screen').style.display = 'none';
  document.getElementById('gameover-screen').style.display = 'none';
  score = 0; coins = 0; lives = 3; enemies = []; effects = [];
  player.x = canvas.width / 2; player.y = canvas.height - 175; player.atkState = 0; player.invincibleTimer = 0;
  gameState = 'PLAYING';
}

function spawnEnemy() {
  const isHard = Math.random() < 0.3;
  const radius = isHard ? 28 : 22;
  enemies.push({ x: radius + Math.random() * (canvas.width - radius * 2), y: -30, radius: radius, hp: isHard ? 3 : 1, maxHp: isHard ? 3 : 1, speed: isHard ? 1.6 : 2.5, vy: 0, isHard: isHard, hitFlash: 0 });
}

function checkAttackHit() {
  const atkX = player.x, atkY = player.y - 45;
  slashEffect = { x: atkX, y: atkY, timer: 8 };
  for (let i = enemies.length - 1; i >= 0; i--) {
    let e = enemies[i];
    if (Math.abs(e.x - atkX) < 65 + e.radius && Math.abs(e.y - atkY) < 60 + e.radius) {
      e.hp -= 1; e.hitFlash = 6;
      if (e.hp <= 0) {
        score += e.isHard ? 300 : 100;
        let gc = e.isHard ? 3 : 1; coins += gc;
        effects.push({ x: e.x, y: e.y, text: `+${gc}🪙`, timer: 30 });
        enemies.splice(i, 1);
      } else {
        e.vy = -10;
        effects.push({ x: e.x, y: e.y - 20, text: "HIT!", timer: 15 });
      }
    }
  }
}

function damagePlayer() {
  if (player.invincibleTimer > 0) return;
  lives -= 1; player.invincibleTimer = 60;
  if (lives <= 0) {
    gameState = 'GAMEOVER';
    document.getElementById('final-score').innerHTML = `SCORE: ${score}<br>COINS: ${coins}枚`;
    document.getElementById('gameover-screen').style.display = 'flex';
  }
}

function update() {
  if (gameState !== 'PLAYING') return;
  frameCount++; bgOffsetY = (bgOffsetY + 3) % 40;
  player.x += player.moveDir * player.speed;
  player.x = Math.max(player.width/2, Math.min(canvas.width - player.width/2, player.x));
  if (player.invincibleTimer > 0) player.invincibleTimer--;

  if (player.atkState > 0) {
    player.atkTimer++;
    if (player.atkState === 1 && player.atkTimer >= 4) { player.atkState = 2; player.atkTimer = 0; }
    else if (player.atkState === 2 && player.atkTimer >= 5) { player.atkState = 3; player.atkTimer = 0; checkAttackHit(); }
    else if (player.atkState === 3 && player.atkTimer >= 9) { player.atkState = 0; player.atkTimer = 0; }
  }

  let spawnInterval = Math.max(35, 80 - Math.floor(score / 500) * 5);
  if (frameCount % spawnInterval === 0) spawnEnemy();

  for (let i = enemies.length - 1; i >= 0; i--) {
    let e = enemies[i]; if (e.hitFlash > 0) e.hitFlash--;
    if (e.vy < 0) { e.y += e.vy; e.vy += 0.8; } else { e.y += e.speed; }
    if (Math.hypot(e.x - player.x, e.y - player.y) < e.radius + 25) { damagePlayer(); enemies.splice(i, 1); continue; }
    if (e.y > canvas.height - 90) { damagePlayer(); enemies.splice(i, 1); }
  }
  for (let i = effects.length - 1; i >= 0; i--) { effects[i].y -= 1; effects[i].timer--; if (effects[i].timer <= 0) effects.splice(i, 1); }
  if (slashEffect && slashEffect.timer > 0) slashEffect.timer--;
}

function drawPlayer() {
  ctx.save(); ctx.translate(player.x, player.y);
  ctx.fillStyle = '#e53935';
  let sway = Math.sin(frameCount * 0.2) * 4;
  ctx.beginPath(); ctx.ellipse(-24, -10 + sway, 9, 24, 0.3, 0, Math.PI*2); ctx.fill();
  ctx.beginPath(); ctx.ellipse(24, -10 - sway, 9, 24, -0.3, 0, Math.PI*2); ctx.fill();
  ctx.fillStyle = '#ffe0b2'; ctx.beginPath(); ctx.arc(0, -15, 18, 0, Math.PI*2); ctx.fill();
  ctx.fillStyle = '#e53935'; ctx.beginPath(); ctx.arc(0, -18, 19, Math.PI, 0); ctx.fill();
  ctx.fillStyle = '#3949ab'; ctx.fillRect(-14, 2, 28, 28);
  ctx.strokeStyle = '#8d6e63'; ctx.lineWidth = 6; ctx.lineCap = 'round';
  ctx.beginPath();
  if (player.atkState === 0) { ctx.moveTo(15, 10); ctx.lineTo(28, -15); }
  else if (player.atkState === 1) { ctx.moveTo(15, 10); ctx.lineTo(35, 10); }
  else if (player.atkState === 2) { ctx.moveTo(10, 5); ctx.lineTo(5, -45); }
  else if (player.atkState === 3) { ctx.moveTo(0, 5); ctx.lineTo(-25, -45); }
  ctx.stroke();
  ctx.restore();
}

function draw() {
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  ctx.fillStyle = '#3b4d3b'; ctx.fillRect(0, 0, canvas.width, canvas.height);
  ctx.fillStyle = '#4a614a';
  for (let y = bgOffsetY - 40; y < canvas.height; y += 40) ctx.fillRect(20, y, canvas.width - 40, 20);

  enemies.forEach(e => {
    ctx.save(); ctx.translate(e.x, e.y);
    ctx.fillStyle = e.hitFlash > 0 ? '#fff' : (e.isHard ? '#ff6b81' : '#48dbfb');
    ctx.beginPath(); ctx.arc(0, 0, e.radius, 0, Math.PI*2); ctx.fill();
    if (e.isHard) {
      ctx.fillStyle = '#333'; ctx.fillRect(-18, -e.radius-10, 36, 5);
      ctx.fillStyle = '#2ed573'; ctx.fillRect(-18, -e.radius-10, 36*(e.hp/e.maxHp), 5);
    }
    ctx.fillStyle = '#222'; ctx.beginPath(); ctx.arc(-7, -2, 3, 0, Math.PI*2); ctx.arc(7, -2, 3, 0, Math.PI*2); ctx.fill();
    ctx.restore();
  });

  if (player.invincibleTimer % 6 < 3) drawPlayer();

  if (slashEffect && slashEffect.timer > 0) {
    ctx.strokeStyle = 'rgba(255,255,255,0.9)'; ctx.lineWidth = 6;
    ctx.beginPath(); ctx.arc(slashEffect.x, slashEffect.y + 15, 55, Math.PI*1.15, Math.PI*1.85); ctx.stroke();
  }
  effects.forEach(ef => {

