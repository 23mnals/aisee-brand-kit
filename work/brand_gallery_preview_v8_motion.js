  function openingFrames(source, destination) {
    const startX = source.left + source.width / 2 - (destination.left + destination.width / 2);
    const startY = source.top + source.height / 2 - (destination.top + destination.height / 2);
    const startScale = Math.sqrt(source.width * source.height / (destination.width * destination.height));
    const distance = Math.hypot(startX, startY);
    const duration = Math.round(Math.min(510, 430 + distance * .16));

    // Precompute one continuous curve so the browser can play it without JS per frame.
    const frames = Array.from({ length: 41 }, (_, index) => {
      const t = index / 40;
      const remainingTravel = (1 - t) ** 4;
      const remainingGrowth = (1 - t) ** 5.4;
      const settle = Math.max(0, (t - .35) / .65);
      const breath = .027 * Math.sin(Math.PI * settle) ** 2;
      const scale = 1 + (startScale - 1) * remainingGrowth + breath;
      const x = startX * remainingTravel;
      const y = startY * remainingTravel;
      return { transform: `translate3d(${x}px, ${y}px, 0) scale(${scale})`, offset: t };
    });

    return { frames, duration };
  }

  function open(card, button) {
    opener = button;
    sequence = cards.filter(item => !item.hidden);
    closing = false;
    stopMotion();
    viewer.classList.remove('is-closing');
    const source = button.getBoundingClientRect();
    render(card);
    viewer.showModal();
    document.documentElement.style.overflow = 'hidden';
    viewer.querySelector('.gallery-close').focus({ preventScroll: true });
    if (reduced.matches) return;

    const art = viewer.querySelector('.gallery-art');
    const { frames, duration } = openingFrames(source, art.getBoundingClientRect());
    play(art, frames, { duration });
    play(viewer.querySelector('.gallery-info'), [
      { transform: 'translateX(8px)', opacity: 0 },
      { transform: 'none', opacity: 1 },
    ], { duration: 245, delay: 65, fill: 'backwards', easing: ease });
  }
