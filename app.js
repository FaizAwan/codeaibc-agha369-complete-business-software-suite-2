/* Complete Business Software Suite - Rich Professional GUI enhancements for all 78 apps.
   Enhances the existing launcher without changing its data or business logic. */
(function(){
"use strict";
var toastTimer=null;
function toast(msg){var t=document.getElementById("richToast");if(!t){t=document.createElement("div");t.id="richToast";t.setAttribute("role","status");document.body.appendChild(t);}t.textContent=msg;t.classList.add("show");clearTimeout(toastTimer);toastTimer=setTimeout(function(){t.classList.remove("show");},2600);}
function ready(fn){if(document.readyState!=="loading")fn();else document.addEventListener("DOMContentLoaded",fn);}
ready(function(){
  /* Remembered light / dark theme */
  try{if(localStorage.getItem("cbs-theme")==="light")document.body.classList.add("light");}catch(e){}
  var bar=document.createElement("div");bar.id="richToolbar";
  var themeBtn=document.createElement("button");themeBtn.type="button";themeBtn.title="Toggle light / dark theme";themeBtn.setAttribute("aria-label","Toggle light or dark theme");
  function themeIcon(){themeBtn.textContent=document.body.classList.contains("light")?"🌙":"☀️";}
  themeIcon();
  themeBtn.addEventListener("click",function(){document.body.classList.toggle("light");themeIcon();try{localStorage.setItem("cbs-theme",document.body.classList.contains("light")?"light":"dark");}catch(e){}toast(document.body.classList.contains("light")?"☀️ Light theme on":"🌙 Dark theme on");});
  var topBtn=document.createElement("button");topBtn.type="button";topBtn.textContent="↑";topBtn.title="Back to top";topBtn.setAttribute("aria-label","Back to top");
  topBtn.addEventListener("click",function(){window.scrollTo({top:0,behavior:"smooth"});});
  bar.appendChild(themeBtn);bar.appendChild(topBtn);document.body.appendChild(bar);

  /* Reveal cards/sections as they scroll into view; re-scan after search/filter renders */
  var io=("IntersectionObserver" in window)?new IntersectionObserver(function(entries){entries.forEach(function(en){if(en.isIntersecting){en.target.classList.add("rich-in");io.unobserve(en.target);}});},{threshold:.08}):null;
  function enhance(root){
    (root||document).querySelectorAll(".card,.section,.stat").forEach(function(el){
      if(el.dataset.richDone)return;el.dataset.richDone="1";
      el.classList.add("rich-reveal");if(io)io.observe(el);else el.classList.add("rich-in");
      if(el.classList.contains("card")){
        el.addEventListener("pointermove",function(ev){var r=el.getBoundingClientRect();var x=(ev.clientX-r.left)/r.width-.5,y=(ev.clientY-r.top)/r.height-.5;el.style.setProperty("--ry",(x*7).toFixed(2)+"deg");el.style.setProperty("--rx",(-y*7).toFixed(2)+"deg");});
        el.addEventListener("pointerleave",function(){el.style.setProperty("--rx","0deg");el.style.setProperty("--ry","0deg");});
      }
    });
  }
  enhance(document);
  new MutationObserver(function(muts){muts.forEach(function(m){m.addedNodes.forEach(function(n){if(n.nodeType===1)enhance(n.parentNode||document);});});}).observe(document.body,{childList:true,subtree:true});

  /* Animated counters in the hero stats */
  document.querySelectorAll(".stat b,.stats b,.kpi b").forEach(function(el){
    var target=parseInt((el.textContent||"").replace(/[^0-9]/g,""),10);if(!target||target>100000)return;
    var suffix=(el.textContent||"").replace(/[0-9,]/g,"").trim();var start=null;
    function step(ts){if(!start)start=ts;var p=Math.min((ts-start)/1100,1);el.textContent=Math.round(target*(1-Math.pow(1-p,3))).toLocaleString()+(suffix?" "+suffix:"");if(p<1)requestAnimationFrame(step);}
    requestAnimationFrame(step);
  });

  /* Friendly feedback when an app is opened / a filter is chosen */
  document.addEventListener("click",function(ev){
    var btn=ev.target.closest?ev.target.closest(".card .btn,.card button,.card a"):null;
    if(btn){var card=btn.closest(".card");var title=card?card.querySelector("h3"):null;toast("✨ Opening "+(title?title.textContent.trim():"app")+" …");}
    var chip=ev.target.closest?ev.target.closest(".chip"):null;
    if(chip)setTimeout(function(){var visible=document.querySelectorAll(".card").length;toast("Showing "+visible+" app"+(visible===1?"":"s")+" — "+chip.textContent.trim());},60);
  });

  /* Keyboard: / focuses search, Esc clears it */
  document.addEventListener("keydown",function(ev){
    var search=document.querySelector(".search,input[type=search]");
    if(ev.key==="/"&&search&&!/INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName)){ev.preventDefault();search.focus();search.select();}
    if(ev.key==="Escape"&&search&&document.activeElement===search){search.value="";search.dispatchEvent(new Event("input",{bubbles:true}));search.blur();toast("Search cleared");}
  });
  var search=document.querySelector(".search,input[type=search]");
  if(search)search.setAttribute("placeholder",(search.getAttribute("placeholder")||"Search apps")+"  ( press / )");
  toast("✨ Rich professional GUI loaded — 78 apps ready");
});
})();

/* Tuned to this page: #search box, clickable app cards, site's own dark toggle. */
(function(){"use strict";
function showToast(msg){var t=document.getElementById("richToast");if(!t)return;t.textContent=msg;t.classList.add("show");setTimeout(function(){t.classList.remove("show");},2600);}
function init(){
  document.body.classList.remove("light");
  var bar=document.getElementById("richToolbar");
  if(bar&&bar.children.length>1)bar.removeChild(bar.children[0]); /* keep only back-to-top */
  var search=document.getElementById("search");
  if(search&&search.placeholder.indexOf("press /")<0)search.placeholder+="  ( press / )";
  document.addEventListener("keydown",function(ev){
    if(!search)return;
    if(ev.key==="/"&&!/INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName)){ev.preventDefault();search.focus();search.select();}
    if(ev.key==="Escape"&&document.activeElement===search){search.value="";search.dispatchEvent(new Event("input",{bubbles:true}));search.blur();showToast("Search cleared");}
  });
  document.addEventListener("click",function(ev){
    var card=ev.target.closest?ev.target.closest(".card"):null;
    if(card){var h=card.querySelector("h3");showToast("✨ Opening "+(h?h.textContent.trim():"app")+" …");}
  });
}
if(document.readyState!=="loading")setTimeout(init,50);else document.addEventListener("DOMContentLoaded",function(){setTimeout(init,50);});
})();

/* Customer entry gate (security): every business app click first asks for
   customer name, email, WhatsApp and address; the app opens only after a
   valid entry. Details are saved in this browser and prefilled next time,
   but entry/confirmation is required on every app click. */
(function(){"use strict";
var bypass=false,pendingCard=null,overlay=null;
function saved(){try{return JSON.parse(localStorage.getItem("cbs-customer")||"{}");}catch(e){return {};}}
function build(){
  overlay=document.createElement("div");overlay.id="gateOverlay";overlay.hidden=true;
  overlay.innerHTML='<div class="gate-card" role="dialog" aria-modal="true" aria-labelledby="gateTitle">'
    +'<button type="button" class="gate-close" aria-label="Close">✕</button>'
    +'<div class="gate-badge">🔐</div>'
    +'<h2 id="gateTitle">Customer Entry</h2>'
    +'<p class="gate-sub"></p>'
    +'<form id="gateForm" novalidate>'
    +'<label>👤 Customer Name *<input name="name" required minlength="2" autocomplete="name" placeholder="e.g. Ahmed Khan"></label>'
    +'<label>✉️ Email *<input name="email" type="email" required autocomplete="email" placeholder="e.g. ahmed@example.com"></label>'
    +'<label>💬 WhatsApp Number *<input name="whatsapp" type="tel" required pattern="[0-9+()\- ]{10,16}" autocomplete="tel" placeholder="e.g. 0300 1234567"></label>'
    +'<label>📍 Address *<textarea name="address" required minlength="8" rows="2" autocomplete="street-address" placeholder="Shop / street, city"></textarea></label>'
    +'<p class="gate-error" role="alert" hidden></p>'
    +'<button type="submit" class="gate-enter">✔ Save &amp; Enter App</button>'
    +'<button type="button" class="gate-cancel">Cancel</button>'
    +'<p class="gate-note">🔒 Security entry — your details stay saved in this browser only.</p>'
    +'</form></div>';
  document.body.appendChild(overlay);
  overlay.querySelector(".gate-close").addEventListener("click",close);
  overlay.querySelector(".gate-cancel").addEventListener("click",close);
  overlay.addEventListener("click",function(ev){if(ev.target===overlay)close();});
  document.addEventListener("keydown",function(ev){if(ev.key==="Escape"&&!overlay.hidden)close();});
  overlay.querySelector("#gateForm").addEventListener("submit",function(ev){
    ev.preventDefault();
    var f=ev.target,err=overlay.querySelector(".gate-error");
    var data={name:f.name.value.trim(),email:f.email.value.trim(),whatsapp:f.whatsapp.value.trim(),address:f.address.value.trim()};
    var msg="";
    if(data.name.length<2)msg="Please enter the customer name.";
    else if(!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(data.email))msg="Please enter a valid email address.";
    else if(data.whatsapp.replace(/[^0-9]/g,"").length<10)msg="Please enter a valid WhatsApp number (at least 10 digits).";
    else if(data.address.length<8)msg="Please enter the full address.";
    if(msg){err.textContent="⚠️ "+msg;err.hidden=false;return;}
    err.hidden=true;
    var app=pendingCard&&pendingCard.querySelector("h3")?pendingCard.querySelector("h3").textContent.trim():"App";
    try{
      localStorage.setItem("cbs-customer",JSON.stringify(data));
      var entries=JSON.parse(localStorage.getItem("cbs-customer-entries")||"[]");
      entries.push(Object.assign({},data,{app:app,at:new Date().toISOString()}));
      localStorage.setItem("cbs-customer-entries",JSON.stringify(entries.slice(-200)));
    }catch(e){}
    var card=pendingCard;close();
    if(card){bypass=true;card.click();setTimeout(function(){bypass=false;},300);}
  });
}
function open(card){
  if(!overlay)build();
  pendingCard=card;
  var h=card.querySelector("h3"),app=h?h.textContent.trim():"App";
  overlay.querySelector("#gateTitle").textContent="🔐 Customer Entry — "+app;
  overlay.querySelector(".gate-sub").textContent="Pehle customer ki details enter karen, phir "+app+" khulega. / Enter customer details first, then the app will open.";
  var s=saved(),f=overlay.querySelector("#gateForm");
  f.name.value=s.name||"";f.email.value=s.email||"";f.whatsapp.value=s.whatsapp||"";f.address.value=s.address||"";
  overlay.querySelector(".gate-error").hidden=true;
  overlay.hidden=false;document.body.style.overflow="hidden";
  setTimeout(function(){(f.name.value?f.querySelector(".gate-enter"):f.name).focus();},60);
}
function close(){if(overlay)overlay.hidden=true;document.body.style.overflow="";pendingCard=null;}
document.addEventListener("click",function(ev){
  if(bypass)return;
  var card=ev.target.closest?ev.target.closest(".card"):null;
  if(!card)return;
  ev.preventDefault();ev.stopPropagation();ev.stopImmediatePropagation();
  open(card);
},true);
})();
