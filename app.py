"""
Hourling - a website that changes with the time of day.

Run:
    pip install flask
    python app.py
Open http://127.0.0.1:5000

- The sun moves left -> right across the sky from 6 AM to 6 PM,
  the crescent moon from 6 PM to 6 AM, in real time.
- Use the clock in the bottom-right corner to jump to any time:
  the sun / moon glide along their path to that time.
"""
from datetime import datetime
from zoneinfo import ZoneInfo

from flask import Flask, jsonify, render_template_string, request

app = Flask(__name__)
TZ = ZoneInfo("Asia/Kolkata")

# Key colours of the sky at certain hours (hour, top colour, bottom colour).
# The page blends smoothly between neighbouring keyframes.
SKY_KEYS = [
    (0.0,  "#050814", "#141a35"),
    (4.5,  "#0b1030", "#2a2350"),
    (6.0,  "#ff9a8b", "#ffd6a5"),   # dawn
    (8.0,  "#6ec3ff", "#d6f0ff"),
    (12.0, "#2f8fff", "#a8dcff"),   # noon
    (16.0, "#4aa3ff", "#ffe3b0"),
    (18.0, "#ff6a3d", "#7a3b8f"),   # sunset
    (19.5, "#2a1f55", "#10132b"),
    (24.0, "#050814", "#141a35"),
]

PHASES = [
    # (start hour, end hour, phase, greeting, message)
    (0, 5, "night", "Good night", "It's late. Save your work and get some sleep."),
    (5, 8, "dawn", "Good morning", "Fresh start. Good time to plan the day."),
    (8, 12, "morning", "Good morning", "Peak focus hours. Tackle the hard stuff."),
    (12, 16, "afternoon", "Good afternoon", "Lunch done? Time for labs and builds."),
    (16, 19, "evening", "Good evening", "Wrap up, go outside, recharge."),
    (19, 24, "night", "Good night", "It's late. Save your work and get some sleep."),
]

def get_now():
    """Current time in IST, or the time chosen with ?time=HH:MM."""
    now = datetime.now(TZ)
    chosen = request.args.get("time")
    if chosen:
        try:
            h, m = map(int, chosen.split(":")[:2])
            now = now.replace(hour=h % 24, minute=m % 60)
        except ValueError:
            pass
    return now


def build_state(now):
    hour = now.hour + now.minute / 60
    phase, greeting, message = next(
        (p, g, m) for s, e, p, g, m in PHASES if s <= hour < e)
    return {
        "phase": phase,
        "greeting": greeting,
        "message": message,
    }


@app.route("/api/state")
def api_state():
    return jsonify(build_state(get_now()))


@app.route("/")
def index():
    return render_template_string(PAGE, s=build_state(get_now()), sky=SKY_KEYS)


PAGE = """<!DOCTYPE html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Hourling</title>
<link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;500;700&display=swap" rel="stylesheet">
<style>
*{box-sizing:border-box}
html,body{margin:0;height:100%}
body{font-family:Outfit,system-ui,sans-serif;overflow:hidden;color:var(--ink,#f5f7ff);
  background:linear-gradient(var(--top,#050814),var(--bottom,#141a35))}
#stars{position:fixed;inset:0}
.star{position:absolute;width:2px;height:2px;background:#fff;border-radius:50%;
  animation:twinkle 3s infinite ease-in-out}
@keyframes twinkle{50%{opacity:.2}}

/* sun and moon are positioned every frame by JS */
.orb{position:fixed;left:0;top:0;will-change:transform}
#sun{width:96px;height:96px;margin:-48px 0 0 -48px;border-radius:50%;
  background:radial-gradient(#fff7c2,#ffd23f);box-shadow:0 0 90px 34px rgba(255,210,63,.5)}
/* crescent: an empty circle whose offset shadow forms the moon */
#moon{width:80px;height:80px;margin:-40px 0 0 -40px;border-radius:50%;
  box-shadow:20px -6px 0 0 #f4f1de;filter:drop-shadow(0 0 14px rgba(225,230,255,.55));
  transform-origin:center}

.hills{position:fixed;left:0;bottom:0;width:100%;height:30vh;z-index:1}
main{position:relative;z-index:2;height:100%;display:flex;flex-direction:column;
  justify-content:center;padding:0 8vw 10vh;gap:.4rem}
#clock{font-size:clamp(56px,13vw,140px);font-weight:700;line-height:1;
  letter-spacing:-.02em;font-variant-numeric:tabular-nums}
#clock small{font-size:.35em;font-weight:500;opacity:.75;margin-left:.2em}
#greeting{font-size:clamp(22px,4vw,40px);font-weight:500}
#message{font-size:18px;opacity:.85;max-width:34ch}
#clock .sec{font-size:.55em;opacity:.8}

/* the plant: grows during the day, fruit drops at midnight */
#plant{position:fixed;z-index:1;left:0;top:0;width:clamp(140px,19vw,250px);height:auto;overflow:visible}
.bar{margin-top:1.2rem;width:min(420px,100%);height:6px;border-radius:9px;background:rgba(255,255,255,.25)}
.bar>div{height:100%;border-radius:9px;background:currentColor}

/* bottom-right clock you can change */
#dial{position:fixed;right:16px;bottom:16px;z-index:3;width:230px;padding:14px 16px;
  border-radius:16px;color:#fff;background:rgba(10,14,30,.72);
  font-size:14px;display:grid;gap:10px}
#dialTime{font-size:28px;font-weight:700;font-variant-numeric:tabular-nums;line-height:1}
#mode{font-size:12px;opacity:.8}
#dial .row{display:flex;gap:8px}
#dial input[type=time]{flex:1;font:inherit;font-size:16px;padding:6px 8px;border-radius:8px;border:0}
#dial input[type=range]{width:100%;accent-color:#ffd23f}
#dial button{font:inherit;padding:6px 12px;border-radius:8px;border:0;cursor:pointer;
  background:#ffd23f;color:#14213d;font-weight:500}
#dial button:disabled{opacity:.45;cursor:default}
@media (max-width:600px){ #dial{left:16px;width:auto;top:16px;bottom:auto}main{padding:150px 8vw 30vh}}
</style></head>
<body>
<div id="stars"></div>
<div id="sun" class="orb"></div>
<div id="moon" class="orb"></div>
<svg class="hills" viewBox="0 0 1440 300" preserveAspectRatio="none">
  <path id="h1" d="M0 140 Q360 40 720 130 T1440 100 V300 H0Z"/>
  <path id="h2" d="M0 210 Q400 120 800 200 T1440 170 V300 H0Z"/>
</svg>
<svg id="plant" viewBox="0 0 220 320" aria-hidden="true">
  <defs><clipPath id="aboveGround"><rect x="-300" y="-400" width="820" height="696"/></clipPath></defs>
  <g clip-path="url(#aboveGround)">
  <g id="old"></g>                      <!-- yesterday's plant, withers after midnight -->
  <path id="stem" fill="none" stroke="#3f8f3a" stroke-linecap="round"/>
  <g id="leaves"></g>
  <g id="flower"></g>
  <circle id="bud" r="0" fill="#5fae45"/>
  <circle id="fruit" r="0" fill="#e2362b"/>
  <ellipse id="seed" rx="5" ry="3.5" fill="#c8a165" opacity="0"/>
  </g>
</svg>

<main>
  <div id="clock">--:--</div>
  <div id="greeting">{{s.greeting}}</div>
  <div id="message">{{s.message}}</div>
  <div class="bar" title="How much of the day has passed"><div id="prog"></div></div>
</main>

<div id="dial">
  <div><div id="dialTime">--:--:--</div><div id="mode">Live</div></div>
  <div class="row">
    <input type="time" id="pick" aria-label="Choose a time">
    <button id="live" disabled>Live</button>
  </div>
  <input type="range" id="slide" min="0" max="1439" step="1" aria-label="Scrub through the day">
</div>

<script>
{
  const SKY = {{ sky|tojson }};
  const $ = id => document.getElementById(id);
  const sun = $('sun'), moon = $('moon'), starsEl = $('stars');

  // ---- stars ----
  for (let i = 0; i < 140; i++) {
    const d = document.createElement('div');
    d.className = 'star';
    d.style.left = Math.random() * 100 + '%';
    d.style.top = Math.random() * 70 + '%';
    d.style.animationDelay = Math.random() * 3 + 's';
    starsEl.appendChild(d);
  }

  // ---- colour helpers ----
  const rgb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
  const mix = (a, b, t) => a.map((v, i) => Math.round(v + (b[i] - v) * t));
  const css = c => `rgb(${c.join(',')})`;
  function skyAt(h) {
    for (let i = 0; i < SKY.length - 1; i++) {
      const [h1, t1, b1] = SKY[i], [h2, t2, b2] = SKY[i + 1];
      if (h >= h1 && h <= h2) {
        const t = (h - h1) / (h2 - h1);
        return [mix(rgb(t1), rgb(t2), t), mix(rgb(b1), rgb(b2), t)];
      }
    }
    return [rgb(SKY[0][1]), rgb(SKY[0][2])];
  }
  function starsAt(h) {
    if (h >= 19.5 || h < 4.5) return 1;
    if (h >= 18) return (h - 18) / 1.5;
    if (h >= 4.5 && h < 6) return 1 - (h - 4.5) / 1.5;
    return 0;
  }

  // ---- time keeping ----
  // offsetMs = how far the shown time is from real time (0 = live)
  let offsetMs = 0;
  const istParts = d => {
    const p = new Intl.DateTimeFormat('en-GB', {timeZone: 'Asia/Kolkata',
      hour: '2-digit', minute: '2-digit', second: '2-digit', hourCycle: 'h23'})
      .formatToParts(d);
    const g = t => +p.find(x => x.type === t).value;
    return {h: g('hour'), m: g('minute'), s: g('second'), ms: d.getMilliseconds()};
  };
  const targetHour = () => {
    const t = istParts(new Date(Date.now() + offsetMs));
    return t.h + t.m / 60 + (t.s + t.ms / 1000) / 3600;
  };
  const pad = n => String(n).padStart(2, '0');
  const fmt = (h, withSec) => {
    const tot = Math.floor(((h % 24) + 24) % 24 * 3600);
    const H = Math.floor(tot / 3600), M = Math.floor(tot / 60) % 60, S = tot % 60;
    const h12 = H % 12 || 12, ap = H < 12 ? 'AM' : 'PM';
    return withSec ? `${pad(H)}:${pad(M)}:${pad(S)}` : [`${h12}:${pad(M)}`, pad(S), ap];
  };


  // ---- the plant ----
  // Day cycle (shown hour h):
  //  0:00-0:18  ripe fruit drops from yesterday's plant and bounces on the soil
  //  0:18-1:30  old plant withers away, fruit shrinks and turns into a seed
  //  1:30-3:00  seed sinks into the soil
  //  3:00-12:00 sprout -> stem grows, leaves unfold
  // 11:00-14:00 bud forms, 14:00-17:00 flower blooms, 19:00-20:30 petals fall
  // 18:30-22:00 fruit grows, 21:00-23:30 it ripens green -> red ... repeat
  const NS = 'http://www.w3.org/2000/svg';
  const GROUND = 292, BASEX = 110, FULL = 205;
  // leaf positions up the stem (fraction of height); the last two are the pair at the tip
  const LEAF_F = [.18, .3, .42, .54, .66, .78, .86, .86];
  const LEAF_S = [1, 1, 1, 1, 1, 1, .7, .7];          // full size of each leaf
  const LEAF_D = 'M0 0 Q14 -11 30 0 Q14 11 0 0Z';
  const seg = (h, a, b) => Math.max(0, Math.min(1, (h - a) / (b - a)));
  const mk = (tag, attrs, parent) => {
    const e = document.createElementNS(NS, tag);
    for (const k in attrs) e.setAttribute(k, attrs[k]);
    parent.appendChild(e); return e;
  };
  const hex = c => css(c);
  function stemPt(H, bend, topX, f) {           // point on the curved stem
    const p0 = [BASEX, GROUND + 6], p1 = [BASEX + bend, GROUND - H / 2], p2 = [topX, GROUND - H];
    const u = 1 - f;
    return [u*u*p0[0] + 2*u*f*p1[0] + f*f*p2[0], u*u*p0[1] + 2*u*f*p1[1] + f*f*p2[1]];
  }
  const stemD = (H, bend, topX) =>
    `M${BASEX} ${GROUND + 6} Q${BASEX + bend} ${GROUND - H / 2} ${topX} ${GROUND - H}`;
  const leafTf = (pt, i, s) =>
    `translate(${pt[0]} ${pt[1]}) rotate(${i % 2 ? -150 : -30}) scale(${s})`;

  // yesterday's (full-grown) plant
  const oldG = $('old');
  const oldStem = mk('path', {d: stemD(FULL, 8, BASEX), fill: 'none', 'stroke-width': 6,
                              'stroke-linecap': 'round'}, oldG);
  const oldLeaves = LEAF_F.map((f, i) =>
    mk('path', {d: LEAF_D, transform: leafTf(stemPt(FULL, 8, BASEX, f), i, LEAF_S[i])}, oldG));

  // today's plant
  const leaves = LEAF_F.map(() => mk('path', {d: LEAF_D, fill: '#4fa83d'}, $('leaves')));
  const flower = $('flower');
  for (let i = 0; i < 6; i++)
    mk('ellipse', {cx: 0, cy: -15, rx: 8, ry: 15, fill: '#ff8fb8',
                   transform: `rotate(${i * 60})`}, flower);
  const stem = $('stem'), bud = $('bud'), fruit = $('fruit'), seed = $('seed');
  const GREEN = rgb('#3f8f3a'), BROWN = rgb('#7a5a32'), LEAF = rgb('#4fa83d');
  const UNRIPE = rgb('#6cbf3a'), RIPE = rgb('#e2362b'), ROT = rgb('#6b4a2a');
  const fruitTop = [BASEX, GROUND - FULL + 2];


  // --- sit the plant exactly on the front hill's surface ---
  // front hill path: M0 210 Q400 120 800 200 T1440 170  (viewBox 1440 x 300)
  const HILL = [[[0, 210], [400, 120], [800, 200]], [[800, 200], [1200, 280], [1440, 170]]];
  const qb = (a, b, c, t) => (1 - t) ** 2 * a + 2 * (1 - t) * t * b + t * t * c;
  function hillY(x) {                      // y on the hill (viewBox units) at x
    for (const [p0, p1, p2] of HILL) {
      if (x < p0[0] || x > p2[0]) continue;
      let lo = 0, hi = 1;
      for (let i = 0; i < 30; i++) {
        const m = (lo + hi) / 2;
        qb(p0[0], p1[0], p2[0], m) < x ? lo = m : hi = m;
      }
      return qb(p0[1], p1[1], p2[1], lo);
    }
    return 200;
  }
  function placePlant() {
    const svgEl = $('plant'), hills = document.querySelector('.hills').getBoundingClientRect();
    const W = innerWidth, w = svgEl.getBoundingClientRect().width, scale = w / 220;
    const cx = W * (W < 600 ? 0.72 : 0.66);          // where the plant stands
    const gy = hills.top + hillY(cx / W * 1440) / 300 * hills.height + 3;
    svgEl.style.transform = `translate(${cx - BASEX * scale}px, ${gy - GROUND * scale}px)`;
  }
  placePlant();
  addEventListener('resize', placePlant);

  function drawPlant(h, now, night) {
    $('plant').style.filter = `brightness(${1 - night * .45})`;

    // --- yesterday's plant + falling fruit (just after midnight) ---
    if (h < 1.5) {
      const wilt = seg(h, 0, 1.2);
      const col = css(mix(GREEN, BROWN, wilt));
      oldG.style.opacity = 1 - seg(h, 0.3, 1.5);
      oldG.setAttribute('transform', `rotate(${wilt * 8} ${BASEX} ${GROUND})`);
      oldStem.setAttribute('stroke', col);
      oldLeaves.forEach(l => l.setAttribute('fill', css(mix(LEAF, BROWN, wilt))));

      let x = fruitTop[0], y, r = 14, col2 = RIPE, op = 1;
      const p = seg(h, 0, 0.3);
      const yG = GROUND - r;
      if (p < 0.8) y = fruitTop[1] + (yG - fruitTop[1]) * (p / 0.8) ** 2;   // gravity
      else y = yG - Math.sin((p - 0.8) / 0.2 * Math.PI) * 14;              // bounce
      if (h >= 0.3) {                         // fruit decays into a seed
        const d = seg(h, 0.3, 1.2);
        r = 14 - 8 * d; y = GROUND - r; col2 = mix(RIPE, ROT, d); x = BASEX + 18 * p;
        op = 1 - seg(h, 1.0, 1.5);
      } else x = BASEX + 18 * p;
      fruit.setAttribute('cx', x); fruit.setAttribute('cy', y);
      fruit.setAttribute('r', r); fruit.setAttribute('fill', css(col2));
      fruit.style.opacity = op;
    } else {
      oldG.style.opacity = 0;
    }

    // --- seed: appears from the fruit, then sinks into the soil ---
    if (h >= 0.9 && h < 3) {
      seed.style.opacity = seg(h, 0.9, 1.4);
      seed.setAttribute('cx', BASEX + 18);
      seed.setAttribute('cy', GROUND - 4 + 20 * seg(h, 1.5, 3));
    } else seed.style.opacity = 0;

    // --- today's plant ---
    const g = seg(h, 3, 12), grow = 1 - (1 - g) ** 2;
    const H = FULL * grow;
    const sway = Math.sin(now / 1400) * 3 * grow;
    const topX = BASEX + sway;
    if (H > 1) {
      stem.setAttribute('d', stemD(H, 8 * grow, topX));
      stem.setAttribute('stroke-width', 2 + 4 * grow);
      stem.style.opacity = 1;
    } else stem.style.opacity = 0;

    // leaves ride up the stem as it grows: they pop out tiny and grow to full size.
    // The tip pair is there from the first sprout; lower leaves join one by one.
    LEAF_F.forEach((f, i) => {
      const gi = i >= 6 ? 0 : f * 0.7;               // growth level when this leaf appears
      const start = i >= 6 ? 0.55 : 0.3;            // the sprout's first pair starts bigger
      const s = seg(g, gi, gi + 0.08) * (start + (1 - start) * g) * LEAF_S[i];
      if (s <= 0 || H <= 1) { leaves[i].style.opacity = 0; return; }
      leaves[i].style.opacity = 1;
      leaves[i].setAttribute('transform', leafTf(stemPt(H, 8 * grow, topX, f), i, s));
    });

    const top = [topX, GROUND - H];
    // bud -> flower centre
    const budR = 7 * seg(h, 11, 14) * (1 - seg(h, 18.5, 20));
    bud.setAttribute('r', budR);
    bud.setAttribute('cx', top[0]); bud.setAttribute('cy', top[1]);
    bud.setAttribute('fill', css(mix(rgb('#5fae45'), rgb('#ffd23f'), seg(h, 14, 16))));
    // petals
    const bloom = seg(h, 14, 17) * (1 - seg(h, 19, 20.5));
    flower.setAttribute('transform', `translate(${top[0]} ${top[1]}) scale(${bloom})`);
    flower.style.opacity = bloom > 0 ? 1 : 0;

    // fruit grows and ripens on the plant (the midnight drop is handled above)
    if (h >= 1.5) {
      const fr = 14 * seg(h, 18.5, 22);
      fruit.style.opacity = fr > 0 ? 1 : 0;
      fruit.setAttribute('r', fr);
      fruit.setAttribute('cx', top[0]); fruit.setAttribute('cy', top[1] + 2);
      fruit.setAttribute('fill', css(mix(UNRIPE, RIPE, seg(h, 21, 23.5))));
    }
  }

  // ---- animated "shown" hour: glides toward the target time ----
  let shown = targetHour();
  let tween = null;                       // {from, delta, start, dur}
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  function glideTo(target) {
    let delta = ((target - shown) % 24 + 24) % 24;   // forward distance
    if (delta > 12) delta -= 24;                       // or go backward if shorter
    const dur = reduce ? 0 : 1200 + Math.abs(delta) * 220;  // longer jump = longer glide
    tween = {from: shown, delta, start: performance.now(), dur};
  }
  const ease = t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;

  // ---- place sun / moon on their arc ----
  // t: 0 = rising on the left, 1 = setting on the right
  function place(el, t, extra) {
    const W = innerWidth, H = innerHeight;
    if (t < -0.08 || t > 1.08) { el.style.transform = `translate(-200px,-200px)`; return; }
    const x = (0.04 + t * 0.92) * W;
    const y = (0.92 - Math.sin(Math.max(0, Math.min(1, t)) * Math.PI) * 0.72) * H
              + (t < 0 || t > 1 ? 60 : 0);
    el.style.transform = `translate(${x}px,${y}px)` + (extra || '');
  }

  // ---- render every frame ----
  let lastSec = -1, lastFetchKey = '';
  function frame(now) {
    const target = targetHour();
    if (tween) {
      const p = tween.dur ? Math.min(1, (now - tween.start) / tween.dur) : 1;
      // keep moving the end point with real time while gliding
      const base = tween.from + tween.delta * ease(p);
      let drift = ((target - (tween.from + tween.delta)) % 24 + 24) % 24;
      if (drift > 12) drift -= 24;          // real time that passed during the glide
      shown = base + drift * ease(p);
      if (p >= 1) tween = null;
    } else {
      shown = target;
    }
    const h = ((shown % 24) + 24) % 24;

    // sky + stars + hills
    const [top, bot] = skyAt(h);
    const b = document.body.style;
    b.setProperty('--top', css(top));
    b.setProperty('--bottom', css(bot));
    b.setProperty('--ink', h >= 7 && h < 17 ? '#14213d' : '#f5f7ff');
    starsEl.style.opacity = starsAt(h);
    $('h1').setAttribute('fill', css(bot.map(v => Math.round(v * .55))));
    $('h2').setAttribute('fill', css(bot.map(v => Math.round(v * .35))));

    // sun 6:00 -> 18:00, moon 18:00 -> 6:00 (both left -> right)
    place(sun, (h - 6) / 12);
    const mt = ((h - 18 + 24) % 24) / 12;
    place(moon, mt > 1.5 ? mt - 2 : mt, ` rotate(${-30 + mt * 60}deg)`); // crescent tilts as it travels

    drawPlant(h, now, starsAt(h));

    // clocks (update text once per shown second)
    const sec = Math.floor(h * 3600);
    if (sec !== lastSec) {
      lastSec = sec;
      const [t12, ss, ap] = fmt(h, false);
      $('clock').innerHTML = `${t12}<span class="sec">:${ss}</span><small>${ap}</small>`;
      $('dialTime').textContent = fmt(h, true);
      $('prog').style.width = (h / 24 * 100) + '%';
      if (!tween && document.activeElement !== $('slide')) $('slide').value = Math.floor(h * 60);
      // ask Python for greeting/message when the shown minute changes
      const key = fmt(h, true).slice(0, 5);
      if (!tween && key !== lastFetchKey) { lastFetchKey = key; loadState(key); }
    }
    requestAnimationFrame(frame);
  }

  async function loadState(hhmm) {
    try {
      const r = await fetch('/api/state?time=' + encodeURIComponent(hhmm));
      const s = await r.json();
      $('greeting').textContent = s.greeting;
      $('message').textContent = s.message;
    } catch (e) { console.log('state fetch failed', e); }
  }

  // ---- bottom-right clock controls ----
  function setShownTime(hours) {
    const nowH = (() => { const t = istParts(new Date()); return t.h + t.m / 60 + t.s / 3600; })();
    offsetMs = (hours - nowH) * 3600 * 1000;
    $('mode').textContent = 'Showing a chosen time';
    $('live').disabled = false;
    glideTo(hours);
  }
  $('pick').addEventListener('change', e => {
    if (!e.target.value) return;
    const [H, M] = e.target.value.split(':').map(Number);
    setShownTime(H + M / 60);
  });
  $('slide').addEventListener('input', e => setShownTime(e.target.value / 60));
  $('live').addEventListener('click', () => {
    offsetMs = 0;
    $('mode').textContent = 'Live';
    $('live').disabled = true;
    $('pick').value = '';
    glideTo(targetHour());
  });

  requestAnimationFrame(frame);
}
</script>
</body></html>
"""

if __name__ == "__main__":
    # Hosting platforms give the port in $PORT and need 0.0.0.0 (all interfaces).
    # Locally this still opens on http://127.0.0.1:5000
    import os
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)),
            debug=os.environ.get("FLASK_DEBUG") == "1")
