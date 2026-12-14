'use client';

import { useState, useEffect, useCallback, useRef } from 'react';
import { A11yState } from './types';
import { getReadableText } from './readableContent';

interface UseSpeechSynthesisProps {
  language: A11yState['language'];
}

export function useSpeechSynthesis({ language }: UseSpeechSynthesisProps) {
  const [isSpeechBarOpen, setIsSpeechBarOpen] = useState(false);
  const [isSpeechSettingsOpen, setIsSpeechSettingsOpen] = useState(false);
  const [speechSupported, setSpeechSupported] = useState(false);
  const [speechError, setSpeechError] = useState(false);
  const [isSpeaking, setIsSpeaking] = useState(false);
  const [isPaused, setIsPaused] = useState(false);
  const [isMuted, setIsMuted] = useState(false);
  const [continuousReading, setContinuousReading] = useState(false);

  const [speechPitch, setSpeechPitch] = useState<number>(1.0);
  const [speechRate, setSpeechRate] = useState<number>(1.0);
  const [availableVoices, setAvailableVoices] = useState<SpeechSynthesisVoice[]>([]);
  const [selectedVoice, setSelectedVoice] = useState<SpeechSynthesisVoice | null>(null);

  const [speechIndex, setSpeechIndex] = useState<number>(0);
  const [speechElements, setSpeechElements] = useState<HTMLElement[]>([]);

  const isPlayingRef = useRef(false);
  const currentUtteranceRef = useRef<SpeechSynthesisUtterance | null>(null);
  const generationRef = useRef(0);
  const mutedRef = useRef(false);
  const mountedRef = useRef(true);

  useEffect(() => {
    mountedRef.current = true;
    return () => {
      mountedRef.current = false;
      generationRef.current += 1;
      isPlayingRef.current = false;
      if (currentUtteranceRef.current) {
        currentUtteranceRef.current.onend = null;
        currentUtteranceRef.current.onerror = null;
        window.speechSynthesis?.cancel();
        currentUtteranceRef.current = null;
      }
      document.querySelectorAll('.a11y-speech-active').forEach(el => el.classList.remove('a11y-speech-active'));
    };
  }, []);

  // Load browser speech voices and match to current selected language
  useEffect(() => {
    const supported = typeof window !== 'undefined' && typeof window.speechSynthesis?.speak === 'function' && typeof SpeechSynthesisUtterance !== 'undefined';
    setSpeechSupported(supported);
    if (!supported) return;

    const loadVoices = () => {
      const voices = window.speechSynthesis.getVoices();
      if (!voices || voices.length === 0) { setAvailableVoices([]); setSelectedVoice(null); return; }
      setAvailableVoices(voices);

      const langCode =
        language === 'he'
          ? 'he'
          : language === 'ar'
          ? 'ar'
          : language === 'ru'
          ? 'ru'
          : 'en';

      const match = voices.find((v) => v.lang.toLowerCase().startsWith(langCode));
      if (match) {
        setSelectedVoice(match);
      } else if (voices.length > 0) {
        setSelectedVoice(null); // Let utterance.lang choose a system voice; do not force a stale foreign voice.
      }
    };

    loadVoices();
    // addEventListener, not the singleton onvoiceschanged property: never overwrite a handler the host page registered.
    window.speechSynthesis.addEventListener('voiceschanged', loadVoices);
    return () => {
      if (window.speechSynthesis) {
        window.speechSynthesis.removeEventListener('voiceschanged', loadVoices);
      }
    };
  }, [language]);

  // Extract all meaningful readable text elements across the page
  const extractReadableElements = useCallback((): HTMLElement[] => {
    if (typeof document === 'undefined') return [];
    const elements = Array.from(
      document.querySelectorAll<HTMLElement>(
        'h1, h2, h3, h4, h5, h6, p, li, [role="heading"], button, a, [role="button"], td, th, span.font-bold'
      )
    );

    return elements.filter((el) => {
      const text = getReadableText(el);
      return text.length >= 2;
    });
  }, []);

  // Remove active highlight from all elements
  const clearSpeechHighlights = useCallback(() => {
    if (typeof document === 'undefined') return;
    document.querySelectorAll('.a11y-speech-active').forEach((el) => {
      el.classList.remove('a11y-speech-active');
    });
  }, []);

  // Speak element at specific index in sequence
  const speakElementAtIndex = useCallback(
    (index: number, elementsList?: HTMLElement[]) => {
      if (typeof window === 'undefined' || typeof window.speechSynthesis?.speak !== 'function' || typeof SpeechSynthesisUtterance === 'undefined') { setSpeechError(true); return; }
      const list = elementsList && elementsList.length > 0 ? elementsList : speechElements;

      if (!list || list.length === 0) {
        const freshList = extractReadableElements();
        setSpeechElements(freshList);
        if (freshList.length === 0) return;
        speakElementAtIndex(0, freshList);
        return;
      }

      if (index < 0 || index >= list.length) {
        clearSpeechHighlights();
        setIsSpeaking(false);
        setIsPaused(false);
        isPlayingRef.current = false;
        setSpeechIndex(0);
        return;
      }

      clearSpeechHighlights();
      const target = list[index];
      if (!target) return;

      target.classList.add('a11y-speech-active');
      target.scrollIntoView({ behavior: 'auto', block: 'center' });

      const generation = ++generationRef.current;
      if (currentUtteranceRef.current) window.speechSynthesis.cancel();
      const text = getReadableText(target);
      if (!text) {
        if (isPlayingRef.current) speakElementAtIndex(index + 1, list);
        return;
      }

      const utterance = new SpeechSynthesisUtterance(text);

      if (selectedVoice) {
        utterance.voice = selectedVoice;
      }
      utterance.lang =
        language === 'he'
          ? 'he-IL'
          : language === 'ar'
          ? 'ar-SA'
          : language === 'ru'
          ? 'ru-RU'
          : 'en-US';

      utterance.rate = speechRate;
      utterance.pitch = speechPitch;
      utterance.volume = mutedRef.current ? 0 : 1;

      utterance.onend = () => {
        if (!mountedRef.current || generation !== generationRef.current) return;
        currentUtteranceRef.current = null;
        if (isPlayingRef.current) {
          speakElementAtIndex(index + 1, list);
        } else {
          clearSpeechHighlights();
          setIsSpeaking(false);
        }
      };

      utterance.onerror = () => {
        if (!mountedRef.current || generation !== generationRef.current) return;
        clearSpeechHighlights();
        isPlayingRef.current = false;
        currentUtteranceRef.current = null;
        setIsSpeaking(false);
        setIsPaused(false);
        setSpeechError(true);
      };

      currentUtteranceRef.current = utterance;
      setSpeechIndex(index);
      setIsSpeaking(true);
      setIsPaused(false);
      setSpeechError(false);
      isPlayingRef.current = true;
      try { window.speechSynthesis.speak(utterance); }
      catch { utterance.onerror?.(new Event('error') as SpeechSynthesisErrorEvent); }
    },
    [
      speechElements,
      extractReadableElements,
      clearSpeechHighlights,
      selectedVoice,
      language,
      speechRate,
      speechPitch,
      isMuted,
    ]
  );

  // Play / Pause Toggle
  const handlePlayPause = useCallback(() => {
    if (typeof window === 'undefined' || typeof window.speechSynthesis?.speak !== 'function' || typeof SpeechSynthesisUtterance === 'undefined') {
      setSpeechError(true);
      return;
    }

    if (isSpeaking) {
      window.speechSynthesis.pause();
      setIsSpeaking(false);
      setIsPaused(true);
    } else if (isPaused && currentUtteranceRef.current) {
      window.speechSynthesis.resume();
      setIsSpeaking(true);
      setIsPaused(false);
    } else {
      isPlayingRef.current = true;
      const list = speechElements.length > 0 ? speechElements : extractReadableElements();
      setSpeechElements(list);
      speakElementAtIndex(speechIndex, list);
    }
  }, [
    isSpeaking,
    isPaused,
    speechElements,
    extractReadableElements,
    speakElementAtIndex,
    speechIndex,
    clearSpeechHighlights,
  ]);

  // Forward >> (Next block)
  const handleNextSentence = useCallback(() => {
    isPlayingRef.current = true;
    const list = speechElements.length > 0 ? speechElements : extractReadableElements();
    setSpeechElements(list);
    const nextIdx = Math.min(list.length - 1, speechIndex + 1);
    speakElementAtIndex(nextIdx, list);
  }, [speechElements, extractReadableElements, speechIndex, speakElementAtIndex]);

  // Rewind << (Previous block)
  const handlePrevSentence = useCallback(() => {
    isPlayingRef.current = true;
    const list = speechElements.length > 0 ? speechElements : extractReadableElements();
    setSpeechElements(list);
    const prevIdx = Math.max(0, speechIndex - 1);
    speakElementAtIndex(prevIdx, list);
  }, [speechElements, extractReadableElements, speechIndex, speakElementAtIndex]);

  // Restart 🔄 (From beginning)
  const handleRestartSpeech = useCallback(() => {
    isPlayingRef.current = true;
    const list = extractReadableElements();
    setSpeechElements(list);
    speakElementAtIndex(0, list);
  }, [extractReadableElements, speakElementAtIndex]);

  // Close floating speech player bar
  const handleCloseSpeech = useCallback(() => {
    generationRef.current += 1;
    if (currentUtteranceRef.current && typeof window !== 'undefined' && 'speechSynthesis' in window) {
      window.speechSynthesis.cancel();
    }
    currentUtteranceRef.current = null;
    isPlayingRef.current = false;
    clearSpeechHighlights();
    setIsSpeechBarOpen(false);
    setIsSpeaking(false);
    setIsPaused(false);
    setContinuousReading(false);
    setIsSpeechSettingsOpen(false);
    setSpeechError(false);
  }, [clearSpeechHighlights]);

  // Toggle Mute 🔊 / 🔇
  const handleToggleMute = useCallback(() => {
    const next = !mutedRef.current;
    mutedRef.current = next;
    setIsMuted(next);
    if (next && currentUtteranceRef.current) {
      generationRef.current += 1;
      isPlayingRef.current = false;
      window.speechSynthesis?.cancel();
      currentUtteranceRef.current = null;
      clearSpeechHighlights();
      setIsSpeaking(false);
      setIsPaused(false);
    }
  }, [clearSpeechHighlights]);

  // Toggle Continuous Reading 📑 (Hover over any text to read)
  const handleToggleContinuous = useCallback(() => {
    setContinuousReading((prev) => {
      const next = !prev;
      if (!next && typeof window !== 'undefined' && 'speechSynthesis' in window) {
        window.speechSynthesis.cancel();
        clearSpeechHighlights();
        setIsSpeaking(false);
      }
      return next;
    });
  }, [clearSpeechHighlights]);

  // Continuous Reading Listener (Hover-to-read across all elements)
  useEffect(() => {
    if (!continuousReading || typeof window === 'undefined' || typeof window.speechSynthesis?.speak !== 'function' || typeof SpeechSynthesisUtterance === 'undefined') return;

    let hoverTimeout: ReturnType<typeof setTimeout> | null = null;
    let hoveredEl: HTMLElement | null = null;

    const handleHover = (e: MouseEvent) => {
      if (hoverTimeout) clearTimeout(hoverTimeout);
      const target = e.target as HTMLElement;
      if (!target || target.closest('.a11y-ignore')) return;

      const text = getReadableText(target);
      if (!text || text.length < 2) return;

      if (hoverTimeout) clearTimeout(hoverTimeout);
      hoverTimeout = setTimeout(() => {
        if (hoveredEl) hoveredEl.classList.remove('a11y-speech-active');
        hoveredEl = target;
        target.classList.add('a11y-speech-active');

        generationRef.current += 1;
        isPlayingRef.current = false;
        if (currentUtteranceRef.current) window.speechSynthesis.cancel();
        const utterance = new SpeechSynthesisUtterance(text);
        if (selectedVoice) utterance.voice = selectedVoice;
        utterance.lang =
          language === 'he'
            ? 'he-IL'
            : language === 'ar'
            ? 'ar-SA'
            : language === 'ru'
            ? 'ru-RU'
            : 'en-US';
        utterance.rate = speechRate;
        utterance.pitch = speechPitch;
        utterance.volume = mutedRef.current ? 0 : 1;
        utterance.onend = () => {
          target.classList.remove('a11y-speech-active');
          if (currentUtteranceRef.current === utterance) currentUtteranceRef.current = null;
        };
        utterance.onerror = () => {
          target.classList.remove('a11y-speech-active');
          if (currentUtteranceRef.current === utterance) currentUtteranceRef.current = null;
        };
        currentUtteranceRef.current = utterance;
        window.speechSynthesis.speak(utterance);
      }, 150);
    };

    document.addEventListener('mouseover', handleHover);
    return () => {
      document.removeEventListener('mouseover', handleHover);
      if (hoverTimeout) clearTimeout(hoverTimeout);
      if (hoveredEl) (hoveredEl as HTMLElement).classList.remove('a11y-speech-active');
      if (currentUtteranceRef.current && !isPlayingRef.current) {
        window.speechSynthesis.cancel(); currentUtteranceRef.current = null;
      }
    };
  }, [continuousReading, selectedVoice, speechRate, speechPitch, isMuted, language]);

  return {
    isSpeechBarOpen,
    speechSupported,
    speechError,
    setIsSpeechBarOpen,
    isSpeechSettingsOpen,
    setIsSpeechSettingsOpen,
    isSpeaking,
    isPaused,
    isMuted,
    continuousReading,
    speechPitch,
    setSpeechPitch,
    speechRate,
    setSpeechRate,
    availableVoices,
    selectedVoice,
    setSelectedVoice,
    handlePlayPause,
    handleNextSentence,
    handlePrevSentence,
    handleRestartSpeech,
    handleCloseSpeech,
    handleToggleMute,
    handleToggleContinuous,
  };
}
