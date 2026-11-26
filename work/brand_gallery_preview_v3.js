(() => {
  const grid = document.querySelector('#chapter-14 #asset-results .asset-list');
  const cards = Array.from(grid.querySelectorAll(':scope > .asset'));
  const aspectRatios = /* CARD_ASPECT_RATIOS */ {};
  grid.dataset.masonry = '';

  // Place each visible work in the shortest column without changing tab order.
  function layout() {
    const style = getComputedStyle(grid);
    const gap = parseFloat(style.getPropertyValue('--gallery-gap'));
    const columns = Number(style.getPropertyValue('--gallery-columns'));
    const width = (grid.clientWidth - gap * (columns - 1)) / columns;
    if (width <= 0) return;

    const ends = Array(columns).fill(0);
    for (const card of cards) {
      if (card.hidden) continue;
      const column = ends.indexOf(Math.min(...ends));
      const ratio = aspectRatios[card.dataset.id] ?? 4 / 3;
      card.style.setProperty('--card-ratio', ratio);
      card.style.setProperty('--card-top', `${ends[column]}px`);
      card.style.setProperty('--card-left', `${column * (width + gap)}px`);
      card.style.setProperty('--card-width', `${width}px`);
      ends[column] += width / ratio + gap;
    }
    grid.style.height = `${Math.max(0, Math.max(...ends) - gap)}px`;
  }

  // The existing gallery uses the hidden attribute to update all filters and pages.
  new MutationObserver(layout).observe(grid, {
    subtree: true,
    attributes: true,
    attributeFilter: ['hidden'],
  });
  new ResizeObserver(layout).observe(grid);
  window.addEventListener('resize', layout);
  layout();
})();
