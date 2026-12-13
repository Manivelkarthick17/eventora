import axios from 'axios'

type ValidationIssue = {
  msg?: string
}

type ApiErrorDetail = string | ValidationIssue[] | null | undefined

function messageFromDetail(detail: ApiErrorDetail): string | undefined {
  if (typeof detail === 'string') {
    return detail
  }

  if (Array.isArray(detail)) {
    const messages = detail
      .map((issue) => issue.msg)
      .filter((message): message is string => Boolean(message))

    if (messages.length > 0) {
      return [...new Set(messages)].join('. ')
    }
  }

  return undefined
}

export function getApiErrorMessage(error: unknown, fallback: string): string {
  if (axios.isAxiosError<{ detail?: ApiErrorDetail }>(error)) {
    return messageFromDetail(error.response?.data?.detail) ?? error.message ?? fallback
  }

  if (error instanceof Error && error.message) {
    return error.message
  }

  return fallback
}
