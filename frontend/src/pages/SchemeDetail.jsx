import { useTranslation } from 'react-i18next';
import { useNavigate } from 'react-router-dom';
import Banner from '../components/Banner';

export default function SchemeDetail() {
  const { t } = useTranslation();
  const navigate = useNavigate();

  return (
    <section className="detail-page">
      <Banner variant="info">{t('banners.disclaimer')}</Banner>
      <div className="status-card">
        <h2>{t('schemeDetail.placeholderTitle')}</h2>
        <p>{t('schemeDetail.placeholderBody')}</p>
        <button type="button" className="btn btn-secondary" onClick={() => navigate(-1)}>
          {t('schemeDetail.backToResults')}
        </button>
      </div>
    </section>
  );
}
