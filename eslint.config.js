// Checks the JavaScript files and the scripts inside index.html. Run: npm run lint
const js = require('@eslint/js'),
  html = require('eslint-plugin-html'),
  globals = require('globals');

module.exports = [
  js.configs.recommended,
  { files: ['**/*.js'], languageOptions: { sourceType: 'commonjs', globals: globals.node } },
  {
    files: ['**/*.html'],
    plugins: { html },
    languageOptions: { sourceType: 'script', globals: { ...globals.browser, DATA: 'readonly' } },
  },
  // data.js only defines DATA, which index.html reads.
  { files: ['data.js'], rules: { 'no-unused-vars': 'off' } },
];
