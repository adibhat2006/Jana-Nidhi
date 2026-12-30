import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { I18nextProvider } from 'react-i18next';
import { describe, expect, test, vi } from 'vitest';
import i18n from '../src/i18n';
import Results from '../src/pages/Results';

describe('Results', () => {
  test('hides numeric scores, splits need_info groups, and supports assistant Skip', async () => {
    sessionStorage.setItem(
      'jn_wizard_student',
      JSON.stringify({ answers: { state: 'KA' }, step: 0 })
    );
    sessionStorage.setItem(
      'jn_wizard_student',
      JSON.stringify({ answers: { state: 'KA' }, step: 0 })
    );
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

  test('wishlist toggle saves/unsaves for logged-in user and edit-profile button navigates', async () => {
    localStorage.setItem('jn_user_token', 'tok-1');
    localStorage.setItem(
      'jn_user_profile',
      JSON.stringify({ id: 1, email: 'u@example.org', full_name: 'U' })
    );

    const fetchMock = vi.fn((url, options = {}) => {
      if (url.startsWith('/auth/me')) {
        return Promise.resolve({
          ok: true,
          status: 200,
          json: async () => ({ id: 1, email: 'u@example.org', full_name: 'U' }),
        });
      }
      if (url.startsWith('/reminders/me')) {
        return Promise.resolve({ ok: true, status: 200, json: async () => [] });
      }
      if (url === '/match') {
        return Promise.resolve({
          ok: true,
          status: 200,
          json: async () => ({
            eligible: [
              {
                id: 10,
                code: 'IN_NSP_CSS',
                name: 'Central Sector Scheme',
                level: 'central',
                benefit_type: 'scholarship',
                benefit_kind: 'cash',
                annual_benefit: null,
                deadline: null,
                score: 0.5,
                score_breakdown: {},
                reasons: [],
                is_sample: false,
                verification_status: 'unverified',
                personas: ['student'],
              },
            ],
            need_info: [],
            next_question: null,
            not_eligible_count: 0,
          }),
        });
      }
      if (url === '/reminders' && options.method === 'POST') {
        return Promise.resolve({
          ok: true,
          status: 201,
          json: async () => ({
            id: 55,
            user_id: 1,
            email: 'u@example.org',
            scheme_id: 10,
            remind_on: '2026-12-30',
            channel: 'email',
            sent: false,
          }),
        });
      }
      if (url === '/reminders/55' && options.method === 'DELETE') {
        return Promise.resolve({ ok: true, status: 204 });
      }
      if (url === '/auth/profile' && options.method === 'PUT') {
        return Promise.resolve({
          ok: true,
          status: 200,
          json: async () => ({
            id: 1,
            email: 'u@example.org',
            full_name: 'U',
            persona_code: 'student',
            profile_answers: {},
          }),
        });
      }
      return Promise.resolve({ ok: true, status: 200, json: async () => ({}) });
    });

    vi.stubGlobal('fetch', fetchMock);
    const { AuthProvider } = await import('../src/context/AuthContext');

    render(
      <I18nextProvider i18n={i18n}>
        <AuthProvider>
          <MemoryRouter initialEntries={['/results/student']}>
            <Routes>
              <Route path="/results/:code" element={<Results />} />
              <Route path="/" element={<div data-testid="landing-edit">Landing</div>} />
            </Routes>
          </MemoryRouter>
        </AuthProvider>
      </I18nextProvider>
    );

    const toggleBtn = await screen.findByTestId('wishlist-toggle-IN_NSP_CSS');
    expect(toggleBtn).toHaveTextContent('Save to Wishlist');
    expect(screen.getByText('Rolling / Open — no deadline alert needed')).toBeInTheDocument();

    fireEvent.click(toggleBtn);
    await waitFor(() => expect(toggleBtn).toHaveTextContent('Saved'));

    fireEvent.click(toggleBtn);
    await waitFor(() => expect(toggleBtn).toHaveTextContent('Save to Wishlist'));

    // Save as my profile calls PUT /auth/profile, shows Default profile badge, toast, and View in Profile
    const saveProfileBtn = screen.getByTestId('save-profile-btn');
    expect(saveProfileBtn).toHaveTextContent('Save as Default Profile');
    fireEvent.click(saveProfileBtn);
    await waitFor(() =>
      expect(screen.getByTestId('default-profile-badge')).toHaveTextContent('✓ Default profile')
    );
    expect(screen.getByTestId('saved-profile-toast')).toBeInTheDocument();
    expect(screen.getByTestId('view-in-profile-btn')).toBeInTheDocument();

    fireEvent.click(screen.getByTestId('edit-profile-btn'));
    await waitFor(() => expect(screen.getByTestId('landing-edit')).toBeInTheDocument());

    localStorage.clear();
    vi.unstubAllGlobals();
  });

  test('guest wishlist click opens AuthPromptModal and guest banner hides when dismissed', async () => {
    localStorage.clear();
    sessionStorage.clear();
    sessionStorage.setItem(
      'jn_wizard_student',
      JSON.stringify({ answers: { state: 'KA' }, step: 0 })
    );

    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      status: 200,
      json: async () => ({
        eligible: [
          {
            id: 10,
            code: 'IN_NSP_CSS',
            name: 'Central Sector Scheme',
            level: 'central',
            benefit_type: 'scholarship',
            benefit_kind: 'cash',
            annual_benefit: null,
            deadline: null,
            score: 0.5,
            score_breakdown: {},
            reasons: [],
            is_sample: false,
            verification_status: 'unverified',
            personas: ['student'],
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
            <Route path="/login" element={<div data-testid="login-route">Login</div>} />
          </Routes>
        </MemoryRouter>
      </I18nextProvider>
    );

    const banner = await screen.findByTestId('guest-alert-banner');
    expect(banner).toBeInTheDocument();

    // Dismiss guest banner -> stores flag in sessionStorage and hides banner
    fireEvent.click(screen.getByTestId('guest-banner-close'));
    expect(screen.queryByTestId('guest-alert-banner')).not.toBeInTheDocument();
    expect(sessionStorage.getItem('dismissedAlertBanner')).toBe('true');

    // Guest clicking Save to Wishlist opens AuthPromptModal without calling POST /reminders
    fireEvent.click(screen.getByTestId('wishlist-toggle-IN_NSP_CSS'));
    expect(screen.getByTestId('auth-prompt-modal')).toBeInTheDocument();
    expect(screen.getByText('Sign in to save to Wishlist')).toBeInTheDocument();
    expect(fetchMock.mock.calls.some(([url]) => url === '/reminders')).toBe(false);

    // Clicking Log In saves guest context and navigates to /login
    fireEvent.click(screen.getByTestId('auth-prompt-login'));
    await waitFor(() => expect(screen.getByTestId('login-route')).toBeInTheDocument());
    const pending = JSON.parse(sessionStorage.getItem('jn_pending_guest'));
    expect(pending.persona_code).toBe('student');
    expect(pending.pendingSchemeId).toBe(10);

    vi.unstubAllGlobals();
  });
});
