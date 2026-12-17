"use strict";

const js = require("@eslint/js");
const globals = require("globals");

// ESLint 9 reads only this file (the old .eslintrc.js is ignored). Same rules as before.
module.exports = [
  js.configs.recommended,
  {
    languageOptions: {
      ecmaVersion: "latest",
      sourceType: "commonjs",
      globals: { ...globals.node, ...globals.jest },
    },
    rules: {
      "no-console": "warn",
      "no-unused-vars": ["error", { argsIgnorePattern: "^_" }],
    },
  },
];
