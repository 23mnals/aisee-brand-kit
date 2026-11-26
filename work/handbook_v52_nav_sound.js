(() => {
  const AudioEngine = window.AudioContext || window.webkitAudioContext;
  const switches = [...document.querySelectorAll('.book-sound-toggle input')];
  const preference = 'aisee-handbook-nav-sound-preview';
  let enabled = Boolean(AudioEngine);
  let context;
  let output;
  let noise;
  const lastCueAt = { click: -Infinity, type: -Infinity, erase: -Infinity };

  const originalPitch = {
    select: [400, 265, .055, .12],
    open: [340, 600, .11, .09],
    close: [470, 245, .085, .085],
  };
  // Pitch start/end, duration, level and optional reply note.
  const bouncePitch = {
    tab: [510, 655, .07, .059, 760],
    type: [830, 960, .032, .030],
    erase: [605, 330, .052, .042],
    menuOpen: [345, 515, .068, .052],
    menuClose: [465, 260, .058, .046],
    filter: [620, 380, .072, .061, 500],
    page: [370, 510, .086, .052, 590],
    expand: [415, 570, .082, .052, 700],
    collapse: [500, 295, .074, .049],
    copy: [595, 785, .092, .062, 965],
    download: [765, 375, .108, .059, 265],
    language: [390, 550, .098, .055, 880],
    reset: [560, 315, .077, .058, 440],
    link: [475, 545, .062, .043],
    tap: [395, 430, .046, .044],
  };

  try { enabled = enabled && localStorage.getItem(preference) !== 'off'; }
  catch { /* Continue with this visit's preference. */ }

  function reflectPreference() {
    for (const input of switches) {
      input.disabled = !AudioEngine;
      input.checked = enabled;
      const english = document.documentElement.lang === 'en';
      input.labels[0].title = !AudioEngine
        ? (english ? 'Interaction sounds unavailable' : '此浏览器不支持交互声音')
        : enabled ? (english ? 'Mute interaction sounds' : '关闭交互声音')
        : (english ? 'Enable interaction sounds' : '开启交互声音');
    }
  }

  function prepareAudio() {
    if (!context) {
      context = new AudioEngine({ latencyHint: 'interactive' });
      output = context.createGain();
      output.connect(context.destination);
    }
    if (context.state === 'suspended' || context.state === 'interrupted') return context.resume();
  }

  function tone(at, from, to, duration, level, attack, type = 'sine') {
    const oscillator = context.createOscillator();
    const gain = context.createGain();
    oscillator.type = type;
    oscillator.frequency.setValueAtTime(from, at);
    oscillator.frequency.exponentialRampToValueAtTime(to, at + duration * .55);
    gain.gain.setValueAtTime(.0001, at);
    gain.gain.linearRampToValueAtTime(level, at + attack);
    gain.gain.exponentialRampToValueAtTime(.0001, at + duration);
    oscillator.connect(gain).connect(output);
    oscillator.start(at);
    oscillator.stop(at + duration);
  }

  function playOriginal(at, kind) {
    const [from, to, duration, level] = originalPitch[kind];
    tone(at, from, to, duration, level, kind === 'select' ? .003 : .01);

    if (!noise) {
      noise = context.createBuffer(1, Math.ceil(context.sampleRate * .05), context.sampleRate);
      const samples = noise.getChannelData(0);
      for (let i = 0; i < samples.length; i++) samples[i] = Math.random() * 2 - 1;
    }
    const grain = context.createBufferSource();
    const filter = context.createBiquadFilter();
    const transient = context.createGain();
    grain.buffer = noise;
    filter.type = 'bandpass';
    filter.frequency.value = kind === 'select' ? 2200 : 1350;
    filter.Q.value = .8;
    transient.gain.setValueAtTime(.04, at);
    transient.gain.exponentialRampToValueAtTime(.0001, at + .022);
    grain.connect(filter).connect(transient).connect(output);
    grain.start(at);
    grain.stop(at + .024);
  }

  function playBounce(at, kind) {
    const [from, to, duration, level, reply] = bouncePitch[kind];
    tone(at, from, to, duration, level, .004);
    tone(at + .004, from * 2.02, to * 1.93, duration * .53, level * .17, .003, 'triangle');
    if (reply) tone(at + duration * .38, reply * .92, reply, duration * .62, level * .39, .003);
  }

  function playCue(kind) {
    const now = performance.now();
    const channel = kind === 'type' || kind === 'erase' ? kind : 'click';
    if (!enabled || now - lastCueAt[channel] < 65) return;
    lastCueAt[channel] = now;
    try {
      const pending = prepareAudio();
      const play = () => {
        if (!enabled || context.state !== 'running') return;
        const at = context.currentTime + .004;
        if (kind in originalPitch) playOriginal(at, kind);
        else playBounce(at, kind);
      };
      if (pending) pending.then(play).catch(() => {});
      else play();
    } catch { /* Audio availability never interrupts navigation. */ }
  }

  reflectPreference();
  for (const input of switches) {
    input.addEventListener('click', event => {
      if (!event.isTrusted) return;
      enabled = input.checked;
      try { localStorage.setItem(preference, enabled ? 'on' : 'off'); }
      catch { /* Keep the preference for this visit. */ }
      reflectPreference();
      if (output) output.gain.value = enabled ? 1 : 0;
      if (enabled) {
        lastCueAt.click = -Infinity;
        playCue('select');
      }
    });
  }

  const galleryViewer = document.querySelector('#gallery-viewer');
  const assetDialog = document.querySelector('#asset-preview-dialog');
  const chapterLinks = '.nav-group a[href^="#chapter-"], .contents a[href^="#chapter-"]';
  const controls = 'button, a[href], summary, [role=button], [role=option], [role=tab]';
  const textFields = 'input[type=search], input[type=text], input:not([type]), textarea';

  function isDialogBackdrop(event) {
    if (event.target === galleryViewer || event.target.matches('.gallery-stage, .gallery-info')) {
      return galleryViewer.open && !galleryViewer.classList.contains('is-closing');
    }
    if (event.target !== assetDialog || !assetDialog.open) return false;
    const bounds = assetDialog.getBoundingClientRect();
    return event.clientX < bounds.left || event.clientX > bounds.right ||
      event.clientY < bounds.top || event.clientY > bounds.bottom;
  }

  function clickCue(control) {
    if (control.matches(chapterLinks)) {
      return control.getAttribute('aria-current') === 'location' ? 'tap' : 'select';
    }
    if (control.matches('#asset-tabs [role=tab]')) {
      return control.getAttribute('aria-selected') === 'true' ? 'tap' : 'tab';
    }
    if (control.matches('[data-gallery-prev], [data-gallery-next]')) return 'select';
    if (control.matches('#chapter-14 .thumb, [data-preview], [data-character-detail]')) return 'open';
    if (control.matches('.gallery-close, #asset-preview-dialog .aisee-dialog__close')) return 'close';
    if (control.matches('[data-copy]')) return 'copy';
    if (control.matches('[data-download], [download]')) return 'download';
    if (control.matches('#menu-toggle, [aria-haspopup=listbox]')) {
      return control.getAttribute('aria-expanded') === 'true' ? 'menuClose' : 'menuOpen';
    }
    if (control.matches('[role=option], [data-asset-subtype], [data-character-group]')) return 'filter';
    if (control.matches('#asset-pagination button, #character-prev, #character-next')) return 'page';
    if (control.matches('.gallery-reset')) return 'reset';
    if (control.matches('[data-book-language]')) return 'language';
    if (control.matches('summary')) return control.parentElement.open ? 'collapse' : 'expand';
    if (control.matches('a[href]')) return 'link';
    return 'tap';
  }

  // A trusted activation yields one cue, including browsers' native button clicks.
  document.addEventListener('click', event => {
    if (!event.isTrusted || event.button !== 0 || event.metaKey || event.ctrlKey || event.altKey || event.shiftKey) return;
    if (!(event.target instanceof Element)) return;
    if (event.target.matches(textFields)) {
      // The first tap can unlock the audio context before a touch keyboard edits the field.
      if (enabled) {
        try { prepareAudio()?.catch(() => {}); }
        catch { /* Editing remains available if audio is unavailable. */ }
      }
      return;
    }
    if (isDialogBackdrop(event)) {
      playCue('close');
      return;
    }
    const control = event.target.closest(controls);
    if (!control || control.matches(':disabled, [aria-disabled=true]') ||
        control.closest('.book-sound-toggle, #gallery-viewer.is-closing')) return;
    playCue(clickCue(control));
  }, { capture: true });

  document.addEventListener('input', event => {
    if (!event.isTrusted || !event.target.matches(textFields)) return;
    const removing = !event.target.value || event.inputType?.startsWith('delete');
    playCue(removing ? 'erase' : 'type');
  }, { capture: true });
})();
