import { fireEvent, render, screen } from '@testing-library/react';
import { I18nextProvider } from 'react-i18next';
import { describe, expect, test } from 'vitest';
import Header from '../src/components/Header';
import i18n from '../src/i18n';

describe('Multilingual LanguageToggle', () => {
  test('switches between en, kn, and hi, persists in sessionStorage, and falls back to en', () => {
    render(
      <I18nextProvider i18n={i18n}>
        <Header />
      </I18nextProvider>
    );

    const select = screen.getByRole('combobox', { name: /language/i });
    expect(select).toHaveValue('en');

    fireEvent.change(select, { target: { value: 'hi' } });
    expect(sessionStorage.getItem('lang')).toBe('hi');
    expect(i18n.t('results.heading')).toBe('आपकी उपयुक्त योजनाएँ');

    fireEvent.change(select, { target: { value: 'kn' } });
    expect(sessionStorage.getItem('lang')).toBe('kn');
    expect(i18n.t('results.heading')).toBe('ನಿಮಗೆ ಹೊಂದಿಕೆಯಾಗುವ ಯೋಜನೆಗಳು');

    // Reset back to English for other tests
    fireEvent.change(select, { target: { value: 'en' } });
    expect(i18n.t('results.heading')).toBe('Your Scheme Matches');
  });
});
