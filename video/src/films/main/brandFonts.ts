import { continueRender, delayRender, staticFile } from 'remotion';

export const brandFonts = {
  display: '"Pixelify Sans", "Onest", sans-serif',
  hud: '"Silkscreen", "JetBrains Mono", monospace',
  ui: '"Onest", sans-serif',
  mono: '"JetBrains Mono", monospace',
} as const;

const FONT_DEFS: Array<{
  family: string;
  file: string;
  weight: string;
  unicodeRange?: string;
}> = [
  {
    family: 'Pixelify Sans',
    file: 'fonts/PixelifySans-latin-ext.woff2',
    weight: '500 700',
    unicodeRange:
      'U+0100-02BA, U+02BD-02C5, U+02C7-02CC, U+02CE-02D7, U+02DD-02FF, U+0304, U+0308, U+0329, U+1D00-1DBF, U+1E00-1E9F, U+1EF2-1EFF, U+2020, U+20A0-20AB, U+20AD-20C4, U+2113, U+2C60-2C7F, U+A720-A7FF',
  },
  {
    family: 'Pixelify Sans',
    file: 'fonts/PixelifySans-latin.woff2',
    weight: '500 700',
    unicodeRange:
      'U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD',
  },
  {
    family: 'Silkscreen',
    file: 'fonts/Silkscreen-400-latin-ext.woff2',
    weight: '400',
    unicodeRange:
      'U+0100-02BA, U+02BD-02C5, U+02C7-02CC, U+02CE-02D7, U+02DD-02FF, U+0304, U+0308, U+0329, U+1D00-1DBF, U+1E00-1E9F, U+1EF2-1EFF, U+2020, U+20A0-20AB, U+20AD-20C4, U+2113, U+2C60-2C7F, U+A720-A7FF',
  },
  {
    family: 'Silkscreen',
    file: 'fonts/Silkscreen-400-latin.woff2',
    weight: '400',
    unicodeRange:
      'U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD',
  },
  {
    family: 'Silkscreen',
    file: 'fonts/Silkscreen-700-latin-ext.woff2',
    weight: '700',
    unicodeRange:
      'U+0100-02BA, U+02BD-02C5, U+02C7-02CC, U+02CE-02D7, U+02DD-02FF, U+0304, U+0308, U+0329, U+1D00-1DBF, U+1E00-1E9F, U+1EF2-1EFF, U+2020, U+20A0-20AB, U+20AD-20C4, U+2113, U+2C60-2C7F, U+A720-A7FF',
  },
  {
    family: 'Silkscreen',
    file: 'fonts/Silkscreen-700-latin.woff2',
    weight: '700',
    unicodeRange:
      'U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD',
  },
  { family: 'Onest', file: 'fonts/Onest-400.woff2', weight: '400' },
  { family: 'Onest', file: 'fonts/Onest-500.woff2', weight: '500' },
  { family: 'Onest', file: 'fonts/Onest-600.woff2', weight: '600' },
  { family: 'Onest', file: 'fonts/Onest-700.woff2', weight: '700' },
  { family: 'JetBrains Mono', file: 'fonts/JetBrainsMono-400.woff2', weight: '400' },
  { family: 'JetBrains Mono', file: 'fonts/JetBrainsMono-500.woff2', weight: '500' },
];

let loaded = false;
let loadingPromise: Promise<void> | null = null;

export function ensureBrandFontsLoaded(): void {
  if (loaded || typeof document === 'undefined') return;
  if (!loadingPromise) {
    const handle = delayRender('Loading DropTape brand fonts');
    loadingPromise = Promise.all(
      FONT_DEFS.map(async (d) => {
        const face = new FontFace(
          d.family,
          `url("${staticFile(d.file)}") format("woff2")`,
          {
            weight: d.weight,
            style: 'normal',
            ...(d.unicodeRange ? { unicodeRange: d.unicodeRange } : {}),
          },
        );
        const loadedFace = await face.load();
        (document.fonts as unknown as { add: (f: FontFace) => void }).add(loadedFace);
      }),
    )
      .then(() => document.fonts.ready)
      .then(() => {
        loaded = true;
        continueRender(handle);
      })
      .catch((err) => {
        console.error('Failed to load brand fonts:', err);
        loaded = true;
        continueRender(handle);
      });
  }
}
