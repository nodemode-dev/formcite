import { el } from './dom';
import { icon } from './icons';

const timers = new WeakMap<Element, number>();
const VISIBLE_MAX = 4;
let watching = false;

const openers = new WeakMap<Element, () => void>();

export interface NoticeOptions { ms?: number; key?: string; onOpen?: () => void }

function stack(root: HTMLElement, fresh?: HTMLElement): void {
  const gap = parseFloat(getComputedStyle(root).rowGap) || 0;
  let y = 0;
  for (let i = root.children.length - 1; i >= 0; i--) {
    const n = root.children[i] as HTMLElement;
    if (n.classList.contains('is-leaving')) continue;
    const h = n.offsetHeight;
    if (n === fresh) {
      n.style.transition = 'none';
      n.style.transform = `translateY(${gap - y}px)`;
      n.getBoundingClientRect();
      n.style.transition = '';
      n.classList.add('is-in');
    }
    n.dataset.y = String(y);
    n.style.transform = `translateY(${-y}px)`;
    y += h + gap;
  }
}

function leave(node: HTMLElement): void {
  window.clearTimeout(timers.get(node));
  const root = node.parentElement;
  if (!root || node.classList.contains('is-leaving')) return;
  const gap = parseFloat(getComputedStyle(root).rowGap) || 0;
  node.classList.add('is-leaving');
  node.style.transform = `translateY(${gap - Number(node.dataset.y || 0)}px)`;
  const s = getComputedStyle(node).transitionDuration.split(',').map((d) => parseFloat(d) || 0);
  timers.set(node, window.setTimeout(() => node.remove(), Math.max(0, ...s) * 1000 + 30));
  stack(root as HTMLElement);
}

function watch(root: HTMLElement): void {
  if (watching) return;
  watching = true;
  root.addEventListener('click', (e) => {
    const target = e.target instanceof Element ? e.target : null;
    const node = target?.closest<HTMLElement>('.fc-toast');
    if (node && target?.closest('.fc-toast-close')) leave(node);
    else if (node) openers.get(node)?.();
  });
}

export function toast(text: string, kind: 'info' | 'error' = 'info', opts: NoticeOptions = {}): () => void {
  const root = document.getElementById('toast-root');
  if (!root) return () => undefined;
  watch(root);
  const ms = opts.ms ?? (kind === 'error' ? 6000 : 3600);
  const key = opts.key ?? text;
  const arm = (n: HTMLElement): void => { window.clearTimeout(timers.get(n)); if (ms > 0) timers.set(n, window.setTimeout(() => leave(n), ms)); };
  const same = (Array.from(root.children) as HTMLElement[]).find((n) => n.dataset.key === key && !n.classList.contains('is-leaving'));
  if (same) {
    const textEl = same.firstElementChild!;
    if (textEl.textContent !== text) textEl.textContent = text;
    same.classList.toggle('is-error', kind === 'error');
    if (opts.onOpen) openers.set(same, opts.onOpen);
    arm(same);
    stack(root);
    return () => leave(same);
  }
  const node = el(`<div class="fc-toast${kind === 'error' ? ' is-error' : ''}" role="status"><span class="fc-toast-text"></span><button class="fc-toast-close" type="button" title="Dismiss" aria-label="Dismiss notice">${icon('close', 12)}</button></div>`);
  node.dataset.key = key;
  if (opts.onOpen) { openers.set(node, opts.onOpen); node.style.pointerEvents = 'auto'; node.style.cursor = 'pointer'; }
  node.firstElementChild!.textContent = text;
  root.append(node);
  const live = (Array.from(root.children) as HTMLElement[]).filter((n) => !n.classList.contains('is-leaving'));
  for (const old of live.slice(0, Math.max(0, live.length - VISIBLE_MAX))) leave(old);
  stack(root, node);
  arm(node);
  return () => leave(node);
}
