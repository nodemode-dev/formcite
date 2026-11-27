export interface ThemeProfile { label: string; vars: Record<string, string>; light?: boolean; oled?: boolean }

export const THEMES: Record<string, ThemeProfile> = {
  'studio': { label: 'Studio Dark', vars: { '--bg-primary': '#111111', '--bg-secondary': '#17151b', '--bg-tertiary': '#222127', '--border-color': '#2a2a2a', '--border-light': '#34333a', '--text-primary': '#f7f7f7', '--text-secondary': '#a4a4a4', '--text-muted': '#717072', '--canvas-bg': '#1c1b1d', '--grid-color': '#5e5e60', '--bg-node': '#191919' } },
  'nodemode-dark': { label: 'NodeMode Dark', vars: { '--bg-primary': '#0a0a0a', '--bg-secondary': '#121218', '--bg-tertiary': '#1a1a24', '--border-color': '#2a2a35', '--border-light': '#3a3a48', '--text-primary': '#e8e8ee', '--text-secondary': '#a8a8b8', '--text-muted': '#6a6a7a', '--canvas-bg': '#0a0a0a', '--grid-color': 'rgba(255,255,255,0.04)' } },
  'midnight': { label: 'Midnight Blue', vars: { '--bg-primary': '#0b1020', '--bg-secondary': '#101830', '--bg-tertiary': '#182242', '--border-color': '#25325c', '--border-light': '#324274', '--text-primary': '#e4e9f7', '--text-secondary': '#9fabd0', '--text-muted': '#63709a', '--canvas-bg': '#0b1020', '--grid-color': 'rgba(160,180,255,0.06)' } },
  'mono': { label: 'Mono Ink', vars: { '--bg-primary': '#0e0e0e', '--bg-secondary': '#161616', '--bg-tertiary': '#202020', '--border-color': '#333333', '--border-light': '#454545', '--text-primary': '#f0f0f0', '--text-secondary': '#ababab', '--text-muted': '#6e6e6e', '--canvas-bg': '#0e0e0e', '--grid-color': 'rgba(255,255,255,0.05)' } },
  'contrast': { label: 'High Contrast', vars: { '--bg-primary': '#000000', '--bg-secondary': '#0a0a0a', '--bg-tertiary': '#161616', '--border-color': '#555555', '--border-light': '#777777', '--text-primary': '#ffffff', '--text-secondary': '#d8d8d8', '--text-muted': '#9a9a9a', '--canvas-bg': '#000000', '--grid-color': 'rgba(255,255,255,0.10)' } },
  'amoled': { label: 'AMOLED Black', oled: true, vars: { '--bg-primary': '#000000', '--bg-secondary': '#000000', '--bg-tertiary': '#141414', '--bg-node': '#000000', '--border-color': '#262626', '--border-light': '#3a3a3a', '--text-primary': '#ededed', '--text-secondary': '#a6a6a6', '--text-muted': '#858585', '--canvas-bg': '#000000', '--grid-color': '#262626' } },
  'light': { label: 'Light', light: true, vars: { '--bg-primary': '#ecebe6', '--bg-secondary': '#f7f6f1', '--bg-tertiary': '#e2e0d8', '--bg-node': '#f4f3ed', '--border-color': '#d1cdc1', '--border-light': '#beb9aa', '--text-primary': '#26241d', '--text-secondary': '#4c4a40', '--text-muted': '#8b887a', '--canvas-bg': '#e7e5dd', '--grid-color': 'rgba(70,60,30,0.10)' } },
  'soft-light': { label: 'Soft Light', light: true, vars: { '--bg-primary': '#e8ebef', '--bg-secondary': '#f4f6f8', '--bg-tertiary': '#dce0e6', '--border-color': '#c3c9d2', '--border-light': '#777d89', '--text-primary': '#2b323c', '--text-secondary': '#454d59', '--text-muted': '#5b6370', '--canvas-bg': '#dfe3e8', '--grid-color': 'rgba(43,50,60,0.08)' } },
};

export const DEFAULT_THEME = 'studio';
export const DEFAULT_ACCENT = '#a077e0';
export const STORAGE_KEY = 'formcite.theme';

export interface ThemeChoice { theme: string; accentColor: string }

const isHex = (v: unknown): v is string => typeof v === 'string' && /^#[0-9a-fA-F]{6}$/.test(v);

export function readChoice(): ThemeChoice {
  try {
    const saved = JSON.parse(localStorage.getItem(STORAGE_KEY) || 'null') as Partial<ThemeChoice> | null;
    if (saved && typeof saved === 'object') {
      return {
        theme: typeof saved.theme === 'string' && saved.theme in THEMES ? saved.theme : DEFAULT_THEME,
        accentColor: isHex(saved.accentColor) ? saved.accentColor : DEFAULT_ACCENT,
      };
    }
  } catch (e) {
    console.error('[theme] read failed:', e);
  }
  return { theme: DEFAULT_THEME, accentColor: DEFAULT_ACCENT };
}

export function saveChoice(choice: ThemeChoice): void {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(choice));
  } catch (e) {
    console.error('[theme] save failed:', e);
  }
}

export function applyTheme(choice: ThemeChoice = readChoice()): void {
  const root = document.documentElement;
  const id = choice.theme in THEMES ? choice.theme : DEFAULT_THEME;
  const theme = THEMES[id];
  for (const [k, v] of Object.entries(theme.vars)) root.style.setProperty(k, v);
  document.body.classList.toggle('theme-light', !!theme.light);
  if (theme.oled) { if (!root.hasAttribute('data-oled')) root.setAttribute('data-oled', ''); } else if (root.hasAttribute('data-oled')) root.removeAttribute('data-oled');
  root.dataset.themeProfile = id;
  root.style.setProperty('--bg-node', theme.vars['--bg-node'] || theme.vars['--bg-secondary']);
  root.style.setProperty('--shadow-lg', theme.light ? '0 4px 14px rgba(96, 90, 70, 0.16)' : '0 8px 32px rgba(0, 0, 0, 0.5)');
  root.style.setProperty('--accent-color', choice.accentColor);
  root.style.setProperty('--accent-color-dim', choice.accentColor + '33');
  root.style.setProperty('--accent-color-hover', `color-mix(in srgb, ${choice.accentColor} 82%, #ffffff)`);
  root.style.background = theme.vars['--bg-primary'];
}
