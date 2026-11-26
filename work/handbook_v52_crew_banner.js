(() => {
  'use strict';

  const figure = document.querySelector('[data-crew-motion]');
  const scene = figure.querySelector('svg');
  const targets = figure.querySelector('.crew-replay-targets');
  const assetDialog = document.querySelector('#asset-preview-dialog');

  const reduction = matchMedia('(prefers-reduced-motion: reduce)');

  function createCrewMotion(scene) {
    /* APPROVED_V6_MOTION */
    /* APPROVED_CHARACTER_MOTION */
    const actions = [drawMagnifier, drawCape, drawKite, drawStamp, drawBow];
    const characterActions = {
      lime: { standard, wave, star, headphones, box },
      limegreen: createLimegreenActions(),
      sproutgreen: createSproutgreenActions(),
      freshgreen: createFreshgreenActions(),
      deepleaf: createDeepleafActions(),
      paleyellow: createPaleyellowActions(),
      brightyellow: createBrightyellowActions(),
      palecyan: createPalecyanActions(),
      paleblue: createPaleblueActions(),
      mistgrey: createMistgreyActions(),
      brightblue: createBrightblueActions(),
      hotpink: { ...createHotpinkActions(), ...createHotpinkFanDanceActions() },
      truered: createTrueredActions(),
    };
    return {
      duration, draw, nextScore,
      currentScore: () => scores[scoreIndex],
      resetScore: () => { scoreIndex = 0; },
      createCharacterMotion: (art, assetId, pose) => characterActions[assetId.split('-')[1]][pose](art),
      drawClip(index, time) {
        const eye = eyes[index];
        drawEye(eye, time);
        poseOnGround(eye, index, time);
        actions[index](time, true);
      },
    };
  }
  const { duration, draw, nextScore, currentScore, resetScore, createCharacterMotion } = createCrewMotion(scene);

  // Each pair frames the actor's own anticipation, action, and finish
  // within the approved V6 choreography, independently of its round offset.
  const clips = [[.22, 3.40], [3.18, 6], [2.23, 7.25], [4.74, 6.35], [5.40, 7]];
  const replays = new Map();
  let time = 0;
  let elapsed = 0;
  let visible = false;
  let previousTimestamp = null;
  let request = 0;

  function replayHasEnded(index, started) {
    const [start, end] = clips[index];
    return elapsed - started >= end - start;
  }

  function render() {
    const score = currentScore();
    if (!replays.size) {
      draw(time, score, !reduction.matches);
      return;
    }
    const replayScore = { action: [...score.action], blink: [...score.blink] };
    for (const [index, started] of replays) {
      const [start, end] = clips[index];
      const local = Math.min(start + elapsed - started, end);
      replayScore.action[index] = time - local;
      replayScore.blink[index] = time - local;
    }
    draw(time, replayScore, !reduction.matches || replays.has(3));
  }

  function tick(timestamp) {
    request = 0;
    const delta = previousTimestamp === null ? 0 : (timestamp - previousTimestamp) / 1000;
    previousTimestamp = timestamp;
    elapsed += delta;
    if (!reduction.matches) time += delta;
    const wrapped = time >= duration;
    if (wrapped) {
      time %= duration;
      nextScore();
    }
    // Let a completed replay rejoin on a round boundary, in its rest pose.
    if (wrapped || reduction.matches) {
      for (const [index, started] of replays) {
        if (replayHasEnded(index, started)) replays.delete(index);
      }
    }
    render();
    schedule();
  }

  function schedule() {
    if ((!reduction.matches || replays.size) && visible && !document.hidden && !assetDialog.open && !request) {
      request = requestAnimationFrame(tick);
    }
  }

  function suspend() {
    cancelAnimationFrame(request);
    request = 0;
    previousTimestamp = null;
  }

  function replay(index) {
    replays.set(index, elapsed);
    render();
    schedule();
  }

  [...targets.querySelectorAll('button')].forEach((target, index) => {
    target.addEventListener('pointerenter', ({ pointerType }) => {
      if (!reduction.matches && (pointerType === 'mouse' || pointerType === 'pen')) replay(index);
    });
    target.addEventListener('click', event => {
      // Touch and keyboard have no hover. Mouse hover already restarted the actor.
      if (event.detail === 0 || event.pointerType !== 'mouse' || reduction.matches) replay(index);
    });
  });

  reduction.addEventListener('change', () => {
    suspend();
    replays.clear();
    time = 0;
    resetScore();
    draw(0);
    schedule();
  });

  document.addEventListener('visibilitychange', () => {
    if (document.hidden) suspend();
    else schedule();
  });

  new MutationObserver(() => {
    if (assetDialog.open) suspend();
    else schedule();
  }).observe(assetDialog, { attributes: true, attributeFilter: ['open'] });

  new IntersectionObserver(([entry]) => {
    visible = entry.isIntersecting;
    if (visible) schedule();
    else suspend();
  }).observe(scene);

  draw(0);
  targets.hidden = false;
  /* GALLERY_MOTION */
})();
