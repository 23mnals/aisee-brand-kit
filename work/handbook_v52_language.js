(() => {
  const root = document.documentElement;
  const links = [...document.querySelectorAll('[data-book-language]')];
  const cover = document.querySelector('.brand-cover > img');
  const chineseCover = cover?.src;
  const englishCover = typeof files === 'object' ? files['brand-guidelines-cover-en']?.png : null;
  let language = 'zh-CN';
  let pending = 0;
  let indexed = false;
  let coverDecode;

  function showSelectedLanguage() {
    for (const link of links) {
      const active = link.dataset.bookLanguage === language;
      link.classList.toggle('book-language-current', active);
      if (active) link.setAttribute('aria-current', 'true');
      else link.removeAttribute('aria-current');
    }
  }

  function prepareEnglishCover() {
    if (!englishCover) return;
    if (!coverDecode) {
      const image = new Image();
      image.src = englishCover;
      coverDecode = image.decode().then(() => true, () => false);
    }
    return coverDecode;
  }

  const copy = /* ENGLISH_COPY */ {};
  const han = /[\u3000-\u303f\u3400-\u9fff\uff01-\uff5e]/; // CJK punctuation too, so a lone 「。」 after a link is translated
  const attributes = ['alt', 'aria-label', 'placeholder', 'title'];
  const excluded = 'script, style, [data-book-language]';
  const counters = {
    '项素材': ['asset', 'assets'],
    '款角色': ['character', 'characters'],
    '组颜色': ['color group', 'color groups'],
  };

  function localize(source) {
    if (!han.test(source)) return source;
    const value = source.trim();
    if (Object.hasOwn(copy, value)) return copy[value];
    const total = value.match(/^(\d+)\s*\/\s*(\d+)\s*(项素材|款角色|组颜色)$/);
    if (total) return `${total[1]} / ${total[2]} ${counters[total[3]][Number(total[2]) === 1 ? 0 : 1]}`;
    const characterArtwork = value.match(/^(.+)的「(.+)」人物矢量图。$/);
    if (characterArtwork) return `SVG artwork for ${localize(characterArtwork[2])} in the ${localize(characterArtwork[1])} family.`;
    const stickerArtwork = value.match(/^「(.+)」人物贴纸，沿轮廓留白边。$/);
    if (stickerArtwork) return `${localize(stickerArtwork[1])} character sticker with a white contour border.`;
    const familiesCount = value.match(/^(\d+) \/ (\d+) 个现行家族$/);
    if (familiesCount) return `${familiesCount[1]} / ${familiesCount[2]} current families`;
    const edition = value.match(/^(.*?)(\d{4}) 年 (\d{1,2}) 月 (\d{1,2}) 日$/);
    if (edition) return `${edition[1]}${['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'][edition[3] - 1]} ${edition[4]}, ${edition[2]}`;
    const page = value.match(/^第 (\d+) \/ (\d+) 页$/);
    if (page) return `Page ${page[1]} of ${page[2]}`;
    const families = value.match(/^(\d+) 组颜色 · 每组一个方形头像$/);
    if (families) return `${families[1]} color groups · One square avatar per group`;
    for (const [test, prefix, suffix] of [
      [/^已下载 (.+)$/, 'Downloaded ', ''],
      [/^已复制 (.+)$/, 'Copied ', ''],
      [/^下载 (.+)$/, 'Download ', ''],
      [/^播放动作 (.+)$/, 'Play motion for ', ''],
      [/^预览\s*(.+)$/, 'Preview ', ''],
      [/^查看人物：(.+)$/, 'View character: ', ''],
      [/^(.+) 字体文件$/, '', ' font file'],
      [/^(.+) 开源授权$/, '', ' open-source license'],
      [/^(.+) · 造型与动作$/, '', ' · Design and Pose'],
      [/^(.+) \/ 精修样稿$/, '', ' / Refinement Proof'],
      [/^· (.+)$/, '· ', ''],
    ]) {
      const match = value.match(test);
      if (match) return prefix + localize(match[1]) + suffix;
    }
    const parts = value.split(/ \/ | (?=字体文件与 OFL)/);
    if (parts.length > 1) return parts.map(localize).join(value.includes(' / ') ? ' / ' : ' ');
    return source;
  }

  // Remember the original value of each changed text node and attribute.
  // Keep the live document, controls, and event listeners across switches.
  const originals = new WeakMap();
  function translateNode(node) {
    const textNode = node.nodeType === Node.TEXT_NODE;
    const translated = originals.get(node) || {};
    for (const name of textNode ? ['text'] : attributes) {
      const current = textNode ? node.nodeValue : node.getAttribute(name);
      if (current === null) continue;
      const previous = translated[name];
      const source = previous?.english === current ? previous.chinese : current;
      let value = language === 'en' ? localize(source) : source;
      if (textNode && value !== source) {
        // CJK prose can abut inline links without a separating space.
        const afterInline = node.previousSibling?.nodeType === Node.ELEMENT_NODE &&
          node.previousSibling.matches('a, em, strong, span, b, i');
        const beforeInline = node.nextSibling?.nodeType === Node.ELEMENT_NODE &&
          node.nextSibling.matches('a, em, strong, span, b, i');
        const leading = afterInline && !/^[.,:;!?)]/.test(value) ? ' ' : source.match(/^\s*/)[0];
        const trailing = beforeInline ? ' ' : source.match(/\s*$/)[0];
        value = leading + value + trailing;
      }
      if (value !== current) {
        if (textNode) node.nodeValue = value;
        else node.setAttribute(name, value);
      }
      if (source !== value) translated[name] = {chinese: source, english: value};
      else delete translated[name];
    }
    if (Object.keys(translated).length) originals.set(node, translated);
    else originals.delete(node);
  }

  function translateTree(node) {
    const element = node.nodeType === Node.ELEMENT_NODE ? node : node.parentElement;
    if (!element || element.closest(excluded)) return;
    translateNode(node);
    if (node.nodeType !== Node.ELEMENT_NODE) return;
    const walker = document.createTreeWalker(node, NodeFilter.SHOW_ELEMENT | NodeFilter.SHOW_TEXT, {
      acceptNode(child) {
        return child.nodeType === Node.ELEMENT_NODE && child.matches(excluded)
          ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT;
      },
    });
    while (walker.nextNode()) translateNode(walker.currentNode);
  }

  function indexEnglishTerms() {
    for (const [selector, key, detail] of [
      ['.asset[data-search]', 'search', 'h3, p, img[alt]'],
      ['.character[data-query]', 'query', 'h4, p, img[alt]'],
      ['.avatar-family[data-family-search]', 'familySearch', '.family-heading h4, .family-variants'],
    ]) {
      for (const card of document.querySelectorAll(selector)) {
        const terms = [...card.querySelectorAll(detail)].map(part => part.getAttribute('alt') || part.textContent);
        card.dataset[key] += ' ' + terms.join(' ');
      }
    }
    indexed = true;
  }

  const observer = new MutationObserver(changes => {
    for (const change of changes) {
      if (change.type === 'childList') {
        for (const node of change.addedNodes) translateTree(node);
      } else if (change.type === 'characterData') {
        translateTree(change.target);
      } else if (!change.target.closest(excluded)) {
        translateNode(change.target);
      }
    }
  });

  function pushLanguage(next) {
    const url = new URL(location.href);
    url.searchParams.set('lang', next);
    const state = {...history.state, bookLanguage: next};
    try {
      history.pushState(state, '', url);
    } catch {
      // File URLs may reject a query-string change via the History API.
      history.pushState(state, '', location.href);
    }
  }

  const description = document.querySelector('meta[name="description"]');
  const chineseDescription = description?.content;
  async function switchLanguage(next, updateHistory = false) {
    const request = ++pending;
    const englishCoverReady = next === 'en' && await prepareEnglishCover();
    if (request !== pending) return;
    try {
      if (next === language) return;
      observer.disconnect();
      language = next;
      root.lang = next;
      if (cover) cover.src = englishCoverReady ? englishCover : chineseCover;
      translateTree(document.head);
      translateTree(document.body);
      showSelectedLanguage();
      if (description) description.content = next === 'en' ? localize(chineseDescription) : chineseDescription;
      if (next === 'en') {
        if (!indexed) indexEnglishTerms();
        observer.observe(document.body, {
          subtree: true, childList: true, characterData: true,
          attributes: true, attributeFilter: attributes,
        });
      }
      if (updateHistory) pushLanguage(next);
    } finally {
      delete root.dataset.bookLocalizing;
    }
  }

  for (const link of links) {
    link.addEventListener('click', event => {
      if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      switchLanguage(link.dataset.bookLanguage, true);
    });
  }
  window.addEventListener('popstate', () => {
    const next = history.state?.bookLanguage ?? new URLSearchParams(location.search).get('lang');
    switchLanguage(next === 'en' ? 'en' : 'zh-CN');
  });
  if (root.lang === 'en') switchLanguage('en');
  else {
    showSelectedLanguage();
    if ('requestIdleCallback' in window) requestIdleCallback(prepareEnglishCover, {timeout: 900});
    else window.setTimeout(prepareEnglishCover, 150);
  }
})();
