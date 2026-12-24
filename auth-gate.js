/* Registration / login gate — professional GUI.
   The main page with all 78 apps stays open and visible.
   The form appears only when a user clicks a specific software;
   after adding name, email, WhatsApp and address, that same software opens. */
(function () {
  'use strict';
  var PROFILE_KEY = 'cbss_user_profile_v1';
  var SESSION_KEY = 'cbss_user_session_v1';
  var pendingApp = null;
  var originalOpenApp = null;

  function getProfile() {
    try { return JSON.parse(localStorage.getItem(PROFILE_KEY) || 'null'); }
    catch (e) { return null; }
  }
  function validProfile(p) {
    return !!(p && p.name && p.name.trim().length >= 3 &&
      /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(p.email || '') &&
      (p.whatsapp || '').replace(/\D/g, '').length >= 10 &&
      (p.whatsapp || '').replace(/\D/g, '').length <= 15 &&
      p.address && p.address.trim().length >= 10);
  }
  function isLoggedIn() {
    return validProfile(getProfile()) && sessionStorage.getItem(SESSION_KEY) === '1';
  }
  function pretty(n) {
    return String(n || '').replace(/([a-z])([A-Z])/g, '$1 $2').replace(/And/g, '&');
  }
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }

  var style = document.createElement('style');
  style.textContent = [
    '@keyframes authFade{from{opacity:0}to{opacity:1}}',
    '@keyframes authUp{from{opacity:0;transform:translateY(26px) scale(.98)}to{opacity:1;transform:none}}',
    '@keyframes authShake{10%,90%{transform:translateX(-1px)}20%,80%{transform:translateX(2px)}30%,50%,70%{transform:translateX(-4px)}40%,60%{transform:translateX(4px)}}',
    '#authGate{position:fixed;inset:0;z-index:99999;display:flex;align-items:center;justify-content:center;padding:20px;overflow:auto;background:radial-gradient(900px 500px at 15% 10%,rgba(124,58,237,.55),transparent 60%),radial-gradient(800px 500px at 90% 90%,rgba(16,185,129,.45),transparent 60%),rgba(10,14,35,.78);backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px);animation:authFade .25s ease both;font-family:Inter,system-ui,Segoe UI,Roboto,Arial,sans-serif}',
    '#authGate *{box-sizing:border-box}',
    '#authGate .card{width:100%;max-width:560px;background:#fff;color:#111827;border-radius:26px;overflow:hidden;box-shadow:0 40px 90px rgba(0,0,0,.45),0 0 0 1px rgba(255,255,255,.25);animation:authUp .35s cubic-bezier(.2,.9,.3,1.2) both;position:relative}',
    '#authGate .card.shake{animation:authShake .45s ease}',
    '#authGate .hero{position:relative;padding:30px 34px 26px;color:#fff;background:linear-gradient(125deg,#4c1d95 0%,#6d28d9 38%,#2563eb 78%,#059669 130%);overflow:hidden}',
    '#authGate .hero:before,#authGate .hero:after{content:"";position:absolute;border-radius:50%;background:rgba(255,255,255,.14)}',
    '#authGate .hero:before{width:240px;height:240px;right:-80px;top:-110px}',
    '#authGate .hero:after{width:150px;height:150px;left:-50px;bottom:-90px;background:rgba(255,255,255,.10)}',
    '#authGate .brand{position:relative;z-index:1;font-size:11px;font-weight:800;letter-spacing:.18em;text-transform:uppercase;opacity:.92}',
    '#authGate .heroRow{position:relative;z-index:1;display:flex;gap:16px;align-items:center;margin-top:16px}',
    '#authGate .lock{flex:0 0 auto;width:58px;height:58px;border-radius:18px;display:flex;align-items:center;justify-content:center;font-size:28px;background:rgba(255,255,255,.18);border:1px solid rgba(255,255,255,.45);box-shadow:inset 0 1px 0 rgba(255,255,255,.5),0 12px 24px rgba(0,0,0,.22)}',
    '#authGate h1{margin:0;font-size:27px;line-height:1.15;letter-spacing:-.02em}',
    '#authGate .sub{position:relative;z-index:1;margin:14px 0 0;font-size:14.5px;line-height:1.6;color:rgba(255,255,255,.92)}',
    '#authGate .badge{position:relative;z-index:1;display:inline-flex;align-items:center;gap:7px;margin-top:16px;padding:7px 13px;border-radius:999px;background:rgba(255,255,255,.18);border:1px solid rgba(255,255,255,.4);font-size:13px;font-weight:700}',
    '#authGate .close{position:absolute;top:16px;right:16px;z-index:2;width:38px;height:38px;border:1px solid rgba(255,255,255,.45);border-radius:50%;background:rgba(255,255,255,.16);color:#fff;font-size:21px;line-height:1;cursor:pointer;transition:.2s}',
    '#authGate .close:hover{background:rgba(255,255,255,.32);transform:rotate(90deg)}',
    '#authGate .body{padding:26px 34px 30px}',
    '#authGate .step{display:flex;align-items:center;gap:10px;margin-bottom:20px;font-size:12px;font-weight:800;letter-spacing:.12em;text-transform:uppercase;color:#7c3aed}',
    '#authGate .step:before,#authGate .step:after{content:"";height:1px;flex:1;background:linear-gradient(90deg,transparent,#ddd6fe,transparent)}',
    '#authGate .grid{display:grid;grid-template-columns:1fr 1fr;gap:16px}',
    '#authGate .field{margin-bottom:16px}#authGate .grid .field{margin-bottom:0}',
    '#authGate label{display:block;margin:0 0 7px;font-size:12px;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:#475569}',
    '#authGate label b{color:#dc2626}',
    '#authGate .wrap{position:relative}',
    '#authGate .icon{position:absolute;left:14px;top:50%;transform:translateY(-50%);font-size:17px;pointer-events:none;opacity:.85}',
    '#authGate .wrap.area .icon{top:16px;transform:none}',
    '#authGate input,#authGate textarea{width:100%;padding:14px 14px 14px 44px;border:1.5px solid #e2e8f0;border-radius:14px;background:#f8fafc;font-size:15.5px;color:#111827;outline:none;transition:border-color .18s,box-shadow .18s,background .18s;font-family:inherit}',
    '#authGate textarea{resize:vertical;min-height:76px;line-height:1.5}',
    '#authGate input::placeholder,#authGate textarea::placeholder{color:#94a3b8}',
    '#authGate input:focus,#authGate textarea:focus{border-color:#7c3aed;background:#fff;box-shadow:0 0 0 4px rgba(124,58,237,.16)}',
    '#authGate .err{display:none;margin:4px 0 14px;padding:12px 14px;border-radius:12px;background:#fef2f2;border:1px solid #fecaca;color:#b91c1c;font-size:14px;font-weight:700}',
    '#authGate .err:not(:empty){display:block}',
    '#authGate button.submit{width:100%;margin-top:6px;padding:16px 20px;border:0;border-radius:15px;background:linear-gradient(120deg,#6d28d9,#2563eb 70%,#059669 140%);color:#fff;font-size:16.5px;font-weight:800;letter-spacing:.01em;cursor:pointer;box-shadow:0 16px 32px rgba(109,40,217,.35);transition:transform .18s,box-shadow .18s,filter .18s;font-family:inherit}',
    '#authGate button.submit:hover{transform:translateY(-2px);filter:brightness(1.07);box-shadow:0 22px 40px rgba(109,40,217,.42)}',
    '#authGate button.submit:active{transform:translateY(0)}',
    '#authGate .trust{display:flex;flex-wrap:wrap;gap:8px 18px;justify-content:center;margin-top:18px;font-size:12.5px;font-weight:600;color:#64748b;text-align:center}',
    '#authGate .note{margin:14px 0 0;font-size:12.5px;line-height:1.6;color:#94a3b8;text-align:center}',
    'body.dark #authGate .card{background:#171b31;color:#eef1ff}',
    'body.dark #authGate label{color:#a5b4fc}',
    'body.dark #authGate input,body.dark #authGate textarea{background:#11152a;border-color:#2c3257;color:#eef1ff}',
    'body.dark #authGate input:focus,body.dark #authGate textarea:focus{background:#171b31}',
    '@media(max-width:560px){#authGate{padding:12px;align-items:flex-start}#authGate .hero{padding:24px 22px 22px}#authGate .body{padding:22px}#authGate h1{font-size:23px}#authGate .grid{grid-template-columns:1fr}#authGate .lock{width:50px;height:50px;font-size:24px}}',
    '@media(prefers-reduced-motion:reduce){#authGate,#authGate .card{animation:none}#authGate .close:hover{transform:none}}',
    '#userChip{display:inline-flex;gap:8px;align-items:center;background:#dcfce7;color:#14532d;padding:7px 10px;border-radius:999px;font-weight:700;font-size:13px}',
    '#userChip button{border:0;background:#14532d;color:#fff;border-radius:999px;padding:5px 10px;cursor:pointer;font-weight:700}'
  ].join('');
  document.head.appendChild(style);

  function showUserChip() {
    var old = document.getElementById('userChip');
    if (old) old.remove();
    if (!isLoggedIn()) return;
    var p = getProfile();
    var chip = document.createElement('span');
    chip.id = 'userChip';
    var label = document.createElement('span');
    label.textContent = '👤 ' + p.name;
    var out = document.createElement('button');
    out.type = 'button'; out.textContent = 'Logout';
    out.onclick = function () {
      sessionStorage.removeItem(SESSION_KEY);
      chip.remove();
      var back = document.getElementById('backBtn');
      var appView = document.getElementById('appView');
      if (back && appView && !appView.classList.contains('hidden')) back.click();
    };
    chip.appendChild(label); chip.appendChild(out);
    var controls = document.querySelector('.controls') || document.querySelector('header');
    if (controls) controls.appendChild(chip);
  }

  function closeGate() {
    var gate = document.getElementById('authGate');
    if (gate) gate.remove();
    document.body.style.overflow = '';
    pendingApp = null;
  }

  function showGate(appName) {
    pendingApp = appName || null;
    var existing = document.getElementById('authGate');
    if (existing) existing.remove();
    var p = getProfile() || {};
    var returning = validProfile(p);
    var appLabel = pendingApp ? pretty(pendingApp) : 'this software';
    var gate = document.createElement('div');
    gate.id = 'authGate';
    gate.innerHTML =
      '<form class="card" id="authForm" novalidate>' +
      '<div class="hero">' +
      '<button type="button" class="close" id="authClose" aria-label="Close">×</button>' +
      '<div class="brand">TechAgha · Complete Business Software Suite</div>' +
      '<div class="heroRow"><div class="lock">🔐</div>' +
      '<h1>' + (returning ? 'Welcome Back' : 'Create Your Access') + '</h1></div>' +
      '<p class="sub">To open <b>' + esc(appLabel) + '</b>, please add your own information first. ' +
      'It takes less than a minute — then ' + esc(appLabel) + ' opens instantly.</p>' +
      '<span class="badge">🚀 Opening: ' + esc(appLabel) + '</span>' +
      '</div>' +
      '<div class="body">' +
      '<div class="step">Your Information</div>' +
      '<div class="field"><label for="authName">Full Name <b>*</b></label>' +
      '<div class="wrap"><span class="icon">👤</span>' +
      '<input id="authName" name="name" autocomplete="name" required placeholder="e.g. Muhammad Ahmed"></div></div>' +
      '<div class="grid">' +
      '<div class="field"><label for="authEmail">Email Address <b>*</b></label>' +
      '<div class="wrap"><span class="icon">✉️</span>' +
      '<input id="authEmail" name="email" type="email" autocomplete="email" required placeholder="you@example.com"></div></div>' +
      '<div class="field"><label for="authWhatsapp">WhatsApp Number <b>*</b></label>' +
      '<div class="wrap"><span class="icon">💬</span>' +
      '<input id="authWhatsapp" name="whatsapp" type="tel" autocomplete="tel" required placeholder="+92 300 1234567"></div></div>' +
      '</div>' +
      '<div class="field" style="margin-top:16px"><label for="authAddress">Complete Address <b>*</b></label>' +
      '<div class="wrap area"><span class="icon">📍</span>' +
      '<textarea id="authAddress" name="address" autocomplete="street-address" rows="3" required placeholder="House / Shop, Street, Area, City"></textarea></div></div>' +
      '<div class="err" id="authError" role="alert"></div>' +
      '<button type="submit" class="submit">' + (returning ? 'Login & Open ' : 'Save Information & Open ') + esc(appLabel) + ' &nbsp;→</button>' +
      '<div class="trust"><span>🔒 Saved on this device</span><span>⚡ Instant access</span><span>✓ All 4 fields required</span></div>' +
      '<p class="note">Your information is saved on this device so you can login again next time.</p>' +
      '</div></form>';
    document.body.appendChild(gate);
    document.body.style.overflow = 'hidden';
    document.getElementById('authName').value = p.name || '';
    document.getElementById('authEmail').value = p.email || '';
    document.getElementById('authWhatsapp').value = p.whatsapp || '';
    document.getElementById('authAddress').value = p.address || '';
    document.getElementById('authClose').onclick = closeGate;
    gate.addEventListener('click', function (ev) { if (ev.target === gate) closeGate(); });
    setTimeout(function () { document.getElementById('authName').focus(); }, 60);

    document.getElementById('authForm').addEventListener('submit', function (ev) {
      ev.preventDefault();
      var profile = {
        name: document.getElementById('authName').value.trim(),
        email: document.getElementById('authEmail').value.trim(),
        whatsapp: document.getElementById('authWhatsapp').value.trim(),
        address: document.getElementById('authAddress').value.trim(),
        registeredAt: p.registeredAt || new Date().toISOString(),
        lastLoginAt: new Date().toISOString()
      };
      var err = document.getElementById('authError');
      function fail(msg, fieldId) {
        err.textContent = '⚠ ' + msg;
        var card = document.getElementById('authForm');
        card.classList.remove('shake');
        void card.offsetWidth;
        card.classList.add('shake');
        var f = document.getElementById(fieldId);
        if (f) f.focus();
      }
      if (profile.name.length < 3) { fail('Please enter your full name.', 'authName'); return; }
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(profile.email)) { fail('Please enter a valid email address.', 'authEmail'); return; }
      var digits = profile.whatsapp.replace(/\D/g, '');
      if (digits.length < 10 || digits.length > 15) { fail('Please enter a valid WhatsApp number (10 to 15 digits).', 'authWhatsapp'); return; }
      if (profile.address.length < 10) { fail('Please enter your complete address.', 'authAddress'); return; }
      localStorage.setItem(PROFILE_KEY, JSON.stringify(profile));
      sessionStorage.setItem(SESSION_KEY, '1');
      var appToOpen = pendingApp;
      closeGate();
      showUserChip();
      if (appToOpen && originalOpenApp) originalOpenApp(appToOpen);
    });
  }

  /* Main page stays open. Only opening a specific software needs information. */
  if (typeof window.openApp === 'function') {
    originalOpenApp = window.openApp;
    window.openApp = function (name) {
      if (!isLoggedIn()) { showGate(name); return; }
      return originalOpenApp.apply(this, arguments);
    };
  }

  showUserChip();
})();

/* Keep the whole card reachable on short screens */
(function(){var s=document.createElement('style');s.textContent='#authGate{align-items:flex-start}#authGate .card{margin:auto}';document.head.appendChild(s);})();
