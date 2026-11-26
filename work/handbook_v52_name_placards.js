(() => {
  const neutral = {
    bodyX: 0, tilt: 0, stretch: 0, gazeX: 0, gazeY: 0, blink: 0,
    waveX: 0, waveY: 0, gripX: 0, gripY: 0, slack: 0, tagAngle: 0, flip: 0, rays: .9, trail: .7,
  };
  const motions = /* NAME_PLACARD_MOTIONS */ {};
  const swayDelay = 235;
  const relayOverlap = 420;
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const rows = [...document.querySelectorAll('[data-name-placards]')];
  const fields = Object.keys(neutral);
  const parts = ['torso', 'pupil', 'eye', 'nearArm', 'farArm', 'freeHand', 'grippingHand', 'link', 'tag', 'tagSurface', 'rays', 'ticks'];
  const origin = {x: 118, y: 179};

  function poseAt(frames, time) {
    const next = frames.findIndex(([at]) => at >= time);
    if (next < 1) return {...neutral, ...frames[next < 0 ? frames.length - 1 : 0][1]};
    const [start, a] = frames[next - 1];
    const [end, b] = frames[next];
    const t = (time - start) / (end - start);
    const weight = t * t * (3 - 2 * t);
    return Object.fromEntries(fields.map(field => {
      const from = a[field] ?? neutral[field];
      const to = b[field] ?? neutral[field];
      return [field, from + (to - from) * weight];
    }));
  }

  function draw(nodes, pose) {
    const {bodyX, tilt, stretch, gazeX, gazeY, blink, waveX, waveY, gripX, gripY, slack, tagAngle, flip, rays, trail} = pose;
    const width = 1 - stretch * .45;
    const height = 1 + stretch;
    const angle = tilt * Math.PI / 180;
    const sine = Math.sin(angle);
    const cosine = Math.cos(angle);
    const transform = (key, value) => nodes[key].setAttribute('transform', value);
    const shoulder = (x, y) => {
      const dx = (x - origin.x) * width;
      const dy = (y - origin.y) * height;
      return [origin.x + bodyX + dx * cosine - dy * sine, origin.y + dx * sine + dy * cosine];
    };
    transform('torso', `translate(${origin.x + bodyX} ${origin.y}) rotate(${tilt}) scale(${width} ${height}) translate(${-origin.x} ${-origin.y})`);
    transform('pupil', `translate(${gazeX} ${gazeY})`);
    transform('eye', `translate(0 108) scale(1 ${1 - blink}) translate(0 -108)`);
    const [leftX, leftY] = shoulder(57, 134);
    const [rightX, rightY] = shoulder(184, 133);
    const freeX = 37 + bodyX + waveX;
    const freeY = 103 + waveY;
    const handX = 209 + gripX;
    const handY = 155 + gripY;
    const holeX = handX + 16 + slack;
    const holeY = handY + 2;
    const face = Math.cos(flip * 2 * Math.PI);
    const faceScale = (face < 0 ? -1 : 1) * Math.max(.045, Math.abs(face));
    nodes.nearArm.setAttribute('d', `M${leftX} ${leftY} C${leftX - 14} ${leftY - 4} ${freeX + 2} ${freeY + 13} ${freeX} ${freeY}`);
    nodes.farArm.setAttribute('d', `M${rightX} ${rightY} C${rightX + 13} ${rightY + 1} ${handX - 10} ${handY - 8} ${handX} ${handY}`);
    nodes.link.setAttribute('d', `M${handX + 5} ${handY} Q${handX + 10} ${handY - 1} ${holeX} ${holeY}`);
    transform('freeHand', `translate(${freeX} ${freeY})`);
    transform('grippingHand', `translate(${handX} ${handY})`);
    transform('tag', `translate(${holeX} ${holeY}) rotate(${tagAngle})`);
    transform('tagSurface', `scale(1 ${faceScale})`);
    nodes.tagSurface.classList.toggle('reverse', face < 0);
    transform('rays', `translate(${bodyX} ${-stretch * 24})`);
    nodes.rays.setAttribute('opacity', rays);
    const tagRadians = tagAngle * Math.PI / 180;
    const tailX = holeX + 116 * Math.cos(tagRadians) - 8 * faceScale * Math.sin(tagRadians);
    const tailY = holeY + 116 * Math.sin(tagRadians) + 8 * faceScale * Math.cos(tagRadians);
    transform('ticks', `translate(${tailX} ${tailY})`);
    nodes.ticks.setAttribute('opacity', trail);
  }

  const controls = rows.map(row => {
    const scenes = [...row.querySelectorAll('.name-placard-scene')].map(svg => Object.fromEntries(
      parts.map(part => [part, svg.querySelector(`[data-part="${part}"]`)]),
    ));
    const keys = [...row.querySelectorAll('.name-placard-scene')].map(svg => svg.dataset.motion || row.dataset.motion);
    const frames = keys.map(key => motions[key]);
    const relay = new Set(keys).size > 1;
    let cursor = 0;
    const offsets = frames.map((timeline, index) => {
      const at = relay ? cursor : index * swayDelay;
      cursor += timeline.at(-1)[0] - relayOverlap;
      return at;
    });
    return {row, scenes, button: row.querySelector('[data-placard-replay]'), frames, offsets};
  });
  let animation = 0;
  let active = null;
  function stop() {
    cancelAnimationFrame(animation);
    if (active) {
      for (const scene of active.scenes) draw(scene, neutral);
      active.row.removeAttribute('data-playing');
    }
    active = null;
  }
  function play(control) {
    stop();
    active = control;
    control.button.querySelector('span').textContent = '重播';
    control.row.dataset.playing = '';
    const start = performance.now();
    const end = Math.max(...control.frames.map((timeline, index) => timeline.at(-1)[0] + control.offsets[index]));
    function frame(now) {
      const time = now - start;
      control.scenes.forEach((scene, index) => draw(scene, poseAt(control.frames[index], Math.max(0, time - control.offsets[index]))));
      if (time < end) animation = requestAnimationFrame(frame);
      else stop();
    }
    animation = requestAnimationFrame(frame);
  }
  for (const control of controls) {
    for (const scene of control.scenes) draw(scene, neutral);
    control.button.addEventListener('click', () => play(control));
  }
  document.addEventListener('visibilitychange', () => { if (document.hidden) stop(); });
  const observer = new IntersectionObserver(entries => {
    for (const entry of entries) {
      if (entry.target === active?.row && !entry.isIntersecting) stop();
    }
  });
  for (const row of rows) observer.observe(row);
  if (!reduced.matches) {
    const first = new IntersectionObserver(([entry]) => {
      if (!entry.isIntersecting || entry.intersectionRatio < .5) return;
      first.disconnect();
      if (!active && !document.hidden) play(controls[0]);
    }, {threshold: .5});
    first.observe(rows[0]);
  }
})();
