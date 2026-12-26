import { useTranslation } from 'react-i18next';
import { Link, useInRouterContext } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import LanguageToggle from './LanguageToggle';
import ThemeToggle from './ThemeToggle';

function NavLink({ to, className, children }) {
  const inRouter = useInRouterContext();
  if (inRouter) {
    return (
      <Link to={to} className={className}>
        {children}
      </Link>
    );
  }
  return (
    <a href={to} className={className}>
      {children}
    </a>
  );
}

export default function Header() {
  const { t } = useTranslation();
  const { user, logout } = useAuth();

  return (
    <header className="app-header">
      <NavLink to="/" className="app-brand">
        <span className="app-logo-wrap">
          <img src="/favicon.png" alt="Jana-Nidhi" className="app-logo" />
        </span>
        <h1 className="app-title">{t('app.title')}</h1>
      </NavLink>
      <nav className="header-nav" aria-label={t('auth.navLabel')}>
        {user ? (
          <>
            <span className="header-user">{user.full_name || user.email}</span>
            <NavLink to="/reminders" className="header-link">
              {t('auth.myReminders')}
            </NavLink>
            <button type="button" className="header-link header-btn" onClick={logout}>
              {t('auth.logout')}
            </button>
          </>
        ) : (
          <>
            <NavLink to="/login" className="header-link">
              {t('auth.loginLink')}
            </NavLink>
            <NavLink to="/signup" className="header-link">
              {t('auth.signupLink')}
            </NavLink>
          </>
        )}
      </nav>
      <div className="header-controls">
        <ThemeToggle />
        <LanguageToggle />
      </div>
    </header>
  );
}
