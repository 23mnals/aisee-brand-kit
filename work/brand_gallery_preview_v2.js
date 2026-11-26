(() => {
  const chapter=document.querySelector('#chapter-14');
  const cards=[...chapter.querySelectorAll('.asset')];
  const categories={brand:'品牌基础',stickers:'贴纸',mascot:'人物原稿',proof:'精修样稿',campaign:'海报与社媒',stationery:'商务与展会',presentation:'演示与模板',merch:'包装与周边'};
  const labels={mascots:'角色与贴纸',campaign:'海报与社媒',presentation:'演示与模板'};
  for(const tab of chapter.querySelectorAll('#asset-tabs button')) if(labels[tab.dataset.category])tab.textContent=labels[tab.dataset.category];
  chapter.querySelector('.chapter-heading > p').textContent='从品牌的每一种表达，找到创作所需的素材。';
  const search=chapter.querySelector('#search');search.placeholder='搜索当前分类的素材';search.setAttribute('aria-label','搜索当前分类的素材');
  const descriptions=new Map();
  const statusFor=card=>{
    if(['brand-standard-logo','brand-standard-mark'].includes(card.dataset.id))return '官方原件';
    if(card.dataset.id.startsWith('x-header-'))return '已确认';
    if(card.dataset.id.startsWith('blog-'))return '已发布';
    if(['stationery','presentation','merch','proof'].includes(card.dataset.category))return '草稿';
    return '';
  };
  const typeCard=cards.find(c=>c.dataset.id==='brand-type-guide');
  typeCard.querySelector('.foundation-type').innerHTML='<strong>Karla</strong><span class="gallery-gotu">Gotu</span><span>字母之间，也有品牌的性格。</span>';
  typeCard.querySelector('p').textContent='Karla 用于拉丁文字与数字；Gotu 以柔和的曲线呈现展示文字。中文使用 Noto Sans SC，保留一致的字重层级。';
  typeCard.querySelector('.foundation-note').textContent='字体文件与 OFL 授权说明均来自项目现有资源，请按各字体许可证使用。';
  const typeActions=typeCard.querySelector('.foundation-actions');
  typeActions.querySelector('[data-copy]').dataset.copy="font-family: Karla, 'Gallery Gotu', 'Noto Sans SC', sans-serif;";
  for(const name of ['Karla','Gotu']) {
    const link=document.createElement('a');link.href='../v6/assets/fonts/'+name+'.woff2';link.download=name+'.woff2';link.textContent=name+' 字体文件';typeActions.append(link);
  }
  for(const name of ['Karla','Gotu']){const license=document.createElement('a');license.href=fontDownloads[name+'.txt'];license.download='OFL-'+name+'.txt';license.textContent=name+' 开源授权';typeActions.append(license);}
  for(const card of cards) {
    const id=card.dataset.id;
    const paragraphs=[...card.querySelectorAll(':scope > p')].map(p=>p.textContent.trim());
    const oldDescription=paragraphs.join(' ');
    descriptions.set(card,/版式修订 \/ 人物清晰度待全套精修/.test(oldDescription)
      ? ({stationery:'现有商务应用平面稿。联系资料与印刷参数须在正式使用前核对。',presentation:'现有演示文稿页面模板，可下载实际 SVG / PNG 文件；当前未提供 PPTX 源文件。',merch:'现有周边印花或展开稿，实际生产前请按供应商尺寸、材质与工艺校验。'}[card.dataset.category] || '现有品牌素材。')
      : oldDescription);
    const title=card.querySelector('h3');
    title.textContent=title.textContent.replace(' / 精修待确认',' / 精修样稿');
    const caption=document.createElement('div');caption.className='gallery-caption';
    const kind=document.createElement('span');kind.textContent=categories[card.dataset.category];caption.append(kind);
    const status=statusFor(card);if(status){const tag=document.createElement('span');tag.className='gallery-status';tag.textContent='· '+status;caption.append(tag);}
    title.after(caption);
    const thumb=card.querySelector('.thumb');thumb.setAttribute('role','button');thumb.tabIndex=0;thumb.setAttribute('aria-haspopup','dialog');thumb.setAttribute('aria-label','预览 '+title.textContent);
    const preview=document.createElement('span');preview.className='gallery-preview-label';preview.innerHTML='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M8 4H4v4m12-4h4v4M4 16v4h4m12-4v4h-4"/></svg>';preview.setAttribute('aria-hidden','true');thumb.append(preview);
    if(id==='brand-standard-logo')card.classList.add('gallery-lead');
    if(['mascot','proof','stickers'].includes(card.dataset.category))thumb.querySelectorAll('img').forEach(i=>i.classList.remove('cover-art'));
  }
  // Native dialog protects focus and leaves every original file association intact.
  const viewer=document.createElement('dialog');viewer.id='gallery-viewer';viewer.setAttribute('aria-labelledby','gallery-title');
  viewer.innerHTML='<button class="gallery-close" aria-label="关闭预览"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><path d="m6 6 12 12M18 6 6 18"/></svg></button><div class="gallery-view-layout"><div class="gallery-stage"></div><div class="gallery-info"><p class="gallery-meta"></p><h2 id="gallery-title"></h2><p class="gallery-description"></p><div class="gallery-detail-actions"></div><p class="gallery-use"></p><p class="gallery-live" role="status" aria-live="polite"></p><div class="gallery-stepper"><button data-gallery-prev aria-label="查看上一张">←</button><span></span><button data-gallery-next aria-label="查看下一张">→</button></div></div></div>';
  document.body.append(viewer);
  // Keep the toolbar outside the animated panel so fixed mobile controls never jump.
  viewer.append(viewer.querySelector('.gallery-stepper'));
  let current=null,opener=null,sequence=[],closing=false,animated=[];
  const reduced=matchMedia('(prefers-reduced-motion:reduce)');
  const ease='cubic-bezier(.16,1,.3,1)';
  // Keep iconography consistent; no permanent text appears on gallery cards.
  for(const [selector,path] of [['[data-gallery-prev]','m14 6-6 6 6 6M8 12h12'],['[data-gallery-next]','m10 6 6 6-6 6M4 12h12']])viewer.querySelector(selector).innerHTML='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><path d="'+path+'"/></svg>';
  function stopMotion(){for(const animation of animated)animation.cancel();animated=[];}
  function play(element,frames,options){const animation=element.animate(frames,options);animated.push(animation);return animation;}
  function render(card){
    current=card;const id=card.dataset.id;const title=card.querySelector('h3').textContent;
    viewer.querySelector('h2').textContent=title;
    viewer.querySelector('.gallery-meta').textContent=[categories[card.dataset.category],statusFor(card)].filter(Boolean).join(' / ');
    viewer.querySelector('.gallery-description').textContent=descriptions.get(card);
    viewer.querySelector('.gallery-live').textContent='';
    const stage=viewer.querySelector('.gallery-stage');stage.replaceChildren();
    const artFrame=document.createElement('div');artFrame.className='gallery-art';artFrame.dataset.galleryId=id;artFrame.dataset.category=card.dataset.category;stage.append(artFrame);
    const thumb=card.querySelector('.thumb');
    if(['brand-colour-guide','brand-type-guide','brand-see-family'].includes(id)){
      const art=thumb.cloneNode(true);art.removeAttribute('role');art.removeAttribute('tabindex');art.removeAttribute('aria-label');art.querySelector('.gallery-preview-label')?.remove();artFrame.append(art);
    }else{
      const original=thumb.querySelector('img');
      if(original){const image=document.createElement('img');image.src=original.currentSrc||original.src;image.alt=title;artFrame.append(image);image.addEventListener('error',()=>{artFrame.textContent='此素材暂时没有可用预览，请查看文件与使用说明。';});}
      else artFrame.textContent='此素材暂时没有可用预览。';
    }
    const actions=viewer.querySelector('.gallery-detail-actions');actions.replaceChildren();
    for(const action of card.querySelectorAll('.actions > *, .foundation-actions > *'))actions.append(action.cloneNode(true));
    // Offer only formats actually embedded in the current registry, including retained character originals.
    if(!['brand-colour-guide','brand-type-guide','brand-see-family'].includes(id)){
      const available=files[id]||{};
      for(const [format,source] of Object.entries(available))if(source && !actions.querySelector(`[data-download="${id}"][data-format="${format}"]`)){
        const button=document.createElement('button');button.dataset.download=id;button.dataset.format=format;button.textContent='下载 '+format.toUpperCase();actions.append(button);
      }
    }
    for(const button of actions.querySelectorAll('[data-download]')){
      if(!files[button.dataset.download]?.[button.dataset.format])button.remove();
      else button.textContent='下载 '+button.dataset.format.toUpperCase();
    }
    for(const link of actions.querySelectorAll('a[href^="#"]'))link.addEventListener('click',()=>{stopMotion();viewer.close();});
    viewer.querySelector('.gallery-use').textContent=['stationery','presentation','merch'].includes(card.dataset.category)
      ? '当前文件用于版式参考。印刷前核对联系资料、出血、色彩配置与素材清晰度。'
      : id==='brand-colour-guide'?'点击 HEX 色值复制。数字素材使用 RGB / sRGB，印刷以供应商 ICC 为准。'
      : '请保留官方图形、颜色与比例。角色原图、精修样稿及已确认版本应按各自用途使用。';
    const index=sequence.indexOf(card);viewer.querySelector('.gallery-stepper span').textContent=`${index+1} / ${sequence.length}`;
    viewer.querySelector('[data-gallery-prev]').disabled=index<=0;viewer.querySelector('[data-gallery-next]').disabled=index>=sequence.length-1;
    viewer.scrollTop=0;
  }
  function open(card,button){
    opener=button;sequence=cards.filter(c=>!c.hidden);closing=false;stopMotion();viewer.classList.remove('is-closing');
    const from=button.getBoundingClientRect();render(card);viewer.showModal();document.documentElement.style.overflow='hidden';viewer.querySelector('.gallery-close').focus({preventScroll:true});
    if(reduced.matches)return;
    const art=viewer.querySelector('.gallery-art'),to=art.getBoundingClientRect();
    const transform=`translate(${from.x-to.x}px,${from.y-to.y}px) scale(${from.width/to.width},${from.height/to.height})`;
    play(art,[{transform,opacity:.65},{transform:'none',opacity:1}],{duration:480,easing:ease});
    play(viewer.querySelector('.gallery-info'),[{transform:'translateX(24px)',opacity:0},{transform:'none',opacity:1}],{duration:360,delay:70,fill:'backwards',easing:ease});
  }
  async function close(){
    if(closing||!viewer.open)return;closing=true;stopMotion();
    if(reduced.matches){viewer.close();closing=false;return;}
    viewer.classList.add('is-closing');
    const art=viewer.querySelector('.gallery-art'),from=art.getBoundingClientRect(),target=current.querySelector('.thumb').getBoundingClientRect();
    const visible=target.bottom>0&&target.top<innerHeight;
    const transform=visible?`translate(${target.x-from.x}px,${target.y-from.y}px) scale(${target.width/from.width},${target.height/from.height})`:'scale(.96)';
    const animation=play(art,[{transform:'none',opacity:1},{transform,opacity:visible?.6:0}],{duration:240,easing:'cubic-bezier(.7,0,.84,0)',fill:'forwards'});
    play(viewer.querySelector('.gallery-info'),[{opacity:1,transform:'none'},{opacity:0,transform:'translateX(16px)'}],{duration:180,easing:'cubic-bezier(.7,0,.84,0)',fill:'forwards'});
    try{await animation.finished;}catch{}
    viewer.close();viewer.classList.remove('is-closing');stopMotion();closing=false;
  }
  for(const card of cards){const button=card.querySelector('.thumb');button.addEventListener('click',()=>open(card,button));button.addEventListener('keydown',event=>{if(['Enter',' '].includes(event.key)){event.preventDefault();open(card,button);}});}
  viewer.querySelector('.gallery-close').addEventListener('click',close);
  viewer.addEventListener('cancel',event=>{event.preventDefault();close();});
  viewer.addEventListener('click',event=>{if(event.target===viewer||event.target.classList.contains('gallery-stage'))close();});
  viewer.addEventListener('close',()=>{document.documentElement.style.overflow='';opener?.focus({preventScroll:true});});
  function step(delta){if(closing)return;const next=sequence[sequence.indexOf(current)+delta];if(next){stopMotion();render(next);if(!reduced.matches)play(viewer.querySelector('.gallery-art'),[{opacity:.3,transform:'translateY(8px)'},{opacity:1,transform:'none'}],{duration:220,easing:ease});}}
  viewer.querySelector('[data-gallery-prev]').addEventListener('click',()=>step(-1));viewer.querySelector('[data-gallery-next]').addEventListener('click',()=>step(1));
  viewer.addEventListener('keydown',event=>{if(['ArrowLeft','ArrowRight'].includes(event.key)&&!event.target.matches('input,textarea')){event.preventDefault();step(event.key==='ArrowLeft'?-1:1);}});
  const status=document.querySelector('#download-status');new MutationObserver(()=>{if(viewer.open)viewer.querySelector('.gallery-live').textContent=status.textContent;}).observe(status,{childList:true,subtree:true});
  const copyStatus=document.querySelector('#copy-status');new MutationObserver(()=>{if(viewer.open)viewer.querySelector('.gallery-live').textContent=copyStatus.textContent;}).observe(copyStatus,{childList:true,subtree:true});
  const empty=chapter.querySelector('#empty');empty.textContent='这里暂时没有匹配的素材。试试其他关键词，或返回当前分类的全部作品。';
  const mascot=document.createElement('img');mascot.src=files['avatar-lime-standard-review'].svg;mascot.alt='';mascot.className='gallery-empty-see';empty.prepend(mascot);
  const reset=document.createElement('button');reset.className='gallery-reset';reset.textContent='清除搜索与格式筛选';reset.type='button';reset.addEventListener('click',()=>{search.value='';const format=chapter.querySelector('#category');format.value='all';format.dispatchEvent(new Event('change',{bubbles:true}));search.dispatchEvent(new Event('input'));search.focus();});empty.append(reset);
  // Open on the review surface; all handbook navigation stays available.
  if(!location.hash)history.replaceState(null,'','#chapter-14');
  const reveal=()=>document.fonts.ready.then(()=>requestAnimationFrame(()=>chapter.querySelector('.chapter-marker').scrollIntoView({behavior:'instant',block:'start'})));
  if(document.readyState==='complete')reveal();else window.addEventListener('load',reveal,{once:true});
})();
