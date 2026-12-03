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
