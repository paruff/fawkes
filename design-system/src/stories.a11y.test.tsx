import fs from 'fs';
import path from 'path';
import { composeStories } from '@storybook/react';
import { render } from '@testing-library/react';
import { axe, toHaveNoViolations } from 'jest-axe';

expect.extend(toHaveNoViolations);

// Every story of every component, so a new component or story is axe-checked without editing this file.
// color-contrast needs a real browser (Lighthouse CI covers it); jsdom cannot compute it.
const AXE_OPTIONS = { rules: { 'color-contrast': { enabled: false } } };
// Known violations, each with its issue. test.failing fails once the story is fixed: then remove it here.
const KNOWN_VIOLATIONS = new Set(['Button Loading']); // #2846: spinner span has aria-label without a role

const componentsDir = path.join(__dirname, 'components');
const components = fs
  .readdirSync(componentsDir, { withFileTypes: true })
  .filter((entry) => entry.isDirectory())
  .map((entry) => entry.name);
const stories = components
  .flatMap((component) =>
    fs
      .readdirSync(path.join(componentsDir, component))
      .filter((file) => file.endsWith('.stories.tsx'))
      .map((file) => [component, path.join(componentsDir, component, file)] as const)
  )
  .flatMap(([component, file]) =>
    // eslint-disable-next-line @typescript-eslint/no-var-requires -- stories are discovered at run time
    Object.entries(composeStories(require(file))).map(
      ([name, Story]) => [`${component} ${name}`, Story] as const
    )
  );

test('every component has at least one story', () => {
  const withStories = new Set(stories.map(([label]) => label.split(' ')[0]));
  expect(components.filter((c) => !withStories.has(c))).toEqual([]);
});

const hasNoViolations = async (_label: string, Story: React.ComponentType) => {
  const { container } = render(<Story />);
  expect(await axe(container, AXE_OPTIONS)).toHaveNoViolations();
};

test.each(stories.filter(([label]) => !KNOWN_VIOLATIONS.has(label)))(
  '%s has no axe violations',
  hasNoViolations
);
test.failing.each(stories.filter(([label]) => KNOWN_VIOLATIONS.has(label)))(
  '%s has a known violation',
  hasNoViolations
);
