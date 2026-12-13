import { Dialog } from './Dialog'

interface ConfirmDialogProps {
  open: boolean
  title: string
  description: string
  confirmLabel: string
  onClose: () => void
  onConfirm: () => void
  pending?: boolean
  destructive?: boolean
}

export function ConfirmDialog({
  open,
  title,
  description,
  confirmLabel,
  onClose,
  onConfirm,
  pending = false,
  destructive = false,
}: ConfirmDialogProps) {
  return (
    <Dialog open={open} title={title} onClose={onClose} className="confirm-dialog">
      <p className="dialog-copy">{description}</p>
      <div className="dialog-actions">
        <button className="button button-secondary" onClick={onClose} type="button">
          Keep it
        </button>
        <button
          className={`button ${destructive ? 'button-danger' : 'button-primary'}`}
          disabled={pending}
          onClick={onConfirm}
          type="button"
        >
          {pending ? 'Working…' : confirmLabel}
        </button>
      </div>
    </Dialog>
  )
}
