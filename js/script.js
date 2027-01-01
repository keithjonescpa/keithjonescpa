// fdor.keithjones.cpa: single-page PPC landing page.
// Loaded as an external file because the CSP (default-src 'self') blocks inline script.

(function () {
  // 1. Carry ad attribution to the booking page.
  // Google Ads click IDs and UTM tags on the landing URL are appended to every
  // booking link so the consultation booking can be attributed to the campaign.
  // Only these marketing parameters are forwarded; nothing else in the URL is.
  // hsa_* are the HubSpot ads auto-tracking parameters; carrying them lets the
  // HubSpot-hosted booking page see the same ad, campaign and keyword IDs.
  var FORWARD = ['gclid', 'gbraid', 'wbraid', 'utm_source', 'utm_medium',
    'utm_campaign', 'utm_term', 'utm_content',
    'hsa_acc', 'hsa_cam', 'hsa_grp', 'hsa_ad', 'hsa_src', 'hsa_tgt',
    'hsa_kw', 'hsa_mt', 'hsa_net', 'hsa_ver'];
  var incoming = new URLSearchParams(window.location.search);
  var carry = [];
  FORWARD.forEach(function (key) {
    var value = incoming.get(key);
    if (value) carry.push([key, value.slice(0, 200)]);
  });
  if (carry.length) {
    document.querySelectorAll('a[data-booking]').forEach(function (link) {
      var url = new URL(link.href);
      carry.forEach(function (pair) { url.searchParams.set(pair[0], pair[1]); });
      link.href = url.toString();
    });
  }

  // 2. Google tag (Google Ads only; no Analytics). Approved by Keith 2026-12-22.
  // Loaded from this file because the CSP blocks inline script; the CSP in
  // _headers allows only Google's ad hosts. Clearing GOOGLE_TAG_ID turns it off.
  var GOOGLE_TAG_ID = 'AW-942901096';

  // Conversion action labels from Google Ads (Goals > Conversions > the action >
  // Tag setup > Use Google tag > "send_to": 'AW-942901096/<label>'). Paste only
  // the part after the slash. Empty means that click records nothing.
  var ADS_CONVERSIONS = {
    book: 'J0AECO3h5dkdEOiOzsED',
    call: 'Jq1LCPDh5dkdEOiOzsED'
  };

  // Consent Mode. Mirrors keithjones.cpa: EEA/UK/CH and unknown country start
  // denied and see a banner; GPC denies ads. US visitors keep conversion
  // measurement (ad_storage / ad_user_data) with ad_personalization denied.
  var OPT_IN_REGIONS = [
    'AT', 'BE', 'BG', 'HR', 'CY', 'CZ', 'DK', 'EE', 'FI', 'FR', 'DE', 'GR',
    'HU', 'IE', 'IT', 'LV', 'LT', 'LU', 'MT', 'NL', 'PL', 'PT', 'RO', 'SK',
    'SI', 'ES', 'SE', 'IS', 'LI', 'NO', 'GB', 'CH',
    'AX', 'GF', 'GP', 'MQ', 'RE', 'YT', 'MF'
  ];
  var UNKNOWN_COUNTRY = { XX: true, T1: true, A1: true, A2: true, O1: true };
  var CONSENT_KEY = 'fdor-consent';
  var EXPIRY_MS = 365 * 24 * 60 * 60 * 1000;
  var consentReady = false;
  var pendingReady = [];
  var tagStarted = false;
  var pageChoice = null;

  window.dataLayer = window.dataLayer || [];
  window.gtag = function () { window.dataLayer.push(arguments); };

  function gpcOn() {
    return navigator.globalPrivacyControl === true;
  }

  function readStored() {
    try {
      var raw = localStorage.getItem(CONSENT_KEY);
      if (!raw) return null;
      var parsed = JSON.parse(raw);
      if (!parsed || typeof parsed !== 'object' || !isFinite(parsed.timestamp)) return null;
      if (Date.now() >= parsed.timestamp + EXPIRY_MS) return null;
      return parsed;
    } catch (e) {
      return null;
    }
  }

  function writeStored(ads) {
    try {
      localStorage.setItem(CONSENT_KEY, JSON.stringify({
        ads: !!ads,
        timestamp: Date.now()
      }));
    } catch (e) { /* ignore */ }
  }

  function isOptInRegion(country) {
    return OPT_IN_REGIONS.indexOf(country) !== -1;
  }

  function normalizeCountry(country) {
    if (!country || UNKNOWN_COUNTRY[country]) return '';
    return country;
  }

  function applyConsent(state) {
    window.gtag('consent', 'update', {
      ad_storage: state.ad_storage,
      ad_user_data: state.ad_user_data,
      ad_personalization: state.ad_personalization,
      analytics_storage: state.analytics_storage
    });
    window.__FDOR_CONSENT__ = state;
  }

  function deniedState(country, reason) {
    return {
      country: country || '',
      reason: reason,
      ad_storage: 'denied',
      ad_user_data: 'denied',
      ad_personalization: 'denied',
      analytics_storage: 'denied',
      banner: reason === 'opt-in' || reason === 'unknown'
    };
  }

  function usState(country) {
    return {
      country: country,
      reason: 'us-default',
      ad_storage: 'granted',
      ad_user_data: 'granted',
      ad_personalization: 'denied',
      analytics_storage: 'granted',
      banner: false
    };
  }

  function grantedState(country) {
    return {
      country: country || '',
      reason: 'accepted',
      ad_storage: 'granted',
      ad_user_data: 'granted',
      ad_personalization: 'denied',
      analytics_storage: 'granted',
      banner: false
    };
  }

  function hideBanner() {
    var banner = document.getElementById('consent-banner');
    if (banner) banner.hidden = true;
  }

  function chooseConsent(ads) {
    var country = window.__FDOR_CONSENT__ && window.__FDOR_CONSENT__.country;
    if (gpcOn()) {
      // GPC keeps ads denied. An Allow click must not be stored as a rejection.
      // A Reject click is an explicit withdrawal and must survive after GPC is off.
      if (!ads) {
        pageChoice = false;
        writeStored(false);
      }
      applyConsent(deniedState(country, 'gpc'));
      hideBanner();
      return;
    }
    pageChoice = !!ads;
    writeStored(ads);
    applyConsent(ads ? grantedState(country) : deniedState(country, 'rejected'));
    hideBanner();
  }

  function showBanner() {
    if (document.getElementById('consent-banner')) {
      document.getElementById('consent-banner').hidden = false;
      return;
    }
    var banner = document.createElement('div');
    banner.id = 'consent-banner';
    banner.className = 'consent-banner';
    banner.setAttribute('role', 'dialog');
    banner.setAttribute('aria-labelledby', 'consent-banner-title');
    banner.innerHTML = '<p id="consent-banner-title">This page uses Google Ads measurement.</p>' +
      '<p>Accept to allow ads cookies for conversion measurement. Reject to keep ads storage off. ' +
      '<a href="/privacy">Privacy policy</a></p>' +
      '<div class="consent-banner-actions">' +
      '<button type="button" class="btn btn-gold" data-consent="accept">Accept</button>' +
      '<button type="button" class="btn btn-outline" data-consent="reject">Reject</button>' +
      '</div>';
    document.body.appendChild(banner);
  }

  document.addEventListener('click', function (event) {
    var choice = event.target && event.target.getAttribute && event.target.getAttribute('data-consent');
    if (!choice) return;
    chooseConsent(choice === 'accept');
  });

  function readCountry(callback) {
    var done = false;
    var finish = function (country) {
      if (done) return;
      done = true;
      callback(normalizeCountry(country || ''));
    };
    setTimeout(function () { finish(''); }, 800);
    try {
      fetch('/cdn-cgi/trace', { credentials: 'same-origin' }).then(function (res) {
        return res.ok ? res.text() : '';
      }).then(function (text) {
        var match = /(?:^|\n)loc=([A-Za-z]{2})(?:\n|$)/.exec(text || '');
        finish(match ? match[1].toUpperCase() : '');
      }).catch(function () { finish(''); });
    } catch (e) {
      finish('');
    }
  }

  function startTag() {
    if (!GOOGLE_TAG_ID || tagStarted) return;
    tagStarted = true;
    window.gtag('js', new Date());
    window.gtag('config', GOOGLE_TAG_ID);
    var tag = document.createElement('script');
    tag.async = true;
    tag.src = 'https://www.googletagmanager.com/gtag/js?id=' + encodeURIComponent(GOOGLE_TAG_ID);
    document.head.appendChild(tag);
  }

  function markConsentReady() {
    consentReady = true;
    pendingReady.splice(0).forEach(function (cb) { cb(); });
  }

  function whenConsentReady(cb) {
    if (consentReady) cb();
    else pendingReady.push(cb);
  }

  // Defaults denied before config, including when GPC is on.
  window.gtag('consent', 'default', {
    ad_storage: 'denied',
    ad_user_data: 'denied',
    ad_personalization: 'denied',
    analytics_storage: 'denied',
    wait_for_update: 1000
  });

  function finishConsent(country) {
    country = normalizeCountry(country);
    var stored = readStored();
    var state;
    if (gpcOn()) {
      state = deniedState(country, 'gpc');
    } else if (pageChoice !== null) {
      state = pageChoice ? grantedState(country) : deniedState(country, 'rejected');
    } else if (stored) {
      state = stored.ads ? grantedState(country) : deniedState(country, 'rejected');
    } else if (!country) {
      state = deniedState('', 'unknown');
    } else if (isOptInRegion(country)) {
      state = deniedState(country, 'opt-in');
    } else if (country === 'US') {
      state = usState(country);
    } else {
      // Known countries outside the US stay denied until the visitor chooses.
      state = deniedState(country, 'unknown');
    }
    applyConsent(state);
    if (state.banner && !gpcOn()) showBanner();
    else hideBanner();
    markConsentReady();
  }

  // Apply GPC or a stored choice before the tag config so the first hit is not
  // stuck on the denied default. Country lookup still runs for regional banners.
  if (gpcOn() || readStored()) {
    finishConsent('');
  }
  startTag();
  if (!gpcOn()) {
    readCountry(finishConsent);
  }

  function sendConversion(sendTo, done) {
    try {
      var payload = { send_to: sendTo, transport_type: 'beacon' };
      if (done) payload.event_callback = done;
      window.gtag('event', 'conversion', payload);
    } catch (e) {
      if (done) done();
    }
  }

  // 3. Record a conversion when a booking or call link is clicked.
  // Wait until consent is applied, then hold booking navigation until Google
  // confirms or 800 ms at most. Clicks that open a new tab are recorded
  // without being held.
  document.querySelectorAll('[data-conversion]').forEach(function (el) {
    el.addEventListener('click', function (event) {
      var label = ADS_CONVERSIONS[el.getAttribute('data-conversion')];
      if (!GOOGLE_TAG_ID || !label || typeof window.gtag !== 'function') return;
      var sendTo = GOOGLE_TAG_ID + '/' + label;
      var leavesPage = el.hasAttribute('data-booking') && !el.target &&
        !(event.ctrlKey || event.metaKey || event.shiftKey || event.button !== 0);
      if (!leavesPage) {
        // Call links open the dialer immediately, so send the beacon now.
        sendConversion(sendTo);
        return;
      }
      event.preventDefault();
      var href = el.href;
      var navigated = false;
      var go = function () { if (!navigated) { navigated = true; window.location.href = href; } };
      whenConsentReady(function () {
        setTimeout(go, 800);
        sendConversion(sendTo, go);
      });
      // Consent lookup is capped at 800 ms; never trap the visitor past that
      // plus the original conversion hold.
      setTimeout(go, 2000);
    });
  });
})();
