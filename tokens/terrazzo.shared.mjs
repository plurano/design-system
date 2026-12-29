// SPDX-FileCopyrightText: 2026 lusoris <lusoris@pm.me>
// SPDX-License-Identifier: EUPL-1.2

export const CORE_LINT_RULES = {
  'core/valid-color': 'error',
  'core/valid-dimension': 'error',
  'core/valid-font-family': 'error',
  'core/valid-font-weight': 'error',
  'core/valid-duration': 'error',
  'core/valid-cubic-bezier': 'error',
  'core/valid-number': 'error',
  'core/valid-link': 'error',
  'core/valid-boolean': 'error',
  'core/valid-string': 'error',
  'core/valid-stroke-style': 'error',
  'core/valid-border': 'error',
  'core/valid-transition': 'error',
  'core/valid-shadow': 'error',
  'core/valid-gradient': 'error',
  'core/valid-typography': 'error',
  'core/consistent-naming': ['error', { format: 'kebab-case' }],
};

/** Expands `#rgb` to `#rrggbb`; returns undefined for any other length. */
function expandRgbHex(lowerHex) {
  if (/^#[0-9a-f]{6}$/.test(lowerHex)) {
    return lowerHex;
  }
  if (/^#[0-9a-f]{3}$/.test(lowerHex)) {
    return `#${lowerHex[1]}${lowerHex[1]}${lowerHex[2]}${lowerHex[2]}${lowerHex[3]}${lowerHex[3]}`;
  }
  return undefined;
}

/**
 * Writes a colour token the way the source projects write it: OKLCH as `oklch()`, sRGB as hex.
 * Returns undefined for aliases and other tokens, so Terrazzo uses its own output.
 */
export function transformTokenForCss(token) {
  if (
    token.aliasChain?.[0] ||
    token.$type !== 'color' ||
    !token.$value ||
    typeof token.$value !== 'object'
  ) {
    return undefined;
  }
  const { colorSpace, components, alpha = 1, hex } = token.$value;
  if (colorSpace === 'oklch') {
    const [l, c, h] = components;
    const coords = `${l ?? 'none'} ${c ?? 'none'} ${h ?? 'none'}`;
    return alpha < 1 ? `oklch(${coords} / ${alpha})` : `oklch(${coords})`;
  }
  if (colorSpace === 'srgb' && typeof hex === 'string') {
    const lower = hex.toLowerCase();
    if (alpha < 1) {
      const rgb = expandRgbHex(lower);
      if (!rgb) {
        return undefined;
      }
      const alphaByte = Math.min(255, Math.max(0, Math.round(alpha * 255)));
      return `${rgb}${alphaByte.toString(16).padStart(2, '0')}`;
    }
    return lower;
  }
  return undefined;
}
