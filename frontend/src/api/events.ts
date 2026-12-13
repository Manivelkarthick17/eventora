import { apiClient } from './client'
import type { Event, EventFilters, EventInput } from '@/types'

export async function listEvents(signal?: AbortSignal): Promise<Event[]> {
  const response = await apiClient.get<Event[]>('/events', { signal })
  return response.data
}

export async function searchEvents(
  filters: EventFilters,
  signal?: AbortSignal,
): Promise<Event[]> {
  const params = Object.fromEntries(
    Object.entries(filters).filter(([, value]) => value !== undefined && value !== ''),
  )
  const response = await apiClient.get<Event[]>('/events/search', {
    params,
    signal,
  })

  return response.data
}

export async function createEvent(input: EventInput): Promise<Event> {
  const response = await apiClient.post<Event>('/events', input)
  return response.data
}

export async function updateEvent(
  eventId: number,
  input: EventInput,
): Promise<Event> {
  const response = await apiClient.put<Event>(`/events/${eventId}`, input)
  return response.data
}

export async function deleteEvent(eventId: number): Promise<void> {
  await apiClient.delete(`/events/${eventId}`)
}

export async function addEventSeats(
  eventId: number,
  seats: number,
): Promise<Event> {
  const response = await apiClient.post<Event>(`/events/${eventId}/add-seats`, {
    seats,
  })

  return response.data
}

export async function bookEvent(
  eventId: number,
  tickets: number,
): Promise<void> {
  await apiClient.post(`/events/${eventId}/book`, { tickets })
}
