(() => {
  const marker = document.getElementById('book-see-cursor');
  const logo = marker.querySelector('img');
  const root = document.documentElement;
  const active = 'book-see-cursor-active';
  const enabled = window.matchMedia('(any-hover: hover) and (any-pointer: fine) and (prefers-reduced-motion: no-preference)');
  const editable = 'textarea, [contenteditable]:not([contenteditable="false"]), input:not([type]), input:is([type="text"], [type="search"], [type="email"], [type="url"], [type="tel"], [type="password"], [type="number"])';
  let loaded = false;
  let press;
  let mousePoint;
  let keyboardMode = false;

  logo.decode().then(() => { loaded = true; }, () => {});

  function hideMarker() {
    root.classList.remove(active);
    press?.cancel();
    if (typeof marker.hidePopover === 'function' && marker.matches(':popover-open')) marker.hidePopover();
  }

  function restoreNative() {
    mousePoint = undefined;
    hideMarker();
  }

  function showAboveDialog(dialog) {
    if (!dialog) {
      if (marker.parentElement !== document.body) {
        marker.removeAttribute('popover');
        document.body.append(marker);
      }
      return true;
    }
    if (typeof marker.showPopover !== 'function') return false;
    try {
      if (marker.parentElement !== dialog) {
        if (marker.matches(':popover-open')) marker.hidePopover();
        dialog.append(marker);
        marker.setAttribute('popover', 'manual');
      }
      if (!marker.matches(':popover-open')) marker.showPopover();
      return marker.matches(':popover-open');
    } catch {
      return false;
    }
  }

  function refreshCursor(target) {
    const dialog = target instanceof Element && target.closest('dialog:modal');
    const nativeCursor = !target || target.closest(editable) || target.matches('#gallery-viewer .gallery-stage, #gallery-viewer .gallery-info');
    if (!loaded || !enabled.matches || nativeCursor || !showAboveDialog(dialog)) {
      hideMarker();
      return;
    }
    marker.style.transform = `translate3d(${mousePoint.x}px, ${mousePoint.y}px, 0)`;
    root.classList.add(active);
  }

  function positionCursor(event) {
    if (event.pointerType !== 'mouse' || !enabled.matches) {
      restoreNative();
      return;
    }
    if (event.type === 'pointerover' && keyboardMode) return;
    keyboardMode = false;
    mousePoint = { x: event.clientX, y: event.clientY };
    refreshCursor(event.target instanceof Element ? event.target : null);
  }

  // A modal can open or close under a stationary pointer.
  const dialogChanges = new MutationObserver(() => {
    if (!mousePoint) return;
    refreshCursor(document.elementFromPoint(mousePoint.x, mousePoint.y));
  });
  for (const dialog of document.querySelectorAll('dialog')) {
    dialogChanges.observe(dialog, { attributes: true, attributeFilter: ['open'] });
  }

  const passive = { passive: true };
  document.addEventListener('pointermove', positionCursor, passive);
  document.addEventListener('pointerover', positionCursor, passive);
  document.addEventListener('pointerdown', event => {
    if (event.button !== 0) return;
    positionCursor(event);
    if (!root.classList.contains(active)) return;
    press?.cancel();
    press = logo.animate([
      { transform: 'scale(1)', easing: 'ease-out' },
      { transform: 'scale(.84)', offset: .36, easing: 'cubic-bezier(.16, 1, .3, 1)' },
      { transform: 'scale(1)' },
    ], 190);
  }, passive);

  document.addEventListener('pointerout', event => {
    if (!event.relatedTarget) restoreNative();
  }, passive);
  document.addEventListener('pointercancel', restoreNative, passive);
  document.addEventListener('keydown', () => {
    keyboardMode = true;
    restoreNative();
  });
  document.addEventListener('visibilitychange', restoreNative);
  window.addEventListener('blur', restoreNative);
  enabled.addEventListener('change', restoreNative);
})();
