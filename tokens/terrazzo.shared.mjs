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

export function transformTokenForCss(token) {
  if (token.aliasChain?.[0] || token.$type !== 'color') {
    return undefined;
  }
  const { colorSpace, components, alpha = 1, hex } = token.$value;
  if (colorSpace === 'oklch') {
    const [l, c, h] = components;
    const coords = `${l ?? 'none'} ${c ?? 'none'} ${h ?? 'none'}`;
    return alpha < 1 ? `oklch(${coords} / ${alpha})` : `oklch(${coords})`;
  }
  if (colorSpace === 'srgb' && typeof hex === 'string') {
    return hex.toLowerCase();
  }
  return undefined;
}
