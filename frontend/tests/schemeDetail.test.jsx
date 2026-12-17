import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { I18nextProvider } from 'react-i18next';
import { describe, expect, test, vi } from 'vitest';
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

function renderDetail() {
  return render(
    <I18nextProvider i18n={i18n}>
      <MemoryRouter initialEntries={['/schemes/1']}>
        <Routes>
          <Route path="/schemes/:id" element={<SchemeDetail />} />
        </Routes>
      </MemoryRouter>
    </I18nextProvider>
  );
}

describe('SchemeDetail', () => {
  test('renders scheme details and handles reminder submit and 409 duplicate', async () => {
    const fetchMock = vi
      .fn()
      .mockResolvedValueOnce({ ok: true, json: async () => FIXED_DEADLINE_SCHEME })
      .mockResolvedValueOnce({
        ok: true,
        json: async () => ({
          id: 1,
          email: 'citizen@example.org',
          scheme_id: 1,
          remind_on: '2027-03-24',
          channel: 'email',
          sent: false,
        }),
      })
      .mockResolvedValueOnce({
        ok: false,
        status: 409,
        json: async () => ({ detail: { detail: 'Duplicate reminder' } }),
      });

    vi.stubGlobal('fetch', fetchMock);
    renderDetail();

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
