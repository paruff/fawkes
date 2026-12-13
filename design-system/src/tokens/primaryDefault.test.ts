/**
 * The default primary button is Flame 500 (#f06300) with a Night label
 * (#061723, 5.62:1) and Flame 600 (#e85800) on hover (DESIGN.md D14).
 * Links, focus rings and secondary buttons stay Indigo 600 (#4f46e5).
 */
import { readFileSync } from 'fs';
import { join } from 'path';
import { colors } from './colors';

const read = (rel: string): string => readFileSync(join(__dirname, '..', rel), 'utf8');

const globalCss = read('styles/global.css');
const buttonCss = read('components/Button/Button.css');

const resolveVar = (name: string): string => {
  const match = globalCss.match(new RegExp(`--${name}:\\s*(#[0-9a-fA-F]{6})`));
  if (!match) throw new Error(`--${name} not defined in global.css`);
  return match[1].toLowerCase();
};

const ruleColor = (selector: string, prop: string): string => {
  const escaped = selector.replace(/[.*+?^${}()|[\]\\:]/g, '\\$&');
  const rule = buttonCss.match(new RegExp(`${escaped}\\s*\\{([^}]*)\\}`));
  if (!rule) throw new Error(`rule ${selector} not found in Button.css`);
  // (?:^|[;{\s]) so "color" does not match inside "background-color".
  const decl = rule[1].match(new RegExp(`(?:^|[;{\\s])${prop}:\\s*([^;]+);`));
  if (!decl) throw new Error(`${prop} not found in ${selector}`);
  const v = decl[1].trim().match(/^var\(--([\w-]+)\)$/);
  return v ? resolveVar(v[1]) : decl[1].trim().toLowerCase();
};

const luminance = (hex: string): number => {
  const [r, g, b] = [1, 3, 5].map((i) => {
    const c = parseInt(hex.slice(i, i + 2), 16) / 255;
    return c <= 0.03928 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4);
  });
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
};

const contrast = (a: string, b: string): number => {
  const [hi, lo] = [luminance(a), luminance(b)].sort((x, y) => y - x);
  return (hi + 0.05) / (lo + 0.05);
};

describe('default primary button is Flame with a Night label', () => {
  it('defines Flame 500/600 and Night in colors.ts', () => {
    expect(colors.flame[500]).toBe('#f06300');
    expect(colors.flame[600]).toBe('#e85800');
    expect(colors.night).toBe('#061723');
  });

  it('resolves the Flame CSS variables from global.css', () => {
    expect(resolveVar('fawkes-flame-500')).toBe(colors.flame[500]);
    expect(resolveVar('fawkes-flame-600')).toBe(colors.flame[600]);
    expect(resolveVar('fawkes-night')).toBe(colors.night);
  });

  it('primary fill is Flame 500, label Night, hover Flame 600', () => {
    expect(ruleColor('.fawkes-button--primary', 'background-color')).toBe('#f06300');
    expect(ruleColor('.fawkes-button--primary', 'color')).toBe('#061723');
    expect(ruleColor('.fawkes-button--primary:hover:not(:disabled)', 'background-color')).toBe(
      '#e85800'
    );
  });

  it('focus ring and links stay Indigo 600', () => {
    expect(resolveVar('fawkes-primary-600')).toBe('#4f46e5');
    expect(buttonCss).toMatch(/outline: 2px solid var\(--fawkes-primary-600\)/);
    expect(colors.primary[600]).toBe('#4f46e5');
  });

  it('Night on every primary button state meets 4.5:1', () => {
    const label = ruleColor('.fawkes-button--primary', 'color');
    const fill = ruleColor('.fawkes-button--primary', 'background-color');
    const hover = ruleColor('.fawkes-button--primary:hover:not(:disabled)', 'background-color');
    expect(contrast(label, fill)).toBeGreaterThanOrEqual(4.5);
    expect(contrast(label, hover)).toBeGreaterThanOrEqual(4.5);
  });
});
