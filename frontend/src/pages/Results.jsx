import { useCallback, useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { postMatch } from '../api/client';
import Banner from '../components/Banner';
import SchemeCard from '../components/SchemeCard';
import StatusBadge from '../components/StatusBadge';

function loadAnswers(code) {
  try {
    const raw = sessionStorage.getItem(`jn_wizard_${code}`);
    if (!raw) return {};
    const parsed = JSON.parse(raw);
    return parsed?.answers && typeof parsed.answers === 'object' ? parsed.answers : {};
  } catch {
    return {};
  }
}

export default function Results() {
  const { code } = useParams();
  const { t, i18n } = useTranslation();
  const navigate = useNavigate();
  const [state, setState] = useState({ loading: true, data: null, error: false });

  const runMatch = useCallback(() => {
    setState({ loading: true, data: null, error: false });
    const answers = loadAnswers(code);
    postMatch({ persona: code, lang: i18n.language, answers })
      .then((data) => {
        setState({ loading: false, data, error: false });
      })
      .catch(() => {
        setState({ loading: false, data: null, error: true });
      });
  }, [code, i18n.language]);

  useEffect(() => {
    runMatch();
  }, [runMatch]);

  const handleStartOver = () => {
    sessionStorage.removeItem(`jn_wizard_${code}`);
    navigate('/');
  };

  if (state.loading) {
    return (
      <section className="results-page" aria-busy="true">
        <p>{t('common.loading')}</p>
      </section>
    );
  }

  if (state.error || !state.data) {
    return (
      <section className="results-page error-box" role="alert">
        <p>{t('results.loadError')}</p>
        <button type="button" className="btn btn-primary" onClick={runMatch}>
          {t('common.retry')}
        </button>
      </section>
    );
  }

  const {
    eligible = [],
    need_info: needInfo = [],
    not_eligible_count: notEligibleCount = 0,
  } = state.data;
  const hasSample = eligible.some((s) => s.is_sample);

  return (
    <section className="results-page">
      <div className="results-banners">
        {hasSample && <Banner variant="warning">{t('banners.sampleData')}</Banner>}
        <Banner variant="info">{t('banners.disclaimer')}</Banner>
      </div>

      <div className="results-header">
        <h2>{t('results.heading')}</h2>
        <p className="results-count">{t('results.eligibleCount', { count: eligible.length })}</p>
      </div>

      {eligible.length === 0 ? (
        <p className="empty-box">{t('results.noEligible')}</p>
      ) : (
        <div className="scheme-list">
          {eligible.map((scheme) => (
            <SchemeCard key={scheme.id} scheme={scheme} />
          ))}
        </div>
      )}

      {needInfo.length > 0 && (
        <details className="need-info-section" open>
          <summary className="need-info-summary">
            {t('results.needInfoHeading', { count: needInfo.length })}
          </summary>
          <p className="need-info-hint">{t('results.needInfoHint')}</p>
          <div className="need-info-list">
            {needInfo.map((item) => (
              <article key={item.id} className="need-info-card">
                <div className="scheme-card-header">
                  <h4>{item.name}</h4>
                  <StatusBadge variant="info" label={t('results.needInfoBadge')} />
                </div>
                <p className="missing-fields">
                  {t('results.missingLabel', { fields: item.missing.join(', ') })}
                </p>
              </article>
            ))}
          </div>
          <Link className="btn btn-secondary" to={`/wizard/${code}`}>
            {t('results.answerMore')}
          </Link>
        </details>
      )}

      <div className="results-footer">
        {notEligibleCount > 0 && (
          <p className="muted-text">{t('results.notEligibleCount', { count: notEligibleCount })}</p>
        )}
        <button type="button" className="btn btn-secondary" onClick={handleStartOver}>
          {t('common.startOver')}
        </button>
      </div>
    </section>
  );
}
