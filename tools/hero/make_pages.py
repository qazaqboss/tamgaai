#!/usr/bin/env python3
"""Генератор страниц героев из heroes_data.py.

    python3 tools/hero/make_pages.py          # heroes/<id>/index.html для каждого би
    python3 tools/hero/make_pages.py --spa    # печатает JS (HEROES_EXTRA / HERO_BIOS_EXTRA) для index.html

Оформление и 3D-сцена — как у heroes/bogenbay/index.html (CSS берётся оттуда же).
"""
import html, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from heroes_data import HEROES, NAV  # noqa: E402

e = html.escape
TEMPLATE = (ROOT / 'heroes/bogenbay/index.html').read_text()
CSS = re.search(r'<style>(.*?)</style>', TEMPLATE, re.S).group(1)
EXTRA_CSS = """
  .quote { border-left: 2px solid var(--gold); padding: 6px 0 6px 22px; margin: 0 0 80px; }
  .quote p.q { font-size: clamp(18px, 2.2vw, 22px); color: #f3ead6; font-style: italic; line-height: 1.5; }
  .quote .who { color: var(--sub); font-size: 12px; margin-top: 10px; }
  .others { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 14px; margin-top: 70px; }
  .other { display: flex; gap: 14px; align-items: center; padding: 14px; border-radius: 16px; border: 1px solid rgba(197,165,90,.22); background: rgba(255,255,255,.025); text-decoration: none; color: var(--ink); transition: border-color .2s, transform .2s; }
  .other:hover { border-color: var(--gold); transform: translateY(-2px); }
  .other.on { border-color: var(--gold); background: linear-gradient(135deg, rgba(197,165,90,.14), rgba(197,165,90,.03)); }
  .other img { width: 54px; height: 76px; object-fit: contain; flex: none; }
  .other b { display: block; font: 400 17px 'Playfair Display', Georgia, serif; color: #fff; }
  .other small { color: var(--sub); font-size: 11px; }
"""


def others_html(current):
    cards = ''.join(
        f'<a class="other{" on" if hid == current else ""}" href="../{hid}/"><img src="../../images/heroes/{hid}.webp" alt="{e(name)}" loading="lazy">'
        f'<span><b>{e(name)}</b><small>{e(years)} · {e(tag)}</small></span></a>' for hid, name, years, tag in NAV)
    return f'<div class="rule" style="margin-top:70px"><p class="kicker" style="white-space:nowrap">Басқа тұлғалар · Другие</p><span></span></div><div class="others" style="margin-top:0">{cards}</div>'


def page(H):
    B = H['bio']
    TAG = ' <span class="tag">даулы · спорно</span>'
    tl = ''.join(
        f'<li><p class="year serif">{e(y)}</p><h4 class="serif">{e(t)}{TAG if (len(row) > 4 and row[4]) else ""}</h4>'
        f'<p>{e(kk)}</p><p class="ru">{e(ru)}</p></li>'
        for row in B['timeline'] for (y, t, kk, ru) in [row[:4]])
    origin = ''.join(f'<div class="card"><span class="kicker">{e(t)}</span><p>{e(kk)}</p><p class="ru">{e(ru)}</p></div>' for t, kk, ru in B['origin'])
    warm = ''.join(f'<div class="card warm"><h3 class="serif">{e(t)}</h3><p>{e(kk)}</p><p class="ru">{e(ru)}</p></div>' for t, kk, ru in (B['debate'], B['legacy']))
    src = ''.join(f'<li>• <a href="{e(u)}" target="_blank" rel="noopener noreferrer">{e(t)}</a></li>' if u else f'<li>• {e(t)}</li>' for t, u in B['sources'])
    quote = ''
    if B.get('quote'):
        q_kk, q_ru, who = B['quote']
        quote = f'<blockquote class="quote"><p class="q serif">{e(q_kk)}</p><p class="ru">{e(q_ru)}</p><p class="who">— {e(who)}</p></blockquote>'
    chips = ''.join(f'<span class="chip">{e(c)}</span>' for c in H['chips'])
    words = H['kk'].split(' ')
    h1 = e(' '.join(words[:-1])) + '<br>' + e(words[-1]) if len(words) > 1 else e(H['kk'])
    js_hero = json.dumps({'model': '../../' + H['model'], 'height': H['height'], 'fit': H['fit'], 'stride': H['stride']})
    return f'''<!doctype html>
<html lang="kk">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(H['full'])} — 3D және өмірбаян · TAMGA AI</title>
<meta name="description" content="{e(H['full'])} ({e(H['years'])}): 3D-бейне және өмірбаян. {e(H['lead'])}">
<meta property="og:title" content="{e(H['full'])} — 3D және өмірбаян">
<meta property="og:description" content="{e(H['lead'])}">
<meta property="og:image" content="https://tamgaai.vercel.app/images/heroes/{H['id']}.webp">
<link rel="icon" href="../../favicon.svg">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600&family=Playfair+Display:ital,wght@0,400;0,700;1,400&display=swap" rel="stylesheet">
<style>{CSS}{EXTRA_CSS}</style>
</head>
<body>

<section id="stage">
  <div id="loading">Жүктелуде…</div>
  <div class="top"><a href="../../">← TAMGA AI</a><a href="#bio">Өмірбаян ↓</a></div>
  <div class="intro">
    <p class="kicker">Батырлар мен билер · Герои и бии</p>
    <h1 class="serif">{h1}</h1>
    <p class="meta">{e(H['years'])} · {e(H['origin'])}</p>
    <p class="lead">{e(H['lead'])}</p>
  </div>
  <div class="controls">
    <button class="btn" id="walkBtn">❚❚ Тоқтау</button>
    <a class="btn ghost" href="#bio">📜 Өмірбаяны</a>
  </div>
  <p class="hint">Тартып айналдырыңыз · дөңгелекпен / екі саусақпен жақындатыңыз</p>
</section>

<main id="bio">
  <section class="head">
    <div>
      <p class="kicker">Өмірбаян · Биография</p>
      <h2 class="serif">{e(H['full'])}</h2>
      <p style="color:#bfae80;margin-top:10px">{e(H['ru'])}</p>
      <div class="chips">{chips}</div>
      <p style="margin-top:26px;font-size:18px;font-weight:300">{e(H['lead'])}</p>
      <p class="ru">{e(H['ru_note'])}</p>
    </div>
    <div class="portrait"><img src="../../images/heroes/{H['id']}.webp" alt="{e(H['full'])}"></div>
  </section>

  <section class="grid2">{origin}</section>

  <div class="rule"><p class="kicker" style="white-space:nowrap">Өмір жолы · Хронология</p><span></span></div>
  <ol class="tl">{tl}</ol>
  {quote}
  <section class="grid2">{warm}</section>

  <section class="card">
    <span class="kicker">Дереккөздер · Источники</span>
    <ul class="sources">{src}</ul>
    <p class="note">Даталар шамамен берілген; ел аузындағы деректер мен құжаттар әр түрлі болуы мүмкін. · Даты приблизительные; сведения преданий и документов могут расходиться.</p>
  </section>

  {others_html(H['id'])}

  <div style="display:flex;justify-content:center;gap:10px;flex-wrap:wrap;margin-top:50px">
    <a class="btn" href="#stage">◈ 3D-ге оралу</a>
    <a class="btn ghost" href="../../">TAMGA AI басты бет</a>
  </div>
</main>
<footer>© TAMGA AI · 3D-модель: Tripo негізінде, қаңқа мен жүріс — TAMGA AI</footer>

<script type="importmap">{{"imports":{{"three":"https://unpkg.com/three@0.149.0/build/three.module.js","three/addons/":"https://unpkg.com/three@0.149.0/examples/jsm/"}}}}</script>
<script type="module">
import * as T from 'three';
import {{ GLTFLoader }} from 'three/addons/loaders/GLTFLoader.js';
import {{ OrbitControls }} from 'three/addons/controls/OrbitControls.js';
const HERO = {js_hero};

const stage = document.getElementById('stage'), loading = document.getElementById('loading'), walkBtn = document.getElementById('walkBtn');
const renderer = new T.WebGLRenderer({{ antialias: true, alpha: true }});
renderer.setPixelRatio(Math.min(devicePixelRatio, 2)); renderer.outputEncoding = T.sRGBEncoding;
renderer.toneMapping = T.ACESFilmicToneMapping; renderer.toneMappingExposure = 0.95;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = T.PCFSoftShadowMap;
stage.prepend(renderer.domElement);
const scene = new T.Scene(); scene.fog = new T.Fog(0x14100a, 9, 22);
const camera = new T.PerspectiveCamera(42, 1, 0.1, 100);
const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 0.95, 0); controls.enableDamping = true; controls.minDistance = 1.8; controls.maxDistance = 11; controls.maxPolarAngle = Math.PI * 0.49;
controls.autoRotate = true; controls.autoRotateSpeed = 0.6; controls.enablePan = false;
camera.position.set(2.1, 1.5, 3.5);
let idle = 0; controls.addEventListener('start', () => {{ controls.autoRotate = false; idle = 0; }});
const resize = () => {{ const w = stage.clientWidth, h = stage.clientHeight; renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix();
  if (w < 720) {{ controls.target.set(0, 0.9, 0); }} }};
new ResizeObserver(resize).observe(stage); resize();

const sun = new T.DirectionalLight(0xffe2b0, 1.35); sun.position.set(3, 6, 4); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, {{ left: -2, right: 2, top: 3, bottom: -1 }}); sun.shadow.bias = -0.0005; scene.add(sun);
scene.add(new T.HemisphereLight(0xfff2d8, 0x2a1e0e, 0.55));
const rim = new T.DirectionalLight(0xC5A55A, 0.6); rim.position.set(-4, 3, -4); scene.add(rim);

// степь: земля и трава «едут» навстречу шагу — герой идёт на месте и всегда в кадре
const tex = (() => {{ const c = document.createElement('canvas'); c.width = c.height = 512; const g = c.getContext('2d');
  g.fillStyle = '#4e4526'; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 9000; i++) {{ const x = Math.random() * 512, y = Math.random() * 512, l = 2 + Math.random() * 7;
    g.strokeStyle = ['#6b5f33', '#57502b', '#7d6e3b', '#4a4426', '#8a7a44'][i % 5]; g.globalAlpha = 0.35 + Math.random() * 0.4; g.lineWidth = 1;
    g.beginPath(); g.moveTo(x, y); g.lineTo(x + (Math.random() - .5) * 3, y - l); g.stroke(); }}
  const t = new T.CanvasTexture(c); t.wrapS = t.wrapT = T.RepeatWrapping; t.repeat.set(10, 10); t.encoding = T.sRGBEncoding; t.anisotropy = 8; return t; }})();
const ground = new T.Mesh(new T.CircleGeometry(14, 72), new T.MeshStandardMaterial({{ map: tex, roughness: 1 }})); ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; scene.add(ground);
const tufts = []; {{ const gm = new T.MeshStandardMaterial({{ color: 0x5a4f26, roughness: 1, side: T.DoubleSide }}), geo = new T.ConeGeometry(0.012, 0.14, 3, 1, true);
  for (let i = 0; i < 420; i++) {{ const m = new T.Mesh(geo, gm); const r = 0.6 + Math.sqrt(Math.random()) * 9, a = Math.random() * Math.PI * 2;
    m.position.set(Math.cos(a) * r, 0.04, Math.sin(a) * r); m.scale.set(0.8 + Math.random() * 0.6, 0.5 + Math.random() * 0.9, 0.8 + Math.random() * 0.6); m.rotation.z = (Math.random() - .5) * 0.4; scene.add(m); tufts.push(m); }} }}

let mixer = null, walk = null, speedK = 0, walking = true, w = 1;
walkBtn.onclick = () => {{ walking = !walking; walkBtn.textContent = walking ? '❚❚ Тоқтау' : '▶ Жүру'; }};
new GLTFLoader().loadAsync(HERO.model, e => {{ if (e.total) loading.textContent = `Жүктелуде… ${{Math.round(e.loaded / e.total * 100)}}%`; }}).then(g => {{
  const hero = g.scene; hero.updateMatrixWorld(true);
  const box = new T.Box3().setFromObject(hero), k = HERO.height / ((box.max.y - box.min.y) * HERO.fit); // рост без головного убора
  hero.scale.setScalar(k); hero.position.y = -box.min.y * k; scene.add(hero);
  hero.traverse(o => {{ if (o.isMesh) {{ o.castShadow = true; o.receiveShadow = true; o.frustumCulled = false; }} }});
  mixer = new T.AnimationMixer(hero); walk = mixer.clipAction(g.animations[0]); walk.play();
  speedK = HERO.stride * k; loading.remove();
}}).catch(e => {{ console.warn('Модель (GLB) не загрузилась', e); loading.textContent = 'Модель жүктелмеді · не загрузилась'; }});

const clock = new T.Clock();
renderer.setAnimationLoop(() => {{
  const dt = Math.min(0.05, clock.getDelta()); idle += dt; if (idle > 6) controls.autoRotate = true;
  if (mixer) {{ w += ((walking ? 1 : 0) - w) * Math.min(1, dt * 3); walk.setEffectiveWeight(Math.max(0.0001, w)); walk.setEffectiveTimeScale(Math.max(0.05, w)); if (w < 0.02) walk.time = 0; mixer.update(dt);
    const d = speedK * w * dt; tex.offset.y -= d / 2.8; tufts.forEach(m => {{ m.position.z -= d; if (m.position.z < -9.5) m.position.z += 19; }}); }}
  controls.update(); renderer.render(scene, camera);
}});
</script>
</body>
</html>
'''


def spa_js():
    heroes = [{k: H[k] for k in ('id', 'model', 'height', 'fit', 'stride', 'kind', 'kk', 'full', 'ru', 'years', 'origin', 'chips', 'lead', 'facts', 'ru_note')} for H in HEROES]
    bios = {H['id']: H['bio'] for H in HEROES}
    j = lambda o: json.dumps(o, ensure_ascii=False, indent=1)
    return ('        // билер — данные генерирует tools/hero/make_pages.py --spa из tools/hero/heroes_data.py\n'
            f'        const HEROES_EXTRA = {j(heroes)};\n        const HERO_BIOS_EXTRA = {j(bios)};\n')


if __name__ == '__main__':
    if '--spa' in sys.argv:
        sys.stdout.write(spa_js())
    else:
        for H in HEROES:
            out = ROOT / 'heroes' / H['id'] / 'index.html'
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(page(H))
            print('wrote', out.relative_to(ROOT))
        # навигация «Басқа тұлғалар» на странице Бөгенбая
        bp = ROOT / 'heroes/bogenbay/index.html'
        s = bp.read_text()
        s = re.sub(r'\n  <!-- others -->.*?<!-- /others -->', '', s, flags=re.S)
        if '.others {' not in s:
            s = s.replace('</style>', EXTRA_CSS + '</style>', 1)
        s = s.replace('\n  <div style="display:flex;justify-content:center;gap:10px;flex-wrap:wrap;margin-top:50px">',
                      '\n  <!-- others -->' + others_html('bogenbay') + '<!-- /others -->\n  <div style="display:flex;justify-content:center;gap:10px;flex-wrap:wrap;margin-top:50px">', 1)
        bp.write_text(s)
        print('updated', bp.relative_to(ROOT))
