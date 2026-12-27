/* PostHog (EU): page views, PDF downloads and enquiry clicks. No cookies and nothing stored in the browser. */
(function () {
  if (/^(localhost|127\.|\[::1\])/.test(location.hostname)) return;
  var s = document.createElement('script'); s.async = true; s.src = 'https://eu-assets.i.posthog.com/static/array.js';
  s.onload = function () {
    window.posthog.init('phc_BfMdg5H7TR9jiA8PzpWM5KT33r2spLCoNXw4uqGVT3FX', {
      api_host: 'https://eu.i.posthog.com', persistence: 'memory', person_profiles: 'identified_only',
      autocapture: false, capture_pageview: false, capture_pageleave: true, disable_session_recording: true, disable_surveys: true,
      loaded: function (ph) { ph.register({ site: 'kvitvarde-maritime' }); ph.capture('$pageview'); }
    });
  };
  document.head.appendChild(s);
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href]'); if (!a || !window.posthog || !window.posthog.capture) return;
    if (/\.pdf$/.test(a.pathname)) window.posthog.capture('pdf_downloaded', { file: a.pathname.split('/').pop() });
    else if (/\/issues\/new/.test(a.href)) window.posthog.capture('enquiry_clicked', { product: new URL(a.href).searchParams.get('title') || 'general' });
  });
})();
