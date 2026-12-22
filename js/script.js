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

  // 2. Google Ads conversion hook, dormant until configured.
  // To activate: fill in the conversion targets (for example 'AW-123456789/AbC-dEfGhIj')
  // AND load the Google tag. The Google tag also requires the Content-Security-Policy
  // in _headers to allow www.googletagmanager.com; until both are done this does nothing.
  var ADS_CONVERSIONS = {
    book: '',
    call: ''
  };
  document.querySelectorAll('[data-conversion]').forEach(function (el) {
    el.addEventListener('click', function () {
      var target = ADS_CONVERSIONS[el.getAttribute('data-conversion')];
      if (target && typeof window.gtag === 'function') {
        window.gtag('event', 'conversion', { send_to: target });
      }
    });
  });
})();
