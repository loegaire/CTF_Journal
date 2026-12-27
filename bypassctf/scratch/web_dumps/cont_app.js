// Continuum edge bundle (build continuum-2026.12-ga)
// --- internal notes (ops) -------------------------------------------------
// Cache warmup pings the renderer worker directly during deploy:
//     GET http://orchestrator:9000/health
// Operator health-probe proxy:  POST /api/probe  {"url": "..."}
//   (runs a server-side GET against a monitored upstream and returns the body)
// Session tokens are HS256; the signing key is resolved by the token's `kid`.
// --------------------------------------------------------------------------
console.log('continuum edge ready');
