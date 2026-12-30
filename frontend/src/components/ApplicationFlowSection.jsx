import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { getApplicationFlow } from '../utils/applicationFlows';

export default function ApplicationFlowSection({ scheme }) {
  const { t } = useTranslation();
  const [isSectionOpen, setIsSectionOpen] = useState(false);
  const [expandedNodeId, setExpandedNodeId] = useState(null);
  const [activeView, setActiveView] = useState('overview');

  const { steps, applicationSubSteps } = getApplicationFlow(scheme, t);
  const expandableStep = steps.find((s) => s.hasSubFlow && applicationSubSteps.length > 0);
  const subFlowOpen = activeView === 'applicationFlow' && Boolean(expandableStep);

  const handleNormalNodeToggle = (stepNumber) => {
    setExpandedNodeId((prev) => (prev === stepNumber ? null : stepNumber));
  };

  return (
    <section className="detail-section how-to-apply-section" data-testid="how-to-apply-section">
      <button
        type="button"
        className={`how-to-apply-toggle ${isSectionOpen ? 'open' : ''}`}
        onClick={() => setIsSectionOpen((open) => !open)}
        aria-expanded={isSectionOpen}
        aria-controls="how-to-apply-panel"
        data-testid="how-to-apply-toggle"
      >
        <span className="how-to-apply-toggle-label">{t('schemeDetail.howToApplyAccordion')}</span>
        <span className="how-to-apply-toggle-chevron" aria-hidden="true">
          {isSectionOpen ? '▾' : '▸'}
        </span>
      </button>

      {isSectionOpen && (
        <div id="how-to-apply-panel" className="how-to-apply-grid" data-testid="how-to-apply-panel">
          <div className="guideline-column" data-testid="guideline-column">
            <h4 className="flow-col-heading">{t('schemeDetail.guidelineTitle')}</h4>
            <ol className="guideline-list">
              {steps.map((step) => {
                const canExpandSub = Boolean(step.hasSubFlow && applicationSubSteps.length > 0);
                const isHighlighted = canExpandSub
                  ? subFlowOpen
                  : expandedNodeId === step.stepNumber;
                return (
                  <li
                    key={step.stepNumber}
                    className={`guideline-step guideline-step-expandable ${isHighlighted ? 'active' : ''}`}
                    onClick={() =>
                      canExpandSub
                        ? setActiveView((v) =>
                            v === 'applicationFlow' ? 'overview' : 'applicationFlow'
                          )
                        : handleNormalNodeToggle(step.stepNumber)
                    }
                    data-testid={`guideline-step-${step.stepNumber}`}
                  >
                    <span className="guideline-num" aria-hidden="true">
                      {step.stepNumber}
                    </span>
                    <div className="guideline-body">
                      <div className="guideline-step-title">{step.title}</div>
                      <p className="guideline-step-desc">{step.description}</p>
                      {step.docs && step.docs.length > 0 && (
                        <div className="guideline-docs">
                          {step.docs.map((doc) => (
                            <span key={doc} className="doc-badge">
                              {doc}
                            </span>
                          ))}
                        </div>
                      )}
                    </div>
                  </li>
                );
              })}
            </ol>
          </div>

          <div className="flowchart-column" data-testid="flowchart-column">
            <h4 className="flow-col-heading">{t('schemeDetail.flowchartTitle')}</h4>

            {subFlowOpen ? (
              <div className="subflow-view" data-testid="application-subflow">
                <div className="subflow-header-bar">
                  <button
                    type="button"
                    className="btn btn-secondary profile-saved-btn"
                    onClick={() => setActiveView('overview')}
                    data-testid="subflow-back-btn"
                  >
                    {t('schemeDetail.backToOverview')}
                  </button>
                  <span className="subflow-header-title">{t('schemeDetail.insideFormTitle')}</span>
                </div>

                <div className="flowchart-track">
                  {applicationSubSteps.map((sub, subIdx) => (
                    <div key={sub.title} className="flowchart-item">
                      <div className="subflow-detail-node">
                        <div className="subflow-node-title">
                          {expandableStep.stepNumber}.{subIdx + 1} {sub.title}
                        </div>
                        <ul className="guideline-substep-fields">
                          {sub.fieldsAsked.map((field) => (
                            <li key={field}>{field}</li>
                          ))}
                        </ul>
                        {sub.tip && (
                          <p className="guideline-substep-tip">
                            <strong>{t('schemeDetail.proTipLabel')}:</strong> {sub.tip}
                          </p>
                        )}
                      </div>
                      {subIdx < applicationSubSteps.length - 1 && (
                        <svg
                          className="flow-arrow flow-arrow-sub"
                          width="20"
                          height="20"
                          viewBox="0 0 24 24"
                          aria-hidden="true"
                        >
                          <line
                            x1="12"
                            y1="0"
                            x2="12"
                            y2="16"
                            stroke="currentColor"
                            strokeWidth="2"
                          />
                          <polygon points="7,14 17,14 12,22" fill="currentColor" />
                        </svg>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            ) : (
              <div className="flowchart-track" data-testid="main-flowchart">
                {steps.map((step, index) => {
                  const nodeType = step.type || 'action';
                  const canExpandSub = Boolean(step.hasSubFlow && applicationSubSteps.length > 0);
                  const isExpanded = !canExpandSub && expandedNodeId === step.stepNumber;
                  return (
                    <div key={step.stepNumber} className="flowchart-item">
                      <button
                        type="button"
                        className={`flow-node flow-node-${nodeType} ${canExpandSub ? 'flow-node-expandable' : ''} ${isExpanded ? 'active' : ''}`}
                        onClick={() =>
                          canExpandSub
                            ? setActiveView('applicationFlow')
                            : handleNormalNodeToggle(step.stepNumber)
                        }
                        aria-expanded={canExpandSub ? false : isExpanded}
                        data-testid={`flow-node-${step.stepNumber}`}
                      >
                        <div className="flow-node-top">
                          <span className="flow-node-badge">
                            {t(`schemeDetail.nodeType.${nodeType}`)}
                          </span>
                          {canExpandSub ? (
                            <span className="flow-expand-pill">
                              {t('schemeDetail.openFormFlowchart')}
                            </span>
                          ) : (
                            <span className="flow-node-chevron" aria-hidden="true">
                              {isExpanded ? '▴' : '▾'}
                            </span>
                          )}
                        </div>
                        <span className="flow-node-title">
                          {step.stepNumber}. {step.title}
                        </span>
                      </button>

                      {isExpanded && (
                        <div
                          className="flow-node-details"
                          data-testid={`flow-node-details-${step.stepNumber}`}
                        >
                          <p className="guideline-step-desc">{step.description}</p>
                          {step.docs && step.docs.length > 0 && (
                            <div className="guideline-docs">
                              {step.docs.map((doc) => (
                                <span key={doc} className="doc-badge">
                                  {doc}
                                </span>
                              ))}
                            </div>
                          )}
                          {step.tip && (
                            <p className="guideline-substep-tip">
                              <strong>{t('schemeDetail.proTipLabel')}:</strong> {step.tip}
                            </p>
                          )}
                        </div>
                      )}

                      {index < steps.length - 1 && (
                        <svg
                          className="flow-arrow"
                          width="24"
                          height="24"
                          viewBox="0 0 24 24"
                          aria-hidden="true"
                        >
                          <line
                            x1="12"
                            y1="0"
                            x2="12"
                            y2="16"
                            stroke="currentColor"
                            strokeWidth="2"
                          />
                          <polygon points="7,14 17,14 12,22" fill="currentColor" />
                        </svg>
                      )}
                    </div>
                  );
                })}
              </div>
            )}
          </div>
        </div>
      )}
    </section>
  );
}
