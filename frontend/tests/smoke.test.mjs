import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { test } from 'vitest';
import { SUPPORTED_LANGUAGES } from '../src/i18n/languages';

function flattenKeys(obj, prefix = '') {
  const keys = [];
  for (const [key, value] of Object.entries(obj)) {
    const fullKey = prefix ? `${prefix}.${key}` : key;
    if (value && typeof value === 'object' && !Array.isArray(value)) {
      keys.push(...flattenKeys(value, fullKey));
    } else {
      keys.push(fullKey);
    }
  }
  return keys.sort();
}

test('all SUPPORTED_LANGUAGES have matching keys and at least 5 keys', () => {
  assert.ok(SUPPORTED_LANGUAGES.length >= 2, 'Expected at least 2 configured languages');
  const baseKeys = flattenKeys(SUPPORTED_LANGUAGES[0].resources);
  assert.ok(baseKeys.length >= 5, `Expected at least 5 i18n keys, found ${baseKeys.length}`);

  for (const lang of SUPPORTED_LANGUAGES.slice(1)) {
    const langKeys = flattenKeys(lang.resources);
    assert.deepEqual(
      langKeys,
      baseKeys,
      `Translation keys for '${lang.code}' must match '${SUPPORTED_LANGUAGES[0].code}'`
    );
  }
});

test('all t() keys used in src/ exist in en.json', () => {
  const srcDir = path.resolve(import.meta.dirname, '..', 'src');
  const enKeys = new Set(flattenKeys(SUPPORTED_LANGUAGES[0].resources));
  for (const k of [...enKeys]) {
    if (k.endsWith('_one') || k.endsWith('_other')) {
      enKeys.add(k.replace(/_(one|other)$/, ''));
    }
  }

  const jsxFiles = [
    path.join(srcDir, 'components', 'Header.jsx'),
    path.join(srcDir, 'components', 'LanguageToggle.jsx'),
    path.join(srcDir, 'components', 'ThemeToggle.jsx'),
    path.join(srcDir, 'components', 'QuestionStep.jsx'),
    path.join(srcDir, 'components', 'SchemeCard.jsx'),
    path.join(srcDir, 'pages', 'Home.jsx'),
    path.join(srcDir, 'pages', 'Landing.jsx'),
    path.join(srcDir, 'pages', 'Wizard.jsx'),
    path.join(srcDir, 'pages', 'Results.jsx'),
    path.join(srcDir, 'pages', 'SchemeDetail.jsx'),
    path.join(srcDir, 'pages', 'AdminLogin.jsx'),
    path.join(srcDir, 'pages', 'AdminDashboard.jsx'),
    path.join(srcDir, 'pages', 'Login.jsx'),
    path.join(srcDir, 'pages', 'Signup.jsx'),
    path.join(srcDir, 'pages', 'MyReminders.jsx'),
    path.join(srcDir, 'pages', 'Profile.jsx'),
    path.join(srcDir, 'pages', 'History.jsx'),
  ];

  const tCallRegex = /\bt\(\s*['"]([^'"]+)['"]/g;
  for (const file of jsxFiles) {
    const content = fs.readFileSync(file, 'utf8');
    let match;
    while ((match = tCallRegex.exec(content)) !== null) {
      assert.ok(enKeys.has(match[1]), `Missing i18n key "${match[1]}" referenced in ${file}`);
    }
  }
});
