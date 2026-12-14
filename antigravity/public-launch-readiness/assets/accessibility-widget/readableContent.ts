/** Visible host text only. This is a reading aid, not an authorization boundary. */
export function isReadableElement(element: HTMLElement): boolean {
  for (let node: HTMLElement | null = element; node; node = node.parentElement) {
    if (node.hidden || node.getAttribute('aria-hidden') === 'true' || node.classList.contains('a11y-ignore')) return false;
    const style = window.getComputedStyle(node);
    if (style.display === 'none' || style.visibility === 'hidden' || style.visibility === 'collapse' || style.opacity === '0') return false;
    if (node.tagName === 'DETAILS' && !node.hasAttribute('open') && !element.closest('summary')) return false;
  }
  return true;
}

export function getReadableText(element: HTMLElement): string {
  if (!isReadableElement(element)) return '';
  const walker = document.createTreeWalker(element, NodeFilter.SHOW_TEXT);
  const parts: string[] = [];
  while (walker.nextNode()) {
    const node = walker.currentNode;
    if (node.parentElement && isReadableElement(node.parentElement)) parts.push(node.textContent || '');
  }
  return parts.join('').trim();
}
