/* WBC_LIBRARY_SHOP_CONTEXT_SETTINGS_V20 */
(function(){
  'use strict';
  const KEY = 'wbc-context-settings-v20';
  const OPEN_EVENT = 'wbc-context-settings-open-v20';
  const COMING_EVENT = 'wbc-context-coming-v20';
  let previouslyFocused = null;
  let ui = null;
  const read = (k, fallback) => { try { const v=localStorage.getItem(k); return v===null?fallback:v; } catch(_) {return fallback;} };
  const write = (k, v) => { try { localStorage.setItem(k,String(v)); } catch(_) {} };
  const volume = (k, fallback) => { const v=Number(read(k,String(fallback)));return Number.isFinite(v)&&v>=0&&v<=100?v:fallback; };
  const escapeText = s => String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const audioChange = () => window.dispatchEvent(new Event('wbc-audio-settings-changed'));
  let keydown = null;
  function closeSettings(){
    const root=document.getElementById(KEY);
    if(root) root.remove();
    if(keydown){ document.removeEventListener('keydown',keydown,true); keydown=null; }
    ui=null;
    if(previouslyFocused && document.contains(previouslyFocused)) previouslyFocused.focus();
    previouslyFocused=null;
  }
  function syncControls(){
    if(!ui)return;
    const root=ui;
    const sound=read('wbc-sfx-enabled','1')!=='0';
    const music=read('wbc-bgm-enabled','1')!=='0';
    const lang=read('wbc-language','en');
    for(const [name,on] of [['sfx',sound],['bgm',music]]){
      const toggle=root.querySelector('.wbc-settings-image-'+name+'-toggle');
      const slider=root.querySelector('.wbc-settings-image-'+name+'-slider');
      const input=slider?.querySelector('input');
      if(toggle){ toggle.classList.toggle('is-on',on);toggle.classList.toggle('is-off',!on);toggle.setAttribute('aria-pressed',String(on));toggle.innerHTML=on?'':'<span>OFF</span>'; }
      if(slider)slider.classList.toggle('is-disabled',!on);
      if(input){ input.disabled=!on;input.value=String(volume('wbc-'+name+'-volume',name==='sfx'?53:45)); }
    }
    for(const name of ['en','ko','zh']){
      const button=root.querySelector('.wbc-settings-image-lang-'+name);
      if(button){button.classList.toggle('is-active',name===lang);button.setAttribute('aria-pressed',String(name===lang));}
    }
    const enPatch=root.querySelector('.wbc-settings-image-neutralize-en');
    if(enPatch)enPatch.hidden=lang!=='ko';
  }
  function showConfirm(){
    if(!ui||ui.querySelector('.wbc-settings-image-confirm'))return;
    const lang=read('wbc-language','en');
    const ko=lang==='ko';
    const overlay=document.createElement('div');overlay.className='wbc-settings-image-confirm';
    overlay.innerHTML='<div class="wbc-settings-image-confirm-card" role="alertdialog" aria-modal="true">'
      + '<strong>'+ (ko?'처음부터 다시 시작할까요?':'Start over from the beginning?')+'</strong>'
      + '<p>'+(ko?'스토리와 현재 게임은 초기화되지만 BEST 점수와 설정값은 그대로 유지됩니다.':'Story progress and the current game will reset. BEST score and settings will be preserved.')+'</p>'
      + '<div><button type="button" data-wbc-confirm="cancel">'+(ko?'취소':'CANCEL')+'</button>'
      + '<button type="button" class="is-danger" data-wbc-confirm="reset">'+(ko?'리셋':'RESET')+'</button></div></div>';
    overlay.addEventListener('click',e=>{
      const btn=e.target.closest('[data-wbc-confirm]');if(!btn)return;
      if(btn.dataset.wbcConfirm==='cancel'){overlay.remove();return;}
      // Same persistent story fields as the in-game reset. Reload to create a clean board.
      try { localStorage.removeItem('wbc-story-next-chapter'); localStorage.removeItem('wbc-story-last-viewed-chapter'); }catch(_){}
      closeSettings(); window.location.reload();
    });
    ui.querySelector('.wbc-settings-image-panel').appendChild(overlay);
  }
  function openSettings(){
    if(document.getElementById(KEY))return;
    previouslyFocused=document.activeElement;
    const root=document.createElement('div');
    root.id=KEY;root.className='wbc-settings-overlay';
    root.setAttribute('role','presentation');
    root.innerHTML='<section class="wbc-settings-image-panel" role="dialog" aria-modal="true" aria-label="Settings" style="background-image:url(/assets/WBC_Settings_Panel_English-DoPABhH_.png)">'
     +'<button type="button" class="wbc-settings-image-hit wbc-settings-image-close" aria-label="Close settings"></button>'
     +'<button type="button" class="wbc-settings-image-hit wbc-settings-image-sfx-toggle" aria-label="Toggle sound effects"></button>'
     +'<div class="wbc-settings-image-slider-wrap wbc-settings-image-sfx-slider"><input aria-label="Sound effects volume" type="range" min="0" max="100"></div>'
     +'<button type="button" class="wbc-settings-image-hit wbc-settings-image-bgm-toggle" aria-label="Toggle background music"></button>'
     +'<div class="wbc-settings-image-slider-wrap wbc-settings-image-bgm-slider"><input aria-label="Background music volume" type="range" min="0" max="100"></div>'
     +'<span class="wbc-settings-image-neutralize-en" aria-hidden="true"></span>'
     +'<button type="button" class="wbc-settings-image-hit wbc-settings-image-lang-en" aria-label="English"></button>'
     +'<button type="button" class="wbc-settings-image-hit wbc-settings-image-lang-ko" aria-label="Korean"></button>'
     +'<button type="button" class="wbc-settings-image-hit wbc-settings-image-lang-zh" aria-label="Chinese"></button>'
     +'<button type="button" class="wbc-settings-image-hit wbc-settings-image-reset" aria-label="Reset game"></button>'
     +'</section>';
    root.addEventListener('pointerdown',e=>{if(e.target===root)closeSettings();});
    root.querySelector('.wbc-settings-image-close').addEventListener('click',closeSettings);
    for(const name of ['sfx','bgm']){
      root.querySelector('.wbc-settings-image-'+name+'-toggle').addEventListener('click',()=>{
        write('wbc-'+name+'-enabled',read('wbc-'+name+'-enabled','1')==='0'?'1':'0');
        audioChange();syncControls();
      });
      root.querySelector('.wbc-settings-image-'+name+'-slider input').addEventListener('input',e=>{
        write('wbc-'+name+'-volume',Math.max(0,Math.min(100,Number(e.target.value)||0)));
        audioChange();
      });
    }
    for(const name of ['en','ko','zh'])root.querySelector('.wbc-settings-image-lang-'+name).addEventListener('click',()=>{
      write('wbc-language',name);syncControls();
    });
    root.querySelector('.wbc-settings-image-reset').addEventListener('click',showConfirm);
    document.body.appendChild(root);ui=root;
    syncControls();
    keydown=e=>{if(e.key==='Escape'){e.preventDefault();e.stopPropagation();const confirm=ui?.querySelector('.wbc-settings-image-confirm');if(confirm)confirm.remove();else closeSettings();}};
    document.addEventListener('keydown',keydown,true);
    root.querySelector('.wbc-settings-image-close').focus({preventScroll:true});
  }

  function smallComing(label){
    const wrap=document.querySelector('.story-library-image-wrap');
    if(!wrap)return;
    wrap.querySelector('.wbc-v23-small-coming')?.remove();
    const n=document.createElement('div');
    n.className='wbc-v23-small-coming';
    n.setAttribute('role','status');
    n.textContent=label+' · COMING SOON';
    wrap.appendChild(n);
    setTimeout(()=>n.remove(),2200);
  }
  function coming(label){
    // An actual user action, no navigation, no purchases.
    if(document.getElementById('wbc-context-coming-v20'))return;
    const overlay=document.createElement('div');overlay.id='wbc-context-coming-v20';
    overlay.innerHTML='<div class="wbc-context-coming-card" role="dialog" aria-modal="true"><strong>'
      + escapeText(label)+' · COMING SOON</strong><button type="button">OK</button></div>';
    const dismiss=()=>overlay.remove();
    overlay.addEventListener('click',e=>{if(e.target===overlay||e.target.closest('button'))dismiss();});
    document.body.appendChild(overlay);
    overlay.querySelector('button').focus({preventScroll:true});
  }
  // Capture before the V19 React onClick can route to the game (root-level delegation).
  // Also leaves Hall of Fame visible while opening settings on top of it.
  document.addEventListener('click',e=>{
    const target=e.target;
    if(!(target instanceof Element))return;
    if(target.closest('.wbc-v19-shop-settings, .wbc-v18-footer-settings')){
       e.preventDefault();e.stopImmediatePropagation();openSettings();
    }
  },true);
  window.addEventListener(OPEN_EVENT,openSettings);
  window.addEventListener(COMING_EVENT,e=>coming(e.detail?.name||'COMING SOON'));
  function mountLibraryFooter(){
    const wrap=document.querySelector('.story-library-image-wrap');
    if(!wrap)return;
    if(!wrap.querySelector('.wbc-v20-library-footer')){
      const footer=document.createElement('div');footer.className='wbc-v20-library-footer';
      const items=[
        ['library','Story Library',()=>{}],
        ['gallery','Gallery - Coming Soon',()=>smallComing('GALLERY')],
        ['journal','Journal - Coming Soon',()=>smallComing('JOURNAL')],
        ['settings','Settings',openSettings]
      ];
      for(const [slug,label,handler] of items){
        const btn=document.createElement('button');btn.type='button';
        btn.className='wbc-v20-library-footer-button wbc-v20-library-'+slug;
        btn.setAttribute('aria-label',label);btn.title=label;
        btn.addEventListener('click',handler);footer.appendChild(btn);
      }
      wrap.appendChild(footer);
    }
    // Only cover the image's old 'a key is required' captions for unfinished stories.
    for(const [slug,label] of [['samurai','The Lonely Samurai'],['dream','The Boy Who Walks in Dreams']]){
      if(wrap.querySelector('.wbc-v20-soon-'+slug))continue;
      const chip=document.createElement('div');chip.className='wbc-v20-story-soon wbc-v20-soon-'+slug;
      chip.textContent='COMING SOON';chip.setAttribute('aria-label',label+' Coming Soon');
      wrap.appendChild(chip);
    }
  }
  // React renders/remounts library on navigation. Keep the footer alive without changing React.
  let queued=false;
  const observer=new MutationObserver(()=>{
    if(queued)return;queued=true;
    requestAnimationFrame(()=>{queued=false;mountLibraryFooter();});
  });
  const start=()=>{mountLibraryFooter();observer.observe(document.getElementById('root')||document.body,{childList:true,subtree:true});};
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start,{once:true});else start();
})();