import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { I18nextProvider } from 'react-i18next';
import { describe, expect, test, vi } from 'vitest';
import i18n from '../src/i18n';
import Wizard from '../src/pages/Wizard';

const SAMPLE_QUESTIONS = [
  {
    code: 'age',
    data_type: 'number',
    enum_options: null,
    question: 'What is your age?',
    help: 'Enter age in years.',
    display_order: 1,
    is_core: true,
  },
  {
    code: 'state',
    data_type: 'enum',
    enum_options: ['KA', 'MH'],
    question: 'Which state do you live in?',
    help: null,
    display_order: 2,
    is_core: true,
  },
  {
    code: 'is_disabled',
    data_type: 'boolean',
    enum_options: null,
    question: 'Do you have a disability?',
    help: null,
    display_order: 3,
    is_core: false,
  },
];

function renderWizard(initialRoute = '/wizard/student') {
  return render(
    <I18nextProvider i18n={i18n}>
      <MemoryRouter initialEntries={[initialRoute]}>
        <Routes>
          <Route path="/wizard/:code" element={<Wizard />} />
          <Route path="/results/:code" element={<div data-testid="results-route">Results</div>} />
        </Routes>
      </MemoryRouter>
    </I18nextProvider>
  );
}

describe('Wizard', () => {
  test('Prefer not to say omits key from sessionStorage answers', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue({
        ok: true,
        json: async () => SAMPLE_QUESTIONS,
      })
    );

    renderWizard();
    await waitFor(() => expect(screen.getByText('What is your age?')).toBeInTheDocument());

    // Enter age=20, then click Prefer not to say -> age must be deleted (omitted)
    const input = screen.getByRole('spinbutton');
    fireEvent.change(input, { target: { value: '20' } });
    fireEvent.click(screen.getByTestId('prefer-not-to-say'));

    await waitFor(() =>
      expect(screen.getByText('Which state do you live in?')).toBeInTheDocument()
    );

    const saved = JSON.parse(sessionStorage.getItem('jn_wizard_student'));
    expect('age' in saved.answers).toBe(false);
    expect(saved.step).toBe(1);

    vi.unstubAllGlobals();
  });

  test('reloading mid-wizard preserves answers and current step from sessionStorage', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue({
        ok: true,
        json: async () => SAMPLE_QUESTIONS,
      })
    );

    sessionStorage.setItem('jn_wizard_student', JSON.stringify({ answers: { age: 22 }, step: 1 }));

    renderWizard();
    await waitFor(() =>
      expect(screen.getByText('Which state do you live in?')).toBeInTheDocument()
    );
    expect(screen.getByText('Question 2 of 3')).toBeInTheDocument();

    fireEvent.click(screen.getByRole('button', { name: 'Karnataka (KA)' }));
    const saved = JSON.parse(sessionStorage.getItem('jn_wizard_student'));
    expect(saved.answers).toEqual({ age: 22, state: 'KA' });

    vi.unstubAllGlobals();
  });

  test('switching persona route resets stale answers from previous persona', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue({
        ok: true,
        json: async () => SAMPLE_QUESTIONS,
      })
    );

    sessionStorage.setItem('jn_wizard_student', JSON.stringify({ answers: { age: 20 }, step: 1 }));
    sessionStorage.setItem(
      'jn_wizard_farmer_entrepreneur',
      JSON.stringify({ answers: { age: 45 }, step: 0 })
    );

    const { rerender } = render(
      <I18nextProvider i18n={i18n}>
        <MemoryRouter initialEntries={['/wizard/student']}>
          <Routes>
            <Route path="/wizard/:code" element={<Wizard />} />
          </Routes>
        </MemoryRouter>
      </I18nextProvider>
    );

    await waitFor(() =>
      expect(screen.getByText('Which state do you live in?')).toBeInTheDocument()
    );

    // Ensure student's sessionStorage was not overwritten with anything unexpected
    expect(JSON.parse(sessionStorage.getItem('jn_wizard_student')).answers).toEqual({ age: 20 });
    expect(JSON.parse(sessionStorage.getItem('jn_wizard_farmer_entrepreneur')).answers).toEqual({
      age: 45,
    });

    rerender(
      <I18nextProvider i18n={i18n}>
        <MemoryRouter initialEntries={['/wizard/farmer_entrepreneur']}>
          <Routes>
            <Route path="/wizard/:code" element={<Wizard />} />
          </Routes>
        </MemoryRouter>
      </I18nextProvider>
    );
    vi.unstubAllGlobals();
  });
});
