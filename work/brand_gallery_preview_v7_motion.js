  function cardTransform(source, destination, scale) {
    const x = source.left + source.width / 2 - (destination.left + destination.width / 2);
    const y = source.top + source.height / 2 - (destination.top + destination.height / 2);
    return `translate(${x}px, ${y}px) scale(${scale})`;
  }

  function cardScale(source, destination) {
    return Math.min(source.width / destination.width, source.height / destination.height);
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
    const destination = art.getBoundingClientRect();
    const scale = cardScale(source, destination);
    play(art, [
      { transform: cardTransform(source, destination, scale), easing: 'cubic-bezier(.25,.7,.35,1)' },
      { transform: cardTransform(source, destination, scale * 1.16), offset: .29, easing: ease },
      { transform: 'none' },
    ], { duration: 520 });
    play(viewer.querySelector('.gallery-info'), [
      { transform: 'translateX(12px)', opacity: 0 },
      { transform: 'none', opacity: 1 },
    ], { duration: 290, delay: 190, fill: 'backwards', easing: ease });
  }

  async function close() {
    if (closing || !viewer.open) return;
    closing = true;
    if (reduced.matches) {
      stopMotion();
      viewer.close();
      closing = false;
      return;
    }

    const art = viewer.querySelector('.gallery-art');
    const info = viewer.querySelector('.gallery-info');
    // Capture the current frame so an interrupted opening can reverse smoothly.
    const currentTransform = getComputedStyle(art).transform;
    const currentOpacity = getComputedStyle(art).opacity;
    const currentInfo = { transform: getComputedStyle(info).transform, opacity: getComputedStyle(info).opacity };
    stopMotion();
    viewer.classList.add('is-closing');
    const from = art.getBoundingClientRect();
    const target = current.querySelector('.thumb').getBoundingClientRect();
    const visible = target.bottom > 0 && target.top < innerHeight;
    const transform = visible ? cardTransform(target, from, cardScale(target, from)) : 'scale(.96)';
    const animation = play(art, [
      { transform: currentTransform, opacity: currentOpacity },
      { transform, opacity: visible ? .6 : 0 },
    ], { duration: 240, easing: 'cubic-bezier(.7,0,.84,0)', fill: 'forwards' });
    play(info, [
      currentInfo,
      { opacity: 0, transform: 'translateX(12px)' },
    ], { duration: 180, easing: 'cubic-bezier(.7,0,.84,0)', fill: 'forwards' });
    try { await animation.finished; } catch {}
    viewer.close();
    viewer.classList.remove('is-closing');
    stopMotion();
    closing = false;
  }
