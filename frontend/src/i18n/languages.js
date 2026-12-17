import en from './en.json';
import hi from './hi.json';
import kn from './kn.json';

/**
 * Central multilingual registry.
 * Adding a new language only requires creating `<code >.json` and adding one entry here.
 */
export const SUPPORTED_LANGUAGES = [
  { code: 'en', name: 'English', nativeLabel: 'English', resources: en },
  { code: 'kn', name: 'Kannada', nativeLabel: 'ಕನ್ನಡ', resources: kn },
  { code: 'hi', name: 'Hindi', nativeLabel: 'हिन्दी', resources: hi },
];

export const SUPPORTED_LANGUAGE_CODES = SUPPORTED_LANGUAGES.map((l) => l.code);
