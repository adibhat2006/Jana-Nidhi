import { expect, test } from '@playwright/test';

test('citizen flow: Landing -> Wizard -> Results -> inline assistant -> SchemeDetail with language switch', async ({
  page,
}) => {
  await page.setViewportSize({ width: 360, height: 800 });
  await page.goto('/');

  // Landing shows 5 persona cards without horizontal overflow
  await expect(page.getByTestId('persona-card-student')).toBeVisible();
  const overflow = await page.evaluate(
    () => document.documentElement.scrollWidth > document.documentElement.clientWidth
  );
  expect(overflow).toBe(false);

  // Switch language to Hindi and verify UI updates, then switch back to English
  const langSelect = page.getByRole('combobox', { name: /language|भाषा/i });
  await langSelect.selectOption('hi');
  await expect(page.getByText('आप किसके लिए योजनाएँ खोज रहे हैं?')).toBeVisible();
  await langSelect.selectOption('en');
  await expect(page.getByText('Who are you looking for schemes for?')).toBeVisible();

  // Select Student persona
  await page.getByTestId('persona-card-student').click();
  await expect(page).toHaveURL(/\/wizard\/student/);

  // Q1: age=20
  await expect(page.getByText('Question 1 of 10')).toBeVisible();
  await page.getByRole('spinbutton').fill('20');
  await page.getByTestId('wizard-next').click();

  // Q2: gender -> Prefer not to say
  await expect(page.getByText('Question 2 of 10')).toBeVisible();
  await page.getByTestId('prefer-not-to-say').click();

  // Q3: state -> KA, reload mid-wizard
  await expect(page.getByText('Question 3 of 10')).toBeVisible();
  await page.getByRole('button', { name: 'KA' }).click();
  await page.reload();
  await expect(page.getByText('Question 3 of 10')).toBeVisible();
  await page.getByTestId('wizard-next').click();

  // Q4: annual_income -> <= 2,00,000
  await expect(page.getByText('Question 4 of 10')).toBeVisible();
  await page.getByRole('button', { name: '₹1,00,001 – ₹2,00,000' }).click();
  await page.getByTestId('wizard-next').click();

  // Q5..Q10: skip remaining
  for (let i = 5; i <= 10; i++) {
    await expect(page.getByText(`Question ${i} of 10`)).toBeVisible();
    await page.getByTestId('prefer-not-to-say').click();
  }

  // Results page shows SAW score and inline Eligibility Assistant
  await expect(page).toHaveURL(/\/results\/student/);
  await expect(page.getByTestId('scheme-score-SMP_GEN_OPEN')).toBeVisible();
  await expect(page.getByTestId('eligibility-assistant')).toBeVisible();

  // Answer inline assistant question (first chip available) and update matches
  const assistant = page.getByTestId('eligibility-assistant');
  const firstChip = assistant.locator('.choice-chip').first();
  if ((await firstChip.count()) > 0) {
    await firstChip.click();
  } else {
    await assistant.locator('input[type="number"]').fill('85');
  }
  await page.getByTestId('assistant-apply').click();

  // Navigate to SchemeDetail
  await page.getByRole('link', { name: 'View details' }).first().click();
  await expect(page).toHaveURL(/\/schemes\/\d+/);
  await expect(page.getByText('Required Documents')).toBeVisible();
  await expect(page.getByText('Eligibility Criteria')).toBeVisible();

  // Switch to Kannada on SchemeDetail
  await page.getByRole('combobox').selectOption('kn');
  await expect(page.getByText('ಅಗತ್ಯ ದಾಖಲೆಗಳು')).toBeVisible();

  // Verify reminder section is rendered on SchemeDetail and test opt-in on scheme 1 (fixed deadline)
  await page.getByRole('combobox').selectOption('en');
  await page.goto('/schemes/1');
  await expect(page.getByTestId('reminder-section')).toBeVisible();
  const uniqueEmail = `e2e-${Date.now()}@example.org`;
  await page.getByLabel('Email address').fill(uniqueEmail);
  await page.getByTestId('reminder-submit').click();
  await expect(
    page.getByText('Reminder set! We will notify you before the deadline.')
  ).toBeVisible();
});
