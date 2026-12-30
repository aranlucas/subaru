import { expect, test } from '@playwright/test'

// Run against the local Worker with pnpm run dev and pnpm exec playwright test tests/chat.spec.ts.
test('send, restore and clear a service conversation', async ({ page }) => {
  await page.goto('http://localhost:5173/#dashboard')
  const open = page.getByRole('button', { name: 'Ask Roadbook' })
  await open.click()
  const question = page.getByRole('textbox', { name: 'Service question' })
  const users = page.locator('.turn.user')
  const answers = page.locator('.turn.assistant')
  await expect(page.getByRole('button', { name: 'Were my oil changes on time?' })).toBeEnabled()
  await question.fill('When did I last change the rear brake pads?')
  await question.press('Enter')
  await expect(users).toHaveCount(1)
  await expect(answers.locator('.evidence')).toBeVisible()
  await expect(answers.locator('p')).toContainText(/rear brake pads/i)
  await question.fill('How much was that?')
  await question.press('Enter')
  await expect(answers).toHaveCount(2, { timeout: 15000 })
  await expect(answers.last().locator('.evidence')).toContainText(/rear brake pads/i)
  await page.reload()
  await open.click()
  await expect(users).toHaveCount(2, { timeout: 15000 })
  await expect(answers).toHaveCount(2, { timeout: 15000 })
  await page.getByRole('button', { name: 'Clear', exact: true }).click()
  await page.getByRole('button', { name: 'Clear chat' }).click()
  await expect(page.locator('.chat-start')).toBeVisible({ timeout: 15000 })
  await page.reload()
  await open.click()
  await expect(page.locator('.chat-start')).toBeVisible({ timeout: 15000 })
})

test('retrying an interrupted answer keeps one question', async ({ page }) => {
  let interrupted = false
  await page.routeWebSocket('**/agents/roadbook-chat/**', (socket) => {
    const server = socket.connectToServer()
    socket.onMessage((frame) => {
      const request = JSON.parse(frame.toString())
      if (interrupted || request.type !== 'cf_agent_use_chat_request') return server.send(frame)
      interrupted = true
      socket.send(
        JSON.stringify({
          type: 'cf_agent_use_chat_response',
          id: request.id,
          body: 'Interrupted',
          error: true,
          done: true,
        }),
      )
    })
  })
  await page.goto('http://localhost:5173/#dashboard')
  await page.getByRole('button', { name: 'Ask Roadbook' }).click()
  await page.getByRole('button', { name: 'Were my oil changes on time?' }).click()
  await page.getByRole('button', { name: 'Try again' }).click()
  await expect(page.locator('.turn.assistant .evidence')).toBeVisible()
  await expect(page.locator('.turn.user')).toHaveCount(1)
})
