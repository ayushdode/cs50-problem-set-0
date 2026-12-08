// Isolated world: relays page messages to the service worker.
window.addEventListener("message", (e) => {
  if (e.source !== window || !e.data || e.data.__foodcap !== 1) return;
  const { method, url, status, body } = e.data;
  try {
    chrome.runtime.sendMessage({ type: "capture", method, url, status, body });
  } catch {} // extension reloaded; page needs a refresh
});
