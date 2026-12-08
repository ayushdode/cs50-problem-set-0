const BACKEND = "http://localhost:8000";
// URL substrings that count as menu / restaurant-list / cart-bill endpoints.
// EMPTY ON PURPOSE until we've seen real samples via debug mode (phase 2 -> 3).
const PATTERNS = { swiggy: [], zomato: [] };
const DEBUG_MAX_ENTRIES = 150, DEBUG_BODY_CHARS = 20000;

const sourceOf = (url) => {
  const h = new URL(url).hostname;
  return h.endsWith("swiggy.com") ? "swiggy" : h.endsWith("zomato.com") ? "zomato" : null;
};

async function bump(key) {
  const s = await chrome.storage.session.get({ [key]: 0 });
  await chrome.storage.session.set({ [key]: s[key] + 1 });
}

async function onCapture(m, tabUrl) {
  await bump("seen"); // diagnostic: reached the service worker, before any filtering
  try { m.url = new URL(m.url, tabUrl).href; } catch { return; } // relative URLs
  const { enabled = true, debug = false } = await chrome.storage.local.get(["enabled", "debug"]);
  if (!enabled) return;
  const source = sourceOf(m.url);
  if (!source) return;

  if (debug) { // log everything JSON, send nothing to the backend
    const { debugLog = [] } = await chrome.storage.local.get("debugLog");
    const text = JSON.stringify(m.body);
    debugLog.push({
      t: new Date().toISOString(), source, method: m.method, status: m.status, url: m.url,
      size: text.length, body: text.slice(0, DEBUG_BODY_CHARS),
    });
    await chrome.storage.local.set({ debugLog: debugLog.slice(-DEBUG_MAX_ENTRIES) });
    console.log("[debug capture]", m.method, m.url, text.length);
    return;
  }

  if (!PATTERNS[source].some((p) => m.url.includes(p))) return;
  try {
    const r = await fetch(`${BACKEND}/ingest`, {
      method: "POST", headers: { "content-type": "application/json" },
      body: JSON.stringify({ source, url: m.url, body: m.body }),
    });
    if (!r.ok) throw new Error(r.status);
    await bump("captured");
  } catch (err) {
    console.warn("ingest failed", err);
    await bump("failed");
  }
}

chrome.runtime.onMessage.addListener((m, sender) => { if (m.type === "capture") onCapture(m, sender.tab?.url); });
