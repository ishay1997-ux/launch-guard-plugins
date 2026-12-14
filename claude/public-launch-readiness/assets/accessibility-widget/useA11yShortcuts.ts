'use client';

import { useState, useEffect, useCallback } from 'react';
import type { A11yState } from './types';

interface UseA11yShortcutsParams {
  /** Current layer flags — Escape dismisses only the topmost open layer. */
  isLanguageOpen?: boolean;
  showReaderModal?: boolean;
  isHideModalOpen?: boolean;
  isSpeechSettingsOpen?: boolean;
  isSpeechBarOpen?: boolean;
  isOpen?: boolean;
  virtualKeyboard?: boolean;
  setIsSpeechSettingsOpen?: React.Dispatch<React.SetStateAction<boolean>>;
  closeSpeech?: () => void;
  setState: React.Dispatch<React.SetStateAction<A11yState>>;
  setIsOpen: React.Dispatch<React.SetStateAction<boolean>>;
  setIsLanguageOpen: React.Dispatch<React.SetStateAction<boolean>>;
  setShowReaderModal: React.Dispatch<React.SetStateAction<boolean>>;
  setIsHideModalOpen: React.Dispatch<React.SetStateAction<boolean>>;
}

export function useA11yShortcuts({
  isLanguageOpen = false,
  showReaderModal = false,
  isHideModalOpen = false,
  isSpeechSettingsOpen = false,
  isSpeechBarOpen = false,
  isOpen = false,
  virtualKeyboard = false,
  setIsSpeechSettingsOpen,
  closeSpeech,
  setState,
  setIsOpen,
  setIsLanguageOpen,
  setShowReaderModal,
  setIsHideModalOpen,
}: UseA11yShortcutsParams) {
  const [activeInput, setActiveInput] = useState<HTMLInputElement | HTMLTextAreaElement | null>(
    null
  );

  // Listen to focus events to support virtual keyboard typing into any active input
  useEffect(() => {
    const handleFocus = (e: FocusEvent) => {
      const target = e.target as HTMLElement;
      if (
        target &&
        isEditableInput(target) &&
        !target.closest('.a11y-ignore')
      ) {
        setActiveInput(target as HTMLInputElement | HTMLTextAreaElement);
      } else if (target && !target.closest('.a11y-ignore')) {
        setActiveInput(null);
      }
    };

    window.addEventListener('focusin', handleFocus);
    return () => window.removeEventListener('focusin', handleFocus);
  }, []);

  // Global Keyboard Shortcuts: Alt+A, Ctrl+F10 (opens drawer), Ctrl+F11 (toggle blind / keyboard nav mode), Escape (closes)
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      // Do not steal the toggle shortcuts while the user types in the host page (or when the host
      // already handled the key). Escape is never suppressed — it must work from any element.
      const target = e.target as HTMLElement | null;
      const tag = target?.tagName;
      const inputType = tag === 'INPUT' ? (target as HTMLInputElement).type : '';
      const isTextEntry =
        !!target &&
        (tag === 'TEXTAREA' ||
          target.isContentEditable ||
          (tag === 'INPUT' && !['radio', 'checkbox', 'range', 'button', 'submit', 'reset', 'file', 'color'].includes(inputType)));
      const insideWidget = !!target?.closest?.('.a11y-ignore');
      const toggleAllowed = !e.defaultPrevented && (!isTextEntry || insideWidget);
      // Open / Close Drawer
      if (
        toggleAllowed &&
        ((e.altKey && (e.code === 'KeyA' || e.key === 'a' || e.key === 'A' || e.key === 'ש')) || // e.code: macOS Option+A yields 'å'
          (e.ctrlKey && e.key === 'F10'))
      ) {
        e.preventDefault();
        setIsOpen((prev) => !prev);
      }
      // Blind / Screen-Reader / Keyboard Mode Toggle
      if (toggleAllowed && e.ctrlKey && e.key === 'F11') {
        e.preventDefault();
        setState((prev) => ({
          ...prev,
          keyboardNav: !prev.keyboardNav,
        }));
      }
      // Close
      // Escape closes the TOPMOST layer only (never during IME composition)
      if (e.key === 'Escape' && !e.isComposing) {
        if (isSpeechSettingsOpen) { setIsSpeechSettingsOpen?.(false); return; }
        if (isHideModalOpen) { setIsHideModalOpen(false); return; }
        if (showReaderModal) { setShowReaderModal(false); return; }
        if (isLanguageOpen) { setIsLanguageOpen(false); return; }
        if (isOpen) { setIsOpen(false); return; }
        if (virtualKeyboard) { setState((prev) => ({ ...prev, virtualKeyboard: false })); return; }
        if (isSpeechBarOpen) { closeSpeech?.(); return; }
      }
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [setState, setIsOpen, setIsLanguageOpen, setShowReaderModal, setIsHideModalOpen, isLanguageOpen, showReaderModal, isHideModalOpen, isSpeechSettingsOpen, setIsSpeechSettingsOpen, isOpen, virtualKeyboard, isSpeechBarOpen, closeSpeech]);

  // Virtual Keyboard Actions
  const handleVirtualKeyPress = useCallback(
    (char: string) => {
      if (!activeInput || !isEditableInput(activeInput) || !document.contains(activeInput)) return;
      const start = activeInput.selectionStart ?? activeInput.value.length;
      const end = activeInput.selectionEnd ?? activeInput.value.length;
      const val = activeInput.value;
      const newVal = val.slice(0, start) + char + val.slice(end);
      if (activeInput.maxLength >= 0 && newVal.length > activeInput.maxLength) return;
      writeInput(activeInput, newVal, start + char.length, 'insertText', char);
    },
    [activeInput]
  );

  const handleVirtualBackspace = useCallback(() => {
    if (!activeInput || !isEditableInput(activeInput) || !document.contains(activeInput)) return;
    const start = activeInput.selectionStart ?? activeInput.value.length;
    const end = activeInput.selectionEnd ?? activeInput.value.length;
    const val = activeInput.value;
    if (start === end && start > 0) {
      const previous = previousCharacterBoundary(val, start);
      writeInput(activeInput, val.slice(0, previous) + val.slice(end), previous, 'deleteContentBackward', null);
    } else if (start !== end) {
      writeInput(activeInput, val.slice(0, start) + val.slice(end), start, 'deleteContentBackward', null);
    }
    activeInput.focus();
  }, [activeInput]);

  return {
    activeInput,
    handleVirtualKeyPress,
    handleVirtualBackspace,
  };
}

function isEditableInput(element: HTMLElement): element is HTMLInputElement | HTMLTextAreaElement {
  if (element instanceof HTMLTextAreaElement) return !element.disabled && !element.readOnly;
  return element instanceof HTMLInputElement && !element.disabled && !element.readOnly &&
    ['text', 'search', 'tel', 'url', 'email', 'password'].includes(element.type);
}

function writeInput(input: HTMLInputElement | HTMLTextAreaElement, value: string, caret: number, inputType: string, data: string | null) {
  const before = new InputEvent('beforeinput', { bubbles: true, cancelable: true, inputType, data });
  if (!input.dispatchEvent(before)) return;
  // React tracks an instance setter. Use the native setter so its input event observes a change.
  const prototype = input instanceof HTMLTextAreaElement ? HTMLTextAreaElement.prototype : HTMLInputElement.prototype;
  Object.getOwnPropertyDescriptor(prototype, 'value')?.set?.call(input, value);
  input.dispatchEvent(new InputEvent('input', { bubbles: true, inputType, data }));
  input.focus({ preventScroll: true });
  // Email controls do not expose selection APIs: append/delete at end is the explicit fallback.
  if (input instanceof HTMLTextAreaElement || ['text', 'search', 'tel', 'url', 'password'].includes(input.type)) input.setSelectionRange(caret, caret);
}

function previousCharacterBoundary(value: string, caret: number): number {
  if (typeof Intl.Segmenter === 'function') {
    const segments = Array.from(new Intl.Segmenter(undefined, { granularity: 'grapheme' }).segment(value.slice(0, caret)));
    return segments.at(-1)?.index ?? 0;
  }
  const last = Array.from(value.slice(0, caret)).at(-1);
  return Math.max(0, caret - (last?.length ?? 1));
}
