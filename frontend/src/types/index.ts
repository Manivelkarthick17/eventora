export type UserRole = 'customer' | 'admin'

export interface User {
  id: number
  name: string
  email: string
  role: UserRole
}

export interface AuthSession {
  access_token: string
  user: User
}

export interface LoginCredentials {
  email: string
  password: string
}

export interface RegistrationDetails extends LoginCredentials {
  name: string
}

export interface Event {
  id: number
  event_code: string
  name: string
  venue: string
  category: string
  event_datetime: string
  ticket_price: number
  available_seats: number
}

export interface EventInput {
  event_code: string
  name: string
  venue: string
  category: string
  event_datetime: string
  ticket_price: number
  available_seats: number
}

export interface EventFilters {
  name?: string
  venue?: string
  category?: string
  date_from?: string
  date_to?: string
  min_price?: number
  max_price?: number
}

export type BookingStatus = 'confirmed' | 'cancelled'

export interface Booking {
  id: number
  user_id: number
  event_id: number
  ticket_count: number
  total_price: number
  booked_at: string
  status: BookingStatus
}

export interface BookingHistory extends Booking {
  event: Event
}
