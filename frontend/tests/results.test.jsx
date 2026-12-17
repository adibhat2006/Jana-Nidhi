import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { I18nextProvider } from 'react-i18next';
import { describe, expect, test, vi } from 'vitest';
import i18n from '../src/i18n';
import Results from '../src/pages/Results';

describe('Results', () => {
  test('renders SAW breakdown and inline Eligibility Assistant re-matches on answer', async () => {
    const fetchMock = vi
      .fn()
      .mockResolvedValueOnce({
        ok: true,
        json: async () => ({
          eligible: [
            {
              id: 1,
              code: 'SMP_GEN_OPEN',
              name: 'SAMPLE: Open Citizen Digital Literacy',
              level: 'private',
              benefit_type: 'training',
              annual_benefit: 5000,
              deadline: null,
              score: 0.37,
              score_breakdown: {
                benefit: 0.5,
                urgency: 0.3,
                ease: 1.0,
                weights: { benefit: 0.35, urgency: 0.4, ease: 0.25 },
              },
              reasons: [],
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
          next_question: {
            code: 'category',
            data_type: 'enum',
            enum_options: ['GEN', 'OBC', 'SC', 'ST'],
            question: 'What is your social category?',
            question_en: 'What is your social category?',
            question_kn: 'ನಿಮ್ಮ ಸಾಮಾಜಿಕ ವರ್ಗ ಯಾವುದು?',
            help: 'Select category',
            display_order: 5,
            is_core: true,
          },
          not_eligible_count: 0,
        }),
      })
      .mockResolvedValueOnce({
        ok: true,
        json: async () => ({
          eligible: [
            {
              id: 2,
              code: 'SMP_STU_STATE_KA',
              name: 'SAMPLE: State Hostel & Tuition Aid',
              level: 'state',
              benefit_type: 'scholarship',
              annual_benefit: 18000,
              deadline: null,
              score: 0.66,
              score_breakdown: {
                benefit: 1.0,
                urgency: 0.3,
                ease: 0.75,
                weights: { benefit: 0.35, urgency: 0.4, ease: 0.25 },
              },
              reasons: ['Belongs to SC, ST, or OBC category'],
              is_sample: true,
            },
          ],
          need_info: [],
          next_question: null,
          not_eligible_count: 0,
        }),
      });

    vi.stubGlobal('fetch', fetchMock);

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
      expect(screen.getByText('SAMPLE: Open Citizen Digital Literacy')).toBeInTheDocument()
    );

    // SAW score and breakdown
    expect(screen.getByTestId('scheme-score-SMP_GEN_OPEN')).toHaveTextContent('Match score: 37%');
    expect(screen.getByText('Benefit value: 0.50 (weight 35%)')).toBeInTheDocument();

    // Inline Eligibility Assistant
    expect(screen.getByTestId('eligibility-assistant')).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'SC' }));
    fireEvent.click(screen.getByTestId('assistant-apply'));

    await waitFor(() =>
      expect(screen.getByText('SAMPLE: State Hostel & Tuition Aid')).toBeInTheDocument()
    );
    expect(fetchMock).toHaveBeenCalledTimes(2);
    expect(JSON.parse(sessionStorage.getItem('jn_wizard_student')).answers.category).toBe('SC');

    vi.unstubAllGlobals();
  });
});
