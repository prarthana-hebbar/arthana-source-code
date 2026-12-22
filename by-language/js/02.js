(()=>{const el=s=>document.querySelector(s),au=el('#au'),ap=el('#ap'),GK='arthana.saved.guest';let me=null,looks=[],online=false,tok='';
const api=async(p,body)=>{const r=await fetch('/api/'+p,body?{method:'POST',headers:{'Content-Type':'application/json','X-Arthana':'1'},body:JSON.stringify(body)}:{}),j=await r.json();if(!r.ok)throw Error(j.error);return j};
[['underground_fashion','50%'],['dark_alternative_fashion','50%'],['avant_garde_fashion_styling','50%'],['grudge_streetwear_outfits','50%'],['avant_garde_upcycled_fashion','50%'],['patchwork_dinum_transformation','70%']].forEach(([k,y])=>{const m=new Image();m.src=IMG[k];m.alt=k.replace(/_/g,' ');m.style.objectPosition='50% '+y;el('#aa').append(m)});
const copy={login:['Come back to your wardrobe.','Log in'],signup:['Start your own issue.','Create account'],forgot:['Forgotten your password?','Send reset link'],reset:['Choose a new password.','Change password']};
function show(v,msg=''){au.classList.add('on');const head=`<img src="${IMG.logo}" alt="ARTHANA">`,back='<button data-u="close">Return to the magazine</button>';
if(v=='account'){ap.innerHTML=head+`<h2>Your saved looks.</h2><p>${me?E(me):'Guest: saved in this browser only.'}</p><ul>${looks.map((l,i)=>`<li><span>${E(l.name)}${l.score!=null?' · '+l.score:''}</span><span><button data-u="load" data-i="${i}">Open</button> <button data-u="del" data-i="${i}">Delete</button></span></li>`).join('')||'<li>Nothing saved yet.</li>'}</ul>${me?'<button data-u="logout">Log out</button>':'<button data-u="login">Log in or sign up</button>'}${back}`}
else{const[h,b]=copy[v];ap.innerHTML=head+`<h2>${h}</h2><form data-v="${v}">${v!='reset'?'<label>Email<input name="email" type="email" required autocomplete="email"></label>':''}${v!='forgot'?`<label>Password<input name="password" type="password" required maxlength="128" ${v=='login'?'autocomplete="current-password"':'minlength="8" autocomplete="new-password"'}></label>`:''}${v=='signup'||v=='reset'?'<label>Confirm password<input name="again" type="password" required autocomplete="new-password"></label>':''}<p role="alert" class="red">${msg||(online?'':'Accounts are off: start server.py to sign in.')}</p><button class="pri" ${online?'':'disabled'}>${b}</button></form>${v=='login'?'<button data-u="signup">Create account</button><button data-u="forgot">Forgot password?</button>':'<button data-u="login">Back to log in</button>'}<button data-u="close">Continue without an account</button>`}}
const label=()=>el('#ab').textContent=me?'My looks':looks.length?'Saved · Sign in':'Sign in';
const guest=()=>{try{return JSON.parse(localStorage.getItem(GK))||[]}catch(e){return[]}};
el('#ab').onclick=()=>show(me||looks.length?'account':'login');
au.addEventListener('keydown',e=>{e.stopPropagation();if(e.key=='Escape')au.classList.remove('on')});
au.addEventListener('submit',async e=>{e.preventDefault();const f=e.target,v=f.dataset.v,d=Object.fromEntries(new FormData(f)),err=f.querySelector('[role=alert]');
if('again'in d&&d.again!=d.password)return err.textContent='The passwords do not match.';
try{const j=await api(v,{...d,token:tok});if(v=='forgot'||v=='reset')return show('login',j.message);const s=await api('me');me=s.email;looks=s.looks;label();au.classList.remove('on');toast('You are logged in.')}catch(x){err.textContent=x.message}});
au.addEventListener('click',async e=>{const b=e.target.closest('[data-u]');if(!b)return;const u=b.dataset.u,l=looks[b.dataset.i];
try{if(u=='close')au.classList.remove('on');
else if(u=='logout'){await api('logout',{x:1});me=null;looks=guest();label();show('login','You are logged out.')}
else if(u=='del'){if(me)looks=(await api('looks/delete',{id:l.id})).looks;else{looks.splice(b.dataset.i,1);localStorage.setItem(GK,JSON.stringify(looks))}label();show('account')}
else if(u=='load'){Object.assign(PGO,JSON.parse(JSON.stringify(l.o)));refreshOutfit();au.classList.remove('on');el('#cv').classList.add('open');pf.turnToPage(PGB)}
else show(u)}catch(x){toast(x.message)}});
document.addEventListener('click',async e=>{const b=e.target.closest('[data-save]');if(!b)return;const q=b.dataset.save=='quest',o=q?QM&&QM.res&&QM.res.o:PGO;
if(!o||!qCount(o))return toast('Add a piece before saving.');
const look={name:q?QM.q.name:'Outfit '+(looks.length+1),score:q?QM.res.score:null,o:JSON.parse(JSON.stringify(o))};
try{if(me)looks=(await api('looks',{look})).looks;else{const n=[look,...guest()];localStorage.setItem(GK,JSON.stringify(n));looks=n}label();toast('Look saved.')}catch(x){toast('Not saved. '+x.message)}},true);
(async()=>{try{const s=await api('me');online=true;me=s.email;looks=s.looks}catch(e){}if(!me)looks=guest();label();
if(location.hash.startsWith('#reset=')){tok=location.hash.slice(7);history.replaceState(null,'',location.pathname);show('reset')}else if(!me)show('login')})()})();
