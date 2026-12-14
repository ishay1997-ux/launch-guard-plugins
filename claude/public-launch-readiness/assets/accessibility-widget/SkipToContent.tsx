'use client';

import React from 'react';
import { A11Y_I18N } from './i18n';
import type { A11yState } from './types';
import './accessibility.widget.css'; // generated: npm run build:a11y-css
import './accessibility.base.css';

export default function SkipToContent({ language = 'he', targetId = 'main-content' }: { language?: A11yState['language']; targetId?: string } = {}) {
  const t = A11Y_I18N[language];
  const skip = (event: React.MouseEvent<HTMLAnchorElement>) => {
    const target = document.getElementById(targetId);
    if (!target) return;
    event.preventDefault();
    if (!target.hasAttribute('tabindex')) {
      target.setAttribute('tabindex', '-1');
      target.addEventListener('blur', () => target.removeAttribute('tabindex'), { once: true });
    }
    target.focus(); target.scrollIntoView({ behavior: 'auto', block: 'start' });
  };
  return (
    <div className="a11y-screen-reader-anchors acc:sr-only acc:focus-within:not-sr-only">
      {/* 1. Blind / Screen-Reader Mode Trigger */}
      <p className="acc:sr-only">{t.shortcutHelp}</p>

      {/* 2. Skip directly to central content */}
      <a
        href={`#${targetId}`}
        onClick={skip}
        className="acc:sr-only acc:focus:not-sr-only acc:focus:fixed acc:focus:top-16 acc:focus:right-2 acc:focus:z-[999999] acc:focus:px-5 acc:focus:py-3 acc:focus:bg-[#C9A84C] acc:focus:text-[#1C1C1C] acc:focus:font-black acc:focus:rounded-xl acc:focus:shadow-2xl acc:focus:outline-none acc:focus:ring-4 acc:focus:ring-black acc:text-sm acc:transition-all"
      >
        {t.skipContent}
      </a>

      {/* 3. Screen Reader Fast Links */}
      <button
        type="button"
        onClick={() => {
          const btn = document.getElementById('a11y-trigger-btn');
          if (btn) btn.click();
        }}
        className="acc:sr-only acc:focus:not-sr-only acc:focus:fixed acc:focus:top-30 acc:focus:right-2 acc:focus:z-[999999] acc:focus:px-5 acc:focus:py-3 acc:focus:bg-slate-900 acc:focus:text-yellow-300 acc:focus:font-black acc:focus:rounded-xl acc:focus:shadow-2xl acc:focus:outline-none acc:focus:ring-4 acc:focus:ring-blue-400 acc:text-sm acc:transition-all acc:cursor-pointer"
      >
        {t.openMenu}
      </button>
    </div>
  );
}
