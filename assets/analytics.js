/* PostHog (EU): page views, PDF downloads, store and enquiry clicks. Cookieless: nothing is stored in the browser,
   PostHog counts visitors with a hash it makes on the server (needs "Cookieless tracking" on in the project). */
(function () {
  if (/^(localhost|127\.|\[::1\])/.test(location.hostname)) return;
  var s = document.createElement('script'); s.async = true; s.src = 'https://eu-assets.i.posthog.com/static/array.js';
  s.onload = function () {
    window.posthog.init('phc_BfMdg5H7TR9jiA8PzpWM5KT33r2spLCoNXw4uqGVT3FX', {
      api_host: 'https://eu.i.posthog.com', cookieless_mode: 'always', person_profiles: 'identified_only',
      autocapture: false, capture_pageview: false, capture_pageleave: true, disable_session_recording: true, disable_surveys: true,
      // /about/ and /about/index.html are one page
      before_send: function (ev) {
        ['$current_url', '$pathname'].forEach(function (k) { if (ev && ev.properties[k]) ev.properties[k] = ev.properties[k].replace(/\/index\.html(?=$|[?#])/, '/'); });
        return ev;
      },
      loaded: function (ph) { ph.register({ site: 'kvitvarde-maritime' }); ph.capture('$pageview'); }
    });
  };
  document.head.appendChild(s);
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href]'); if (!a || !window.posthog || !window.posthog.capture) return;
    if (/\.pdf$/.test(a.pathname)) window.posthog.capture('pdf_downloaded', { file: a.pathname.split('/').pop() });
    else if (a.hostname === 'www.cgtrader.com') window.posthog.capture('store_clicked', { from: location.pathname });
    else if (/\/issues\/new/.test(a.href)) window.posthog.capture('enquiry_clicked', { product: new URL(a.href).searchParams.get('title') || 'general' });
  });
})();
