// Движения батыра (Tripo auto-rig + пресеты): walk / idle / look_around / slash.
// Ходьба у Tripo с root motion: бедро уезжает вперёд за цикл и в конце цикла прыгает назад.
// Убираем линейный дрейф бедра (вертикальное покачивание остаётся) — батыр идёт на месте,
// а земля едет навстречу ровно с той скоростью, с которой шла бы опорная нога: стопы не скользят.
//
// createHeroMotion(T, gltf, k) → { mixer, speed(), play(name), auto(), mode, update(dt) }
//   k — масштаб, с которым модель будет поставлена в сцену (вызывать до hero.scale.setScalar(k));
//   speed() — м/с для прокрутки земли.

export const MOTIONS = [
  { id: 'auto', kk: '✦ Авто', ru: 'сам' },
  { id: 'walk', kk: 'Жүру', ru: 'идёт' },
  { id: 'idle', kk: 'Тұру', ru: 'стоит' },
  { id: 'look_around', kk: 'Барлау', ru: 'осматривается' },
  { id: 'slash', kk: 'Қылыш', ru: 'удар саблей' },
];

// «Дозор»: идёт по степи, останавливается осмотреться, снова идёт, рубит саблей, переводит дух.
const PATROL = [['walk', 7], ['look_around', 6.5], ['walk', 6], ['slash', 0], ['idle', 4]];

function stripRootDrift(T, clip) {
  if (clip.__drift != null) return clip.__drift;   // GLTF кэшируется: клип уже выпрямлен при первом показе — не обнулять скорость
  for (const tr of clip.tracks) {
    if (!/(^|\.)Hip\.position$/.test(tr.name) && !tr.name.endsWith('Hip.position')) continue;
    const v = tr.values, t = tr.times, n = t.length, D = t[n - 1] - t[0] || 1;
    const d = [v[(n - 1) * 3] - v[0], v[(n - 1) * 3 + 1] - v[1], v[(n - 1) * 3 + 2] - v[2]];
    for (let i = 0; i < n; i++) { const f = (t[i] - t[0]) / D; for (let c = 0; c < 3; c++) v[i * 3 + c] -= d[c] * f; }
    return (clip.__drift = Math.hypot(d[0], d[1], d[2]) / clip.duration);   // ед. модели (в пространстве родителя бедра) в секунду
  }
  return 0;
}

export function createHeroMotion(T, g, k) {
  const hero = g.scene, clips = {};
  for (const c of g.animations) clips[c.name] = c;
  let walkSpeed = 0;
  if (clips.walk) {
    // вызывать ДО масштабирования модели в сцене: масштаб родителя бедра — в единицах исходной модели
    hero.updateMatrixWorld(true);
    let ps = 1; hero.traverse(o => { if (o.name === 'Hip' && o.parent) { const s = new T.Vector3(); o.parent.getWorldScale(s); ps = s.x; } });
    walkSpeed = stripRootDrift(T, clips.walk) * ps * k;
  }
  const mixer = new T.AnimationMixer(hero), acts = {};
  for (const n in clips) { const a = mixer.clipAction(clips[n]); if (n === 'slash') { a.setLoop(T.LoopOnce); a.clampWhenFinished = true; } acts[n] = a; }
  const first = acts.walk || Object.values(acts)[0];
  let cur = first; cur.play();
  let mode = 'auto', step = 0, left = PATROL[0][1];

  function play(name, fade = 0.45) {
    const a = acts[name]; if (!a) return;
    if (a === cur && name !== 'slash') return;
    a.reset(); a.setEffectiveWeight(1); a.setEffectiveTimeScale(1); a.play();
    if (cur && cur !== a) cur.crossFadeTo(a, fade, false); else a.fadeIn(fade);
    cur = a;
  }
  function next() { step = (step + 1) % PATROL.length; const [n, s] = PATROL[step]; left = s || (acts[n] ? acts[n].getClip().duration - 0.35 : 1); play(n); }

  mixer.addEventListener('finished', e => { if (mode === 'slash' && e.action === acts.slash) { play('idle', 0.6); } });

  return {
    mixer, acts,
    get mode() { return mode; },
    set(m) { mode = m; if (m === 'auto') { step = -1; next(); } else play(m); },
    // скорость земли: только пока идёт ходьба, с учётом её веса в кроссфейде
    speed() { const a = acts.walk; return a && a.isRunning() ? walkSpeed * a.getEffectiveWeight() : 0; },
    update(dt) { if (mode === 'auto') { left -= dt; if (left <= 0) next(); } mixer.update(dt); },
  };
}
