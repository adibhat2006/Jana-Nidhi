import { render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { I18nextProvider } from 'react-i18next';
import { describe, expect, test, vi } from 'vitest';
import i18n from '../src/i18n';
import SchemeDetail from '../src/pages/SchemeDetail';

describe('SchemeDetail', () => {
  test('renders scheme details, documents, rules, external links, and banners', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue({
        ok: true,
        json: async () => ({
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
        }),
      })
    );

    render(
      <I18nextProvider i18n={i18n}>
        <MemoryRouter initialEntries={['/schemes/1']}>
          <Routes>
            <Route path="/schemes/:id" element={<SchemeDetail />} />
          </Routes>
        </MemoryRouter>
      </I18nextProvider>
    );

    await waitFor(() =>
      expect(screen.getByText('SAMPLE: Merit Higher Education Grant')).toBeInTheDocument()
    );
    expect(
      screen.getByText('Sample data for demonstration - verify on official portals before applying')
    ).toBeInTheDocument();
    expect(
      screen.getByText(
        'This is a preliminary eligibility guide, not an official government determination.'
      )
    ).toBeInTheDocument();
    expect(screen.getByText('Income Certificate')).toBeInTheDocument();
    expect(screen.getByText('Annual family income is up to ₹2,50,000')).toBeInTheDocument();
    expect(screen.getByRole('link', { name: 'Visit official portal' })).toHaveAttribute(
      'rel',
      'noopener noreferrer'
    );

    vi.unstubAllGlobals();
  });
});
