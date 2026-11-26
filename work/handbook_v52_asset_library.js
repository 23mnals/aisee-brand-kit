const search = document.querySelector('#search');
const format = document.querySelector('#category');
const assetColour = document.querySelector('#asset-colour');
const libraryTools = search.closest('.library-tools');
const assetMotionToggle = document.querySelector('#asset-motion-toggle');
const assetTabs = [...document.querySelectorAll('#asset-tabs [role="tab"]')];
const assets = [...document.querySelectorAll('#asset-results .asset')];
const assetResults = document.querySelector('#asset-results');
const assetCountLabel = document.querySelector('#count');
const assetEmpty = document.querySelector('#empty');
const assetPagination = document.querySelector('#asset-pagination');
const assetPrevious = assetPagination.querySelector('[data-previous]');
const assetNext = assetPagination.querySelector('[data-next]');
const assetSubtypes = document.querySelector('#asset-subtypes');
const subtypeButtons = [...assetSubtypes.querySelectorAll('[data-asset-subtype]')];
const assetPageLabel = assetPagination.querySelector('span');
const assetPageSize = 12;
const assetSelectionKey = 'aisee-v52-asset-selection:' + location.pathname;
let activeAssetTab = assetTabs[0];
let assetPage = 1;
let assetSubtype = 'all';

function readAssetSelection() {
  const fallback = history.state?.aiseeAssetSelection;
  try {
    return JSON.parse(sessionStorage.getItem(assetSelectionKey)) ?? fallback;
  } catch {
    return fallback;
  }
}

function saveAssetSelection() {
  const selection = {category: activeAssetTab.dataset.category, subtype: assetSubtype};
  try {
    sessionStorage.setItem(assetSelectionKey, JSON.stringify(selection));
  } catch {
    // Some browsers restrict storage for offline file URLs.
    history.replaceState({...history.state, aiseeAssetSelection: selection}, '');
  }
}

function filterAssets() {
  const category = activeAssetTab.dataset.category;
  const family = assets.filter(card => category === 'mascots'
    ? ['stickers','mascot','proof'].includes(card.dataset.category)
    : card.dataset.category === category);
  const group = family.filter(card=>category!=='mascots' || assetSubtype==='all' || card.dataset.category===assetSubtype);
  const query = search.value.toLowerCase().trim();
  const showCharacters = category === 'mascots' && assetSubtype === 'mascot';
  libraryTools.toggleAttribute('data-character-tools', showCharacters);
  assetMotionToggle.hidden = !showCharacters;
  const field = showCharacters ? assetColour : format;
  const matching = group.filter(card => card.dataset.search.toLowerCase().includes(query)
    && (field.value === 'all' || (showCharacters
      ? card.dataset.characterColour === field.value
      : card.dataset.assetFormats.split(' ').includes(field.value))));
  const totalPages = Math.max(1, Math.ceil(matching.length / assetPageSize));
  assetPage = Math.min(assetPage, totalPages);
  const first = (assetPage - 1) * assetPageSize;
  const visible = new Set(matching.slice(first, first + assetPageSize));
  for (const card of assets) card.hidden = !visible.has(card);
  assetCountLabel.textContent = `${matching.length} / ${group.length} 项素材`;
  assetEmpty.hidden = matching.length > 0;
  assetPagination.hidden = totalPages < 2;
  assetPageLabel.textContent = `第 ${assetPage} / ${totalPages} 页`;
  assetPrevious.disabled = assetPage === 1;
  assetNext.disabled = assetPage === totalPages;
}

function selectAssetTab(tab, subtype = 'all') {
  activeAssetTab = tab;
  for (const candidate of assetTabs) {
    candidate.setAttribute('aria-selected', String(candidate === tab));
    candidate.tabIndex = candidate === tab ? 0 : -1;
  }
  assetResults.setAttribute('aria-labelledby', tab.id);
  assetResults.dataset.activeCategory = tab.dataset.category;
  assetSubtypes.hidden = tab.dataset.category !== 'mascots';
  assetSubtype = assetSubtypes.hidden ? 'all' : subtype;
  for (const button of subtypeButtons) {
    button.setAttribute('aria-pressed', String(button.dataset.assetSubtype === assetSubtype));
  }
  assetPage = 1;
  filterAssets();
  saveAssetSelection();
}
for(const button of subtypeButtons) button.addEventListener('click',()=>{
  assetSubtype = button.dataset.assetSubtype;
  for(const candidate of subtypeButtons) candidate.setAttribute('aria-pressed',String(candidate===button));
  assetPage=1;
  filterAssets();
  saveAssetSelection();
});
for (const [index, tab] of assetTabs.entries()) {
  tab.addEventListener('click', () => selectAssetTab(tab));
  tab.addEventListener('keydown', event => {
    const nextIndex = {
      ArrowLeft: (index + assetTabs.length - 1) % assetTabs.length,
      ArrowRight: (index + 1) % assetTabs.length,
      Home: 0,
      End: assetTabs.length - 1,
    }[event.key];
    if (nextIndex === undefined) return;
    event.preventDefault();
    const next = assetTabs[nextIndex];
    selectAssetTab(next);
    next.focus();
  });
}
function resetAssetPage() {
  assetPage = 1;
  filterAssets();
}
search.addEventListener('input', resetAssetPage);
format.addEventListener('change', resetAssetPage);
assetColour.addEventListener('change', resetAssetPage);
assetPrevious.addEventListener('click', () => {
  assetPage--;
  filterAssets();
  assetResults.scrollIntoView({ block: 'start' });
});
assetNext.addEventListener('click', () => {
  assetPage++;
  filterAssets();
  assetResults.scrollIntoView({ block: 'start' });
});
const savedAssetSelection = readAssetSelection();
const savedAssetTab = assetTabs.find(tab => tab.dataset.category === savedAssetSelection?.category);
const savedSubtype = subtypeButtons.find(button => button.dataset.assetSubtype === savedAssetSelection?.subtype);
selectAssetTab(savedAssetTab ?? assetTabs[0], savedSubtype?.dataset.assetSubtype);
