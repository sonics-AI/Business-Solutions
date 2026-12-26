(function(){
var f=document.getElementById("review-form");if(!f)return;
var ENDPOINT="https://sonics-ai-contact-form.young-frost-5b31.workers.dev/";
var lang=f.getAttribute("data-lang")==="es"?"es":"en";
var T={en:{sending:"Sending…",ok:"We received your information. Our team will contact you as soon as possible to follow up on your request.",err:"Something went wrong. Please email us at info@sonics-ai.com.",wait:"Please wait a second while we verify you're human, then try again."},
es:{sending:"Enviando…",ok:"Recibimos su información. Nuestro equipo se pondrá en contacto con usted lo antes posible para darle seguimiento a su solicitud.",err:"Algo salió mal. Por favor escríbanos a info@sonics-ai.com.",wait:"Espere un segundo mientras verificamos que es una persona, y vuelva a intentar."}}[lang];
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
var TRK=["utm_source","utm_medium","utm_campaign","utm_content","utm_term"];
function fillTracking(){var q;try{q=new URLSearchParams(location.search);}catch(x){q=null;}
TRK.forEach(function(k){var el=E[k];if(el)el.value=q?(q.get(k)||"").slice(0,200):"";});
if(E["page_url"])E["page_url"].value=(location.origin+location.pathname+location.search).slice(0,500);}
fillTracking();
f.addEventListener("reset",function(){setTimeout(fillTracking,0);});
f.addEventListener("submit",function(e){
e.preventDefault();
if(busy)return;
if(!f.checkValidity()){f.reportValidity();return;}
var tk=token();
if(!tk){show(T.wait,"err");return;}
busy=true;var label=btn.textContent;btn.disabled=true;btn.textContent=T.sending;msg.className="rf-msg";msg.textContent="";
var id=uid();
var body={name:E["name"].value.trim(),business:E["business"].value.trim(),email:E["email"].value.trim(),website:E["website"].value.trim(),goal_seek:E["goal_seek"].value.trim(),goal_worry:E["goal_worry"].value.trim(),goal_expect:E["goal_expect"].value.trim(),utm_source:E["utm_source"].value,utm_medium:E["utm_medium"].value,utm_campaign:E["utm_campaign"].value,utm_content:E["utm_content"].value,utm_term:E["utm_term"].value,page_url:E["page_url"].value,lang:lang,submission_id:id,turnstile_token:tk,company_website:E["company_website"].value};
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
