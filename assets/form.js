(function(){
var f=document.getElementById("review-form");if(!f)return;
var lang=f.getAttribute("data-lang")==="es"?"es":"en";
var T={en:{sending:"Sending…",ok:"Thank you — we received your request and will reply by email.",err:"Something went wrong. Please email us at info@sonics-ai.com.",subj:"Free review request (EN) — "},
es:{sending:"Enviando…",ok:"Gracias — recibimos tu solicitud y te responderemos por correo.",err:"Algo salió mal. Escríbenos a info@sonics-ai.com.",subj:"Solicitud de revisión gratuita (ES) — "}}[lang];
var msg=document.getElementById("review-msg"),btn=f.querySelector('button[type="submit"]'),E=f.elements;
function show(t,c){msg.className="rf-msg "+c;msg.textContent=t;}
function utm(){var o={};try{var p=new URLSearchParams(location.search);["utm_source","utm_medium","utm_campaign","utm_content","fbclid"].forEach(function(k){if(p.get(k))o[k]=p.get(k);});}catch(x){}return o;}
function track(){var c=null;try{c=localStorage.getItem("sonics_cookie");}catch(x){}
if(c==="no"||typeof fbq!=="function")return;
fbq("track","Contact",{contact_method:"form",language:lang,form_name:"free_review"},{eventID:"contact_"+Date.now()+"_"+Math.random().toString(36).slice(2,8)});}
f.addEventListener("submit",function(e){
e.preventDefault();
if(E["_honey"].value){return;}
if(!f.checkValidity()){f.reportValidity();return;}
var label=btn.textContent;btn.disabled=true;btn.textContent=T.sending;msg.className="rf-msg";msg.textContent="";
var body={name:E["name"].value.trim(),email:E["email"].value.trim(),business:E["business"].value.trim(),website:E["website"].value.trim(),message:E["message"].value.trim(),language:lang,page_url:location.href.split("#")[0],_replyto:E["email"].value.trim(),_subject:T.subj+E["business"].value.trim(),_template:"table",_captcha:"false"};
var u=utm();for(var k in u){body[k]=u[k];}
var ctl=typeof AbortController==="function"?new AbortController():null,tm=setTimeout(function(){if(ctl)ctl.abort();},20000);
fetch("https://formsubmit.co/ajax/info@sonics-ai.com",{method:"POST",headers:{"Content-Type":"application/json","Accept":"application/json"},body:JSON.stringify(body),signal:ctl?ctl.signal:undefined})
.then(function(r){return r.json().then(function(d){return{ok:r.ok,d:d};});})
.then(function(x){clearTimeout(tm);
if(x.ok&&(x.d.success===true||x.d.success==="true")){f.reset();show(T.ok,"ok");track();}
else{show(T.err,"err");}})
.catch(function(){clearTimeout(tm);show(T.err,"err");})
.then(function(){btn.disabled=false;btn.textContent=label;});
});
})();
