# Accessibility preferences widget — source

Copy this complete directory into a React host; use the package-level INSTALLATION.md for dependencies, integration, CSS order and acceptance checks. The fixture was tested with React 19.2.8; other versions and actual Next.js builds require host verification.

Runtime dependencies: React, framer-motion and lucide-react. Host Tailwind is unnecessary. Keep all three imported stylesheets and their order. Generated utilities use the acc: prefix. Rebuild with npm run build:a11y-css after class changes, then run the freshness tests.

Supported UI languages: he/en/ar/ru, with RTL for Hebrew/Arabic. Exposed props: siteName, statementUrl, defaultDockSide, storageKey and defaultLanguage. SkipToContent accepts language and targetId; provide a real main-content focus destination. Set a site-specific storageKey and mount only one widget.

Capabilities include contrast preferences, typography/rem scaling to 150%, image outlines, link/heading emphasis, CSS motion reduction, cursors, reader view, virtual keyboard and browser speech. The panel does not automatically follow the system light/dark theme. Fixed-pixel content is not enlarged by rem scaling. Motion controls do not guarantee stopping arbitrary JavaScript, video or canvas.

This supplements host accessibility. It is not a screen reader, certification or universal arbitrary-site adapter. Physical-mobile speech, assistive technology and all host color combinations need receiver testing. See package-level VALIDATION.md for evidence and boundaries.
