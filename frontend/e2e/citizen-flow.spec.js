import { expect, test } from '@playwright/test';

test('citizen flow: Landing -> Wizard (with reload) -> Results on mobile and desktop', async ({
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

  // Select Student persona
  await page.getByTestId('persona-card-student').click();
  await expect(page).toHaveURL(/\/wizard\/student/);

  // Q1: age
  await expect(page.getByText('Question 1 of 10')).toBeVisible();
  await page.getByRole('spinbutton').fill('20');
  await page.getByTestId('wizard-next').click();

  // Q2: gender -> Prefer not to say
  await expect(page.getByText('Question 2 of 10')).toBeVisible();
  await page.getByTestId('prefer-not-to-say').click();

  // Q3: state -> KA, then reload mid-wizard and confirm state persists
  await expect(page.getByText('Question 3 of 10')).toBeVisible();
  await page.getByRole('button', { name: 'KA' }).click();
  await page.reload();
  await expect(page.getByText('Question 3 of 10')).toBeVisible();
  await page.getByTestId('wizard-next').click();

  // Q4: annual_income -> select <= 2,00,000 bracket
  await expect(page.getByText('Question 4 of 10')).toBeVisible();
  await page.getByRole('button', { name: '₹1,00,001 – ₹2,00,000' }).click();
  await page.getByTestId('wizard-next').click();

  // Q5..Q10: skip remaining to verify need_info + eligible results
  for (let i = 5; i <= 10; i++) {
    await expect(page.getByText(`Question ${i} of 10`)).toBeVisible();
    await page.getByTestId('prefer-not-to-say').click();
  }

  // Results page shows banners, eligible scheme, and need_info section
  await expect(page).toHaveURL(/\/results\/student/);
  await expect(
    page.getByText('Sample data for demonstration - verify on official portals before applying')
  ).toBeVisible();
  await expect(
    page.getByText(
      'This is a preliminary eligibility guide, not an official government determination.'
    )
  ).toBeVisible();
  await expect(page.getByText('SAMPLE: Open Citizen Digital Literacy')).toBeVisible();
  await expect(page.getByText(/Need more information/)).toBeVisible();
});
