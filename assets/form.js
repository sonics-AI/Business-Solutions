(function(){
var f=document.getElementById("review-form");if(!f)return;
var ENDPOINT="https://sonics-ai-contact-form.young-frost-5b31.workers.dev/";
var lang=f.getAttribute("data-lang")==="es"?"es":"en";
var T={en:{sending:"Sending…",ok:"We received your information. Our team will contact you as soon as possible to follow up on your request.",err:"Something went wrong. Please email us at info@sonics-ai.com.",wait:"Please wait a second while we verify you're human, then try again."},
es:{sending:"Enviando…",ok:"Recibimos su información. Nuestro equipo se pondrá en contacto con usted lo antes posible para darle seguimiento a su solicitud.",err:"Algo salió mal. Escríbenos a info@sonics-ai.com.",wait:"Espera un segundo mientras verificamos que eres una persona, y vuelve a intentar."}}[lang];
var NET=[["facebook","Facebook"],["instagram","Instagram"],["tiktok","TikTok"],["youtube","YouTube"],["pinterest","Pinterest"],["google","Google"],["x","X"],["linkedin","LinkedIn"],["threads","Threads"]];
var R={en:{net:"Network",pick:"Choose a network",link:"Link or username",rm:"Remove this link"},es:{net:"Red",pick:"Elija la red",link:"Enlace o usuario",rm:"Quitar este enlace"}}[lang];
var box=document.getElementById("rf-extra"),addBtn=document.getElementById("rf-add"),rowN=0;
function used(except){var u={};if(box)[].forEach.call(box.querySelectorAll("select"),function(s){if(s!==except&&s.value)u[s.value]=1;});return u;}
function fillOpts(s){var u=used(s),cur=s.value;s.innerHTML="";var o=document.createElement("option");o.value="";o.textContent=R.pick;s.appendChild(o);
NET.forEach(function(n){if(!u[n[0]]||n[0]===cur){var p=document.createElement("option");p.value=n[0];p.textContent=n[1];s.appendChild(p);}});s.value=cur;}
function refresh(){if(!box)return;[].forEach.call(box.querySelectorAll("select"),fillOpts);
addBtn.hidden=box.querySelectorAll(".rf-row").length>=NET.length;}
function addRow(){if(!box||box.querySelectorAll(".rf-row").length>=NET.length)return;
rowN++;var row=document.createElement("div");row.className="rf-row";
var sid="rf-net"+rowN,iid="rf-lnk"+rowN;
row.innerHTML='<button type="button" class="rf-x" aria-label="'+R.rm+'">\u00d7</button><label for="'+sid+'">'+R.net+'</label><select id="'+sid+'"></select><label for="'+iid+'">'+R.link+'</label><input type="text" id="'+iid+'" autocomplete="off">';
box.appendChild(row);var s=row.querySelector("select"),i=row.querySelector("input");fillOpts(s);
s.addEventListener("change",function(){i.required=false;refresh();});
i.addEventListener("input",function(){s.required=i.value.trim()!=="";});
row.querySelector(".rf-x").addEventListener("click",function(){row.remove();refresh();addBtn.focus();});
refresh();s.focus();}
function extras(){var o={};if(box)[].forEach.call(box.querySelectorAll(".rf-row"),function(r){var s=r.querySelector("select"),i=r.querySelector("input");if(s.value&&i.value.trim())o[s.value]=i.value.trim();});return o;}
if(box&&addBtn){addBtn.hidden=false;addBtn.addEventListener("click",addRow);f.addEventListener("reset",function(){box.innerHTML="";rowN=0;addBtn.hidden=false;});}
var msg=document.getElementById("review-msg"),btn=f.querySelector('button[type="submit"]'),E=f.elements,busy=false;
function show(t,c){msg.className="rf-msg "+c;msg.textContent=t;}
function uid(){try{if(window.crypto&&crypto.randomUUID)return crypto.randomUUID();}catch(x){}
return "id-"+Date.now().toString(36)+"-"+Math.random().toString(36).slice(2,10)+Math.random().toString(36).slice(2,10);}
function token(){var t="";try{if(window.turnstile&&turnstile.getResponse)t=turnstile.getResponse()||"";}catch(x){}
if(!t){var i=f.querySelector('[name="cf-turnstile-response"]');if(i)t=i.value||"";}return t;}
function resetCheck(){try{if(window.turnstile&&turnstile.reset)turnstile.reset();}catch(x){}}
function track(id){var c=null;try{c=localStorage.getItem("sonics_cookie");}catch(x){}
if(c==="no"||typeof fbq!=="function")return;
fbq("track","Contact",{contact_method:"form",language:lang,form_name:"free_review"},{eventID:id});}
f.addEventListener("submit",function(e){
e.preventDefault();
if(busy)return;
if(!f.checkValidity()){f.reportValidity();return;}
var tk=token();
if(!tk){show(T.wait,"err");return;}
busy=true;var label=btn.textContent;btn.disabled=true;btn.textContent=T.sending;msg.className="rf-msg";msg.textContent="";
var id=uid();
var body={name:E["name"].value.trim(),email:E["email"].value.trim(),business:E["business"].value.trim(),website:E["website"].value.trim(),facebook:"",instagram:"",tiktok:"",youtube:"",pinterest:"",google:"",x:"",linkedin:"",threads:"",message:E["message"].value.trim(),business_type:E["business_type"].value,need:E["need"].value,advertising_now:E["advertising_now"].value,budget:E["budget"].value,lang:lang,submission_id:id,turnstile_token:tk,company_website:E["company_website"].value};
var ex=extras();for(var k in ex){body[k]=ex[k];}
var ctl=typeof AbortController==="function"?new AbortController():null,tm=setTimeout(function(){if(ctl)ctl.abort();},30000);
fetch(ENDPOINT,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body),signal:ctl?ctl.signal:undefined})
.then(function(r){return r.json();})
.then(function(d){clearTimeout(tm);
if(d&&d.ok===true){f.reset();resetCheck();show(T.ok,"ok");track(id);}
else{show(T.err,"err");resetCheck();}})
.catch(function(){clearTimeout(tm);show(T.err,"err");resetCheck();})
.then(function(){busy=false;btn.disabled=false;btn.textContent=label;});
});
})();
