import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { Link, useInRouterContext } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import LanguageToggle from './LanguageToggle';
import ProfileDrawer from './ProfileDrawer';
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
  const { user, logout, drawerOpen, openDrawer, closeDrawer } = useAuth();
  const [localDrawerOpen, setLocalDrawerOpen] = useState(false);
  const isDrawerOpen = openDrawer ? drawerOpen : localDrawerOpen;
  const handleOpenDrawer = openDrawer || (() => setLocalDrawerOpen(true));
  const handleCloseDrawer = closeDrawer || (() => setLocalDrawerOpen(false));

  const displayName = user ? user.full_name || user.email || user.phone_number || 'Account' : '';
  const initial = displayName.trim().charAt(0).toUpperCase() || 'U';

  return (
    <>
      <header className="app-header">
        <NavLink to="/" className="app-brand">
          <span className="app-logo-wrap">
            <img src="/favicon.png" alt="Jana-Nidhi" className="app-logo" />
          </span>
          <h1 className="app-title">{t('app.title')}</h1>
        </NavLink>

        <div className="header-controls">
          {user ? (
            <button
              type="button"
              className="profile-trigger-btn"
              onClick={handleOpenDrawer}
              aria-expanded={isDrawerOpen}
              aria-haspopup="dialog"
              data-testid="profile-drawer-trigger"
            >
              <span className="profile-avatar" aria-hidden="true">
                {initial}
              </span>
              <span className="profile-trigger-name">{displayName}</span>
            </button>
          ) : (
            <nav className="header-nav" aria-label={t('auth.navLabel')}>
              <NavLink to="/login" className="header-link">
                {t('auth.loginLink')}
              </NavLink>
              <NavLink to="/signup" className="header-link">
                {t('auth.signupLink')}
              </NavLink>
            </nav>
          )}
          <ThemeToggle />
          <LanguageToggle />
        </div>
      </header>

      {user && (
        <ProfileDrawer
          isOpen={isDrawerOpen}
          onClose={handleCloseDrawer}
          user={user}
          onLogout={logout}
        />
      )}
    </>
  );
}
