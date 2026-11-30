/**
 * CropSense AI — Design Tokens
 *
 * Single source of truth for all design decisions.
 * These values mirror the CSS custom properties defined in index.css.
 * Use these in TypeScript/component logic; use the CSS vars in Tailwind classes.
 */

// ─── Palette ────────────────────────────────────────────────────────────────

export const COLOR = {
  // Brand — Emerald green (agriculture, growth, trust)
  primary: {
    50: "#f0fdf4",
    100: "#dcfce7",
    200: "#bbf7d0",
    300: "#86efac",
    400: "#4ade80",
    500: "#22c55e",
    600: "#16a34a", // ← Brand base
    700: "#15803d",
    800: "#166534",
    900: "#14532d",
  },

  // Accent — Amber (soil, harvest, warm CTA)
  amber: {
    50: "#fffbeb",
    100: "#fef3c7",
    400: "#fbbf24",
    500: "#f59e0b",
    600: "#d97706", // ← Accent base
    700: "#b45309",
  },

  // Neutral — Stone (earthy, warm, not cold corporate)
  surface: {
    50: "#fafaf9",
    100: "#f5f5f4",
    200: "#e7e5e4",
    300: "#d6d3d1",
    400: "#a8a29e",
    500: "#78716c",
    600: "#57534e",
    700: "#44403c",
    800: "#292524",
    900: "#1c1917",
  },

  // Semantic
  success: { light: "#dcfce7", base: "#16a34a", dark: "#14532d" },
  warning: { light: "#fef3c7", base: "#d97706", dark: "#78350f" },
  danger: {
    50: "#fef2f2",
    400: "#f87171",
    500: "#ef4444",
    600: "#dc2626",
  },
  info: { light: "#dbeafe", base: "#2563eb", dark: "#1e3a8a" },
} as const;

// ─── Typography ─────────────────────────────────────────────────────────────

export const FONT = {
  display: '"DM Serif Display", Georgia, serif',
  sans: '"Noto Sans", "Noto Sans Devanagari", system-ui, sans-serif',
} as const;

export const TYPE_SCALE = {
  xs: "0.75rem",    // 12px
  sm: "0.875rem",   // 14px
  base: "1rem",     // 16px
  lg: "1.125rem",   // 18px
  xl: "1.25rem",    // 20px
  "2xl": "1.5rem",  // 24px
  "3xl": "1.875rem",// 30px
  "4xl": "2.25rem", // 36px
  "5xl": "3rem",    // 48px
  "6xl": "3.75rem", // 60px
} as const;

// ─── Spacing (4px base grid) ────────────────────────────────────────────────

export const SPACING = {
  px: "1px",
  0: "0",
  0.5: "0.125rem",  // 2px
  1: "0.25rem",     // 4px
  2: "0.5rem",      // 8px
  3: "0.75rem",     // 12px
  4: "1rem",        // 16px
  5: "1.25rem",     // 20px
  6: "1.5rem",      // 24px
  8: "2rem",        // 32px
  10: "2.5rem",     // 40px
  12: "3rem",       // 48px
  16: "4rem",       // 64px
  20: "5rem",       // 80px
  24: "6rem",       // 96px
} as const;

// ─── Radius ─────────────────────────────────────────────────────────────────

export const RADIUS = {
  none: "0",
  sm: "0.25rem",    // 4px
  md: "0.5rem",     // 8px
  lg: "0.75rem",    // 12px
  xl: "1rem",       // 16px
  "2xl": "1.25rem", // 20px
  full: "9999px",
} as const;

// ─── Shadows ─────────────────────────────────────────────────────────────────

export const SHADOW = {
  sm: "0 1px 2px 0 rgb(0 0 0 / 0.05)",
  md: "0 4px 6px -1px rgb(0 0 0 / 0.08), 0 2px 4px -2px rgb(0 0 0 / 0.05)",
  lg: "0 10px 15px -3px rgb(0 0 0 / 0.08), 0 4px 6px -4px rgb(0 0 0 / 0.05)",
  xl: "0 20px 25px -5px rgb(0 0 0 / 0.08), 0 8px 10px -6px rgb(0 0 0 / 0.05)",
  "primary-sm": "0 2px 8px 0 rgb(22 163 74 / 0.25)",
  "primary-md": "0 4px 16px 0 rgb(22 163 74 / 0.30)",
} as const;

// ─── Breakpoints ─────────────────────────────────────────────────────────────

export const BREAKPOINT = {
  sm: "640px",
  md: "768px",
  lg: "1024px",
  xl: "1280px",
  "2xl": "1536px",
} as const;

// ─── Motion ──────────────────────────────────────────────────────────────────

export const MOTION = {
  duration: {
    fast: "150ms",
    base: "200ms",
    slow: "300ms",
  },
  easing: {
    out: "cubic-bezier(0.16, 1, 0.3, 1)",
    in: "cubic-bezier(0.4, 0, 1, 1)",
    inOut: "cubic-bezier(0.4, 0, 0.2, 1)",
  },
} as const;

// ─── Z-Index ─────────────────────────────────────────────────────────────────

export const Z = {
  base: 0,
  raised: 10,
  dropdown: 20,
  sticky: 30,
  overlay: 40,
  modal: 50,
  toast: 60,
} as const;

// ─── Touch target minimum (WCAG 2.2 AA) ─────────────────────────────────────

export const MIN_TOUCH_TARGET = "44px";
