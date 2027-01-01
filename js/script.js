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

  if (GOOGLE_TAG_ID) {
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    window.gtag('js', new Date());
    window.gtag('config', GOOGLE_TAG_ID);
    var tag = document.createElement('script');
    tag.async = true;
    tag.src = 'https://www.googletagmanager.com/gtag/js?id=' + encodeURIComponent(GOOGLE_TAG_ID);
    document.head.appendChild(tag);
  }

  // 3. Record a conversion when a booking or call link is clicked.
  // The booking link leaves the page, so the browser could cancel the hit;
  // hold navigation until Google confirms, or 800 ms at most. Clicks that open
  // a new tab (Ctrl/Cmd/Shift/middle click) are recorded without being held.
  document.querySelectorAll('[data-conversion]').forEach(function (el) {
    el.addEventListener('click', function (event) {
      var label = ADS_CONVERSIONS[el.getAttribute('data-conversion')];
      if (!GOOGLE_TAG_ID || !label || typeof window.gtag !== 'function') return;
      var sendTo = GOOGLE_TAG_ID + '/' + label;
      var leavesPage = el.hasAttribute('data-booking') && !el.target &&
        !(event.ctrlKey || event.metaKey || event.shiftKey || event.button !== 0);
      // A tag error must never stop the visitor from booking or calling.
      if (!leavesPage) {
        try {
          window.gtag('event', 'conversion', { send_to: sendTo, transport_type: 'beacon' });
        } catch (e) { /* ignore */ }
        return;
      }
      event.preventDefault();
      var href = el.href;
      var done = false;
      var go = function () { if (!done) { done = true; window.location.href = href; } };
      setTimeout(go, 800);
      try {
        window.gtag('event', 'conversion', { send_to: sendTo, transport_type: 'beacon', event_callback: go });
      } catch (e) { go(); }
    });
  });
})();
