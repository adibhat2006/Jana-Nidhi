import { useTranslation } from 'react-i18next';
import { Link } from 'react-router-dom';
import StatusBadge from './StatusBadge';

export default function SchemeCard({ scheme }) {
  const { t } = useTranslation();

  return (
    <article className="scheme-card" data-testid={`scheme-card-${scheme.code}`}>
      <div className="scheme-card-header">
        <h3 className="scheme-title">{scheme.name}</h3>
        <div className="scheme-badges">
          <span className="level-badge">{scheme.level.toUpperCase()}</span>
          <StatusBadge variant="ok" label={t('results.eligibleBadge')} />
        </div>
      </div>

      <div className="scheme-meta">
        <span>
          {t('results.annualBenefit', { amount: scheme.annual_benefit.toLocaleString() })}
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
      </div>
    </article>
  );
}
