(function(){
'use strict';
var D=JSON.parse(document.getElementById('data').textContent),T=D.t,$=function(i){return document.getElementById(i)};
var root=document.documentElement,calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
var APPLE='https://apps.apple.com/app/id6760161339',PLAY='https://play.google.com/store/apps/details?id=com.menufy.app';
var os=root.classList.contains('ios')?'ios':root.classList.contains('android')?'android':'';
function px(){try{fbq.apply(null,arguments)}catch(e){}}
function el(tag,cls,html){var n=document.createElement(tag);if(cls)n.className=cls;if(html!=null)n.innerHTML=html;return n}
function press(box,on){[].forEach.call(box.children,function(c){c.setAttribute('aria-pressed',c===on)})}
function seen(node,fn,th){if(!node||!('IntersectionObserver' in window))return;var o=new IntersectionObserver(function(e){if(e.some(function(x){return x.isIntersecting})){o.disconnect();fn()}},{threshold:th||.35});o.observe(node)}

/* Store links: one InitiateCheckout per click, named by placement. */
document.addEventListener('click',function(e){
  var a=e.target.closest('a');if(!a)return;
  var s=a.getAttribute('data-store');
  if(s)px('track','InitiateCheckout',{content_name:a.getAttribute('data-at'),content_category:s});
  else if(a.hasAttribute('data-smart')&&os){
    e.preventDefault();
    px('track','InitiateCheckout',{content_name:a.getAttribute('data-smart'),content_category:os==='ios'?'AppStore':'GooglePlay'});
    location.href=os==='ios'?APPLE:PLAY;
  }
});

/* Speech: the device's own voices. Silent buttons are hidden, not shown broken. */
var synth=window.speechSynthesis,voices=[],sayers=[];
function voiceFor(l){var b=l.slice(0,2).toLowerCase(),f=voices.filter(function(v){return v.lang.replace('_','-').toLowerCase()===l.toLowerCase()});
  return f[0]||(l.slice(0,2)==='zh'?null:voices.filter(function(v){return v.lang.slice(0,2).toLowerCase()===b})[0])}
function refresh(){sayers.forEach(function(f){f()})}
function loadVoices(){if(synth){voices=synth.getVoices()||[];refresh()}}
if(synth){loadVoices();if(synth.addEventListener)synth.addEventListener('voiceschanged',loadVoices);setTimeout(loadVoices,800)}
function speak(btn,text,l){if(!synth)return;synth.cancel();var u=new SpeechSynthesisUtterance(text);u.lang=l;var v=voiceFor(l);if(v)u.voice=v;u.rate=.9;
  btn.classList.add('on');u.onend=u.onerror=function(){btn.classList.remove('on')};synth.speak(u)}

/* 1. Playable phone */
var demo=$('demo'),items=$('items'),bar=$('bar'),hint=$('hint'),diet={shell:true},cart={},touched=false,timers=[];
function state(s){demo.setAttribute('data-s',s);
  [['cam','.cam'],['list','.list'],['slip','.slip']].forEach(function(p){demo.querySelector(p[1]).inert=!(p[0]===s)});
  hint.textContent={cam:T.hint0,scan:T.hint1,list:T.hint2,slip:T.hint3}[s]}
function tags(d){return d.has.filter(function(k){return diet[k]}).map(function(k){return '<span class="tag">'+D.diet[k].tag+'</span>'}).join('')}
function drawItems(anim){items.className='items'+(anim?' anim':'');items.innerHTML='';
  D.dishes.forEach(function(d,i){var n=el('div','dish','<img src="/lp/'+d.id+'.webp" alt="" width="68" height="68"><div><b>'+d.n+'</b><span class="loc" lang="th">'+d.th+'</span><div class="pr num">'+d.p+' THB<em>'+d.c+'</em></div></div>');
    n.style.setProperty('--i',i);
    var b=el('button','add',cart[d.id]?'✓':'+');b.setAttribute('aria-pressed',!!cart[d.id]);b.setAttribute('aria-label',T.add.replace('%',d.n));
    b.onclick=function(){touched=true;cart[d.id]=!cart[d.id];b.textContent=cart[d.id]?'✓':'+';b.setAttribute('aria-pressed',cart[d.id]);drawBar()};
    n.appendChild(b);n.appendChild(el('p','de',d.d));var t=el('div','tags',tags(d));n._t=t;n._d=d;n.appendChild(t);items.appendChild(n)})}
function drawBar(){var c=D.dishes.filter(function(d){return cart[d.id]}).length;bar.disabled=!c;if(c)bar.textContent=T.bar.replace('%',c)}
Object.keys(D.diet).forEach(function(k){var b=el('button','chip',D.diet[k].n);b.setAttribute('aria-pressed',!!diet[k]);
  b.onclick=function(){touched=true;diet[k]=!diet[k];b.setAttribute('aria-pressed',diet[k]);[].forEach.call(items.children,function(n){n._t.innerHTML=tags(n._d)})};$('diet').appendChild(b)});
function shoot(){if(demo.getAttribute('data-s')!=='cam')return;cart={};drawBar();state('scan');items.scrollTop=0;
  timers.push(setTimeout(function(){drawItems(true);state('list')},calm?300:1700))}
$('shoot').onclick=function(){touched=true;shoot()};
bar.onclick=function(){
  $('decl').innerHTML=Object.keys(D.diet).filter(function(k){return diet[k]}).map(function(k){return '<div><b lang="th">'+D.diet[k].th+'</b><small>'+D.diet[k].m+'</small></div>'}).join('');
  $('ord').innerHTML=D.dishes.filter(function(d){return cart[d.id]}).map(function(d){return '<div><img src="/lp/'+d.id+'.webp" alt="" width="50" height="50"><p><b lang="th">'+d.th+'</b><small>'+d.n+'</small></p><span>×1</span></div>'}).join('');
  state('slip')};
$('again').onclick=function(){if(synth)synth.cancel();state('cam')};
$('slipsay').onclick=function(){var s=['ขอสั่งเมนูเหล่านี้ค่ะ'].concat(Object.keys(D.diet).filter(function(k){return diet[k]}).map(function(k){return D.diet[k].th}),D.dishes.filter(function(d){return cart[d.id]}).map(function(d){return d.th}));speak(this,s.join(' , '),'th-TH')};
sayers.push(function(){$('slipsay').hidden=!voiceFor('th-TH')});
state('cam');
/* Nobody pressed it? Show what happens once. */
if(!calm)seen(demo,function(){setTimeout(function(){if(!touched)shoot()},4500)},.6);

/* Characters jump when poked */
[].forEach.call(document.querySelectorAll('.pal'),function(p){p.onclick=function(){p.classList.remove('hop');void p.offsetWidth;p.classList.add('hop')}});

/* 2. Order blind */
var table=$('table'),rev=$('reveal'),opened={},busy=false,country=0;
function drawMenu(){var m=$('bmenu');m.innerHTML='';D.blind[country].d.forEach(function(d,i){var b=el('button','pick',null),k=country+'-'+i;b.appendChild(el('span','',d.o)).lang=D.blind[country].l;
  if(opened[k])b.classList.add('done');b.onclick=function(){serve(d,k,b)};m.appendChild(b)})}
D.blind.forEach(function(c,i){var b=el('button','tab',c.n);b.setAttribute('aria-pressed',!i);b.onclick=function(){country=i;press($('btabs'),b);drawMenu()};$('btabs').appendChild(b)});
function serve(d,k,b){if(busy)return;busy=true;var was=table.classList.contains('open');table.classList.remove('open');
  if(innerWidth<861)table.scrollIntoView({behavior:calm?'auto':'smooth',block:'center'});
  setTimeout(function(){table.classList.add('shake');
    rev.innerHTML='<span class="stamp'+(d.s===2?' good':'')+'">'+T.stamp[d.s]+'</span><span class="o" lang="'+D.blind[country].l+'">'+d.o+'</span><b>'+d.t+'</b><p>'+d.x+'</p>'+d.w.map(function(w){return '<span class="tag">'+w+'</span> '}).join('');
    setTimeout(function(){table.classList.remove('shake');table.classList.add('open');opened[k]=1;b.classList.add('done');busy=false;
      var n=Object.keys(opened).length;$('after').innerHTML=(n<3?T.after1:T.after3)},calm?50:560)},was&&!calm?520:80)}
drawMenu();

/* 3. Phrases (the app's own phrase file) */
var lang=D.langs[0],phr=D.keys[0];
function drawPhrase(){var t=$('bt');t.textContent=D.phrases[lang.c][phr];t.lang=lang.v;t.classList.remove('in');void t.offsetWidth;t.classList.add('in');$('bm').textContent=D.mean[phr];$('bsay').hidden=!voiceFor(lang.v)}
D.langs.forEach(function(l,i){var b=el('button','lang',l.f+' '+l.n);b.setAttribute('aria-pressed',!i);b.onclick=function(){lang=l;press($('langs'),b);drawPhrase();b.scrollIntoView({behavior:calm?'auto':'smooth',inline:'center',block:'nearest'})};$('langs').appendChild(b)});
D.keys.forEach(function(k,i){var b=el('button','phb',D.mean[k]);b.setAttribute('aria-pressed',!i);b.onclick=function(){phr=k;press($('ph'),b);drawPhrase();if(!$('bsay').hidden)speak($('bsay'),D.phrases[lang.c][k],lang.v)};$('ph').appendChild(b)});
$('bsay').onclick=function(){speak(this,D.phrases[lang.c][phr],lang.v)};
sayers.push(function(){$('bsay').hidden=!voiceFor(lang.v)});drawPhrase();refresh();

/* 4. Spot the mistake on the bill */
var lines=$('lines'),found=0,bad=D.bill.filter(function(b){return !b.ok}).length;
D.bill.forEach(function(b){var n=el('button','ln','<span>'+b.n+'<small>'+b.q+'</small></span><span class="num">'+b.p+'.00</span><span class="v">'+(b.ok?'✓ ':'⚠ ')+b.v+'</span>');n._b=b;n.onclick=function(){mark(n)};lines.appendChild(n)});
function mark(n){if(n._x)return;n._x=1;n.classList.add(n._b.ok?'ok':'ng');if(!n._b.ok)found++;
  var v=$('verdict'),s=v.querySelector('span');if(found===bad){v.classList.add('bad');s.textContent=T.v2;$('checkall').hidden=true}else s.textContent=n._b.ok?T.vok:T.v1}
$('checkall').onclick=function(){[].forEach.call(lines.children,function(n,i){setTimeout(function(){mark(n)},calm?0:i*420)})};

/* 5. Menu photo → translated dish */
var cmp=$('cmp'),sb=$('seg').children;
function show(v){cmp.setAttribute('data-v',v);press($('seg'),sb[v==='a'?1:0]);[].forEach.call(cmp.querySelectorAll('.bef'),function(n){n.setAttribute('aria-hidden',v==='a')});[].forEach.call(cmp.querySelectorAll('.aft'),function(n){n.setAttribute('aria-hidden',v!=='a')})}
sb[0].onclick=function(){show('b')};sb[1].onclick=function(){show('a')};show('b');
seen(cmp,function(){setTimeout(function(){show('a')},1100)},.6);

/* 6. Which pack? */
function calc(){var d=+$('days').value,m=+$('meals').value,n=d*m,left=n-5,p=null;
  $('days').style.setProperty('--f',(d-1)/29*100+'%');$('meals').style.setProperty('--f',(m-1)/2*100+'%');
  $('dayso').textContent=(d===1?T.day1:T.dayn).replace('%',d);$('mealso').textContent=(m===1?T.meal1:T.mealn).replace('%',m);
  if(left>0)p=D.packs.filter(function(x){return x.n>=left})[0];
  $('ans').innerHTML=p?'<b>'+T.ansb.replace('%n',n).replace('%p',p.n).replace('%y',p.p)+'</b><span>'+(p.n>left?T.anss.replace('%r',p.n-left):T.ans0)+'</span>':'<b>'+(n===1?T.free01:T.free0).replace('%n',n)+'</b><span>'+T.free1+'</span>';
  [].forEach.call($('packs').children,function(li,i){li.classList.toggle('on',D.packs[i]===p)})}
$('days').oninput=$('meals').oninput=calc;calc();

/* Phone-only download bar: after the hero, away from sections with their own buttons */
if(os&&'IntersectionObserver' in window){var dock=$('dock'),vis={};dock.hidden=false;
  ['.hero','#pricing','#get'].forEach(function(q){var n=document.querySelector(q);new IntersectionObserver(function(e){vis[q]=e[e.length-1].isIntersecting;
    dock.classList.toggle('show',scrollY>300&&!vis['.hero']&&!vis['#pricing']&&!vis['#get'])}).observe(n)})}

/* Meta Pixel, kept small: ViewContent (pricing seen), Engaged (30s) */
seen($('pricing'),function(){px('track','ViewContent',{content_name:'pricing',content_category:'landing'})});
setTimeout(function(){px('trackCustom','Engaged',{seconds:30})},30000);
})();
