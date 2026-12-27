#!/usr/bin/env python3
"""Run python3 build-shell.py when changing header.html or footer.html for file:// preview."""
from pathlib import Path
import json
root = Path(__file__).resolve().parent
fragments = {key: (root / (key + ".html")).read_text() for key in ("header", "footer")}
logic = r"""(() => {
  const script = document.currentScript;
  const key = script.dataset.region;
  const fallback = SHELL[key];
  if (!fallback) return;
  // Parser-time rendering gives file:// previews a complete shell without CORS.
  const shellSelector = key === "header" ? ".site-header" : "#footer";
  if (!document.querySelector(shellSelector)) document.write(fallback);
  const applyCurrent = () => {
    const file = location.pathname.split("/").pop() || "index.html";
    document.querySelectorAll(".nav-menu a").forEach(a => {
      const href = a.getAttribute("href");
      if (href === file || (file.startsWith("news-") && href === "news.html") || (file === "index.html" && href === "index.html#homeBanner")) a.setAttribute("aria-current", "page");
      else a.removeAttribute("aria-current");
    });
  };
  const bindDemo = () => {
    const menu = document.querySelector("[data-demo]");
    if (!menu || menu.dataset.demoBound === "true") return;
    menu.dataset.demoBound = "true";
    const summary = menu.querySelector("summary");
    for (const field of ["account", "password"]) {
      const value = menu.dataset[field === "account" ? "demoAccount" : "demoPassword"];
      const target = menu.querySelector('[data-demo-field="' + field + '"]');
      if (target && value && value.trim()) {
        target.textContent = value;
        target.dataset.configured = "true";
      }
    }
    menu.addEventListener("toggle", () => {
      if (menu.open) { const product = document.querySelector("[data-product-menu]"); if (product) product.open = false; }
    });
    menu.addEventListener("pointerenter", event => {
      if (event.pointerType === "mouse") menu.open = true;
    });
    menu.addEventListener("pointerleave", event => {
      if (event.pointerType === "mouse" && !menu.contains(document.activeElement)) menu.open = false;
    });
    menu.addEventListener("focusin", event => {
      if (event.target === summary && summary.matches(":focus-visible")) menu.open = true;
    });
    menu.addEventListener("focusout", event => {
      if (!event.relatedTarget || !menu.contains(event.relatedTarget)) menu.open = false;
    });
    menu.addEventListener("keydown", event => {
      if (event.key === "Escape" && menu.open) {
        event.preventDefault(); summary.focus(); menu.open = false;
      }
    });
    document.addEventListener("pointerdown", event => {
      if (menu.isConnected && !menu.contains(event.target)) menu.open = false;
    });
  };
  const bindProduct = () => {
    const menu = document.querySelector("[data-product-menu]");
    if (!menu || menu.dataset.productBound === "true") return;
    menu.dataset.productBound = "true";
    const summary = menu.querySelector("summary");
    const file = location.pathname.split("/").pop() || "index.html";
    if (file === "features.html") summary.dataset.current = "true";
    menu.addEventListener("pointerenter", event => {
      if (event.pointerType === "mouse") menu.open = true;
    });
    menu.addEventListener("pointerleave", event => {
      if (event.pointerType === "mouse" && !menu.contains(document.activeElement)) menu.open = false;
    });
    menu.addEventListener("focusin", event => {
      if (event.target === summary && summary.matches(":focus-visible")) menu.open = true;
    });
    menu.addEventListener("focusout", event => {
      if (!event.relatedTarget || !menu.contains(event.relatedTarget)) menu.open = false;
    });
    menu.addEventListener("keydown", event => {
      if (event.key === "Escape" && menu.open) {
        event.preventDefault(); summary.focus(); menu.open = false;
      }
    });
    menu.addEventListener("toggle", () => {
      if (menu.open) { const demo = document.querySelector("[data-demo]"); if (demo) demo.open = false; }
    });
    document.addEventListener("pointerdown", event => {
      if (menu.isConnected && !menu.contains(event.target)) menu.open = false;
    });
  };
  document.addEventListener("DOMContentLoaded", () => { applyCurrent(); bindDemo(); bindProduct(); }, { once: true });
  // On an HTTP server, use the actual HTML fragments directly; fallback stays if unavailable.
  if (/^https?:$/.test(location.protocol)) {
    fetch(key + ".html").then(res => { if (!res.ok) throw new Error("fragment unavailable"); return res.text(); })
      .then(markup => {
        if (markup.trim() === fallback.trim()) return;
        const target = document.querySelector(key === "header" ? ".site-header" : "#footer");
        if (target) { target.outerHTML = markup; applyCurrent(); bindDemo(); bindProduct(); }
      }).catch(() => {});
  }
})();"""
(root / "site-shell.js").write_text("// Generated from header.html and footer.html; run python3 build-shell.py.\n(() => {\nconst SHELL = " + json.dumps(fragments, ensure_ascii=False) + ";\n" + logic + "\n})();\n")

# Synchronize generated static markup for crawlers and file:// previews.
import re
for page in root.glob("*.html"):
    source = page.read_text()
    if "<!-- SHARED:header:START -->" not in source:
        continue
    for key, fragment in fragments.items():
        pattern = r"<!-- SHARED:" + key + r":START -->.*?<!-- SHARED:" + key + r":END -->"
        markup = "<!-- SHARED:" + key + ":START -->\n" + fragment.rstrip() + "\n<!-- SHARED:" + key + ":END -->"
        source, count = re.subn(pattern, lambda _: markup, source, flags=re.S)
        if count != 1:
            raise RuntimeError("Invalid shared markers: " + page.name)
    page.write_text(source)
