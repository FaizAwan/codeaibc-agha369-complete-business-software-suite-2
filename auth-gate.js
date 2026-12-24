/* Registration / login gate.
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
  style.textContent =
    '#authGate{position:fixed;inset:0;z-index:99999;background:rgba(15,23,42,.72);display:flex;align-items:center;justify-content:center;padding:18px;overflow:auto}' +
    '#authGate .card{background:#fff;max-width:520px;width:100%;border-radius:18px;padding:28px;box-shadow:0 24px 60px rgba(0,0,0,.35);font-family:system-ui,Segoe UI,Arial,sans-serif;color:#111827;position:relative}' +
    '#authGate h1{font-size:25px;margin:0 36px 8px 0}#authGate p{color:#4b5563;line-height:1.5;margin:0 0 18px}' +
    '#authGate label{display:block;font-weight:700;margin:14px 0 6px}' +
    '#authGate input,#authGate textarea{width:100%;box-sizing:border-box;padding:12px;border:1px solid #d1d5db;border-radius:10px;font-size:16px}' +
    '#authGate button.submit{width:100%;margin-top:20px;padding:14px;border:0;border-radius:10px;background:#16a34a;color:#fff;font-size:17px;font-weight:800;cursor:pointer}' +
    '#authGate button.submit:hover{background:#15803d}#authGate .err{color:#b91c1c;min-height:22px;margin-top:10px;font-weight:600}' +
    '#authGate .note{font-size:13px;margin-top:14px}' +
    '#authGate .close{position:absolute;top:14px;right:14px;width:36px;height:36px;border:0;border-radius:50%;background:#f3f4f6;color:#111827;font-size:20px;cursor:pointer}' +
    '#userChip{display:inline-flex;gap:8px;align-items:center;background:#dcfce7;color:#14532d;padding:7px 10px;border-radius:999px;font-weight:700;font-size:13px}' +
    '#userChip button{border:0;background:#14532d;color:#fff;border-radius:999px;padding:5px 10px;cursor:pointer;font-weight:700}';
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
      '<button type="button" class="close" id="authClose" aria-label="Close">×</button>' +
      '<h1>' + (returning ? '🔐 Login to Open ' : '🔐 Register to Open ') + esc(appLabel) + '</h1>' +
      '<p>To open <b>' + esc(appLabel) + '</b>, please first add your own information: ' +
      'name, email, WhatsApp number and complete address. After that, ' + esc(appLabel) + ' will open.</p>' +
      '<label for="authName">Full Name *</label>' +
      '<input id="authName" name="name" autocomplete="name" required placeholder="e.g. Muhammad Ahmed">' +
      '<label for="authEmail">Email Address *</label>' +
      '<input id="authEmail" name="email" type="email" autocomplete="email" required placeholder="you@example.com">' +
      '<label for="authWhatsapp">WhatsApp Number *</label>' +
      '<input id="authWhatsapp" name="whatsapp" type="tel" autocomplete="tel" required placeholder="+92 300 1234567">' +
      '<label for="authAddress">Complete Address *</label>' +
      '<textarea id="authAddress" name="address" autocomplete="street-address" rows="3" required placeholder="House / Shop, Street, Area, City"></textarea>' +
      '<div class="err" id="authError" role="alert"></div>' +
      '<button type="submit" class="submit">' + (returning ? 'Login & Open ' : 'Save Information & Open ') + esc(appLabel) + '</button>' +
      '<p class="note">Your information is saved on this device so you can login again. All four fields are compulsory.</p>' +
      '</form>';
    document.body.appendChild(gate);
    document.body.style.overflow = 'hidden';
    document.getElementById('authName').value = p.name || '';
    document.getElementById('authEmail').value = p.email || '';
    document.getElementById('authWhatsapp').value = p.whatsapp || '';
    document.getElementById('authAddress').value = p.address || '';
    document.getElementById('authClose').onclick = closeGate;
    gate.addEventListener('click', function (ev) { if (ev.target === gate) closeGate(); });
    setTimeout(function () { document.getElementById('authName').focus(); }, 50);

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
      if (profile.name.length < 3) { err.textContent = 'Please enter your full name.'; return; }
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(profile.email)) { err.textContent = 'Please enter a valid email address.'; return; }
      var digits = profile.whatsapp.replace(/\D/g, '');
      if (digits.length < 10 || digits.length > 15) { err.textContent = 'Please enter a valid WhatsApp number (10 to 15 digits).'; return; }
      if (profile.address.length < 10) { err.textContent = 'Please enter your complete address.'; return; }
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
