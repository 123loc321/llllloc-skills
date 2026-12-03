// llllloc review boxes: green = approve (the task box), red = reject (attribute custom-q-reject), on every queue line.
// Installed as a SiYuan JS snippet by queue.py. Drawn with CSS only, so nothing is added inside the note itself.
(() => {
  if (window.__qReviewBoxes) return;
  window.__qReviewBoxes = true;
  const CHECK = "M232.49 80.49l-128 128a12 12 0 0 1-17 0l-56-56a12 12 0 1 1 17-17L96 183 215.51 63.51a12 12 0 0 1 17 17Z";
  const CROSS = "M208.49 191.51a12 12 0 0 1-17 17L128 145l-63.51 63.49a12 12 0 0 1-17-17L111 128 47.51 64.49a12 12 0 0 1 17-17L128 111l63.51-63.52a12 12 0 0 1 17 17L145 128Z";
  const icon = (d) => `url("data:image/svg+xml,${encodeURIComponent(`<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 256 256'><path fill='white' d='${d}'/></svg>`)}") center/13px no-repeat`;
  const li = '.protyle-wysiwyg .li[data-subtype="t"][custom-q-id]', box = li + ">.protyle-action--task";
  const css = document.createElement("style");
  css.textContent = `
    ${li}>[data-node-id]{margin-left:60px}
    ${box}{width:60px;--q-yes:#1a7f37;--q-no:#cf222e}
    ${box}>svg{display:none}
    ${box}::before,${box}::after{content:"";position:absolute;top:8px!important;width:18px!important;height:18px!important;margin:0!important;box-sizing:border-box;border-radius:5px!important;border:2px solid!important;background:none!important;transform:none!important;mask:none!important;opacity:1!important;cursor:pointer}
    ${box}::before{left:6px!important;border-color:var(--q-yes)!important}
    ${box}::after{left:32px!important;border-color:var(--q-no)!important}
    ${li}[data-task=" "]>.protyle-action--task:not([data-q-side="no"]):hover::before{background-color:color-mix(in srgb,var(--q-yes) 18%,transparent)!important}
    ${li}:not([custom-q-reject="1"])>.protyle-action--task[data-q-side="no"]:hover::after{background-color:color-mix(in srgb,var(--q-no) 18%,transparent)!important}
    ${li}:not([data-task=" "])>.protyle-action--task::before{background:${icon(CHECK)} var(--q-yes)!important}
    ${li}[custom-q-reject="1"]>.protyle-action--task::after{background:${icon(CROSS)} var(--q-no)!important}
    ${li}:not([data-task=" "])>.p{text-decoration:none!important;color:inherit!important}
    ${li}[custom-q-reject="1"]>.p{text-decoration:line-through!important;opacity:.62}
    html[data-theme-mode="dark"] ${box}{--q-yes:#3fb950;--q-no:#f85149}`;
  document.head.append(css);
  const task = (e) => e.target.closest?.(box);
  const isNo = (e, b) => e.clientX - b.getBoundingClientRect().left >= 28;
  document.addEventListener("mousemove", (e) => { const b = task(e); if (b) { b.dataset.qSide = isNo(e, b) ? "no" : "yes"; b.title = isNo(e, b) ? "Reject" : "Approve"; } }, true);
  // The view changes at once. The app's own tick saves the whole line with its old attributes, so when both change the red box is saved after it.
  const setNo = (item, v, wait = 0) => {
    v ? item.setAttribute("custom-q-reject", v) : item.removeAttribute("custom-q-reject");
    setTimeout(() => fetch("/api/attr/setBlockAttrs", { method: "POST", body: JSON.stringify({ id: item.dataset.nodeId, attrs: { "custom-q-reject": v } }) })
      .then((r) => r.json()).then((r) => { if (r.code) throw new Error(r.msg); })
      .catch((err) => alert("The red box was not saved: " + err.message)), wait);
  };
  let passing = false;
  document.addEventListener("click", (e) => {
    const b = task(e);
    if (!b || passing) return;
    const item = b.parentElement, rejected = item.getAttribute("custom-q-reject") === "1", ticked = item.dataset.task !== " ";
    if (!isNo(e, b)) { if (rejected) setNo(item, "", 1200); return; } // green: the app's own tick runs
    e.preventDefault(); e.stopImmediatePropagation();
    if (!rejected && ticked) { passing = true; b.click(); passing = false; } // only one box at a time
    setNo(item, rejected ? "" : "1", ticked ? 1200 : 0);
  }, true);
  for (const t of ["mousedown", "mouseup"]) document.addEventListener(t, (e) => { const b = task(e); if (b && isNo(e, b)) e.stopImmediatePropagation(); }, true);
})();
