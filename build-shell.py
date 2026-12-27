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
    // Published pages link to the clean site root; direct file previews use the HTML file.
    document.querySelectorAll("[data-home-link]").forEach(a => {
      a.setAttribute("href", location.protocol === "file:" ? "index.html" : "./");
    });
    const file = location.pathname.split("/").pop() || "index.html";
    document.querySelectorAll(".nav-menu > .nav-item > a, .product-menu-link").forEach(a => {
      const href = a.getAttribute("href");
      if (href === file || (file.startsWith("news-") && href === "news.html") || (file === "index.html" && href === "./")) a.setAttribute("aria-current", "page");
      else a.removeAttribute("aria-current");
    });
  };
  const isMobileNav = () => typeof matchMedia === "function" && matchMedia("(max-width: 900px)").matches;
  const setProductOpen = (menu, open) => {
    if (!menu) return;
    const toggle = menu.querySelector(".product-menu-toggle");
    const panel = menu.querySelector(".product-panel-wrap");
    if (!toggle || !panel) return;
    menu.dataset.open = String(open);
    toggle.setAttribute("aria-expanded", String(open));
    toggle.setAttribute("aria-label", open ? "收起产品功能菜单" : "展开产品功能菜单");
    panel.hidden = !open;
    if (open) {
      const demo = document.querySelector("[data-demo]");
      if (demo) demo.open = false;
    }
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
      if (menu.open) { const product = document.querySelector("[data-product-menu]"); setProductOpen(product, false); }
    });
    menu.addEventListener("pointerenter", event => {
      if (!isMobileNav() && event.pointerType === "mouse") menu.open = true;
    });
    menu.addEventListener("pointerleave", event => {
      if (!isMobileNav() && event.pointerType === "mouse" && !menu.contains(document.activeElement)) menu.open = false;
    });
    menu.addEventListener("focusin", event => {
      if (!isMobileNav() && event.target === summary && summary.matches(":focus-visible")) menu.open = true;
    });
    menu.addEventListener("focusout", event => {
      if (!isMobileNav() && (!event.relatedTarget || !menu.contains(event.relatedTarget))) menu.open = false;
    });
    menu.addEventListener("keydown", event => {
      if (event.key === "Escape" && menu.open) {
        event.preventDefault(); summary.focus(); menu.open = false;
      }
    });
    document.addEventListener("pointerdown", event => {
      if (!isMobileNav() && menu.isConnected && !menu.contains(event.target)) menu.open = false;
    });
  };
  const bindProduct = () => {
    const menu = document.querySelector("[data-product-menu]");
    if (!menu || menu.dataset.productBound === "true") return;
    menu.dataset.productBound = "true";
    const link = menu.querySelector(".product-menu-link");
    const toggle = menu.querySelector(".product-menu-toggle");
    if (!link || !toggle) return;
    const isOpen = () => menu.dataset.open === "true";
    const setOpen = open => setProductOpen(menu, open);
    toggle.addEventListener("click", () => setOpen(!isOpen()));
    menu.addEventListener("pointerenter", event => {
      if (!isMobileNav() && event.pointerType === "mouse") setOpen(true);
    });
    menu.addEventListener("pointerleave", event => {
      if (!isMobileNav() && event.pointerType === "mouse" && !menu.contains(document.activeElement)) setOpen(false);
    });
    menu.addEventListener("focusin", event => {
      if (!isMobileNav() && event.target === link && link.matches(":focus-visible")) setOpen(true);
    });
    menu.addEventListener("focusout", event => {
      if (!isMobileNav() && (!event.relatedTarget || !menu.contains(event.relatedTarget))) setOpen(false);
    });
    menu.addEventListener("keydown", event => {
      if (event.key === "Escape" && isOpen()) {
        event.preventDefault(); toggle.focus(); setOpen(false);
      }
    });
    document.addEventListener("pointerdown", event => {
      if (!isMobileNav() && menu.isConnected && !menu.contains(event.target)) setOpen(false);
    });
  };
  let disposeMobile = null;
  const bindMobileNav = () => {
    const header = document.querySelector(".site-header");
    if (!header || header.dataset.mobileNavBound === "true" || typeof matchMedia !== "function") return;
    const trigger = header.querySelector(".mobile-nav-toggle");
    const drawer = header.querySelector(".site-nav-content");
    const closeButton = header.querySelector(".mobile-nav-close");
    const backdrop = header.querySelector(".mobile-nav-backdrop");
    if (!trigger || !drawer || !closeButton || !backdrop) return;
    header.dataset.mobileNavBound = "true";
    header.classList.add("mobile-nav-ready");
    const media = matchMedia("(max-width: 900px)");
    let open = false;
    const setDrawer = (next, restoreFocus = true) => {
      open = Boolean(next && media.matches);
      header.classList.toggle("mobile-nav-open", open);
      document.documentElement.classList.toggle("site-mobile-drawer-open", open);
      trigger.setAttribute("aria-expanded", String(open));
      trigger.setAttribute("aria-label", open ? "关闭网站菜单" : "打开网站菜单");
      if (media.matches) {
        drawer.inert = !open;
        drawer.setAttribute("aria-hidden", String(!open));
      } else {
        drawer.inert = false;
        drawer.removeAttribute("aria-hidden");
      }
      if (open) {
        drawer.setAttribute("role", "dialog");
        drawer.setAttribute("aria-modal", "true");
        drawer.setAttribute("aria-labelledby", "mobileNavTitle");
        closeButton.focus({preventScroll:true});
      } else {
        drawer.removeAttribute("role");
        drawer.removeAttribute("aria-modal");
        drawer.removeAttribute("aria-labelledby");
        setProductOpen(header.querySelector("[data-product-menu]"), false);
        const demo = header.querySelector("[data-demo]");
        if (demo) demo.open = false;
        if (restoreFocus && media.matches) trigger.focus({preventScroll:true});
      }
    };
    trigger.addEventListener("click", () => setDrawer(!open));
    closeButton.addEventListener("click", () => setDrawer(false));
    backdrop.addEventListener("click", () => setDrawer(false));
    drawer.addEventListener("click", event => {
      const link = event.target.closest("a[href]");
      if (open && link) setDrawer(false);
    });
    const onKey = event => {
      if (!open || event.defaultPrevented) return;
      if (event.key === "Escape") { event.preventDefault(); setDrawer(false); return; }
      if (event.key !== "Tab") return;
      const items = [...drawer.querySelectorAll('a[href], button:not([disabled]), summary, [tabindex]:not([tabindex="-1"])')].filter(el => el.getClientRects().length > 0 && el.tabIndex >= 0);
      if (!items.length) { event.preventDefault(); closeButton.focus(); return; }
      const first = items[0], last = items[items.length - 1], active = document.activeElement;
      if (event.shiftKey && (active === first || !drawer.contains(active))) { event.preventDefault(); last.focus(); }
      else if (!event.shiftKey && (active === last || !drawer.contains(active))) { event.preventDefault(); first.focus(); }
    };
    const onFocus = event => { if (open && !drawer.contains(event.target)) closeButton.focus({preventScroll:true}); };
    const onResize = () => setDrawer(false, false);
    const onPageHide = () => setDrawer(false, false);
    document.addEventListener("keydown", onKey);
    document.addEventListener("focusin", onFocus);
    window.addEventListener("pagehide", onPageHide);
    if (media.addEventListener) media.addEventListener("change", onResize);
    else media.addListener(onResize);
    disposeMobile = () => {
      setDrawer(false, false);
      document.removeEventListener("keydown", onKey);
      document.removeEventListener("focusin", onFocus);
      window.removeEventListener("pagehide", onPageHide);
      if (media.removeEventListener) media.removeEventListener("change", onResize);
      else media.removeListener(onResize);
      disposeMobile = null;
    };
    // Preserve desktop states; initialize only mobile accessibility/visibility.
    if (media.matches) setDrawer(false, false);
  };
  if (key === "header") bindMobileNav();
  document.addEventListener("DOMContentLoaded", () => { applyCurrent(); bindDemo(); bindProduct(); if (key === "header") bindMobileNav(); }, { once: true });
  // On an HTTP server, use the actual HTML fragments directly; fallback stays if unavailable.
  if (/^https?:$/.test(location.protocol)) {
    fetch(key + ".html").then(res => { if (!res.ok) throw new Error("fragment unavailable"); return res.text(); })
      .then(markup => {
        if (markup.trim() === fallback.trim()) return;
        const target = document.querySelector(key === "header" ? ".site-header" : "#footer");
        if (target) { if (key === "header" && disposeMobile) disposeMobile(); target.outerHTML = markup; applyCurrent(); bindDemo(); bindProduct(); if (key === "header") bindMobileNav(); }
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
