(() => {
  'use strict';

  const chapter = document.querySelector('#chapter-14');
  const viewer = document.querySelector('#gallery-viewer');
  const stage = viewer.querySelector('.gallery-stage');
  const results = chapter.querySelector('#asset-results');
  const cards = new Map([...results.querySelectorAll('.asset[data-category="mascot"]')]
    .map(card => [card.dataset.id, card]));
  const roundOutlines = /* ROUND_OUTLINES */ {};
  const outlineWidth = /* BODY_OUTLINE_WIDTH */ 0;
  const ns = 'http://www.w3.org/2000/svg';
  const posterAngle = 105;
  const state = {outline: false, pointed: false, angle: posterAngle};
  const controls = [];
  const originals = new Map();
  const nearbyCards = new Set();
  const imageRevisions = new WeakMap();
  const motionBodies = new WeakMap();
  const controlMarkup = `
    <label class="aisee-toggle" data-color="lime" data-size="16">
      <input class="aisee-sr-only" type="checkbox" role="switch" data-see-outline>
      <span class="aisee-toggle__control" aria-hidden="true"><span class="aisee-toggle__thumb"></span></span>
      <span class="aisee-toggle__label">身体描边</span>
    </label>
    <div class="see-head-options" role="group" aria-label="头型">
      <button type="button" data-see-head="rounded" aria-pressed="true">圆拱</button>
      <button type="button" data-see-head="pointed" aria-pressed="false">尖顶</button>
    </div>
    <label class="see-apex-angle" hidden>
      <span>尖顶角度</span>
      <input type="range" min="100" max="160" step="1" value="${posterAngle}">
      <output aria-hidden="true">${posterAngle}°</output>
    </label>`;
  const bodySelector = 'g[data-part="body"] > path:first-of-type, g[id$="-body-layer-asset-preview"] > path:first-of-type';
  const rounded = value => Number(value.toFixed(2));
  const svgParser = new DOMParser();
  const serializer = new XMLSerializer();
  let revision = 0;
  let edited = new Map();
  let shapeOutlines = new Map();
  let pendingFrame = 0;

  function makeControls() {
    const group = document.createElement('div');
    group.className = 'see-variants';
    group.setAttribute('role', 'group');
    group.setAttribute('aria-label', '人物造型');
    group.innerHTML = controlMarkup;
    controls.push(group);
    group.querySelector('[data-see-outline]').addEventListener('change', event => {
      state.outline = event.currentTarget.checked;
      update();
    });
    for (const button of group.querySelectorAll('[data-see-head]')) {
      button.addEventListener('click', () => {
        state.pointed = button.dataset.seeHead === 'pointed';
        update();
      });
    }
    group.querySelector('input[type="range"]').addEventListener('input', event => {
      state.angle = event.currentTarget.valueAsNumber;
      update();
    });
    return group;
  }

  function syncControls() {
    for (const group of controls) {
      const angle = group.querySelector('.see-apex-angle');
      group.querySelector('[data-see-outline]').checked = state.outline;
      for (const button of group.querySelectorAll('[data-see-head]')) {
        button.setAttribute('aria-pressed', String((button.dataset.seeHead === 'pointed') === state.pointed));
      }
      angle.hidden = !state.pointed;
      const range = angle.querySelector('input');
      const output = angle.querySelector('output');
      const readout = state.angle + '°';
      if (range.valueAsNumber !== state.angle) range.value = state.angle;
      range.setAttribute('aria-valuetext', readout);
      if (output.value !== readout) output.value = readout;
    }
  }

  // The Signal Feed and rewrite posters use a straight-sided silhouette
  // with a shallow taper and small fillets. Keep each frame's body anchors.
  function pointedBody(path, angle) {
    const body = /^M([\d\s.,-]+)C([\d\s.,C-]+)Q([\d\s.,-]+)H/.exec(path);
    if (!body) return path;
    const numbers = segment => segment.match(/-?(?:\d*\.)?\d+/g).map(Number);
    const curves = numbers(body[2]);
    if (curves.length !== 24) return path;
    const [left] = numbers(body[1]);
    const right = curves[22];
    const apex = curves.slice(10, 12);
    const baseline = numbers(body[3])[3];
    const width = right - left;
    const slope = Math.tan((180 - angle) * Math.PI / 360);
    const inset = width * .065;
    const shoulder = x => [x, apex[1] + Math.abs(x - apex[0]) * slope];
    const vertices = [[left, baseline], shoulder(left + inset), apex,
      shoulder(right - inset), [right, baseline]];
    const fillets = [.04, .025, .009, .025, .04];
    const point = ([x, y]) => `${rounded(x)} ${rounded(y)}`;
    return vertices.map((vertex, index) => {
      const insetPoint = target => {
        const dx = target[0] - vertex[0], dy = target[1] - vertex[1];
        const fraction = width * fillets[index] / Math.hypot(dx, dy);
        return point([vertex[0] + dx * fraction, vertex[1] + dy * fraction]);
      };
      const before = insetPoint(vertices[(index + 4) % 5]);
      const after = insetPoint(vertices[(index + 1) % 5]);
      return `${index === 0 ? 'M' : 'L'}${before} Q${point(vertex)} ${after}`;
    }).join(' ') + 'Z';
  }

  function measuredOutline(path) {
    const length = path.getTotalLength();
    const count = Math.max(24, Math.ceil(length / 2));
    const points = Array.from({length: count}, (_, index) => path.getPointAtLength(index * length / count));
    const left = [];
    const right = [];
    for (const [index, point] of points.entries()) {
      const previous = points[(index + count - 1) % count];
      const next = points[(index + 1) % count];
      const dx = next.x - previous.x;
      const dy = next.y - previous.y;
      const magnitude = Math.hypot(dx, dy) || 1;
      const phase = Math.PI * 2 * index / count;
      const pressure = 1 + .24 * Math.cos(phase + .72) + .10 * Math.sin(2 * phase + .504);
      const radius = outlineWidth * .5 * pressure;
      const x = -dy * radius / magnitude;
      const y = dx * radius / magnitude;
      left.push(`${rounded(point.x + x)} ${rounded(point.y + y)}`);
      right.push(`${rounded(point.x - x)} ${rounded(point.y - y)}`);
    }
    return 'M' + left.join('L') + 'ZM' + right.reverse().join('L') + 'Z';
  }

  function applyShape(path, raw, outline, cache = true, settings = state) {
    const shape = settings.pointed ? pointedBody(raw, settings.angle) : raw;
    if (path.getAttribute('d') !== shape) path.setAttribute('d', shape);
    if (!settings.outline) {
      outline.setAttribute('display', 'none');
      return shape;
    }
    outline.removeAttribute('display');
    let border = roundOutlines[shape] || shapeOutlines.get(shape);
    if (!border) {
      border = measuredOutline(path);
      if (cache) shapeOutlines.set(shape, border);
    }
    if (outline.getAttribute('d') !== border) outline.setAttribute('d', border);
    return shape;
  }

  function addOutline(path) {
    const outline = path.ownerDocument.createElementNS(ns, 'path');
    outline.setAttribute('data-body-outline', '');
    outline.setAttribute('fill', '#111111');
    outline.setAttribute('fill-rule', 'evenodd');
    outline.setAttribute('stroke', 'none');
    if (path.hasAttribute('transform')) outline.setAttribute('transform', path.getAttribute('transform'));
    path.after(outline);
    return outline;
  }

  function original(id) {
    if (!originals.has(id)) {
      originals.set(id, fetch(files[id].svg).then(response => {
        if (!response.ok) throw new Error('Cannot open ' + id);
        return response.text();
      }));
    }
    return originals.get(id);
  }

  function artwork(id) {
    if (!edited.has(id)) {
      const settings = {...state};
      edited.set(id, original(id).then(source => {
        const doc = svgParser.parseFromString(source, 'image/svg+xml');
        const path = doc.querySelector('#body-layer > path');
        const outline = addOutline(path);
        applyShape(path, path.getAttribute('d'), outline, true, settings);
        if (!settings.outline) outline.remove();
        return serializer.serializeToString(doc.documentElement);
      }));
    }
    return edited.get(id);
  }

  function updateImage(image, id) {
    const current = revision;
    if (imageRevisions.get(image) === current) return;
    imageRevisions.set(image, current);
    if (!state.outline && !state.pointed) {
      if (image.getAttribute('src') !== files[id].svg) image.src = files[id].svg;
      return;
    }
    artwork(id).then(svg => {
      if (revision === current && image.isConnected) {
        image.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg);
      }
    }).catch(error => {
      if (imageRevisions.get(image) === current) imageRevisions.delete(image);
      console.error(error);
    });
  }

  function updateGalleryImage() {
    const frame = stage.querySelector('.gallery-art');
    const enabled = cards.has(frame?.dataset.galleryId);
    detailControls.hidden = !enabled;
    const image = frame?.querySelector(':scope > img');
    if (enabled && image) updateImage(image, frame.dataset.galleryId);
  }

  function updateMotionBody(path) {
    const motion = motionBodies.get(path);
    const current = path.getAttribute('d');
    if (motion.applied === current && motion.revision === revision) return;
    if (motion.applied !== current) motion.raw = current;
    motion.applied = applyShape(path, motion.raw, motion.outline, Object.hasOwn(roundOutlines, motion.raw));
    motion.revision = revision;
    if (motion.mask && motion.mask.getAttribute('d') !== motion.applied) {
      motion.mask.setAttribute('d', motion.applied);
    }
  }

  function prepareMotion(svg) {
    for (const path of svg.querySelectorAll(bodySelector)) {
      if (!motionBodies.has(path)) {
        if (!state.outline && !state.pointed) continue;
        const mask = svg.querySelector('[data-part="paint-body-mask"]');
        motionBodies.set(path, {outline: addOutline(path), mask});
      }
      updateMotionBody(path);
    }
  }

  function update() {
    revision++;
    edited = new Map();
    shapeOutlines = new Map();
    syncControls();
    if (pendingFrame) return;
    pendingFrame = requestAnimationFrame(() => {
      pendingFrame = 0;
      for (const card of nearbyCards) {
        if (card.hidden) continue;
        updateImage(card.querySelector('.thumb > img'), card.dataset.id);
        const art = card.querySelector('.asset-motion-art');
        if (art) prepareMotion(art);
      }
      if (viewer.open) {
        updateGalleryImage();
        const art = stage.querySelector('.asset-motion-art');
        if (art) prepareMotion(art);
      }
    });
  }

  const galleryControls = makeControls();
  results.querySelector('#asset-motion-toggle').before(galleryControls);
  const detailControls = makeControls();
  viewer.querySelector('.gallery-description').after(detailControls);
  const libraryTools = chapter.querySelector('.library-tools');
  detailControls.hidden = true;
  galleryControls.hidden = !libraryTools.hasAttribute('data-character-tools');
  syncControls();

  const visibleCards = new IntersectionObserver(entries => {
    for (const {target: card, isIntersecting} of entries) {
      if (isIntersecting && !card.hidden) {
        nearbyCards.add(card);
        updateImage(card.querySelector('.thumb > img'), card.dataset.id);
        const art = card.querySelector('.asset-motion-art');
        if (art) prepareMotion(art);
      } else {
        nearbyCards.delete(card);
      }
    }
  }, {rootMargin: '140px 0px'});
  for (const card of cards.values()) visibleCards.observe(card);

  const visibility = new MutationObserver(() => {
    galleryControls.toggleAttribute('hidden', !libraryTools.hasAttribute('data-character-tools'));
  });
  visibility.observe(libraryTools, {attributes: true, attributeFilter: ['data-character-tools']});

  const artworkChanges = new MutationObserver(changes => {
    let frameChanged = false;
    const motionShapes = new Set();
    for (const change of changes) {
      if (change.type === 'attributes') {
        if (motionBodies.has(change.target)) motionShapes.add(change.target);
        continue;
      }
      if (change.target === stage) frameChanged = true;
      for (const node of change.addedNodes) {
        if (node.matches?.('.asset-motion-art') && node.isConnected) prepareMotion(node);
      }
    }
    for (const path of motionShapes) if (path.isConnected) updateMotionBody(path);
    if (frameChanged) updateGalleryImage();
  });
  const artworkOptions = {childList: true, attributes: true, attributeFilter: ['d'], subtree: true};
  artworkChanges.observe(results, artworkOptions);
  artworkChanges.observe(stage, artworkOptions);

  viewer.addEventListener('click', async event => {
    const button = event.target.closest('button[data-download][data-format="svg"]');
    const id = button?.dataset.download;
    if (!cards.has(id) || (!state.outline && !state.pointed)) return;
    event.preventDefault();
    event.stopPropagation();
    button.disabled = true;
    const version = state.pointed ? '-pointed-' + state.angle + 'deg' : '';
    const suffix = state.outline ? '-outline' : '';
    const live = viewer.querySelector('.gallery-live');
    try {
      const svg = await artwork(id);
      const url = URL.createObjectURL(new Blob([svg], {type: 'image/svg+xml'}));
      const link = document.createElement('a');
      link.href = url;
      link.download = id + version + suffix + '.svg';
      link.click();
      setTimeout(() => URL.revokeObjectURL(url), 1500);
      live.textContent = '已下载 ' + link.download;
    } catch (error) {
      live.textContent = '下载 SVG 失败，请重试。';
      console.error(error);
    } finally {
      button.disabled = false;
    }
  }, true);
})();
