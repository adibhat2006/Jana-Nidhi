import { useCallback, useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { useNavigate } from 'react-router-dom';
import {
  adminAddRule,
  adminCreateScheme,
  adminDeleteRule,
  adminDeleteScheme,
  adminGetSchemes,
  adminUpdateScheme,
  adminVerifyScheme,
  clearAdminToken,
  getAdminToken,
} from '../api/client';

const EMPTY_SCHEME = {
  code: '',
  name_en: '',
  name_kn: '',
  description_en: '',
  description_kn: '',
  level: 'central',
  state_code: '',
  provider: '',
  benefit_type: 'cash',
  annual_benefit_value: 10000,
  deadline_date: '',
  is_rolling: true,
  difficulty: 2,
  apply_url: 'https://example.org',
  source_url: '',
  is_sample: true,
  persona_codes: 'general',
};

const EMPTY_RULE = {
  group_no: 1,
  attribute_code: 'age',
  operator: 'gte',
  value: '18',
  reason_en: '',
  reason_kn: '',
};

export default function AdminDashboard() {
  const { t } = useTranslation();
  const navigate = useNavigate();
  const [schemes, setSchemes] = useState([]);
  const [loading, setLoading] = useState(true);
  const [errorMsg, setErrorMsg] = useState('');
  const [showCreate, setShowCreate] = useState(false);
  const [createForm, setCreateForm] = useState(EMPTY_SCHEME);
  const [editingScheme, setEditingScheme] = useState(null);
  const [ruleSchemeId, setRuleSchemeId] = useState(null);
  const [ruleForm, setRuleForm] = useState(EMPTY_RULE);
  const [deleteRuleId, setDeleteRuleId] = useState('');

  const handleAuthError = useCallback(
    (err) => {
      if (err?.status === 401) {
        clearAdminToken();
        navigate('/admin/login');
        return true;
      }
      return false;
    },
    [navigate]
  );

  const loadSchemes = useCallback(() => {
    setLoading(true);
    setErrorMsg('');
    adminGetSchemes()
      .then((data) => {
        setSchemes(data);
        setLoading(false);
      })
      .catch((err) => {
        if (!handleAuthError(err)) {
          setErrorMsg(t('admin.loadError'));
          setLoading(false);
        }
      });
  }, [handleAuthError, t]);

  useEffect(() => {
    if (!getAdminToken()) {
      navigate('/admin/login');
      return;
    }
    loadSchemes();
  }, [navigate, loadSchemes]);

  const handleSignOut = () => {
    clearAdminToken();
    navigate('/admin/login');
  };

  const handleVerify = async (id) => {
    setErrorMsg('');
    try {
      await adminVerifyScheme(id);
      loadSchemes();
    } catch (err) {
      if (!handleAuthError(err)) setErrorMsg(err.message || t('admin.actionError'));
    }
  };

  const handleDelete = async (id) => {
    setErrorMsg('');
    try {
      await adminDeleteScheme(id);
      loadSchemes();
    } catch (err) {
      if (!handleAuthError(err)) setErrorMsg(err.message || t('admin.actionError'));
    }
  };

  const handleCreateSubmit = async (e) => {
    e.preventDefault();
    setErrorMsg('');
    try {
      await adminCreateScheme({
        ...createForm,
        state_code: createForm.state_code.trim() || null,
        source_url: createForm.source_url.trim() || null,
        deadline_date: createForm.deadline_date || null,
        annual_benefit_value: Number(createForm.annual_benefit_value),
        difficulty: Number(createForm.difficulty),
        persona_codes: createForm.persona_codes
          .split(',')
          .map((c) => c.trim())
          .filter(Boolean),
      });
      setShowCreate(false);
      setCreateForm(EMPTY_SCHEME);
      loadSchemes();
    } catch (err) {
      if (!handleAuthError(err)) setErrorMsg(err.message || t('admin.actionError'));
    }
  };

  const handleEditSubmit = async (e) => {
    e.preventDefault();
    if (!editingScheme) return;
    setErrorMsg('');
    try {
      await adminUpdateScheme(editingScheme.id, {
        name_en: editingScheme.name_en,
        name_kn: editingScheme.name_kn,
        description_en: editingScheme.description_en,
        description_kn: editingScheme.description_kn,
        annual_benefit_value: Number(editingScheme.annual_benefit_value),
        deadline_date: editingScheme.deadline_date || null,
        is_rolling: Boolean(editingScheme.is_rolling),
        is_sample: Boolean(editingScheme.is_sample),
        source_url: editingScheme.source_url || null,
      });
      setEditingScheme(null);
      loadSchemes();
    } catch (err) {
      if (!handleAuthError(err)) setErrorMsg(err.message || t('admin.actionError'));
    }
  };

  const handleAddRuleSubmit = async (e) => {
    e.preventDefault();
    if (!ruleSchemeId) return;
    setErrorMsg('');
    let parsedValue = ruleForm.value;
    try {
      parsedValue = JSON.parse(ruleForm.value);
    } catch {
      // Keep string value as-is for enum rules
    }
    try {
      await adminAddRule(ruleSchemeId, {
        group_no: Number(ruleForm.group_no),
        attribute_code: ruleForm.attribute_code.trim(),
        operator: ruleForm.operator,
        value: parsedValue,
        reason_en: ruleForm.reason_en,
        reason_kn: ruleForm.reason_kn,
      });
      setRuleForm(EMPTY_RULE);
      setRuleSchemeId(null);
      loadSchemes();
    } catch (err) {
      if (!handleAuthError(err)) setErrorMsg(err.message || t('admin.actionError'));
    }
  };

  const handleDeleteRule = async () => {
    if (!deleteRuleId.trim()) return;
    setErrorMsg('');
    try {
      await adminDeleteRule(Number(deleteRuleId));
      setDeleteRuleId('');
      loadSchemes();
    } catch (err) {
      if (!handleAuthError(err)) setErrorMsg(err.message || t('admin.actionError'));
    }
  };

  return (
    <section className="admin-dashboard">
      <div className="admin-toolbar">
        <h2>{t('admin.dashboardHeading')}</h2>
        <div className="admin-toolbar-actions">
          <button
            type="button"
            className="btn btn-primary"
            onClick={() => setShowCreate((prev) => !prev)}
          >
            {showCreate ? t('admin.cancel') : t('admin.createScheme')}
          </button>
          <button type="button" className="btn btn-secondary" onClick={handleSignOut}>
            {t('admin.signOut')}
          </button>
        </div>
      </div>

      {errorMsg && (
        <p className="form-error" role="alert">
          {errorMsg}
        </p>
      )}

      {showCreate && (
        <form className="status-card admin-form" onSubmit={handleCreateSubmit}>
          <h3>{t('admin.createScheme')}</h3>
          <input
            className="text-input"
            placeholder="code (e.g. SMP_NEW)"
            value={createForm.code}
            onChange={(e) => setCreateForm({ ...createForm, code: e.target.value })}
            required
          />
          <input
            className="text-input"
            placeholder="name_en"
            value={createForm.name_en}
            onChange={(e) => setCreateForm({ ...createForm, name_en: e.target.value })}
            required
          />
          <input
            className="text-input"
            placeholder="name_kn"
            value={createForm.name_kn}
            onChange={(e) => setCreateForm({ ...createForm, name_kn: e.target.value })}
            required
          />
          <input
            className="text-input"
            placeholder="description_en"
            value={createForm.description_en}
            onChange={(e) => setCreateForm({ ...createForm, description_en: e.target.value })}
            required
          />
          <input
            className="text-input"
            placeholder="description_kn"
            value={createForm.description_kn}
            onChange={(e) => setCreateForm({ ...createForm, description_kn: e.target.value })}
            required
          />
          <input
            className="text-input"
            placeholder="provider"
            value={createForm.provider}
            onChange={(e) => setCreateForm({ ...createForm, provider: e.target.value })}
            required
          />
          <input
            className="text-input"
            type="number"
            placeholder="annual_benefit_value"
            value={createForm.annual_benefit_value}
            onChange={(e) => setCreateForm({ ...createForm, annual_benefit_value: e.target.value })}
            required
          />
          <input
            className="text-input"
            placeholder="personas (comma-separated)"
            value={createForm.persona_codes}
            onChange={(e) => setCreateForm({ ...createForm, persona_codes: e.target.value })}
          />
          <button type="submit" className="btn btn-primary">
            {t('admin.save')}
          </button>
        </form>
      )}

      {editingScheme && (
        <form className="status-card admin-form" onSubmit={handleEditSubmit}>
          <h3>
            {t('admin.edit')}: {editingScheme.code}
          </h3>
          <input
            className="text-input"
            value={editingScheme.name_en}
            onChange={(e) => setEditingScheme({ ...editingScheme, name_en: e.target.value })}
            required
          />
          <input
            className="text-input"
            value={editingScheme.name_kn}
            onChange={(e) => setEditingScheme({ ...editingScheme, name_kn: e.target.value })}
            required
          />
          <input
            className="text-input"
            type="number"
            value={editingScheme.annual_benefit_value}
            onChange={(e) =>
              setEditingScheme({ ...editingScheme, annual_benefit_value: e.target.value })
            }
          />
          <input
            className="text-input"
            placeholder="source_url"
            value={editingScheme.source_url || ''}
            onChange={(e) => setEditingScheme({ ...editingScheme, source_url: e.target.value })}
          />
          <label className="checkbox-label">
            <input
              type="checkbox"
              checked={Boolean(editingScheme.is_sample)}
              onChange={(e) => setEditingScheme({ ...editingScheme, is_sample: e.target.checked })}
            />
            <span>is_sample</span>
          </label>
          <div className="admin-card-actions">
            <button type="submit" className="btn btn-primary">
              {t('admin.save')}
            </button>
            <button
              type="button"
              className="btn btn-secondary"
              onClick={() => setEditingScheme(null)}
            >
              {t('admin.cancel')}
            </button>
          </div>
        </form>
      )}

      {ruleSchemeId && (
        <form className="status-card admin-form" onSubmit={handleAddRuleSubmit}>
          <h3>{t('admin.addRuleHeading')}</h3>
          <input
            className="text-input"
            placeholder={t('admin.attributeCode')}
            value={ruleForm.attribute_code}
            onChange={(e) => setRuleForm({ ...ruleForm, attribute_code: e.target.value })}
            required
          />
          <select
            className="text-input"
            value={ruleForm.operator}
            onChange={(e) => setRuleForm({ ...ruleForm, operator: e.target.value })}
          >
            {['eq', 'neq', 'lt', 'lte', 'gt', 'gte', 'between', 'in', 'not_in'].map((op) => (
              <option key={op} value={op}>
                {op}
              </option>
            ))}
          </select>
          <input
            className="text-input"
            placeholder={t('admin.ruleValue')}
            value={ruleForm.value}
            onChange={(e) => setRuleForm({ ...ruleForm, value: e.target.value })}
            required
          />
          <input
            className="text-input"
            placeholder={t('admin.reasonEn')}
            value={ruleForm.reason_en}
            onChange={(e) => setRuleForm({ ...ruleForm, reason_en: e.target.value })}
            required
          />
          <input
            className="text-input"
            placeholder={t('admin.reasonKn')}
            value={ruleForm.reason_kn}
            onChange={(e) => setRuleForm({ ...ruleForm, reason_kn: e.target.value })}
            required
          />
          <div className="admin-card-actions">
            <button type="submit" className="btn btn-primary">
              {t('admin.addRule')}
            </button>
            <button
              type="button"
              className="btn btn-secondary"
              onClick={() => setRuleSchemeId(null)}
            >
              {t('admin.cancel')}
            </button>
          </div>
          <div className="reminder-input-row">
            <input
              type="number"
              className="text-input"
              placeholder={t('admin.deleteRuleId')}
              value={deleteRuleId}
              onChange={(e) => setDeleteRuleId(e.target.value)}
            />
            <button type="button" className="btn btn-ghost" onClick={handleDeleteRule}>
              {t('admin.deleteRule')}
            </button>
          </div>
        </form>
      )}

      {loading ? (
        <p>{t('common.loading')}</p>
      ) : (
        <div className="scheme-list">
          {schemes.map((s) => (
            <article key={s.id} className="scheme-card" data-testid={`admin-scheme-${s.code}`}>
              <div className="scheme-card-header">
                <h3>{s.name_en}</h3>
                <div className="scheme-badges">
                  <span className="level-badge">{s.level.toUpperCase()}</span>
                  {s.is_sample && (
                    <span className="status-badge status-loading">{t('admin.sampleBadge')}</span>
                  )}
                </div>
              </div>
              <div className="scheme-meta">
                <span>
                  {s.is_rolling || !s.deadline_date
                    ? t('results.rollingDeadline')
                    : t('results.deadline', { date: s.deadline_date })}
                </span>
                <span>
                  {s.last_verified_on
                    ? t('admin.verifiedOn', { date: s.last_verified_on })
                    : t('admin.notVerified')}
                </span>
                <span>{t('admin.ruleCount', { count: s.rule_count })}</span>
              </div>
              <div className="admin-card-actions">
                <button
                  type="button"
                  className="btn btn-primary"
                  onClick={() => handleVerify(s.id)}
                  data-testid={`verify-${s.code}`}
                >
                  {t('admin.verifyToday')}
                </button>
                <button
                  type="button"
                  className="btn btn-secondary"
                  onClick={() => setEditingScheme({ ...s })}
                >
                  {t('admin.edit')}
                </button>
                <button
                  type="button"
                  className="btn btn-secondary"
                  onClick={() => setRuleSchemeId(s.id)}
                >
                  {t('admin.rules')}
                </button>
                <button type="button" className="btn btn-ghost" onClick={() => handleDelete(s.id)}>
                  {t('admin.delete')}
                </button>
              </div>
            </article>
          ))}
        </div>
      )}
    </section>
  );
}
