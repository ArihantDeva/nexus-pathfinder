import { test, expect } from '@playwright/test';

test('Suez simulation resolves, downloads manifest, and approves', async ({ page }) => {
  await page.goto('/');
  await expect(page.getByRole('heading', { name: /Nexus-SCM/i })).toBeVisible();
  await expect(page.getByText('SHP-TW-802')).toBeVisible();

  await page.getByRole('button', { name: /Simulate Suez Collapse/i }).click();
  await expect(page.getByText(/plan approved/i)).toBeVisible({ timeout: 15000 });
  await expect(page.getByText('SUP-MY-017').first()).toBeVisible();
  await expect(page.getByText('Penang -> Singapore -> Cape Town -> Gibraltar -> Hamburg', { exact: true })).toBeVisible();

  const downloadPromise = page.waitForEvent('download');
  await page.getByRole('link', { name: /Download Manifest/i }).click();
  const download = await downloadPromise;
  expect(download.suggestedFilename()).toContain('manifest');

  await page.getByRole('button', { name: /Approve & Execute/i }).click();
  await expect(page.getByText(/Execution approved/i)).toBeVisible();
});
