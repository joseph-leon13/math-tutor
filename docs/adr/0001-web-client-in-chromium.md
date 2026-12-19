# ADR 0001 — The client is a web app run in Chromium, not Tauri/Electron

**Status:** accepted 2026-12-18

## Context

The handoff assumed a Windows 2-in-1 and suggested Tauri or Electron. The actual device is a
ThinkPad T14s 2-in-1 on Arch Linux / GNOME Wayland with a Wacom HID pen. The notebook depends on
Pointer Events with `pointerType === "pen"`, `pressure`, and `getCoalescedEvents()` for smooth ink
and palm rejection. Tauri on Linux renders through WebKitGTK, whose pen support is the weakest of
the engines; Chromium's is the strongest and is already installed.

## Decision

Vite + React + TypeScript SPA. In dev it runs on Vite (`:5173`, proxying `/api`); in use the FastAPI
backend serves the built `frontend/dist`. Launched as `chromium --app=…` or installed as a PWA.

## Consequences

- No native packaging step; the same client works from any device on the tailnet.
- Native-only needs (tray, global hotkeys, filesystem) would require wrapping in Electron later.
  The React app is written so that wrap needs no rewrite (no Node APIs, storage via IndexedDB).
