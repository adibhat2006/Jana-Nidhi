import { useTranslation } from 'react-i18next';
import { SUPPORTED_LANGUAGES } from '../i18n/languages';

export default function LanguageToggle() {
  const { i18n, t } = useTranslation();

  const handleChange = (e) => {
    const lang = e.target.value;
    i18n.changeLanguage(lang);
    sessionStorage.setItem('lang', lang);
  };

  return (
    <div className="lang-switcher">
      <label htmlFor="language-select" className="sr-only">
        {t('language.label')}
      </label>
      <select
        id="language-select"
        className="lang-select"
        aria-label={t('language.label')}
        value={i18n.language}
        onChange={handleChange}
      >
        {SUPPORTED_LANGUAGES.map((lang) => (
          <option key={lang.code} value={lang.code}>
            {lang.nativeLabel}
          </option>
        ))}
      </select>
    </div>
  );
}
