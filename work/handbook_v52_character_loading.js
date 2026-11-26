(() => {
  const frames = document.querySelectorAll('[data-character-image="loading"]');
  const visibility = new IntersectionObserver(entries => {
    for (const { target, isIntersecting } of entries) {
      if (target.dataset.characterImage === 'loading') {
        target.classList.toggle('character-image-in-view', isIntersecting);
      }
    }
  });

  for (const frame of frames) {
    const image = frame.querySelector('img');
    const settle = state => {
      visibility.unobserve(frame);
      frame.classList.remove('character-image-in-view');
      frame.dataset.characterImage = state;
    };
    const reveal = async () => {
      try {
        await image.decode();
        settle('ready');
      } catch {
        settle('unavailable');
      }
    };

    if (image.hasAttribute('src') && image.complete) {
      reveal();
    } else {
      image.addEventListener('load', reveal, { once: true });
      image.addEventListener('error', () => settle('unavailable'), { once: true });
    }
    visibility.observe(frame);
  }
})();
