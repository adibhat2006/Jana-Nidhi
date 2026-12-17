import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { test } from 'vitest';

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

test('en.json and kn.json have matching keys and at least 5 keys', () => {
  const i18nDir = path.resolve(import.meta.dirname, '..', 'src', 'i18n');
  const en = JSON.parse(fs.readFileSync(path.join(i18nDir, 'en.json'), 'utf8'));
  const kn = JSON.parse(fs.readFileSync(path.join(i18nDir, 'kn.json'), 'utf8'));

  const enKeys = flattenKeys(en);
  const knKeys = flattenKeys(kn);

  assert.ok(enKeys.length >= 5, `Expected at least 5 i18n keys, found ${enKeys.length}`);
  assert.deepEqual(enKeys, knKeys, 'English and Kannada translation keys must match');
});

test('all t() keys used in src/ exist in en.json and kn.json', () => {
  const srcDir = path.resolve(import.meta.dirname, '..', 'src');
  const en = JSON.parse(fs.readFileSync(path.join(srcDir, 'i18n', 'en.json'), 'utf8'));
  const enKeys = new Set(flattenKeys(en));
  // i18next plural suffixes (_one, _other) resolve from base key
  for (const k of [...enKeys]) {
    if (k.endsWith('_one') || k.endsWith('_other')) {
      enKeys.add(k.replace(/_(one|other)$/, ''));
    }
  }

  const jsxFiles = [
    path.join(srcDir, 'components', 'Header.jsx'),
    path.join(srcDir, 'components', 'LanguageToggle.jsx'),
    path.join(srcDir, 'components', 'QuestionStep.jsx'),
    path.join(srcDir, 'components', 'SchemeCard.jsx'),
    path.join(srcDir, 'pages', 'Home.jsx'),
    path.join(srcDir, 'pages', 'Landing.jsx'),
    path.join(srcDir, 'pages', 'Wizard.jsx'),
    path.join(srcDir, 'pages', 'Results.jsx'),
    path.join(srcDir, 'pages', 'SchemeDetail.jsx'),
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
