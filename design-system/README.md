# Fawkes Design System

A comprehensive design system with reusable components, design tokens, and style guide for the Fawkes platform.

## Features

🚧 **Components in progress** - `Button` is built; the other 41 components are placeholders, so the catalog lists the design system as experimental (#2847)
✅ **Design Tokens** - Consistent colors, typography, spacing across the platform
✅ **Fully Accessible** - WCAG 2.1 AA compliant with ARIA support
✅ **TypeScript First** - Full type safety and IntelliSense support
✅ **Storybook Documentation** - Interactive component playground and documentation
✅ **Tested** - Jest + React Testing Library + accessibility tests
✅ **Tree-shakeable** - Import only what you need

## Installation

```bash
npm install @fawkes/design-system
```

## Usage

```tsx
import { Button, Card, Alert } from '@fawkes/design-system';

function App() {
  return (
    <Card>
      <Alert variant="success">Welcome to Fawkes!</Alert>
      <Button variant="primary" size="large">
        Get Started
      </Button>
    </Card>
  );
}
```

## Design Tokens

Use design tokens for consistent styling:

```tsx
import { tokens } from '@fawkes/design-system';

const styles = {
  color: tokens.colors.primary[600],
  fontSize: tokens.typography.fontSize.lg,
  spacing: tokens.spacing[4],
};
```

### Alignment with the suite design reference

The suite's canonical design reference and tokens are owned by uFawkes.dev:
[DESIGN.md](https://github.com/paruff/uFawkes.dev/blob/main/DESIGN.md) and <https://ufawkes.dev/design/tokens.json>. These tokens are being aligned with it, and
the neutral and status scales already match. The default primary is
`primary-600` (`#4f46e5`, 6.29:1 on white); `primary-500` (`#6366f1`) is 4.47:1,
just under the 4.5:1 AA floor, so don't use it for filled buttons or text.

## Development

```bash
# Install dependencies
npm install

# Run Storybook
npm run storybook

# Run tests
npm test

# Run accessibility tests
npm run test:a11y

# Build the library
npm run build
```

## Components

### Layout

- Container
- Grid
- Stack
- Spacer
- Box

### Typography

- Heading
- Text
- Code

### Forms

- Button
- IconButton
- ButtonGroup
- Input
- Select
- Checkbox
- Radio
- Switch
- Textarea
- FormField
- FormLabel
- FormHelperText
- FormErrorMessage

### Feedback

- Alert
- Toast
- Spinner
- Progress
- Badge
- Skeleton

### Navigation

- Tabs
- Breadcrumbs
- Pagination
- Menu
- Link

### Display

- Card
- Avatar
- Chip
- Tooltip
- Modal
- Drawer
- Divider
- Image

### Data

- Table
- List

## Accessibility

All components follow WCAG 2.1 AA standards:

- Semantic HTML
- ARIA attributes
- Keyboard navigation
- Screen reader support
- Focus management
- Color contrast ratios

## Browser Support

- Chrome (last 2 versions)
- Firefox (last 2 versions)
- Safari (last 2 versions)
- Edge (last 2 versions)

## Contributing

See [CONTRIBUTING.md](./CONTRIBUTING.md) for contribution guidelines.

## License

MIT License - see [LICENSE](../LICENSE) for details.

## Links

- [Storybook](http://design-system.fawkes.local) - Interactive component documentation
- [GitHub Repository](https://github.com/paruff/fawkes)
- [Issue Tracker](https://github.com/paruff/fawkes/issues)

## Keeping tokens in sync with uFawkes.dev

The suite tokens live at <https://ufawkes.dev/design/tokens.json>. The MkDocs site applies them in `docs/stylesheets/ufawkes-brand.css`. To check that the shared indigo and gray scales in `src/tokens/colors.ts` still match:

```bash
python3 scripts/check-design-token-sync.py            # fetches the published tokens
python3 scripts/check-design-token-sync.py ./tokens.json   # or a local copy
```
