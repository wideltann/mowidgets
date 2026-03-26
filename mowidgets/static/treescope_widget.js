function render({ model, el }) {
  const container = document.createElement("div");
  container.className = "treescope-widget";
  el.appendChild(container);

  function update() {
    const html = model.get("html_content");
    if (!html) {
      container.innerHTML = '<span class="ts-empty">No content</span>';
      return;
    }
    container.innerHTML = "";

    const iframe = document.createElement("iframe");
    iframe.style.width = "100%";
    iframe.style.border = "none";
    iframe.style.display = "block";
    iframe.style.minHeight = "40px";

    container.appendChild(iframe);

    const doc = iframe.contentDocument || iframe.contentWindow.document;
    doc.open();
    doc.write(
      '<!DOCTYPE html><html><head>' +
      '<style>' +
      'html, body { margin: 0; padding: 0; background: transparent; overflow: visible; }' +
      'body { font-family: monospace; font-size: 13px; }' +

      '</style>' +
      '<script>' +
      'window.IntersectionObserver = function(cb) {' +
      '  return {' +
      '    observe: function(t) {' +
      '      setTimeout(function() {' +
      '        cb([{ isIntersecting: true, intersectionRatio: 1, target: t }]);' +
      '      }, 0);' +
      '    },' +
      '    unobserve: function() {},' +
      '    disconnect: function() {},' +
      '    takeRecords: function() { return []; }' +
      '  };' +
      '};' +
      'window.requestAnimationFrame = function(fn) { return setTimeout(fn, 0); };' +
      'window.cancelAnimationFrame = function(id) { clearTimeout(id); };' +
      '<\/script>' +
      '</head><body>' + html +
      '<script>' +
      'function resize() {' +
      '  var tc = document.querySelector("treescope-container");' +
      '  if (tc && tc.shadowRoot) {' +
      '    var root = tc.shadowRoot.querySelector(".treescope_root");' +
      '    if (root) {' +
      '      root.style.contain = "none";' +
      '      root.style.contentVisibility = "visible";' +
      '    }' +
      '  }' +
      // Temporarily make iframe very tall so content can expand naturally,
      // then measure the actual content height and set iframe to that.
      '  frameElement.style.height = "10px";' +
      '  var h = document.body.scrollHeight;' +
      '  if (h > 0) {' +
      '    var maxH = 600;' +
      '    if (h > maxH) {' +
      '      frameElement.style.height = maxH + "px";' +
      '      document.documentElement.style.overflow = "auto";' +
      '      document.body.style.overflow = "auto";' +
      '    } else {' +
      '      frameElement.style.height = h + "px";' +
      '      document.documentElement.style.overflow = "hidden";' +
      '      document.body.style.overflow = "hidden";' +
      '    }' +
      '  }' +
      '}' +
      'setInterval(resize, 300);' +
      'setTimeout(resize, 100);' +
      'setTimeout(resize, 500);' +
      'setTimeout(resize, 1500);' +
      'setTimeout(function() {' +
      '  var tc = document.querySelector("treescope-container");' +
      '  if (tc && tc.shadowRoot) {' +
      '    new MutationObserver(function() { setTimeout(resize, 50); })' +
      '      .observe(tc.shadowRoot, { childList: true, subtree: true, attributes: true });' +
      '    var fixStyle = document.createElement("style");' +
      '    fixStyle.textContent = ".arrayviz_container { padding-top: 22px; position: relative; }";' +
      '    tc.shadowRoot.appendChild(fixStyle);' +
      '  }' +
      '}, 500);' +
      '<\/script>' +
      '</body></html>'
    );
    doc.close();
  }

  update();
  model.on("change:html_content", update);
}

export default { render };
