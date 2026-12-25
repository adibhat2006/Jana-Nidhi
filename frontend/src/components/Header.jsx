import { useTranslation } from 'react-i18next';
import LanguageToggle from './LanguageToggle';
import ThemeToggle from './ThemeToggle';

export default function Header() {
  const { t } = useTranslation();

  return (
    <header className="app-header">
      <div className="app-brand">
        <span className="app-logo-wrap">
          <img src="/favicon.png" alt="Jana-Nidhi" className="app-logo" />
        </span>
        <h1 className="app-title">{t('app.title')}</h1>
      </div>
      <div className="header-controls">
        <ThemeToggle />
        <LanguageToggle />
      </div>
    </header>
  );
}
