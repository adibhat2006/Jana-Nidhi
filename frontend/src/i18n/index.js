import i18n from 'i18next';
import { initReactI18next } from 'react-i18next';

import { SUPPORTED_LANGUAGE_CODES, SUPPORTED_LANGUAGES } from './languages';

const STORAGE_KEY = 'lang';
const savedLang = sessionStorage.getItem(STORAGE_KEY);
const initialLang = SUPPORTED_LANGUAGE_CODES.includes(savedLang) ? savedLang : 'en';

const resources = Object.fromEntries(
  SUPPORTED_LANGUAGES.map((lang) => [lang.code, { translation: lang.resources }])
);

i18n.use(initReactI18next).init({
  resources,
  lng: initialLang,
  fallbackLng: 'en',
  interpolation: {
    escapeValue: false,
  },
});

export default i18n;
