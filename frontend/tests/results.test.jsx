import { render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { I18nextProvider } from 'react-i18next';
import { describe, expect, test, vi } from 'vitest';
import i18n from '../src/i18n';
import Results from '../src/pages/Results';

describe('Results', () => {
  test('renders eligible schemes, need_info section, sample banner, and disclaimer', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue({
        ok: true,
        json: async () => ({
          eligible: [
            {
              id: 1,
              code: 'SMP_STU_MERIT',
              name: 'SAMPLE: Merit Higher Education Grant',
              level: 'central',
              benefit_type: 'scholarship',
              annual_benefit: 30000,
              deadline: '2027-03-31',
              score: 0,
              reasons: ['Annual family income is up to ₹2,50,000'],
              is_sample: true,
            },
          ],
          need_info: [
            {
              id: 2,
              code: 'SMP_STU_STATE_KA',
              name: 'SAMPLE: State Hostel & Tuition Aid',
              missing: ['category'],
            },
          ],
          next_question: null,
          not_eligible_count: 1,
        }),
      })
    );

    render(
      <I18nextProvider i18n={i18n}>
        <MemoryRouter initialEntries={['/results/student']}>
          <Routes>
            <Route path="/results/:code" element={<Results />} />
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
    expect(screen.getByText('1 eligible scheme found')).toBeInTheDocument();
    expect(screen.getByText('Annual family income is up to ₹2,50,000')).toBeInTheDocument();
    expect(screen.getByText('SAMPLE: State Hostel & Tuition Aid')).toBeInTheDocument();
    expect(screen.getByText('Missing: category')).toBeInTheDocument();

    vi.unstubAllGlobals();
  });
});
