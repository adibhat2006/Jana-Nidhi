import { expect, test } from '@playwright/test';

test('citizen flow: Landing -> Dynamic Wizard -> Results -> inline assistant -> SchemeDetail with language switch', async ({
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

  // Select Student persona -> 7 dynamic questions from GET /questions?persona=student
  await page.getByTestId('persona-card-student').click();
  await expect(page).toHaveURL(/\/wizard\/student/);

  // Q1: gender -> female
  await expect(page.getByText('Question 1 of 7')).toBeVisible();
  await page.getByRole('button', { name: 'female', exact: true }).click();
  await page.getByTestId('wizard-next').click();

  // Q2: state -> KA, reload mid-wizard and verify state persists
  await expect(page.getByText('Question 2 of 7')).toBeVisible();
  await page.getByRole('button', { name: 'KA', exact: true }).click();
  await page.reload();
  await expect(page.getByText('Question 2 of 7')).toBeVisible();
  await page.getByTestId('wizard-next').click();

  // Q3: annual_income -> <= 2,00,000
  await expect(page.getByText('Question 3 of 7')).toBeVisible();
  await page.getByRole('button', { name: '₹1,00,001 – ₹2,00,000' }).click();
  await page.getByTestId('wizard-next').click();

  // Q4: category -> Prefer not to say (so inline assistant prompts for it on Results)
  await expect(page.getByText('Question 4 of 7')).toBeVisible();
  await page.getByTestId('prefer-not-to-say').click();

  // Q5: education_level -> undergraduate
  await expect(page.getByText('Question 5 of 7')).toBeVisible();
  await page.getByRole('button', { name: 'undergraduate', exact: true }).click();
  await page.getByTestId('wizard-next').click();

  // Q6..Q7: skip marks_percent and course_type
  await expect(page.getByText('Question 6 of 7')).toBeVisible();
  await page.getByTestId('prefer-not-to-say').click();
  await expect(page.getByText('Question 7 of 7')).toBeVisible();
  await page.getByTestId('prefer-not-to-say').click();

  // Results page shows inline Eligibility Assistant
  await expect(page).toHaveURL(/\/results\/student/);
  await expect(page.getByTestId('eligibility-assistant')).toBeVisible();

  // Answer inline assistant question (category -> SC) to unlock Karnataka scholarships
  const assistant = page.getByTestId('eligibility-assistant');
  await assistant.getByRole('button', { name: 'SC', exact: true }).click();
  await page.getByTestId('assistant-apply').click();

  // Real Karnataka scheme appears with SAW score
  await expect(page.getByTestId('scheme-card-KA_SSP_POSTMATRIC')).toBeVisible();
  await expect(page.getByTestId('scheme-score-KA_SSP_POSTMATRIC')).toBeVisible();

  // Navigate to SchemeDetail
  await page.getByRole('link', { name: 'View details' }).first().click();
  await expect(page).toHaveURL(/\/schemes\/\d+/);
  await expect(page.getByText('Required Documents')).toBeVisible();
  await expect(page.getByText('Eligibility Criteria')).toBeVisible();
  await expect(page.getByTestId('reminder-section')).toBeVisible();

  // Switch to Kannada on SchemeDetail
  await page.getByRole('combobox').selectOption('kn');
  await expect(page.getByText('ಅಗತ್ಯ ದಾಖಲೆಗಳು')).toBeVisible();
});
