import { useCallback, useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { useNavigate, useParams } from 'react-router-dom';
import { getSchemeDetail } from '../api/client';
import Banner from '../components/Banner';

export default function SchemeDetail() {
  const { id } = useParams();
  const { t, i18n } = useTranslation();
  const navigate = useNavigate();
  const [state, setState] = useState({ loading: true, scheme: null, error: null });

  const loadDetail = useCallback(() => {
    setState({ loading: true, scheme: null, error: null });
    getSchemeDetail(id, i18n.language)
      .then((scheme) => {
        setState({ loading: false, scheme, error: null });
      })
      .catch((err) => {
        setState({
          loading: false,
          scheme: null,
          error: err?.status === 404 ? 'not_found' : 'error',
        });
      });
  }, [id, i18n.language]);

  useEffect(() => {
    loadDetail();
  }, [loadDetail]);

  if (state.loading) {
    return (
      <section className="detail-page" aria-busy="true">
        <p>{t('common.loading')}</p>
      </section>
    );
  }

  if (state.error === 'not_found') {
    return (
      <section className="detail-page error-box" role="alert">
        <p>{t('schemeDetail.notFound')}</p>
        <button type="button" className="btn btn-secondary" onClick={() => navigate(-1)}>
          {t('schemeDetail.backToResults')}
        </button>
      </section>
    );
  }

  if (state.error || !state.scheme) {
    return (
      <section className="detail-page error-box" role="alert">
        <p>{t('schemeDetail.loadError')}</p>
        <button type="button" className="btn btn-primary" onClick={loadDetail}>
          {t('common.retry')}
        </button>
      </section>
    );
  }

  const s = state.scheme;

  return (
    <section className="detail-page">
      <div className="results-banners">
        {s.is_sample && <Banner variant="warning">{t('banners.sampleData')}</Banner>}
        <Banner variant="info">{t('banners.disclaimer')}</Banner>
      </div>

      <article className="status-card detail-card">
        <div className="scheme-card-header">
          <h2>{s.name}</h2>
          <span className="level-badge">{s.level.toUpperCase()}</span>
        </div>

        <p className="detail-description">{s.description}</p>

        <div className="detail-meta-grid">
          <span>{t('schemeDetail.provider', { provider: s.provider })}</span>
          <span>
            {t('schemeDetail.state', {
              state: s.state_code || t('schemeDetail.allStates'),
            })}
          </span>
          <span>
            {t('results.annualBenefit', {
              amount: s.annual_benefit_value.toLocaleString(),
            })}
          </span>
          <span>
            {s.is_rolling || !s.deadline_date
              ? t('results.rollingDeadline')
              : t('results.deadline', { date: s.deadline_date })}
          </span>
        </div>

        <div className="detail-section">
          <h3>{t('schemeDetail.documentsHeading')}</h3>
          <ul className="detail-list">
            {s.documents.map((doc) => (
              <li key={doc.id}>
                <span>{doc.name}</span>{' '}
                <span className="muted-text">
                  ({doc.is_mandatory ? t('schemeDetail.mandatory') : t('schemeDetail.optional')})
                </span>
              </li>
            ))}
          </ul>
        </div>

        <div className="detail-section">
          <h3>{t('schemeDetail.rulesHeading')}</h3>
          {s.rules.length === 0 ? (
            <p className="muted-text">{t('schemeDetail.noRules')}</p>
          ) : (
            <ul className="detail-list">
              {s.rules.map((rule, idx) => (
                <li key={`${rule.group_no}-${rule.attribute_code}-${idx}`}>{rule.reason}</li>
              ))}
            </ul>
          )}
        </div>

        <div className="detail-links">
          <a
            href={s.apply_url}
            target="_blank"
            rel="noopener noreferrer"
            className="btn btn-primary"
          >
            {t('schemeDetail.applyLink')}
          </a>
          {s.source_url && (
            <a
              href={s.source_url}
              target="_blank"
              rel="noopener noreferrer"
              className="btn btn-secondary"
            >
              {t('schemeDetail.sourceLink')}
            </a>
          )}
          <button type="button" className="btn btn-ghost" onClick={() => navigate(-1)}>
            {t('schemeDetail.backToResults')}
          </button>
        </div>

        {s.last_verified_on && (
          <p className="muted-text detail-verified">
            {t('schemeDetail.lastVerified', { date: s.last_verified_on })}
          </p>
        )}
      </article>
    </section>
  );
}
