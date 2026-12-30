import { useTranslation } from 'react-i18next';
import { Link } from 'react-router-dom';
import StatusBadge from './StatusBadge';

export default function SchemeCard({
  scheme,
  isSaved = false,
  isSaving = false,
  showGuestPrompt = false,
  onToggleSave = null,
}) {
  const { t } = useTranslation();
  const hasBenefit = scheme.annual_benefit !== null && scheme.annual_benefit !== undefined;
  const isUnverified = !scheme.verification_status || scheme.verification_status === 'unverified';
  const isRolling = !scheme.deadline;

  return (
    <article className="scheme-card" data-testid={`scheme-card-${scheme.code}`}>
      <div className="scheme-card-header">
        <h3 className="scheme-title">{scheme.name}</h3>
        <div className="scheme-badges">
          <span className="level-badge">{scheme.level.toUpperCase()}</span>
          <StatusBadge variant="ok" label={t('results.eligibleBadge')} />
          {isUnverified && <StatusBadge variant="info" label={t('results.unverifiedNotice')} />}
        </div>
      </div>

      <div className="scheme-meta">
        <span>
          {hasBenefit
            ? t('results.annualBenefit', { amount: scheme.annual_benefit.toLocaleString() })
            : t('results.amountVaries')}
        </span>
        <span>
          {scheme.deadline
            ? t('results.deadline', { date: scheme.deadline })
            : t('results.rollingDeadline')}
        </span>
      </div>

      {scheme.reasons && scheme.reasons.length > 0 && (
        <div className="scheme-reasons">
          <h4>{t('results.whyMatched')}</h4>
          <ul>
            {scheme.reasons.map((reason) => (
              <li key={reason}>{reason}</li>
            ))}
          </ul>
        </div>
      )}

      <div className="scheme-actions">
        <Link className="btn btn-secondary" to={`/schemes/${scheme.id}`}>
          {t('common.viewDetails')}
        </Link>
        {onToggleSave && (
          <button
            type="button"
            className={`btn ${isSaved ? 'btn-primary' : 'btn-ghost'}`}
            disabled={isSaving}
            onClick={() => onToggleSave(scheme)}
            aria-pressed={isSaved}
            data-testid={`wishlist-toggle-${scheme.code}`}
          >
            {isSaving ? t('wishlist.saving') : isSaved ? t('wishlist.saved') : t('wishlist.save')}
          </button>
        )}
      </div>

      {isRolling && onToggleSave && (
        <p className="muted-text" style={{ marginTop: '0.4rem', fontSize: '0.85rem' }}>
          {t('wishlist.rollingNoAlert')}
        </p>
      )}

      {showGuestPrompt && (
        <p className="muted-text" role="status" style={{ marginTop: '0.4rem', fontSize: '0.9rem' }}>
          {t('wishlist.loginToSave')} <Link to="/login">{t('auth.loginLink')}</Link>
        </p>
      )}
    </article>
  );
}
