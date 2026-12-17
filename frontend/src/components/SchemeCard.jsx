import { useTranslation } from 'react-i18next';
import { Link } from 'react-router-dom';
import StatusBadge from './StatusBadge';

export default function SchemeCard({ scheme }) {
  const { t } = useTranslation();
  const scorePct = Math.round((scheme.score ?? 0) * 100);
  const breakdown = scheme.score_breakdown;
  const weights = breakdown?.weights;

  return (
    <article className="scheme-card" data-testid={`scheme-card-${scheme.code}`}>
      <div className="scheme-card-header">
        <h3 className="scheme-title">{scheme.name}</h3>
        <div className="scheme-badges">
          <span className="level-badge">{scheme.level.toUpperCase()}</span>
          <span className="score-badge" data-testid={`scheme-score-${scheme.code}`}>
            {t('results.scoreLabel', { score: scorePct })}
          </span>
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

      {breakdown && weights && (
        <details className="score-breakdown">
          <summary>{t('results.scoreBreakdown')}</summary>
          <ul>
            <li>
              {t('results.benefitScore', {
                val: breakdown.benefit.toFixed(2),
                weight: Math.round(weights.benefit * 100),
              })}
            </li>
            <li>
              {t('results.urgencyScore', {
                val: breakdown.urgency.toFixed(2),
                weight: Math.round(weights.urgency * 100),
              })}
            </li>
            <li>
              {t('results.easeScore', {
                val: breakdown.ease.toFixed(2),
                weight: Math.round(weights.ease * 100),
              })}
            </li>
          </ul>
        </details>
      )}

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
