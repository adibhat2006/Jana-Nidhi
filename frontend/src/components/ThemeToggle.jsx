import { useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';

const THEME_KEY = 'theme';

function getInitialTheme() {
  const saved = sessionStorage.getItem(THEME_KEY);
  return saved === 'dark' ? 'dark' : 'light';
}

export default function ThemeToggle() {
  const { t } = useTranslation();
  const [theme, setTheme] = useState(getInitialTheme);

  useEffect(() => {
    document.documentElement.setAttribute('data-theme', theme);
    sessionStorage.setItem(THEME_KEY, theme);
  }, [theme]);

  const toggleTheme = () => {
    setTheme((prev) => (prev === 'dark' ? 'light' : 'dark'));
  };

  const isDark = theme === 'dark';

  return (
    <button
      type="button"
      className="theme-toggle-btn"
      onClick={toggleTheme}
      aria-label={isDark ? t('theme.switchToLight') : t('theme.switchToDark')}
      aria-pressed={isDark}
      data-testid="theme-toggle"
    >
      <span aria-hidden="true">{isDark ? '☀️' : '🌙'}</span>
      <span>{isDark ? t('theme.light') : t('theme.dark')}</span>
    </button>
  );
}
