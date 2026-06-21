import { expect, test } from '@playwright/test'

test('renders the KnowledgeForge landing page', async ({ page }) => {
  await page.goto('/')
  await expect(page.getByRole('heading', { name: 'KnowledgeForge' })).toBeVisible()
  await expect(page.getByRole('link', { name: /view app/i })).toBeVisible()
})
