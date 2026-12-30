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
    fireEvent.click(screen.getByTestId('profile-drawer-trigger'));
    expect(screen.getByTestId('profile-drawer')).toBeInTheDocument();
    expect(screen.getByTestId('nav-my-profile')).toHaveTextContent('My Profile');
    expect(screen.getByTestId('nav-history')).toHaveTextContent('History');
    expect(screen.getByTestId('nav-my-wishlist')).toHaveTextContent('My Wishlist');
    expect(screen.getByTestId('nav-change-persona')).toHaveTextContent('Check for Someone Else');
    expect(screen.queryByTestId('drawer-saved-profile-card')).not.toBeInTheDocument();
    expect(screen.queryByTestId('drawer-history-section')).not.toBeInTheDocument();
  });

  test('Returning user with saved profile redirects straight to /results/:code on login', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue({
        ok: true,
        status: 200,
        json: async () => ({
          access_token: 'user-jwt-returning',
          token_type: 'bearer',
          user: {
            id: 2,
            email: 'ret@example.org',
            full_name: 'Kiran',
            preferred_lang: 'en',
            persona_code: 'student',
            profile_answers: { state: 'KA', age: 20 },
          },
        }),
      })
    );

    render(
      <I18nextProvider i18n={i18n}>
        <AuthProvider>
          <MemoryRouter initialEntries={[{ pathname: '/login', state: { from: '/reminders' } }]}>
            <Routes>
              <Route path="/login" element={<Login />} />
              <Route path="/reminders" element={<div data-testid="wishlist-route">Wishlist</div>} />
              <Route
                path="/results/:code"
                element={<div data-testid="student-results-route">Student Results</div>}
              />
            </Routes>
          </MemoryRouter>
        </AuthProvider>
      </I18nextProvider>
    );

    fireEvent.change(screen.getByLabelText('Email address'), {
      target: { value: 'ret@example.org' },
    });
    fireEvent.change(screen.getByLabelText('Password'), { target: { value: 'secret123' } });
    fireEvent.click(screen.getByRole('button', { name: 'Sign in' }));

    await waitFor(() => expect(screen.getByTestId('student-results-route')).toBeInTheDocument());
    expect(screen.queryByTestId('wishlist-route')).not.toBeInTheDocument();
    const saved = JSON.parse(sessionStorage.getItem('jn_wizard_student'));
    expect(saved.answers).toEqual({ state: 'KA', age: 20 });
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

  test('Phone OTP login sends OTP, verifies, and redirects returning user', async () => {
    const fetchMock = vi.fn((url) => {
      if (url === '/auth/phone/request-otp') {
        return Promise.resolve({
          ok: true,
          status: 200,
          json: async () => ({
            sent: true,
            phone_number: '+919876543210',
            expires_in_seconds: 300,
          }),
        });
      }
      if (url === '/auth/phone/verify-otp') {
        return Promise.resolve({
          ok: true,
          status: 200,
          json: async () => ({
            access_token: 'phone-jwt-999',
            token_type: 'bearer',
            user: {
              id: 5,
              email: null,
              phone_number: '+919876543210',
              full_name: 'Ramesh',
              preferred_lang: 'en',
              preferred_channel: 'sms',
              persona_code: 'farmer_entrepreneur',
              profile_answers: { state: 'KA' },
            },
          }),
        });
      }
      return Promise.resolve({ ok: true, status: 200, json: async () => ({}) });
    });

    vi.stubGlobal('fetch', fetchMock);

    render(
      <I18nextProvider i18n={i18n}>
        <AuthProvider>
          <MemoryRouter initialEntries={['/login']}>
            <Routes>
              <Route path="/login" element={<Login />} />
              <Route
                path="/results/:code"
                element={<div data-testid="farmer-results-route">Farmer Results</div>}
              />
            </Routes>
          </MemoryRouter>
        </AuthProvider>
      </I18nextProvider>
    );

    fireEvent.click(screen.getByRole('tab', { name: 'Use Phone (OTP)' }));
    fireEvent.change(screen.getByLabelText('10-digit mobile number'), {
      target: { value: '9876543210' },
    });
    fireEvent.click(screen.getByRole('button', { name: 'Send OTP' }));

    await waitFor(() =>
      expect(screen.getByText('Enter the 6-digit OTP sent to +919876543210')).toBeInTheDocument()
    );
    fireEvent.change(screen.getByLabelText('6-digit OTP'), { target: { value: '123456' } });
    fireEvent.click(screen.getByRole('button', { name: 'Verify & Continue' }));

    await waitFor(() => expect(screen.getByTestId('farmer-results-route')).toBeInTheDocument());
    expect(localStorage.getItem('jn_user_token')).toBe('phone-jwt-999');
  });

  test('Change Persona in Header navigates to / without redirecting back or logging out', async () => {
    const Landing = (await import('../src/pages/Landing')).default;
    localStorage.setItem('jn_user_token', 'tok-keep');
    localStorage.setItem(
      'jn_user_profile',
      JSON.stringify({
        id: 1,
        email: 'u@example.org',
        full_name: 'Asha',
        persona_code: 'student',
        profile_answers: { state: 'KA' },
      })
    );

    vi.stubGlobal(
      'fetch',
      vi.fn((url) => {
        if (url === '/auth/me') {
          return Promise.resolve({
            ok: true,
            status: 200,
            json: async () => ({
              id: 1,
              email: 'u@example.org',
              full_name: 'Asha',
              persona_code: 'student',
              profile_answers: { state: 'KA' },
            }),
          });
        }
        if (url.startsWith('/personas')) {
          return Promise.resolve({
            ok: true,
            status: 200,
            json: async () => [
              { id: 1, code: 'student', name: 'Student', name_en: 'Student', name_kn: 'ವಿದ್ಯಾರ್ಥಿ' },
            ],
          });
        }
        return Promise.resolve({ ok: true, status: 200, json: async () => ({}) });
      })
    );

    render(
      <I18nextProvider i18n={i18n}>
        <AuthProvider>
          <MemoryRouter initialEntries={['/reminders']}>
            <Header />
            <Routes>
              <Route path="/" element={<Landing />} />
              <Route path="/reminders" element={<div>Wishlist Page</div>} />
              <Route
                path="/results/:code"
                element={<div data-testid="unexpected-redirect">Results</div>}
              />
            </Routes>
          </MemoryRouter>
        </AuthProvider>
      </I18nextProvider>
    );

    fireEvent.click(await screen.findByTestId('profile-drawer-trigger'));
    const changeBtn = await screen.findByTestId('nav-change-persona');
    fireEvent.click(changeBtn);

    await waitFor(() =>
      expect(screen.getByText('Who are you looking for schemes for?')).toBeInTheDocument()
    );
    expect(screen.queryByTestId('unexpected-redirect')).not.toBeInTheDocument();
    expect(localStorage.getItem('jn_user_token')).toBe('tok-keep');
  });

  test('Profile page renders My Matches by Persona grid from history', async () => {
    sessionStorage.clear();
    localStorage.setItem('jn_user_token', 'tok-matches');
    localStorage.setItem(
      'jn_user_profile',
      JSON.stringify({
        id: 1,
        email: 'u@example.org',
        full_name: 'Asha',
      })
    );

    vi.stubGlobal(
      'fetch',
      vi.fn((url) => {
        if (url === '/auth/me') {
          return Promise.resolve({
            ok: true,
            status: 200,
            json: async () => ({
              id: 1,
              email: 'u@example.org',
              full_name: 'Asha',
            }),
          });
        }
        if (url.startsWith('/personas')) {
          return Promise.resolve({
            ok: true,
            status: 200,
            json: async () => [
              { id: 1, code: 'student', name: 'Student', name_en: 'Student', name_kn: 'ವಿದ್ಯಾರ್ಥಿ' },
              {
                id: 2,
                code: 'employee',
                name: 'Employee / Worker',
                name_en: 'Employee / Worker',
                name_kn: 'ಉದ್ಯೋಗಿ',
              },
            ],
          });
        }
        if (url === '/history') {
          return Promise.resolve({
            ok: true,
            status: 200,
            json: async () => [
              {
                id: 10,
                persona_code: 'student',
                profile_answers: { state: 'KA', annual_income: 150000 },
                match_count: 6,
                label: 'Student · KA',
                created_at: '2026-12-30T10:00:00Z',
              },
            ],
          });
        }
        return Promise.resolve({ ok: true, status: 200, json: async () => ({}) });
      })
    );

    const Profile = (await import('../src/pages/Profile')).default;
    render(
      <I18nextProvider i18n={i18n}>
        <AuthProvider>
          <MemoryRouter initialEntries={['/profile']}>
            <Routes>
              <Route path="/profile" element={<Profile />} />
              <Route
                path="/results/:code"
                element={<div data-testid="my-matches-results">Student Matches</div>}
              />
            </Routes>
          </MemoryRouter>
        </AuthProvider>
      </I18nextProvider>
    );

    const stuCard = await screen.findByTestId('profile-persona-card-student');
    expect(stuCard).toHaveTextContent('6 matches');
    const empCard = screen.getByTestId('profile-persona-card-employee');
    expect(empCard).toHaveTextContent('Nothing searched yet');
    expect(screen.getByTestId('profile-persona-search-employee')).toHaveTextContent('Search Now');

    fireEvent.click(screen.getByTestId('profile-persona-view-student'));
    await waitFor(() => expect(screen.getByTestId('my-matches-results')).toBeInTheDocument());
    const saved = JSON.parse(sessionStorage.getItem('jn_wizard_student'));
    expect(saved.answers).toEqual({ state: 'KA', annual_income: 150000 });
  });

  test('History page lists past searches, opens matches, and deletes entry', async () => {
    localStorage.setItem('jn_user_token', 'tok-hist');
    localStorage.setItem(
      'jn_user_profile',
      JSON.stringify({ id: 1, email: 'u@example.org', full_name: 'Asha' })
    );

    vi.stubGlobal(
      'fetch',
      vi.fn((url, options = {}) => {
        if (url === '/auth/me') {
          return Promise.resolve({
            ok: true,
            status: 200,
            json: async () => ({ id: 1, email: 'u@example.org', full_name: 'Asha' }),
          });
        }
        if (url === '/history' && (!options.method || options.method === 'GET')) {
          return Promise.resolve({
            ok: true,
            status: 200,
            json: async () => [
              {
                id: 99,
                persona_code: 'employee',
                profile_answers: { state: 'KA', age: 30 },
                match_count: 3,
                label: 'Employee / Worker · KA · Age 30',
                created_at: '2026-12-30T10:00:00Z',
              },
            ],
          });
        }
        if (url === '/history/99' && options.method === 'DELETE') {
          return Promise.resolve({ ok: true, status: 204 });
        }
        return Promise.resolve({ ok: true, status: 200, json: async () => ({}) });
      })
    );

    const History = (await import('../src/pages/History')).default;
    render(
      <I18nextProvider i18n={i18n}>
        <AuthProvider>
          <MemoryRouter initialEntries={['/history']}>
            <Routes>
              <Route path="/history" element={<History />} />
              <Route
                path="/results/:code"
                element={<div data-testid="history-results-route">History Results</div>}
              />
            </Routes>
          </MemoryRouter>
        </AuthProvider>
      </I18nextProvider>
    );

    const card = await screen.findByTestId('history-card-99');
    expect(card).toHaveTextContent('3 eligible schemes');

    fireEvent.click(screen.getByTestId('delete-history-99'));
    await waitFor(() => expect(screen.queryByTestId('history-card-99')).not.toBeInTheDocument());
    expect(
      screen.getByText('No search history yet. Start a search to see past results here.')
    ).toBeInTheDocument();
  });

  test('Logout clears auth and wizard sessionStorage and redirects to /', async () => {
    localStorage.setItem('jn_user_token', 'tok-logout');
    localStorage.setItem(
      'jn_user_profile',
      JSON.stringify({ id: 1, email: 'u@example.org', full_name: 'Asha', persona_code: 'student' })
    );
    sessionStorage.setItem(
      'jn_wizard_student',
      JSON.stringify({ answers: { state: 'KA' }, step: 0 })
    );

    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue({
        ok: true,
        status: 200,
        json: async () => ({ id: 1, email: 'u@example.org', full_name: 'Asha' }),
      })
    );

    const replaceMock = vi.fn();
    vi.stubGlobal('location', { ...window.location, replace: replaceMock });

    render(
      <I18nextProvider i18n={i18n}>
        <AuthProvider>
          <MemoryRouter initialEntries={['/results/student']}>
            <Header />
            <Routes>
              <Route path="/" element={<div data-testid="landing-after-logout">Landing</div>} />
              <Route path="/results/:code" element={<div>Stale Results</div>} />
            </Routes>
          </MemoryRouter>
        </AuthProvider>
      </I18nextProvider>
    );

    fireEvent.click(await screen.findByTestId('profile-drawer-trigger'));
    const logoutBtn = await screen.findByTestId('nav-logout');
    fireEvent.click(logoutBtn);

    await waitFor(() => expect(replaceMock).toHaveBeenCalledWith('/'));
    expect(localStorage.getItem('jn_user_token')).toBeNull();
    expect(localStorage.getItem('jn_user_profile')).toBeNull();
    expect(sessionStorage.getItem('jn_wizard_student')).toBeNull();
  });
});
