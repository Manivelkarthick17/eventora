import { apiClient } from './client'
import type { Booking, BookingHistory } from '@/types'

export async function listMyBookings(): Promise<BookingHistory[]> {
  const response = await apiClient.get<BookingHistory[]>('/bookings/me')
  return response.data
}

export async function cancelBooking(bookingId: number): Promise<Booking> {
  const response = await apiClient.post<Booking>(
    `/bookings/${bookingId}/cancel`,
  )

  return response.data
}
