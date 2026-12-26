import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { I18nextProvider } from 'react-i18next';
import { afterEach, describe, expect, test, vi } from 'vitest';
import Header from '../src/components/Header';
import { AuthProvider } from '../src/context/AuthContext';
import i18n from '../src/i18n';
import Login from '../src/pages/Login';
import Signup from '../src/pages/Signup';

describe('Citizen Auth (Login & Signup)', () => {
  afterEach(() => {
    localStorage.clear();
    vi.unstubAllGlobals();
  });

  test('Login stores token/user in localStorage and updates Header', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue({
        ok: true,
        status: 200,
        json: async () => ({
          access_token: 'user-jwt-123',
          token_type: 'bearer',
          user: { id: 1, email: 'asha@example.org', full_name: 'Asha', preferred_lang: 'en' },
        }),
      })
    );

    render(
      <I18nextProvider i18n={i18n}>
        <AuthProvider>
          <MemoryRouter initialEntries={['/login']}>
            <Header />
            <Routes>
              <Route path="/login" element={<Login />} />
              <Route path="/" element={<div data-testid="home-route">Home</div>} />
            </Routes>
          </MemoryRouter>
        </AuthProvider>
      </I18nextProvider>
    );

    fireEvent.change(screen.getByLabelText('Email address'), {
      target: { value: 'asha@example.org' },
    });
    fireEvent.change(screen.getByLabelText('Password'), { target: { value: 'secret123' } });
    fireEvent.click(screen.getByRole('button', { name: 'Sign in' }));

    await waitFor(() => expect(screen.getByTestId('home-route')).toBeInTheDocument());
    expect(localStorage.getItem('jn_user_token')).toBe('user-jwt-123');
    expect(screen.getByText('My Reminders')).toBeInTheDocument();
  });

  test('Signup displays 409 duplicate email error', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue({
        ok: false,
        status: 409,
        json: async () => ({ detail: { detail: 'Email exists', code: 'EMAIL_EXISTS' } }),
      })
    );

    render(
      <I18nextProvider i18n={i18n}>
        <AuthProvider>
          <MemoryRouter initialEntries={['/signup']}>
            <Routes>
              <Route path="/signup" element={<Signup />} />
            </Routes>
          </MemoryRouter>
        </AuthProvider>
      </I18nextProvider>
    );

    fireEvent.change(screen.getByLabelText('Full name'), { target: { value: 'Asha' } });
    fireEvent.change(screen.getByLabelText('Email address'), {
      target: { value: 'asha@example.org' },
    });
    fireEvent.change(screen.getByLabelText('Password'), { target: { value: 'secret123' } });
    fireEvent.click(screen.getByRole('button', { name: 'Create account' }));

    await waitFor(() => expect(screen.getByRole('alert')).toBeInTheDocument());
    expect(screen.getByText('An account with this email already exists.')).toBeInTheDocument();
  });
});
