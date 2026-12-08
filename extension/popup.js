const $ = (id) => document.getElementById(id);
async function refresh() {
  const l = await chrome.storage.local.get({ enabled: true, debug: false, debugLog: [] });
  const s = await chrome.storage.session.get({ captured: 0, failed: 0, seen: 0 });
  $("enabled").checked = l.enabled; $("debug").checked = l.debug;
  $("captured").textContent = s.captured; $("failed").textContent = s.failed; $("seen").textContent = s.seen;
  $("dlog").textContent = l.debugLog.length;
}
for (const k of ["enabled", "debug"]) $(k).onchange = (e) => chrome.storage.local.set({ [k]: e.target.checked });
$("clr").onclick = async () => { await chrome.storage.local.set({ debugLog: [] }); refresh(); };
$("dl").onclick = async () => {
  const { debugLog = [] } = await chrome.storage.local.get("debugLog");
  const url = URL.createObjectURL(new Blob([JSON.stringify(debugLog, null, 1)], { type: "application/json" }));
  Object.assign(document.createElement("a"), { href: url, download: "debug-log.json" }).click();
};
fetch("http://localhost:8000/health").then((r) => r.ok).catch(() => false).then((ok) => {
  $("backend").textContent = ok ? "connected" : "not reachable"; $("backend").className = ok ? "ok" : "bad";
});
refresh(); setInterval(refresh, 1000);
