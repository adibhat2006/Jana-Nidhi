import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { I18nextProvider } from 'react-i18next';
import { describe, expect, test, vi } from 'vitest';
import i18n from '../src/i18n';
import AdminDashboard from '../src/pages/AdminDashboard';
import AdminLogin from '../src/pages/AdminLogin';

function renderAdminApp(initialRoute) {
  return render(
    <I18nextProvider i18n={i18n}>
      <MemoryRouter initialEntries={[initialRoute]}>
        <Routes>
          <Route path="/admin/login" element={<AdminLogin />} />
          <Route path="/admin" element={<AdminDashboard />} />
        </Routes>
      </MemoryRouter>
    </I18nextProvider>
  );
}

describe('AdminLogin & AdminDashboard', () => {
  test('AdminLogin stores token on success and shows error on 401', async () => {
    const fetchMock = vi
      .fn()
      .mockResolvedValueOnce({
        ok: false,
        status: 401,
        json: async () => ({ detail: { detail: 'Invalid email or password' } }),
      })
      .mockResolvedValueOnce({
        ok: true,
        json: async () => ({ access_token: 'jwt-token-123', token_type: 'bearer' }),
      })
      .mockResolvedValueOnce({
        ok: true,
        json: async () => [],
      });

    vi.stubGlobal('fetch', fetchMock);
    renderAdminApp('/admin/login');

    fireEvent.change(screen.getByLabelText('Email'), { target: { value: 'admin@example.org' } });
    fireEvent.change(screen.getByLabelText('Password'), { target: { value: 'wrong' } });
    fireEvent.click(screen.getByRole('button', { name: 'Sign in' }));

    await waitFor(() => expect(screen.getByText('Invalid email or password.')).toBeInTheDocument());

    fireEvent.change(screen.getByLabelText('Password'), { target: { value: 'correct' } });
    fireEvent.click(screen.getByRole('button', { name: 'Sign in' }));

    await waitFor(() => expect(screen.getByText('Admin Scheme Manager')).toBeInTheDocument());
    expect(sessionStorage.getItem('jn_admin_token')).toBe('jwt-token-123');

    vi.unstubAllGlobals();
  });

  test('AdminDashboard redirects when unauthenticated and verifies scheme today', async () => {
    renderAdminApp('/admin');
    await waitFor(() => expect(screen.getByText('Admin Sign In')).toBeInTheDocument());

    sessionStorage.setItem('jn_admin_token', 'valid-token');
    const fetchMock = vi
      .fn()
      .mockResolvedValueOnce({
        ok: true,
        json: async () => [
          {
            id: 1,
            code: 'SMP_STU_MERIT',
            name_en: 'SAMPLE: Merit Higher Education Grant',
            name_kn: 'KN',
            description_en: 'D',
            description_kn: 'D',
            level: 'central',
            deadline_date: '2027-03-31',
            is_rolling: false,
            is_sample: true,
            last_verified_on: null,
            rule_count: 3,
          },
        ],
      })
      .mockResolvedValueOnce({
        ok: true,
        json: async () => ({ id: 1, last_verified_on: '2026-12-17' }),
      })
      .mockResolvedValueOnce({
        ok: true,
        json: async () => [
          {
            id: 1,
            code: 'SMP_STU_MERIT',
            name_en: 'SAMPLE: Merit Higher Education Grant',
            name_kn: 'KN',
            description_en: 'D',
            description_kn: 'D',
            level: 'central',
            deadline_date: '2027-03-31',
            is_rolling: false,
            is_sample: true,
            last_verified_on: '2026-12-17',
            rule_count: 3,
          },
        ],
      });

    vi.stubGlobal('fetch', fetchMock);
    renderAdminApp('/admin');

    await waitFor(() =>
      expect(screen.getByText('SAMPLE: Merit Higher Education Grant')).toBeInTheDocument()
    );
    fireEvent.click(screen.getByTestId('verify-SMP_STU_MERIT'));

    await waitFor(() => expect(screen.getByText('Verified: 2026-12-17')).toBeInTheDocument());

    vi.unstubAllGlobals();
  });
});
