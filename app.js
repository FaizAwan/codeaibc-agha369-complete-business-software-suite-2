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
