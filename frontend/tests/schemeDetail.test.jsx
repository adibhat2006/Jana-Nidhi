import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { I18nextProvider } from 'react-i18next';
import { describe, expect, test, vi } from 'vitest';
import { AuthProvider } from '../src/context/AuthContext';
import i18n from '../src/i18n';
import SchemeDetail from '../src/pages/SchemeDetail';

const FIXED_DEADLINE_SCHEME = {
  id: 1,
  code: 'SMP_STU_MERIT',
  name: 'SAMPLE: Merit Higher Education Grant',
  description: 'Sample merit-based scholarship.',
  level: 'central',
  state_code: null,
  provider: 'Sample Central Ministry',
  benefit_type: 'scholarship',
  annual_benefit_value: 30000,
  deadline_date: '2027-03-31',
  is_rolling: false,
  difficulty: 2,
  apply_url: 'https://example.org/sample/stu-merit',
  source_url: 'https://example.org/sample/stu-merit',
  last_verified_on: '2026-12-01',
  is_active: true,
  is_sample: true,
  personas: ['student'],
  documents: [{ id: 1, name: 'Income Certificate', is_mandatory: true }],
  rules: [
    {
      group_no: 1,
      attribute_code: 'annual_income',
      operator: 'lte',
      value: 250000,
      reason: 'Annual family income is up to ₹2,50,000',
    },
  ],
};

function renderDetail({ withAuth = false } = {}) {
  const tree = (
    <MemoryRouter initialEntries={['/schemes/1']}>
      <Routes>
        <Route path="/schemes/:id" element={<SchemeDetail />} />
      </Routes>
    </MemoryRouter>
  );
  return render(
    <I18nextProvider i18n={i18n}>
      {withAuth ? <AuthProvider>{tree}</AuthProvider> : tree}
    </I18nextProvider>
  );
}

describe('SchemeDetail', () => {
  test('renders scheme details and handles reminder submit and 409 duplicate for logged-in user', async () => {
    localStorage.setItem('jn_user_token', 'tok-detail');
    localStorage.setItem(
      'jn_user_profile',
      JSON.stringify({ id: 1, email: 'citizen@example.org', full_name: 'Asha' })
    );

    const fetchMock = vi.fn((url, options = {}) => {
      if (url === '/auth/me') {
        return Promise.resolve({
          ok: true,
          status: 200,
          json: async () => ({ id: 1, email: 'citizen@example.org', full_name: 'Asha' }),
        });
      }
      if (url.startsWith('/schemes/1')) {
        return Promise.resolve({ ok: true, status: 200, json: async () => FIXED_DEADLINE_SCHEME });
      }
      if (url === '/reminders' && options.method === 'POST') {
        const postCalls = fetchMock.mock.calls.filter(([u]) => u === '/reminders').length;
        if (postCalls === 1) {
          return Promise.resolve({
            ok: true,
            status: 201,
            json: async () => ({
              id: 1,
              email: 'citizen@example.org',
              scheme_id: 1,
              remind_on: '2027-03-24',
              channel: 'email',
              sent: false,
            }),
          });
        }
        return Promise.resolve({
          ok: false,
          status: 409,
          json: async () => ({ detail: { detail: 'Duplicate reminder' } }),
        });
      }
      return Promise.resolve({ ok: true, status: 200, json: async () => ({}) });
    });

    vi.stubGlobal('fetch', fetchMock);
    renderDetail({ withAuth: true });

    await waitFor(() =>
      expect(screen.getByText('SAMPLE: Merit Higher Education Grant')).toBeInTheDocument()
    );
    expect(screen.getByRole('link', { name: 'Visit official portal' })).toHaveAttribute(
      'rel',
      'noopener noreferrer'
    );

    const emailInput = screen.getByLabelText('Email address');
    fireEvent.change(emailInput, { target: { value: 'citizen@example.org' } });
    fireEvent.click(screen.getByTestId('reminder-submit'));

    await waitFor(() =>
      expect(
        screen.getByText('Reminder set! We will notify you before the deadline.')
      ).toBeInTheDocument()
    );

    fireEvent.change(emailInput, { target: { value: 'citizen@example.org' } });
    fireEvent.click(screen.getByTestId('reminder-submit'));

    await waitFor(() =>
      expect(
        screen.getByText('You already have an active reminder for this scheme.')
      ).toBeInTheDocument()
    );

    localStorage.clear();
    vi.unstubAllGlobals();
  });

  test('guest clicking Save to Wishlist opens AuthPromptModal without calling POST /reminders', async () => {
    localStorage.clear();
    const fetchMock = vi
      .fn()
      .mockResolvedValueOnce({ ok: true, json: async () => FIXED_DEADLINE_SCHEME });
    vi.stubGlobal('fetch', fetchMock);

    renderDetail();
    await waitFor(() =>
      expect(screen.getByText('SAMPLE: Merit Higher Education Grant')).toBeInTheDocument()
    );

    fireEvent.click(screen.getByTestId('reminder-submit'));
    await waitFor(() => expect(screen.getByTestId('auth-prompt-modal')).toBeInTheDocument());
    expect(fetchMock.mock.calls.some(([url]) => url === '/reminders')).toBe(false);

    vi.unstubAllGlobals();
  });

  test('renders side-by-side How to Apply guideline and interactive flowchart', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValueOnce({
        ok: true,
        json: async () => ({
          ...FIXED_DEADLINE_SCHEME,
          code: 'KA_SSP_POSTMATRIC',
        }),
      })
    );

    renderDetail();
    await waitFor(() => expect(screen.getByTestId('how-to-apply-section')).toBeInTheDocument());

    // Collapsed by default
    const toggleBtn = screen.getByTestId('how-to-apply-toggle');
    expect(toggleBtn).toHaveAttribute('aria-expanded', 'false');
    expect(screen.queryByTestId('guideline-column')).not.toBeInTheDocument();
    expect(screen.queryByTestId('flowchart-column')).not.toBeInTheDocument();

    // Expand the dropdown to reveal both columns side by side
    fireEvent.click(toggleBtn);
    expect(toggleBtn).toHaveAttribute('aria-expanded', 'true');
    expect(screen.getByTestId('guideline-column')).toBeInTheDocument();
    expect(screen.getByTestId('flowchart-column')).toBeInTheDocument();

    // Left column Step 3 should NOT include the inline "Open form flowchart" text
    expect(screen.getByTestId('guideline-step-3')).not.toHaveTextContent('Open form flowchart');
    expect(screen.getByTestId('flow-node-3')).toHaveTextContent('Open form flowchart');

    // Normal node (node 1) is a button that toggles accordion details inline
    const node1 = screen.getByTestId('flow-node-1');
    expect(node1.tagName).toBe('BUTTON');
    expect(screen.queryByTestId('flow-node-details-1')).not.toBeInTheDocument();
    fireEvent.click(node1);
    expect(screen.getByTestId('flow-node-details-1')).toBeInTheDocument();
    expect(screen.getByTestId('guideline-step-1')).toHaveClass('active');
    fireEvent.click(node1);
    expect(screen.queryByTestId('flow-node-details-1')).not.toBeInTheDocument();

    // Fill Application (node 3) opens the dedicated Application Filling Sub-Flowchart
    expect(screen.queryByTestId('application-subflow')).not.toBeInTheDocument();
    const fillNode = screen.getByTestId('flow-node-3');
    expect(fillNode.tagName).toBe('BUTTON');
    fireEvent.click(fillNode);

    expect(screen.getByTestId('application-subflow')).toBeInTheDocument();
    expect(screen.queryByTestId('main-flowchart')).not.toBeInTheDocument();
    expect(screen.getByText('Inside the Application Form')).toBeInTheDocument();
    expect(screen.queryByTestId('guideline-substeps')).not.toBeInTheDocument();
    expect(screen.getByText('College Name & AISHE / College Code')).toBeInTheDocument();

    // Back button returns immediately to compact main flowchart
    fireEvent.click(screen.getByTestId('subflow-back-btn'));
    expect(screen.queryByTestId('application-subflow')).not.toBeInTheDocument();
    expect(screen.getByTestId('main-flowchart')).toBeInTheDocument();

    vi.unstubAllGlobals();
  });

  test('SAST (KA_AB_ARK) Step 3 opens 5-node nested sub-flowchart', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValueOnce({
        ok: true,
        json: async () => ({
          ...FIXED_DEADLINE_SCHEME,
          code: 'KA_AB_ARK',
          name: 'Ayushman Bharat – Arogya Karnataka (AB-ArK)',
          level: 'state',
          provider: 'Suvarna Arogya Suraksha Trust (SAST)',
        }),
      })
    );

    renderDetail();
    await waitFor(() => expect(screen.getByTestId('how-to-apply-section')).toBeInTheDocument());

    fireEvent.click(screen.getByTestId('how-to-apply-toggle'));
    fireEvent.click(screen.getByTestId('flow-node-3'));
    const subflow = screen.getByTestId('application-subflow');
    expect(subflow).toBeInTheDocument();
    expect(subflow).toHaveTextContent('3.1 Identity & Ration Card Check');
    expect(subflow).toHaveTextContent('BPL / APL Ration Card Number');
    expect(subflow).toHaveTextContent('3.5 Preview, Submit & Generate Card/Slip');

    vi.unstubAllGlobals();
  });

  test('hides reminder form and shows rolling note for rolling schemes', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValueOnce({
        ok: true,
        json: async () => ({
          ...FIXED_DEADLINE_SCHEME,
          deadline_date: null,
          is_rolling: true,
        }),
      })
    );

    renderDetail();
    await waitFor(() => expect(screen.getByTestId('reminder-rolling-note')).toBeInTheDocument());
    expect(screen.queryByTestId('reminder-submit')).not.toBeInTheDocument();

    vi.unstubAllGlobals();
  });
});
