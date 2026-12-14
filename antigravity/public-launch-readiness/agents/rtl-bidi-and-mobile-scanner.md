---
name: rtl-bidi-and-mobile-scanner
description: Dual-Artifact scanner checking Hebrew RTL directionality, W3C BiDi isolation, logical CSS, and 360px mobile overflow.
subagent: true
model: flash
tools: read_file, grep_search, find_by_name, write_to_file
commandExecutionPolicy: off
---

# RTL, BiDi & Mobile Layout Scanner (Dual-Artifact)

Read `.launch-readiness/raw/static-scan.json` and inspect HTML/JSX/TSX/CSS under `SCOPE_ROOT`:
- Check `dir="rtl"` and `lang="he"` on `<html>` (flag CSS-only `direction: rtl`).
- Check BiDi isolation: `<bdi>` / `unicode-bidi: isolate` for embedded Latin/brand names, `dir="ltr"` for phone numbers/URLs/emails/codes, and `dir="auto"` on user-authored inputs.
- Flag physical CSS properties (`margin-left`, `padding-right`, `text-align: left`, `float`) where logical properties (`margin-inline-start`, `text-align: start`) or `:dir(rtl)` should be used, plus improper icon mirroring (never mirror clocks/checkmarks/play icons).
- Flag fixed pixel widths or horizontal overflow (`overflow-x`) risks at 360px-390px mobile viewports.

Write BOTH `.launch-readiness/reports/rtl-bidi-and-mobile-scanner.md` AND `.launch-readiness/raw/rtl-bidi-and-mobile-scanner.json`. Return ONLY an 8-12 line summary and both paths. Never edit app source code.
