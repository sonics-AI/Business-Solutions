(function(){
var ID="1512394917449945",K="sonics_cookie";
function get(){try{return localStorage.getItem(K)}catch(e){return null}}
function put(v){try{localStorage.setItem(K,v)}catch(e){}}
!function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)};if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version="2.0";n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}(window,document,"script","https://connect.facebook.net/en_US/fbevents.js");
if(get()==="no"){fbq("consent","revoke");}
fbq("set","autoConfig",false,ID);fbq("init",ID);fbq("track","PageView");
document.addEventListener("click",function(e){var a=e.target.closest&&e.target.closest('a[href^="tel:"],a[href^="sms:"],a[href^="mailto:"]');if(a&&get()!=="no"){var h=a.getAttribute("href")||"",m=h.indexOf("sms:")===0?"text":h.indexOf("mailto:")===0?"email":"phone";fbq("track","Contact",{contact_method:m});}});
function banner(){
if(get())return;
var es=(document.documentElement.lang||"en").slice(0,2)==="es",root=location.pathname==="/";
var T=es?"Usamos cookies y el Pixel de Meta para medir y mejorar nuestros anuncios.":"We use cookies and the Meta Pixel to measure and improve our ads.";
if(root)T="We use cookies and the Meta Pixel to measure and improve our ads. / Usamos cookies y el Pixel de Meta para medir y mejorar nuestros anuncios.";
var P=es?"/es/privacidad/":"/en/privacy/",L=es?"Política de Privacidad":"Privacy Policy",A=es?"Aceptar":"Accept",D=es?"Rechazar":"Decline";
var d=document.createElement("div");
d.setAttribute("role","dialog");d.setAttribute("aria-label","Cookies");
d.style.cssText="position:fixed;left:0;right:0;bottom:0;z-index:9999;background:#0f172a;color:#fff;padding:14px 20px;display:flex;flex-wrap:wrap;gap:12px;align-items:center;justify-content:center;font-size:14px;line-height:1.4";
d.innerHTML='<span>'+T+' <a href="'+P+'" style="color:#fff;text-decoration:underline">'+L+'</a></span><button type="button" id="sx-no" style="background:transparent;color:#fff;border:1px solid #fff;border-radius:6px;padding:8px 16px;cursor:pointer">'+D+'</button><button type="button" id="sx-yes" style="background:#2563eb;color:#fff;border:0;border-radius:6px;padding:8px 16px;cursor:pointer">'+A+'</button>';
document.body.appendChild(d);
document.getElementById("sx-yes").onclick=function(){put("yes");fbq("consent","grant");d.remove()};
document.getElementById("sx-no").onclick=function(){put("no");fbq("consent","revoke");d.remove()};
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",banner);else banner();
})();
