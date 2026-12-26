import js from '@eslint/js';
import { createRequire } from 'node:module';
import { defineConfig } from 'eslint/config';
import jsxA11y from 'eslint-plugin-jsx-a11y';
import react from 'eslint-plugin-react';
import reactHooks from 'eslint-plugin-react-hooks';
import storybook from 'eslint-plugin-storybook';
import globals from 'globals';
import tseslint from 'typescript-eslint';

// eslint-plugin-react's version 'detect' calls context.getFilename(), which ESLint 10
// removed, so pass the installed React version instead.
const reactVersion = createRequire(import.meta.url)('react/package.json').version;

// Flat config for ESLint 10 (#3373); same rule sets as the former .eslintrc.js.
export default defineConfig([
  {
    files: ['src/**/*.{ts,tsx}'],
    extends: [
      js.configs.recommended,
      react.configs.flat.recommended,
      reactHooks.configs.flat.recommended,
      tseslint.configs.recommended,
      jsxA11y.flatConfigs.recommended,
      storybook.configs['flat/recommended'],
    ],
    languageOptions: {
      ecmaVersion: 'latest',
      sourceType: 'module',
      parserOptions: {
        ecmaFeatures: {
          jsx: true,
        },
      },
      globals: {
        ...globals.browser,
        ...globals.node,
      },
    },
    settings: {
      react: {
        version: reactVersion,
      },
    },
    rules: {
      'react/react-in-jsx-scope': 'off',
      'react/prop-types': 'off',
      '@typescript-eslint/no-explicit-any': 'warn',
    },
  },
]);
