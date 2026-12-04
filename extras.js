// Added by tools/build_pages.py. Share bars, tab titles, and #chronicle/<entry> links.
(function(){
  var BASE='https://palestinitis-book.github.io/palestinitis/';
  function enc(s){return encodeURIComponent(s)}
  function bar(url,title,kind){
    var t=title+' | Palestinitis';
    var d=document.createElement('div');d.className='share';
    d.innerHTML='<span class="lbl">Share this '+kind+':</span>'+
      '<a target="_blank" rel="noopener" href="https://x.com/intent/tweet?text='+enc(t)+'&url='+enc(url)+'">X</a>'+
      '<a target="_blank" rel="noopener" href="https://wa.me/?text='+enc(t+' '+url)+'">WhatsApp</a>'+
      '<a target="_blank" rel="noopener" href="https://www.facebook.com/sharer/sharer.php?u='+enc(url)+'">Facebook</a>'+
      '<a target="_blank" rel="noopener" href="https://www.reddit.com/submit?url='+enc(url)+'&title='+enc(t)+'">Reddit</a>'+
      '<button type="button" data-copy="'+url+'">Copy link</button>';
    return d;
  }
  window.palShareBar=bar;
  document.addEventListener('click',function(e){
    var b=e.target.closest('button[data-copy]');if(!b)return;
    var u=b.getAttribute('data-copy'),done=function(){b.textContent='Link copied';setTimeout(function(){b.textContent='Copy link'},2000)};
    if(navigator.clipboard)navigator.clipboard.writeText(u).then(done,function(){prompt('Copy this link',u)});else prompt('Copy this link',u);
  });
  // Visitor counting (GoatCounter: no cookies, no personal data). Each chapter counts as its own page.
  window.goatcounter={no_onload:true};
  var gcLast;
  function gcCount(){var h=location.hash,p=location.pathname+(h&&h!=='#home'&&h!=='#'?h.replace(/^#chronicle\/.*/,'#chronicle'):'');
    if(p===gcLast||!window.goatcounter.count)return;gcLast=p;window.goatcounter.count({path:p})}
  var gcs=document.createElement('script');gcs.async=true;gcs.src='https://gc.zgo.at/count.js';gcs.setAttribute('data-goatcounter','https://palestinitis.goatcounter.com/count');
  gcs.onload=function(){setTimeout(gcCount,50)};document.head.appendChild(gcs);
  ['hashchange','popstate','click'].forEach(function(ev){window.addEventListener(ev,function(){setTimeout(gcCount,50)})});
  if(document.body.dataset.page)return; // stand-alone page: bar is built in
  // Full book (index.html): add a share bar to the Preface, chapters and case histories
  document.querySelectorAll('section.view[id^="v-ch-"],section.view[id^="v-story-"],#v-preface').forEach(function(sec){
    var v=sec.id.slice(2),h=sec.querySelector('h2'),title=h?h.textContent.trim():'Palestinitis';
    var kind=v.indexOf('story-')===0?'case history':v==='preface'?'page':'chapter';
    var pns=sec.querySelectorAll('.pn'),pn=pns[pns.length-1];
    sec.insertBefore(bar(BASE+v+'.html',title,kind),pn||null);
  });
  function retitle(){setTimeout(function(){
    var s=document.querySelector('section.view:not([hidden])'),h=s&&s.querySelector('h2');
    document.title=(s&&s.id!=='v-home'&&h)?h.textContent.trim()+' | Palestinitis':'Palestinitis';
  },0)}
  window.addEventListener('hashchange',retitle);window.addEventListener('popstate',retitle);document.addEventListener('click',retitle);
  // #chronicle/<entry id> opens the Chronicle at that entry
  var m=location.hash.match(/^#chronicle\/(.+)$/);
  if(m){history.replaceState(null,'',location.pathname);var a=document.createElement('a');a.href='#chronicle';a.dataset.target=decodeURIComponent(m[1]);a.hidden=true;document.body.appendChild(a);a.click();a.remove()}
  retitle();
})();

// Footnotes: tap a number to read the note in a pop-up, instead of jumping to the end of the chapter.
(function(){
  var sheet=null,last=null;
  function close(){if(sheet){sheet.remove();sheet=null;if(last)last.focus({preventScroll:true})}}
  document.addEventListener('click',function(e){
    var a=e.target.closest('sup.ref a');
    if(!a){if(sheet&&!e.target.closest('.fn-sheet'))close();return}
    var tid=a.dataset.target||((a.getAttribute('href')||'').indexOf('#ref-')===0?a.getAttribute('href').slice(1):'');var li=tid&&document.getElementById(tid);if(!li)return;
    e.preventDefault();e.stopImmediatePropagation();
    close();last=a;
    sheet=document.createElement('div');sheet.className='fn-sheet';sheet.setAttribute('role','dialog');sheet.setAttribute('aria-label','Reference '+a.textContent);
    var body=li.cloneNode(true);body.removeAttribute('id');body.removeAttribute('class');
    var up=body.querySelector('.up');if(up)up.remove();
    var h=document.createElement('div');h.className='fn-h';h.innerHTML='<span>Reference '+a.textContent+'</span><button type="button">Close</button>';
    h.querySelector('button').onclick=close;
    var all=document.createElement('a');all.href=a.getAttribute('href');all.className='fn-all';all.textContent='See all references';
    all.addEventListener('click',function(ev){ev.preventDefault();close();li.scrollIntoView({block:'center'});li.classList.add('hl')});
    var d=document.createElement('div');while(body.firstChild)d.appendChild(body.firstChild);
    sheet.appendChild(h);sheet.appendChild(d);sheet.appendChild(all);
    document.body.appendChild(sheet);sheet.querySelector('button').focus({preventScroll:true});
  },true);
  document.addEventListener('keydown',function(e){if(e.key==='Escape')close()});
  window.addEventListener('hashchange',close);
})();

/* member-note */
(function(){function add(){document.querySelectorAll('.pn').forEach(function(pn){var p=pn.previousElementSibling;if(p&&p.classList.contains('member-note'))return;var n=document.createElement('p');n.className='member-note sans';n.style.cssText='font-size:15px;color:var(--muted);text-align:center;margin:32px 0 12px;font-family:inherit';n.innerHTML='These books are free to read. If they matter to you, you can <a href="https://buymeacoffee.com/palestinitis/membership" target="_blank" rel="noopener">become a member</a> from £3 a month to support the writing. Thank you.';pn.parentNode.insertBefore(n,pn)})}if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',add);else add()})();
