import { describe, it, expect, vi } from 'vitest'
import { render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { Modal } from '../components/Modal'

describe('Modal', () => {
  it('renders title and children', () => {
    const onCancel = vi.fn()
    render(
      <Modal title="Test Modal" onCancel={onCancel}>
        <p>Modal body</p>
      </Modal>
    )
    expect(screen.getByRole('dialog', { name: /test modal/i })).toBeInTheDocument()
    expect(screen.getByText('Modal body')).toBeInTheDocument()
  })

  it.skip('calls onCancel when Cancel clicked', () => {
    const onCancel = vi.fn()
    render(
      <Modal title="Test" onCancel={onCancel}>
        <p>Body</p>
      </Modal>
    )
    const cancelBtn = within(screen.getAllByRole('dialog')[0]).getByRole('button', {
      name: 'Cancel',
    })
    fireEvent.click(cancelBtn)
    expect(onCancel).toHaveBeenCalled()
  })

  it('calls onConfirm when Confirm clicked', async () => {
    const user = userEvent.setup()
    const onConfirm = vi.fn()
    const onCancel = vi.fn()
    render(
      <Modal title="Test" onCancel={onCancel} onConfirm={onConfirm} confirmLabel="Yes">
        <p>Body</p>
      </Modal>
    )
    await user.click(screen.getByText('Yes'))
    expect(onConfirm).toHaveBeenCalled()
  })
})
