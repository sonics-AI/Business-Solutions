(function(){
var f=document.getElementById("review-form");if(!f)return;
var ENDPOINT="https://sonics-ai-contact-form.young-frost-5b31.workers.dev/";
var lang=f.getAttribute("data-lang")==="es"?"es":"en";
var T={en:{sending:"Sending…",ok:"We received your information. Our team will contact you as soon as possible to follow up on your request.",err:"Something went wrong. Please email us at info@sonics-ai.com.",wait:"Please wait a second while we verify you're human, then try again."},
es:{sending:"Enviando…",ok:"Recibimos su información. Nuestro equipo se pondrá en contacto con usted lo antes posible para darle seguimiento a su solicitud.",err:"Algo salió mal. Escríbenos a info@sonics-ai.com.",wait:"Espera un segundo mientras verificamos que eres una persona, y vuelve a intentar."}}[lang];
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
var body={name:E["name"].value.trim(),email:E["email"].value.trim(),business:E["business"].value.trim(),website:E["website"].value.trim(),facebook:E["facebook"].value.trim(),instagram:E["instagram"].value.trim(),tiktok:E["tiktok"].value.trim(),youtube:E["youtube"].value.trim(),pinterest:E["pinterest"].value.trim(),google:E["google"].value.trim(),x:E["x"].value.trim(),linkedin:E["linkedin"].value.trim(),threads:E["threads"].value.trim(),message:E["message"].value.trim(),business_type:E["business_type"].value,need:E["need"].value,advertising_now:E["advertising_now"].value,budget:E["budget"].value,lang:lang,submission_id:id,turnstile_token:tk,company_website:E["company_website"].value};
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
