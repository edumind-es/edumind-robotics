import { expect, test } from '@playwright/test'
import { mockEdumindApi } from './fixtures'

test.use({ serviceWorkers: 'block' })

test.beforeEach(async ({ page }) => {
  await mockEdumindApi(page)
  await page.addInitScript(() => {
    localStorage.setItem('edumind_robotics_projects', JSON.stringify([{
      id: 'proj_1',
      name: 'Semaforo',
      code: 'display.show(7)',
      createdAt: '2026-01-10T10:00:00.000Z',
      updatedAt: '2026-01-10T10:00:00.000Z',
      platform: 'microbit',
    }]))
  })
  await page.goto('/')
  await page.getByRole('button', { name: /Abrir Laboratorio/ }).click()
  await page.getByRole('button', { name: '📁 Proyectos' }).click()
})

for (const tecla of ['Enter', 'Space']) {
  test(`proyectos: se llega con el tabulador y se abre con ${tecla}`, async ({ page }) => {
    await page.getByRole('button', { name: 'Importar JSON' }).focus()
    await page.keyboard.press('Tab')
    await expect(page.locator(':focus')).toContainText('Semaforo')

    await page.keyboard.press(tecla)

    await expect(page.locator('.projects-panel')).toHaveCount(0)
    await expect(page.locator('.monaco-editor .view-lines').first()).toContainText('display.show(7)')
  })
}

test('proyectos: los botones de actualizar y eliminar dicen a qué proyecto afectan', async ({ page }) => {
  await expect(page.getByRole('button', { name: 'Actualizar «Semaforo» con el código actual' })).toBeVisible()
  await expect(page.getByRole('button', { name: 'Eliminar «Semaforo»' })).toBeVisible()
})
