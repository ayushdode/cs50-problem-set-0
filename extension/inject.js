// Runs in the PAGE context. Only observes responses the page already requested; makes no requests of its own.
(() => {
  const MAX = 3_000_000; // skip huge bodies
  const send = (method, url, status, text) => {
    if (!text || text.length > MAX) return;
    let body;
    try { body = JSON.parse(text); } catch { return; } // JSON only
    window.postMessage({ __foodcap: 1, method, url, status, body }, "*");
  };

  const origFetch = window.fetch;
  window.fetch = function (input, init) {
    const p = origFetch.apply(this, arguments);
    p.then((res) => {
      const ct = res.headers.get("content-type") || "";
      if (!ct.includes("json")) return;
      const url = res.url || (typeof input === "string" ? input : input.url);
      const method = (init && init.method) || (input && input.method) || "GET";
      res.clone().text().then((t) => send(method, url, res.status, t)).catch(() => {});
    }).catch(() => {});
    return p; // original promise, untouched
  };

  const open = XMLHttpRequest.prototype.open;
  XMLHttpRequest.prototype.open = function (method, url) {
    this.addEventListener("load", () => {
      try {
        const ct = this.getResponseHeader("content-type") || "";
        if (!ct.includes("json")) return;
        const text = this.responseType === "" || this.responseType === "text"
          ? this.responseText
          : this.responseType === "json" ? JSON.stringify(this.response) : null;
        send(method, this.responseURL || url, this.status, text);
      } catch {}
    });
    return open.apply(this, arguments);
  };
})();
