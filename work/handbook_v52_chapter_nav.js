(() => {
  const chapters = [...document.querySelectorAll('section.chapter')];
  const navLinks = [...document.querySelectorAll('.nav-group a')];
  const sidebar = document.querySelector('.sidebar');
  const sidebarLinks = navLinks.filter(link => sidebar.contains(link));
  const reduceMotion = matchMedia('(prefers-reduced-motion: reduce)');
  const markers = new Map(navLinks.map(link => {
    const marker = document.createElement('i');
    marker.className = 'chapter-location-dot';
    marker.setAttribute('aria-hidden', 'true');
    link.append(marker);
    return [link, marker];
  }));

  const flyingDot = document.createElement('i');
  flyingDot.className = 'chapter-arc-dot';
  flyingDot.setAttribute('aria-hidden', 'true');
  flyingDot.hidden = true;
  document.body.append(flyingDot);

  let current;
  let flight;
  let trackingFrame = 0;
  let scrollPause = false;
  let resumeTimer;

  function setCurrent(id) {
    if (id === current) return;
    current = id;
    for (const link of navLinks) {
      if (link.hash === '#' + id) link.setAttribute('aria-current', 'location');
      else link.removeAttribute('aria-current');
    }
  }

  function clearFlight() {
    if (flight) flight.cancel();
    flight = null;
    sidebar.classList.remove('chapter-arc-active');
    flyingDot.hidden = true;
  }

  function flyTo(id) {
    const markerFor = chapter => markers.get(sidebarLinks.find(link => link.hash === '#' + chapter));
    const from = flight ? flyingDot.getBoundingClientRect() : markerFor(current)?.getBoundingClientRect();
    clearFlight();
    setCurrent(id);
    const to = markerFor(id)?.getBoundingClientRect();
    if (reduceMotion.matches || !from?.width || !to?.width) return;
    const dx = to.left - from.left;
    const dy = to.top - from.top;
    const distance = Math.hypot(dx, dy);
    if (distance < 4) return;

    const available = sidebar.getBoundingClientRect().right - Math.max(from.right, to.right) - 8;
    const bow = Math.max(4, Math.min(58, available, distance * .19));
    const keyframes = Array.from({length: 31}, (_, step) => {
      const t = step / 30;
      const arc = Math.sin(Math.PI * t);
      const x = from.left + dx * t + bow * arc;
      const y = from.top + dy * t;
      return {transform: `translate3d(${x}px, ${y}px, 0) scale(${1 + .16 * arc})`};
    });
    sidebar.classList.add('chapter-arc-active');
    flyingDot.hidden = false;
    const motion = flyingDot.animate(keyframes, {
      duration: Math.min(480, 215 + distance * .47),
      easing: 'cubic-bezier(.28,.08,.25,1)',
      fill: 'both',
    });
    flight = motion;
    motion.onfinish = () => { if (flight === motion) clearFlight(); };
  }

  function updateFromScroll() {
    trackingFrame = 0;
    if (scrollPause) return;
    let id;
    for (const chapter of chapters) {
      if (chapter.getBoundingClientRect().top > innerHeight * .28) break;
      id = chapter.id;
    }
    if (id !== current) clearFlight();
    setCurrent(id);
  }

  function waitForDestination() {
    scrollPause = true;
    clearTimeout(resumeTimer);
    resumeTimer = setTimeout(() => { scrollPause = false; }, 180);
  }

  function scrollByHand() {
    if (!scrollPause && !flight) return;
    scrollPause = false;
    clearTimeout(resumeTimer);
    clearFlight();
  }

  document.addEventListener('click', event => {
    if (event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    const link = event.target.closest('.nav-group a, .contents a');
    const id = link?.hash.slice(1);
    if (!chapters.some(chapter => chapter.id === id)) return;
    // Existing sound feedback reads the previous selection during this click.
    queueMicrotask(() => {
      waitForDestination();
      flyTo(id);
    });
  });
  window.addEventListener('scroll', () => {
    if (scrollPause) waitForDestination();
    else if (!trackingFrame) trackingFrame = requestAnimationFrame(updateFromScroll);
  }, {passive: true});
  window.addEventListener('wheel', scrollByHand, {passive: true});
  window.addEventListener('touchmove', scrollByHand, {passive: true});
  window.addEventListener('keydown', event => {
    if (!event.target.closest('button, input, select, textarea, [contenteditable]') &&
        ['ArrowUp','ArrowDown','PageUp','PageDown','Home','End',' '].includes(event.key)) scrollByHand();
  });
  window.addEventListener('resize', () => {
    clearFlight();
    updateFromScroll();
  });
  sidebar.addEventListener('scroll', clearFlight, {passive: true});
  reduceMotion.addEventListener('change', clearFlight);
  updateFromScroll();
})();
