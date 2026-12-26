import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { I18nextProvider } from 'react-i18next';
import { describe, expect, test, vi } from 'vitest';
import i18n from '../src/i18n';
import Results from '../src/pages/Results';

describe('Results', () => {
  test('hides numeric scores, splits need_info groups, and supports assistant Skip', async () => {
    const fetchMock = vi
      .fn()
      .mockResolvedValueOnce({
        ok: true,
        json: async () => ({
          eligible: [
            {
              id: 1,
              code: 'KA_AB_ARK',
              name: 'Ayushman Bharat – Arogya Karnataka',
              level: 'state',
              benefit_type: 'insurance',
              benefit_kind: 'cover',
              annual_benefit: null,
              deadline: null,
              score: 0.45,
              score_breakdown: {
                benefit: 0.5,
                urgency: 0.3,
                ease: 1.0,
                weights: { benefit: 0.35, urgency: 0.4, ease: 0.25 },
              },
              reasons: [],
              is_sample: false,
              verification_status: 'unverified',
              personas: ['general'],
            },
          ],
          need_info: [
            {
              id: 2,
              code: 'KA_SSP_POSTMATRIC',
              name: 'Karnataka SSP Post-Matric Scholarship',
              missing: ['category', 'education_level'],
              personas: ['student'],
            },
            {
              id: 3,
              code: 'IN_PM_KISAN',
              name: 'PM-KISAN',
              missing: ['farmer_type', 'land_acres'],
              personas: ['farmer_entrepreneur'],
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
              code: 'KA_SSP_POSTMATRIC',
              name: 'Karnataka SSP Post-Matric Scholarship',
              level: 'state',
              benefit_type: 'scholarship',
              benefit_kind: 'cash',
              annual_benefit: null,
              deadline: null,
              score: 0.66,
              score_breakdown: {},
              reasons: ['Belongs to eligible reserved/minority category'],
              is_sample: false,
              verification_status: 'unverified',
              personas: ['student'],
            },
          ],
          need_info: [],
          next_question: {
            code: 'marks_percent',
            data_type: 'number',
            enum_options: null,
            question: 'Marks?',
            question_en: 'Marks?',
            question_kn: 'KN',
            help: null,
            display_order: 7,
            is_core: false,
          },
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
      expect(screen.getByText('Ayushman Bharat – Arogya Karnataka')).toBeInTheDocument()
    );

    // Numeric scores must be hidden in UI
    expect(screen.queryByText(/Match score:/i)).not.toBeInTheDocument();

    // Two need-info groups: primary open, secondary collapsed
    expect(screen.getByTestId('primary-need-info')).toHaveAttribute('open');
    expect(screen.getByTestId('secondary-need-info')).not.toHaveAttribute('open');

    // Answer inline assistant once, then Skip stops further prompts
    fireEvent.click(screen.getByRole('button', { name: 'SC' }));
    fireEvent.click(screen.getByTestId('assistant-apply'));

    await waitFor(() =>
      expect(screen.getByText('Karnataka SSP Post-Matric Scholarship')).toBeInTheDocument()
    );
    expect(screen.getByTestId('eligibility-assistant')).toBeInTheDocument();

    fireEvent.click(screen.getByTestId('assistant-skip'));
    expect(screen.queryByTestId('eligibility-assistant')).not.toBeInTheDocument();

    vi.unstubAllGlobals();
  });
});
