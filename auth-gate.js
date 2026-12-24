/* Registration / login gate: no software can be opened until the user
   adds their name, email, WhatsApp number and address. */
(function () {
  'use strict';
  var PROFILE_KEY = 'cbss_user_profile_v1';
  var SESSION_KEY = 'cbss_user_session_v1';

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

  var style = document.createElement('style');
  style.textContent =
    '#authGate{position:fixed;inset:0;z-index:99999;background:linear-gradient(135deg,#0f172a,#14532d);display:flex;align-items:center;justify-content:center;padding:18px;overflow:auto}' +
    '#authGate .card{background:#fff;max-width:520px;width:100%;border-radius:18px;padding:28px;box-shadow:0 24px 60px rgba(0,0,0,.35);font-family:system-ui,Segoe UI,Arial,sans-serif;color:#111827}' +
    '#authGate h1{font-size:26px;margin:0 0 8px}#authGate p{color:#4b5563;line-height:1.5;margin:0 0 18px}' +
    '#authGate label{display:block;font-weight:700;margin:14px 0 6px}' +
    '#authGate input,#authGate textarea{width:100%;box-sizing:border-box;padding:12px;border:1px solid #d1d5db;border-radius:10px;font-size:16px}' +
    '#authGate button{width:100%;margin-top:20px;padding:14px;border:0;border-radius:10px;background:#16a34a;color:#fff;font-size:17px;font-weight:800;cursor:pointer}' +
    '#authGate button:hover{background:#15803d}#authGate .err{color:#b91c1c;min-height:22px;margin-top:10px;font-weight:600}' +
    '#authGate .note{font-size:13px;margin-top:14px}' +
    '#userChip{display:inline-flex;gap:8px;align-items:center;background:#dcfce7;color:#14532d;padding:7px 10px;border-radius:999px;font-weight:700;font-size:13px}' +
    '#userChip button{border:0;background:#14532d;color:#fff;border-radius:999px;padding:5px 10px;cursor:pointer;font-weight:700}';
  document.head.appendChild(style);

  function setSiteVisible(visible) {
    ['header', 'main', 'footer'].forEach(function (sel) {
      document.querySelectorAll(sel).forEach(function (el) {
        el.style.display = visible ? '' : 'none';
      });
    });
    document.body.style.overflow = visible ? '' : 'hidden';
  }

  function showUserChip() {
    var old = document.getElementById('userChip');
    if (old) old.remove();
    var p = getProfile();
    if (!validProfile(p)) return;
    var chip = document.createElement('span');
    chip.id = 'userChip';
    var label = document.createElement('span');
    label.textContent = '👤 ' + p.name;
    var out = document.createElement('button');
    out.type = 'button'; out.textContent = 'Logout';
    out.onclick = function () {
      sessionStorage.removeItem(SESSION_KEY);
      chip.remove();
      showGate();
    };
    chip.appendChild(label); chip.appendChild(out);
    var controls = document.querySelector('.controls') || document.querySelector('header');
    if (controls) controls.appendChild(chip);
  }

  function unlock() {
    var gate = document.getElementById('authGate');
    if (gate) gate.remove();
    setSiteVisible(true);
    showUserChip();
  }

  function showGate() {
    setSiteVisible(false);
    var existing = document.getElementById('authGate');
    if (existing) existing.remove();
    var p = getProfile() || {};
    var returning = validProfile(p);
    var gate = document.createElement('div');
    gate.id = 'authGate';
    gate.innerHTML =
      '<form class="card" id="authForm" novalidate>' +
      '<h1>' + (returning ? '🔐 Welcome back — Login' : '🔐 Register to Continue') + '</h1>' +
      '<p>No person can open or login to these softwares without first adding their own information. ' +
      'Please add your name, email, WhatsApp number and complete address, then continue.</p>' +
      '<label for="authName">Full Name *</label>' +
      '<input id="authName" name="name" autocomplete="name" required placeholder="e.g. Muhammad Ahmed">' +
      '<label for="authEmail">Email Address *</label>' +
      '<input id="authEmail" name="email" type="email" autocomplete="email" required placeholder="you@example.com">' +
      '<label for="authWhatsapp">WhatsApp Number *</label>' +
      '<input id="authWhatsapp" name="whatsapp" type="tel" autocomplete="tel" required placeholder="+92 300 1234567">' +
      '<label for="authAddress">Complete Address *</label>' +
      '<textarea id="authAddress" name="address" autocomplete="street-address" rows="3" required placeholder="House / Shop, Street, Area, City"></textarea>' +
      '<div class="err" id="authError" role="alert"></div>' +
      '<button type="submit">' + (returning ? 'Login & Open Softwares' : 'Save Information & Open Softwares') + '</button>' +
      '<p class="note">Your information is saved on this device so you can login again. All four fields are compulsory — the softwares stay locked until they are completed correctly.</p>' +
      '</form>';
    document.body.appendChild(gate);
    document.getElementById('authName').value = p.name || '';
    document.getElementById('authEmail').value = p.email || '';
    document.getElementById('authWhatsapp').value = p.whatsapp || '';
    document.getElementById('authAddress').value = p.address || '';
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
      unlock();
    });
  }

  /* Block opening any software while locked, even if the overlay is removed. */
  if (typeof window.openApp === 'function') {
    var originalOpenApp = window.openApp;
    window.openApp = function () {
      if (!isLoggedIn()) { showGate(); return; }
      return originalOpenApp.apply(this, arguments);
    };
  }

  if (isLoggedIn()) unlock(); else showGate();
})();
