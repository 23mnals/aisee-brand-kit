const motionToggle = document.querySelector('#asset-motion-toggle');
const motionInput = motionToggle.querySelector('input');
const compressedCharacterClips = /* APPROVED_CHARACTER_CLIPS */ '';
const clipBytes = Uint8Array.from(atob(compressedCharacterClips), char => char.charCodeAt(0));
const characterClips = JSON.parse(new TextDecoder('utf-8').decode(pako.inflate(clipBytes)));
const galleryClips = [...scene.querySelectorAll('[data-actor]')].map((actor, index) => ({
  id: actor.dataset.actor,
  name: actor.querySelector('title').textContent,
  mount: surface => mountBannerClip(surface, index),
}));
for (const [id, clip] of Object.entries(characterClips)) {
  galleryClips.push({ id, name: clip.name, mount: surface => mountCharacterClip(surface, id, clip) });
}
const clipsById = new Map(galleryClips.map(clip => [clip.id, clip]));
const motionButtons = [];
const galleryScene = createGalleryScene();
let galleryMotion;
let galleryViewer;
let activeClip;
let galleryFrame;
let hoverDelay;

function stopGalleryClip() {
  clearTimeout(hoverDelay);
  cancelAnimationFrame(galleryFrame);
  if (!activeClip) return;
  activeClip.surface.removeAttribute('data-motion-playing');
  activeClip.art.remove();
  activeClip = null;
}

function createGalleryScene() {
  const preview = scene.cloneNode(true);
  for (const element of preview.querySelectorAll(':scope > title, :scope > desc, :scope > rect')) {
    element.remove();
  }
  preview.setAttribute('viewBox', '0 0 280 211');
  preview.removeAttribute('width');
  preview.removeAttribute('height');
  preview.removeAttribute('aria-labelledby');
  preview.setAttribute('aria-hidden', 'true');
  preview.classList.add('asset-motion-art');
  for (const actor of preview.querySelectorAll('[data-actor]')) actor.removeAttribute('transform');
  // Keep SVG masks and clip paths local to this copy of the scene.
  for (const node of preview.querySelectorAll('*')) {
    if (node.id) node.id += '-asset-preview';
    for (const attribute of node.attributes) {
      if (attribute.value.includes('url(#')) {
        attribute.value = attribute.value.replace(/url\(#([^)]+)\)/g, 'url(#$1-asset-preview)');
      }
    }
  }
  return preview;
}

function mountBannerClip(surface, index) {
  surface.append(galleryScene);
  galleryMotion ??= createCrewMotion(galleryScene);
  for (const [i, actor] of [...galleryScene.querySelectorAll('[data-actor]')].entries()) {
    actor.style.visibility = i === index ? 'visible' : 'hidden';
  }
  const [first, last] = clips[index];
  // The approved standalone bow includes the final blink settling at 7.24 s.
  const end = galleryClips[index].id === 'avatar-hotpink-bow' ? 7.24 : last;
  return { art: galleryScene, duration: end - first, draw: elapsed => galleryMotion.drawClip(index, first + elapsed) };
}

function mountCharacterClip(surface, assetId, clip) {
  const art = new DOMParser().parseFromString(clip.svg, 'image/svg+xml').documentElement;
  art.classList.replace('artwork', 'asset-motion-art');
  art.removeAttribute('width');
  art.removeAttribute('height');
  surface.append(art);
  try {
    return { art, duration: clip.duration, draw: createCharacterMotion(art, assetId, clip.pose) };
  } catch (error) {
    art.remove();
    throw error;
  }
}

function motionEnabled() {
  return motionInput.checked && !motionToggle.hidden && !document.hidden;
}

function playGalleryClip(surface, clip, canPlay, manual = false) {
  if (!motionEnabled() || !canPlay()) return;
  stopGalleryClip();
  const { art, duration, draw } = clip.mount(surface);
  activeClip = { surface, art, manual };
  surface.setAttribute('data-motion-playing', '');
  const started = performance.now();
  draw(0);

  function advance(now) {
    const elapsed = (now - started) / 1000;
    if (elapsed >= duration || !motionEnabled() || !canPlay()) {
      stopGalleryClip();
      return;
    }
    draw(elapsed);
    galleryFrame = requestAnimationFrame(advance);
  }
  galleryFrame = requestAnimationFrame(advance);
}

function createMotionButton(clip) {
  const button = document.createElement('button');
  button.type = 'button';
  button.className = 'asset-motion-play';
  button.setAttribute('aria-label', '播放动作 ' + clip.name);
  button.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5.5 19 12 9 18.5Z" fill="currentColor"/></svg>';
  return button;
}

for (const clip of galleryClips) {
  const card = document.querySelector(`#chapter-14 .asset[data-id="${clip.id}"]`);
  if (!card) continue;
  const thumb = card.querySelector('.thumb');
  const button = createMotionButton(clip);
  button.hidden = true;
  const canPlay = () => !card.hidden && !galleryViewer?.open;
  card.append(button);
  card.dataset.assetMotion = '';
  motionButtons.push(button);
  button.addEventListener('click', () => playGalleryClip(thumb, clip, canPlay, true));
  card.addEventListener('pointerenter', event => {
    if (event.pointerType !== 'mouse' || reduction.matches || !motionEnabled() || !canPlay()) return;
    hoverDelay = setTimeout(() => playGalleryClip(thumb, clip, canPlay), 140);
  });
  card.addEventListener('pointerleave', () => {
    clearTimeout(hoverDelay);
    if (activeClip?.surface === thumb && !activeClip.manual) stopGalleryClip();
  });
  thumb.addEventListener('click', stopGalleryClip, true);
  thumb.addEventListener('keydown', event => {
    if (event.key === 'Enter' || event.key === ' ') stopGalleryClip();
  }, true);
}
document.addEventListener('DOMContentLoaded', () => {
  galleryViewer = document.querySelector('#gallery-viewer');
  const stage = galleryViewer.querySelector('.gallery-stage');
  let lastSurface;
  // The static viewer replaces the frame on each change of material. Its opening
  // transition and the character animation share that frame without replacing it.
  const observer = new MutationObserver(() => {
    const surface = galleryViewer.open ? stage.querySelector('.gallery-art') : null;
    if (surface === lastSurface) return;
    if (lastSurface && activeClip?.surface === lastSurface) stopGalleryClip();
    lastSurface = surface;
    const clip = clipsById.get(surface?.dataset.galleryId);
    if (!clip || !motionEnabled()) return;
    const canPlay = () => galleryViewer.open && surface.parentElement === stage;
    let button = surface.querySelector('.asset-motion-play');
    if (!button) {
      button = createMotionButton(clip);
      surface.append(button);
      button.addEventListener('click', () => playGalleryClip(surface, clip, canPlay, true));
    }
    playGalleryClip(surface, clip, canPlay, true);
  });
  observer.observe(galleryViewer, { attributes: true, attributeFilter: ['open'] });
  observer.observe(stage, { childList: true });
}, { once: true });

motionInput.addEventListener('change', () => {
  for (const button of motionButtons) button.hidden = !motionInput.checked;
  if (!motionInput.checked) stopGalleryClip();
});
reduction.addEventListener('change', stopGalleryClip);
document.addEventListener('visibilitychange', () => {
  if (document.hidden) stopGalleryClip();
});
