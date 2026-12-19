(function(){
var f=document.getElementById("review-form");if(!f)return;
var lang=f.getAttribute("data-lang")==="es"?"es":"en";
var T={en:{sending:"Sending…",ok:"Thank you! We got your request and will reply to your email with your free written review.",err:"Something went wrong. Please email us at info@sonics-ai.com.",subj:"Free written review request (EN)"},
es:{sending:"Enviando…",ok:"¡Gracias! Recibimos tu solicitud y te responderemos por correo con tu revisión gratis por escrito.",err:"Algo salió mal. Escríbenos a info@sonics-ai.com.",subj:"Solicitud de revisión gratis (ES)"}}[lang];
var msg=document.getElementById("review-msg"),btn=f.querySelector('button[type="submit"]'),E=f.elements;
function show(t,c){msg.className="rf-msg "+c;msg.textContent=t;}
function utm(){var o=[];try{var p=new URLSearchParams(location.search);["utm_source","utm_medium","utm_campaign","utm_content","fbclid"].forEach(function(k){if(p.get(k))o.push(k+"="+p.get(k));});}catch(x){}return o.join("&");}
function track(){var c=null;try{c=localStorage.getItem("sonics_cookie");}catch(x){}
if(c==="no"||typeof fbq!=="function")return;
fbq("track","Contact",{contact_method:"form",language:lang},{eventID:"contact_"+Date.now()+"_"+Math.random().toString(36).slice(2,8)});}
f.addEventListener("submit",function(e){
e.preventDefault();
if(E["_honey"].value){return;}
if(!f.checkValidity()){f.reportValidity();return;}
var label=btn.textContent;btn.disabled=true;btn.textContent=T.sending;msg.className="rf-msg";msg.textContent="";
var body={name:E["name"].value.trim(),email:E["email"].value.trim(),business:E["business"].value.trim(),message:E["message"].value.trim(),language:lang,page:location.pathname,campaign:utm(),_subject:T.subj,_template:"table",_captcha:"false"};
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
