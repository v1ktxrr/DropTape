// Official DropTape "Arcade Tape Deck" (Pixel Art Synthwave) palette and geometry tokens.
// Matches DESIGN.md and extension/popup/popup.css.

export const BG = '#100922';         // Void Midnight — main ground
export const BG_DECK = '#180E32';    // Cassette Outline — recessed areas, headers
export const SURFACE = '#221349';    // Tape Indigo — cards, inputs, panels
export const SURFACE_HI = '#2C185C'; // Cassette Body — highlighted cards
export const SURFACE_SUBTLE = '#1B1038';

export const BORDER = '#442A82';     // Indigo border (2px pixel)
export const BORDER_HI = '#5F3EB0';  // Highlighted border
export const SHADOW = '#080414';     // Deep pixel drop shadow

export const TEXT = '#F7F2FF';       // Arcade Cream — primary text
export const MUTED = '#A99AD0';      // Soft Lavender — secondary labels

export const ORANGE = '#FF6600';     // Arrow body — primary CTA
export const AMBER = '#FF842E';      // Top bevel highlight
export const PINK = '#FF2480';       // Left reel + arrow tip — Tape accent
export const CYAN = '#00F0FF';       // Right reel — active engine, selection, focus

export const SUCCESS = '#00E5A0';    // Arcade Mint — download complete
export const WARNING = '#FFB830';    // Retro Amber — warnings
export const ERROR = '#FF3B6B';      // Neon Crimson — errors

export const CAPTURE_STRIP =
  'linear-gradient(90deg, #FF2480 0%, #FF6600 50%, #00F0FF 100%)';

export const RADIUS_SM = 2;
export const RADIUS_MD = 4;

export const pixelShadow = (px = 4, color = SHADOW) =>
  `${px}px ${px}px 0 ${color}`;
