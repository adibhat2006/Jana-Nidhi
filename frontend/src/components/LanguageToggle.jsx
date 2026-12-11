import { useTranslation } from 'react-i18next';

export default function LanguageToggle() {
  const { i18n, t } = useTranslation();

  const changeLanguage = (lang) => {
    i18n.changeLanguage(lang);
    sessionStorage.setItem('lang', lang);
  };

  return (
    <div className="lang-toggle" role="group" aria-label={t('language.label')}>
      <button
        type="button"
        className={`lang-btn ${i18n.language === 'en' ? 'active' : ''}`}
        onClick={() => changeLanguage('en')}
        aria-pressed={i18n.language === 'en'}
      >
        {t('language.english')}
      </button>
      <button
        type="button"
        className={`lang-btn ${i18n.language === 'kn' ? 'active' : ''}`}
        onClick={() => changeLanguage('kn')}
        aria-pressed={i18n.language === 'kn'}
      >
        {t('language.kannada')}
      </button>
    </div>
  );
}
