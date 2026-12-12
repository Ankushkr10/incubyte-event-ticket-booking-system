import { useEffect, useState } from 'react'
import {
  ArrowLeft, ArrowRight, CalendarDays, Check, CheckCircle2, ChevronDown, Clock3,
  Compass, CreditCard, Filter, Flame, LayoutDashboard, LogOut, MapPin,
  Menu, Minus, Plus, Search, ShieldCheck, SlidersHorizontal,
  Sparkles, Ticket, Trash2, Users, X, Zap, Edit3, Heart, CalendarPlus,
  Music2, Trophy, Drama, Mic2, Star, AlertCircle, RefreshCcw,
} from 'lucide-react'

const CATEGORIES = ['all', 'concert', 'conference', 'sports', 'theatre']
const THEMES = {
  concert: { color: '#b78aff', gradient: 'linear-gradient(135deg, #5136a4 0%, #8855c6 54%, #e78abd 100%)', mark: '♫', label: 'LIVE MUSIC' },
  conference: { color: '#8bb7ff', gradient: 'linear-gradient(135deg, #12577a 0%, #387b9d 50%, #9abce4 100%)', mark: '✳', label: 'TECH & IDEAS' },
  sports: { color: '#ffc085', gradient: 'linear-gradient(135deg, #965026 0%, #db805a 53%, #f4bb82 100%)', mark: '✦', label: 'GAME DAY' },
  theatre: { color: '#e9a9f6', gradient: 'linear-gradient(135deg, #76395f 0%, #a94f88 53%, #db92af 100%)', mark: '❋', label: 'ON STAGE' },
}
const EMPTY_FILTERS = { name: '', venue: '', category: 'all', from_date: '', to_date: '', min_price: '', max_price: '' }
const emptyDraft = () => ({ event_code: '', name: '', venue: '', category: 'concert', date_time: '', ticket_price: '499', seats_available: '100', description: '' })

const currency = amount => new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 }).format(Number(amount || 0))
const day = iso => new Date(iso).toLocaleDateString('en-IN', { day: '2-digit', month: 'short' })
const fullDay = iso => new Date(iso).toLocaleDateString('en-IN', { day: 'numeric', month: 'long', year: 'numeric' })
const clock = iso => new Date(iso).toLocaleTimeString('en-IN', { hour: 'numeric', minute: '2-digit' })
const isStarted = iso => new Date(iso).getTime() <= Date.now()
const toLocalInput = iso => {
  const date = new Date(iso)
  return new Date(date.getTime() - date.getTimezoneOffset() * 60000).toISOString().slice(0, 16)
}

async function api(path, token, options = {}) {
  const response = await fetch(path, {
    ...options,
    headers: { ...(options.body ? { 'Content-Type': 'application/json' } : {}), ...(token ? { Authorization: `Bearer ${token}` } : {}), ...options.headers },
  })
  if (response.status === 204) return null
  const data = await response.json().catch(() => null)
  if (!response.ok) {
    const message = typeof data?.detail === 'string' ? data.detail :
      Array.isArray(data?.detail) ? data.detail.map(issue => issue.msg).join('; ') :
      'Something went wrong. Please try again.'
    const error = new Error(message)
    error.status = response.status
    throw error
  }
  return data
}

function Brand({ compact = false }) {
  return <div className="brand-lockup">
    <span className="brand-icon"><Ticket size={22} strokeWidth={2.7} /></span>
    {!compact && <span className="brand-name">ticketly<span className="brand-dot">.</span></span>}
  </div>
}

function Button({ children, className = '', variant = 'primary', ...props }) {
  return <button className={`action-btn action-${variant} ${className}`} {...props}>{children}</button>
}

function AuthScreen({ onLogin, busy, error }) {
  const [mode, setMode] = useState('login')
  const [form, setForm] = useState({ full_name: '', email: '', password: '' })
  const update = e => setForm(previous => ({ ...previous, [e.target.name]: e.target.value }))
  const submit = e => { e.preventDefault(); onLogin(mode, form) }

  return <div className="auth-layout min-h-screen">
    <div className="auth-showcase">
      <div className="auth-top"><Brand /><span className="auth-topline">EXPERIENCES WORTH REMEMBERING</span></div>
      <div className="auth-showcase-content">
        <span className="eyebrow"><Sparkles size={14} /> FOR THE MOMENTS THAT MATTER</span>
        <h1>Life happens<br /><em>out there.</em></h1>
        <p>From the first beat to the final encore. Find your people, discover something new, and make it a night to remember.</p>
        <div className="auth-highlights">
          <div><span className="highlight-emoji">✦</span><strong>Discover</strong><small>Events you’ll love</small></div>
          <div><span className="highlight-emoji">◇</span><strong>Book</strong><small>In just a few clicks</small></div>
          <div><span className="highlight-emoji">↗</span><strong>Experience</strong><small>Make every moment count</small></div>
        </div>
      </div>
      <div className="auth-art"><div className="auth-art-ring"/><div className="auth-art-ticket"><span>THE NEXT BIG THING</span><span>ADMIT ONE ✶</span></div><div className="auth-art-star">✳</div></div>
      <p className="auth-caption">YOUR NEXT STORY STARTS HERE ✳</p>
    </div>
    <div className="auth-form-pane">
      <div className="auth-mobile-brand"><Brand /></div>
      <div className="auth-form-box">
        <div className="auth-form-icon"><Ticket size={25}/></div>
        <span className="subtle-caption">WELCOME TO TICKETLY</span>
        <h2>{mode === 'login' ? 'Good to have you back.' : 'Start making memories.'}</h2>
        <p className="form-description">{mode === 'login' ? 'Sign in to discover your next unforgettable experience.' : 'Create a free account to explore and book incredible events.'}</p>
        <div className="auth-switch"><button className={mode === 'login' ? 'selected' : ''} onClick={() => setMode('login')}>Sign in</button><button className={mode === 'register' ? 'selected' : ''} onClick={() => setMode('register')}>Create account</button></div>
        <form className="auth-form" onSubmit={submit}>
          {mode === 'register' && <label>Full name<input required minLength={2} maxLength={120} name="full_name" placeholder="Your full name" value={form.full_name} onChange={update}/></label>}
          <label>Email address<input required type="email" name="email" autoComplete="email" placeholder="you@example.com" value={form.email} onChange={update}/></label>
          <label>Password<input required type="password" minLength={mode === 'register' ? 8 : 1} name="password" autoComplete={mode === 'login' ? 'current-password' : 'new-password'} placeholder={mode === 'login' ? 'Enter your password' : 'At least 8 characters'} value={form.password} onChange={update}/></label>
          {error && <div className="form-error"><AlertCircle size={16}/>{error}</div>}
          <Button disabled={busy} className="auth-submit">{busy ? 'Please wait…' : mode === 'login' ? 'Sign in to Ticketly' : 'Create my account'}<ArrowRight size={17}/></Button>
        </form>
        <div className="auth-footnote"><ShieldCheck size={15}/> Secure sign-in · Your experiences, your way</div>
      </div>
      <div className="auth-bottom">© {new Date().getFullYear()} Ticketly. Discover. Book. Experience.</div>
    </div>
  </div>
}

function Sidebar({ page, setPage, user, onLogout, mobile, onClose }) {
  const nav = [
    { key: 'explore', title: 'Discover events', Icon: Compass },
    { key: 'bookings', title: 'My bookings', Icon: Ticket },
    ...(user.is_admin ? [{ key: 'admin', title: 'Manage events', Icon: LayoutDashboard }] : []),
  ]
  return <aside className={`sidebar ${mobile ? 'sidebar-mobile' : ''}`}>
    <div className="sidebar-brand"><Brand />{mobile && <button className="icon-only" onClick={onClose}><X size={22}/></button>}</div>
    <div className="sidebar-section-title">MENU</div>
    <nav className="sidebar-nav">{nav.map(({ key, title, Icon }) => <button key={key} className={`sidebar-link ${page === key ? 'active' : ''}`} onClick={() => { setPage(key); onClose?.() }}><Icon size={19}/><span>{title}</span>{page === key && <span className="nav-active-dot"/>}</button>)}</nav>
    <div className="sidebar-filler"/>
    <div className="sidebar-promo"><div className="sidebar-promo-shine">✳</div><span>MAKE MORE<br/>MEMORIES</span><p>Good times are better together.</p><button onClick={() => { setPage('explore'); onClose?.() }}>Explore events <ArrowRight size={14}/></button></div>
    <button className="sidebar-signout" onClick={onLogout}><LogOut size={18}/> Sign out</button>
    <div className="sidebar-mini-footer">© Ticketly {new Date().getFullYear()}</div>
  </aside>
}

function EventPoster({ event, large = false }) {
  const theme = THEMES[event.category.toLowerCase()] || THEMES.concert
  return <div className={`event-poster ${large ? 'event-poster-large' : ''}`} style={{ background: theme.gradient }}>
    <div className="poster-texture"/><div className="poster-orbit poster-orbit-one"/><div className="poster-orbit poster-orbit-two"/>
    <div className="poster-head"><span className="poster-eyebrow">{theme.label}</span><span className="poster-symbol">{theme.mark}</span></div>
    <div className="poster-word">{event.category.toUpperCase()}</div>
    <div className="poster-bottom"><span className="poster-datelabel">{day(event.date_time).toUpperCase()}</span><span className="poster-mini-star">✺</span></div>
  </div>
}

function EventCard({ event, onBook, admin, onEdit, onSeats, onDelete }) {
  const sold = event.seats_available <= 0
  const disabled = sold || isStarted(event.date_time)
  return <article className="event-card">
    <div className="poster-container"><EventPoster event/>{sold && <div className="sold-label">SOLD OUT</div>}</div>
    <div className="event-body">
      <div className="card-meta"><span className="category-pill">{event.category}</span><span className="card-id">#{event.event_code}</span></div>
      <h3>{event.name}</h3>
      <div className="event-info"><CalendarDays size={15}/>{fullDay(event.date_time)} <span className="dot-separator">•</span> {clock(event.date_time)}</div>
      <div className="event-info"><MapPin size={15}/><span className="truncate">{event.venue}</span></div>
      <div className="card-divider"/>
      <div className="event-card-footer"><div><span className="from-label">STARTING FROM</span><div className="price-label">{currency(event.ticket_price)}<small>/ ticket</small></div></div>
        {admin ? <div className="admin-card-actions"><button className="square-button" title="Edit event" aria-label={`Edit ${event.name}`} onClick={() => onEdit(event)}><Edit3 size={17}/></button><button className="square-button" title="Add seats" aria-label={`Add seats to ${event.name}`} onClick={() => onSeats(event)}><Plus size={18}/></button><button className="square-button danger" title="Delete event" aria-label={`Delete ${event.name}`} onClick={() => onDelete(event)}><Trash2 size={16}/></button></div>
        : <button className={`book-card-btn ${disabled ? 'disabled' : ''}`} disabled={disabled} onClick={() => onBook(event)}>{sold ? 'Sold out' : disabled ? 'Started' : 'Book now'} {!disabled && <ArrowRight size={15}/>}</button>}
      </div>
      <div className={`seats-indicator ${event.seats_available < 25 ? 'seats-low' : ''}`}><span className="seat-pulse"/>{sold ? 'No seats available' : `${event.seats_available} seats available`}</div>
    </div>
  </article>
}

function Modal({ children, onClose, className = '' }) {
  useEffect(() => {
    const keydown = e => { if (e.key === 'Escape') onClose() }
    window.addEventListener('keydown', keydown)
    return () => window.removeEventListener('keydown', keydown)
  }, [onClose])
  return <div className="modal-backdrop" onMouseDown={e => { if (e.target === e.currentTarget) onClose() }}><section role="dialog" aria-modal="true" className={`modal-card ${className}`}>{children}</section></div>
}

function BookModal({ event, onClose, onConfirm, busy }) {
  const [tickets, setTickets] = useState(1)
  const max = event.seats_available
  const increase = () => setTickets(value => Math.min(max, value + 1))
  const decrease = () => setTickets(value => Math.max(1, value - 1))
  return <Modal onClose={onClose}><div className="modal-top"><div><span className="subtle-caption">ONE STEP AWAY</span><h2>Make it official.</h2></div><button onClick={onClose} className="icon-only"><X size={21}/></button></div>
    <div className="modal-event-summary"><div className="summary-symbol"><Ticket size={24}/></div><div><strong>{event.name}</strong><span>{fullDay(event.date_time)} · {clock(event.date_time)}</span><small>{event.venue}</small></div></div>
    <div className="ticket-chooser"><div><strong>General admission</strong><span>{currency(event.ticket_price)} per ticket</span></div><div className="qty-controls"><button disabled={tickets === 1 || busy} onClick={decrease} aria-label="Decrease tickets"><Minus size={16}/></button><strong>{tickets}</strong><button disabled={tickets >= max || busy} onClick={increase} aria-label="Increase tickets"><Plus size={16}/></button></div></div>
    <div className="modal-breakdown"><div><span>{currency(event.ticket_price)} × {tickets} {tickets === 1 ? 'ticket' : 'tickets'}</span><span>{currency(Number(event.ticket_price) * tickets)}</span></div><div className="total-row"><strong>Total</strong><strong>{currency(Number(event.ticket_price) * tickets)}</strong></div></div>
    <Button disabled={busy} className="modal-primary" onClick={() => onConfirm(event, tickets)}>{busy ? 'Booking…' : 'Confirm booking'}<ArrowRight size={17}/></Button><p className="modal-footnote"><ShieldCheck size={14}/> Your seat is reserved as soon as you confirm.</p>
  </Modal>
}

function EventFormModal({ editing, onClose, onSave, busy }) {
  const [draft, setDraft] = useState(() => editing ? { ...editing, date_time: toLocalInput(editing.date_time) } : emptyDraft())
  const update = e => setDraft(old => ({ ...old, [e.target.name]: e.target.value }))
  const submit = e => {
    e.preventDefault()
    onSave({ event_code: draft.event_code, name: draft.name, venue: draft.venue, category: draft.category,
      date_time: new Date(draft.date_time).toISOString(), ticket_price: Number(draft.ticket_price),
      seats_available: Number(draft.seats_available), description: draft.description }, editing?.id)
  }
  return <Modal onClose={onClose} className="form-modal"><div className="modal-top"><div><span className="subtle-caption">EVENT MANAGEMENT</span><h2>{editing ? 'Edit event' : 'Create a new event'}</h2></div><button className="icon-only" onClick={onClose}><X size={21}/></button></div>
    <form className="event-form" onSubmit={submit}>
      <div className="form-grid"><label>Event name<input name="name" required minLength={2} value={draft.name} onChange={update} placeholder="Example: Summer Music Fest"/></label><label>Unique event code<input name="event_code" required minLength={2} value={draft.event_code} onChange={update} placeholder="MUSIC-2027"/></label></div>
      <div className="form-grid"><label>Venue<input name="venue" required minLength={2} value={draft.venue} onChange={update} placeholder="City Arena, New Delhi"/></label><label>Category<select name="category" value={draft.category} onChange={update}>{CATEGORIES.filter(category => category !== 'all').map(category => <option key={category} value={category}>{category}</option>)}</select></label></div>
      <div className="form-grid"><label>Date & time<input name="date_time" type="datetime-local" required value={draft.date_time} onChange={update}/></label><label>Ticket price (₹)<input name="ticket_price" type="number" min="0" step="0.01" required value={draft.ticket_price} onChange={update}/></label></div>
      <div className="form-grid"><label>Seats available<input name="seats_available" type="number" min="0" step="1" required value={draft.seats_available} onChange={update}/></label><label>Event type<div className="form-static">Public event <CheckCircle2 size={16}/></div></label></div>
      <label>Description<textarea name="description" rows={3} maxLength={3000} value={draft.description} onChange={update} placeholder="What makes this event special?"/></label>
      <div className="form-actions"><Button type="button" variant="secondary" onClick={onClose}>Cancel</Button><Button disabled={busy}>{busy ? 'Saving…' : editing ? 'Save changes' : 'Create event'}<ArrowRight size={16}/></Button></div>
    </form>
  </Modal>
}

function SeatModal({ event, onClose, onSave, busy }) {
  const [seats, setSeats] = useState(25)
  return <Modal onClose={onClose}><div className="modal-top"><div><span className="subtle-caption">INVENTORY MANAGEMENT</span><h2>Add more seats</h2></div><button className="icon-only" onClick={onClose}><X size={21}/></button></div>
    <p className="modal-support">Increase availability for <strong>{event.name}</strong>. Current seats: {event.seats_available}.</p>
    <label className="modal-label">Additional seats<input type="number" min="1" step="1" value={seats} onChange={e => setSeats(e.target.value)}/></label>
    <Button className="modal-primary" disabled={busy || !Number.isInteger(Number(seats)) || Number(seats) < 1} onClick={() => onSave(event.id, Number(seats))}>{busy ? 'Updating…' : 'Add seats'}<Plus size={17}/></Button>
  </Modal>
}

function Bookings({ bookings, onCancel, busy, onDiscover }) {
  return <div className="content-section">
    <div className="page-intro"><div><span className="subtle-caption">YOUR EXPERIENCES</span><h1>My bookings<span className="title-period">.</span></h1><p>All your plans, one lovely place.</p></div><span className="large-count">{bookings.length} <small>total bookings</small></span></div>
    {bookings.length === 0 ? <div className="empty-state"><span className="empty-icon"><Ticket size={35}/></span><h2>No bookings yet</h2><p>Your next great story is just a ticket away.</p><Button onClick={onDiscover}>Find an event <ArrowRight size={17}/></Button></div> : <div className="booking-list">{bookings.map(booking => {
      const canCancel = booking.status === 'confirmed' && !isStarted(booking.event_date_time)
      return <article className="booking-row" key={booking.id}><div className="booking-thumb"><Ticket size={26}/></div><div className="booking-main"><div className="booking-title-row"><h3>{booking.event_name}</h3><span className={`status-chip ${booking.status}`}><span className="status-dot"/>{booking.status}</span></div><div className="booking-details"><span><CalendarDays size={14}/>{fullDay(booking.event_date_time)}</span><span><MapPin size={14}/>{booking.venue}</span></div><span className="booking-reference">BOOKING #{String(booking.id).padStart(5, '0')} · {booking.tickets} {booking.tickets === 1 ? 'ticket' : 'tickets'}</span></div><div className="booking-right"><strong>{currency(booking.total_price)}</strong>{canCancel && <button disabled={busy} onClick={() => onCancel(booking)} className="cancel-link">Cancel booking</button>}{!canCancel && <span className="booking-muted">{booking.status === 'cancelled' ? 'Tickets returned' : 'Event started'}</span>}</div></article>
    })}</div>}
  </div>
}

function App() {
  const [session, setSession] = useState(() => { try { return JSON.parse(sessionStorage.getItem('ticketly-session') || 'null') } catch { return null } })
  const [page, setPage] = useState('explore')
  const [events, setEvents] = useState([])
  const [bookings, setBookings] = useState([])
  const [filters, setFilters] = useState(EMPTY_FILTERS)
  const [showAdvanced, setShowAdvanced] = useState(false)
  const [loading, setLoading] = useState(false)
  const [busy, setBusy] = useState(false)
  const [authError, setAuthError] = useState('')
  const [toast, setToast] = useState(null)
  const [bookingEvent, setBookingEvent] = useState(null)
  const [editingEvent, setEditingEvent] = useState(null)
  const [seatsEvent, setSeatsEvent] = useState(null)
  const [showMobileNav, setShowMobileNav] = useState(false)
  const [failedLoad, setFailedLoad] = useState(false)
  const token = session?.token
  const user = session?.user

  const notify = (message, kind = 'success') => { setToast({ message, kind }); setTimeout(() => setToast(null), 4600) }
  const logout = () => { sessionStorage.removeItem('ticketly-session'); setSession(null); setEvents([]); setBookings([]); setPage('explore') }

  async function refreshBookings() {
    if (!token) return
    setBookings(await api('/api/bookings/me', token))
  }

  async function refreshEvents(nextFilters = filters) {
    if (!token) return
    const params = new URLSearchParams()
    Object.entries(nextFilters).forEach(([key, value]) => { if (value && value !== 'all') params.append(key, value) })
    setEvents(await api(`/api/events/search${params.toString() ? `?${params}` : ''}`, token))
  }

  useEffect(() => {
    if (!token) return
    let current = true
    api('/api/auth/me', token).then(profile => {
      if (current && profile.email !== user.email) logout()
    }).catch(error => { if (current && error.status === 401) logout() })
    return () => { current = false }
  }, [token])

  useEffect(() => {
    if (!token) return
    let current = true
    const timeout = setTimeout(async () => {
      if (!current) return
      setLoading(true)
      try {
        const params = new URLSearchParams()
        Object.entries(filters).forEach(([key, value]) => { if (value && value !== 'all') params.append(key, value) })
        const result = await api(`/api/events/search${params.toString() ? `?${params}` : ''}`, token)
        if (current) { setEvents(result); setFailedLoad(false) }
      } catch (error) { if (current) { setFailedLoad(true); notify(error.message, 'error') } }
      finally { if (current) setLoading(false) }
    }, filters.name || filters.venue ? 280 : 50)
    return () => { current = false; clearTimeout(timeout) }
  }, [filters, token])

  useEffect(() => { if (token) refreshBookings().catch(err => notify(err.message, 'error')) }, [token])

  async function login(mode, form) {
    setBusy(true); setAuthError('')
    try {
      if (mode === 'register') {
        await api('/api/auth/register', null, { method: 'POST', body: JSON.stringify(form) })
      }
      const data = await api('/api/auth/login', null, { method: 'POST', body: JSON.stringify({ email: form.email, password: form.password }) })
      const value = { token: data.access_token, user: data.user }
      sessionStorage.setItem('ticketly-session', JSON.stringify(value))
      setSession(value)
    } catch (error) { setAuthError(error.message) }
    finally { setBusy(false) }
  }

  async function book(event, tickets) {
    setBusy(true)
    try { await api(`/api/events/${event.id}/book`, token, { method: 'POST', body: JSON.stringify({ tickets }) }); setBookingEvent(null); await Promise.all([refreshEvents(), refreshBookings()]); notify('You’re booked! Your tickets are ready.') }
    catch (error) { notify(error.message, 'error') }
    finally { setBusy(false) }
  }

  async function cancel(booking) {
    if (!window.confirm(`Cancel your booking for ${booking.event_name}? Your ${booking.tickets} ticket(s) will be returned.`)) return
    setBusy(true)
    try { await api(`/api/bookings/${booking.id}/cancel`, token, { method: 'POST' }); await Promise.all([refreshEvents(), refreshBookings()]); notify('Booking cancelled. Seats are available again.') }
    catch (error) { notify(error.message, 'error') }
    finally { setBusy(false) }
  }

  async function saveEvent(payload, id) {
    setBusy(true)
    try {
      await api(id ? `/api/events/${id}` : '/api/events', token, { method: id ? 'PUT' : 'POST', body: JSON.stringify(payload) })
      setEditingEvent(null); await refreshEvents(); notify(id ? 'Event updated successfully.' : 'Your event is live!')
    } catch (error) { notify(error.message, 'error') }
    finally { setBusy(false) }
  }

  async function deleteEvent(event) {
    if (!window.confirm(`Delete "${event.name}"? Events with bookings cannot be deleted.`)) return
    setBusy(true)
    try { await api(`/api/events/${event.id}`, token, { method: 'DELETE' }); await refreshEvents(); notify('Event deleted.') }
    catch (error) { notify(error.message, 'error') }
    finally { setBusy(false) }
  }

  async function addSeats(id, seats) {
    setBusy(true)
    try { await api(`/api/events/${id}/add-seats`, token, { method: 'POST', body: JSON.stringify({ seats }) }); setSeatsEvent(null); await refreshEvents(); notify(`${seats} seats added successfully.`) }
    catch (error) { notify(error.message, 'error') }
    finally { setBusy(false) }
  }

  if (!session) return <AuthScreen onLogin={login} busy={busy} error={authError}/>
  const isAdminPage = page === 'admin' && user.is_admin
  const shownEvents = events
  const totalSeats = events.reduce((total, event) => total + event.seats_available, 0)
  const activeFilters = Object.values(filters).some(value => value && value !== 'all')

  return <div className="app-shell min-h-screen">
    <Sidebar page={page} setPage={setPage} user={user} onLogout={logout} mobile={false}/>
    {showMobileNav && <div className="mobile-nav-overlay" onMouseDown={e => { if (e.target === e.currentTarget) setShowMobileNav(false) }}><Sidebar page={page} setPage={setPage} user={user} onLogout={logout} mobile onClose={() => setShowMobileNav(false)}/></div>}
    <main className="main-pane">
      <header className="topbar"><div className="topbar-left"><button className="mobile-menu icon-only" onClick={() => setShowMobileNav(true)}><Menu size={22}/></button><span className="topbar-kicker"><span className="topbar-dot"/> THE HOME OF LIVE EXPERIENCES</span></div><div className="topbar-right"><span className="topbar-today"><CalendarDays size={15}/>{new Date().toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })}</span><div className="topbar-divider"/><span className="topbar-avatar">{user.full_name.charAt(0).toUpperCase()}</span><div className="topbar-name"><strong>{user.full_name.split(' ')[0]}</strong><small>{user.is_admin ? 'Admin' : 'Member'}</small></div><ChevronDown size={15} className="topbar-caret"/></div></header>
      <div className="main-scroll">
        {page === 'bookings' ? <Bookings bookings={bookings} onCancel={cancel} busy={busy} onDiscover={() => setPage('explore')}/> : <>
          {isAdminPage ? <div className="page-intro admin-heading"><div><span className="subtle-caption">YOUR CONTROL CENTER</span><h1>Manage events<span className="title-period">.</span></h1><p>Create moments, manage capacity, keep the show running.</p></div><Button onClick={() => setEditingEvent('new')}><Plus size={18}/> Create event</Button></div>
          : <section className="hero-banner"><div className="hero-main"><span className="hero-tag"><Zap size={13}/> DISCOVER WHAT’S HAPPENING</span><h1>Find your next<br/><em>great story.</em></h1><p>Concerts that move you. Ideas that inspire. Moments you’ll never forget.</p><a href="#events" className="hero-cta">Explore events <ArrowRight size={18}/></a></div><div className="hero-graphic" aria-hidden="true"><div className="hero-circle circle-one"/><div className="hero-circle circle-two"/><div className="hero-light"/><div className="hero-ticket"><div className="hero-ticket-top"><span>YOUR PASS TO</span><Sparkles size={20}/></div><div className="hero-ticket-main">SOMETHING<br/>AMAZING<span>✳</span></div><div className="hero-ticket-bottom">GENERAL ADMISSION <span>NO. 001</span></div></div></div><div className="hero-bottom-note">✳ GOOD TIMES AHEAD</div></section>}
          <div className="overview-row"><div className="overview-item"><span className="overview-icon violet-icon"><CalendarDays size={20}/></span><div><strong>{events.length}</strong><span>Upcoming events</span></div></div><div className="overview-divider"/><div className="overview-item"><span className="overview-icon coral-icon"><Ticket size={21}/></span><div><strong>{totalSeats.toLocaleString('en-IN')}</strong><span>Seats available</span></div></div><div className="overview-divider"/><div className="overview-item"><span className="overview-icon blue-icon"><Flame size={20}/></span><div><strong>{new Set(events.map(event => event.category)).size}</strong><span>Event categories</span></div></div><div className="overview-mobile-prompt">MAKE MEMORIES <Sparkles size={14}/></div></div>
          <section className="events-section" id="events"><div className="events-header"><div><span className="subtle-caption">{isAdminPage ? 'EVENT INVENTORY' : 'CURATED FOR YOU'}</span><h2>{isAdminPage ? 'All upcoming events' : 'Explore experiences'} <span className="event-count">{shownEvents.length}</span></h2><p>{isAdminPage ? 'Edit, delete, or add seats to upcoming events.' : 'There’s something amazing happening near you.'}</p></div>{!isAdminPage && <div className="events-decorative"><Star size={17} fill="currentColor"/><span>THE GOOD STUFF</span></div>}</div>
            <div className="filter-toolbar"><div className="search-wrapper"><Search size={19}/><input aria-label="Search events by name" placeholder="Search for an event..." value={filters.name} onChange={e => setFilters(old => ({ ...old, name: e.target.value }))}/>{filters.name && <button onClick={() => setFilters(old => ({ ...old, name: '' }))}><X size={16}/></button>}</div><div className="select-wrapper"><Filter size={16}/><select aria-label="Filter by category" value={filters.category} onChange={e => setFilters(old => ({ ...old, category: e.target.value }))}>{CATEGORIES.map(category => <option key={category} value={category}>{category === 'all' ? 'All categories' : category.charAt(0).toUpperCase() + category.slice(1)}</option>)}</select><ChevronDown size={14}/></div><button className={`filters-toggle ${showAdvanced ? 'toggle-active' : ''}`} onClick={() => setShowAdvanced(value => !value)}><SlidersHorizontal size={18}/><span>Filters</span></button></div>
            {showAdvanced && <div className="advanced-filter-grid"><label>Venue<input placeholder="Search by venue" value={filters.venue} onChange={e => setFilters(old => ({ ...old, venue: e.target.value }))}/></label><label>From date<input type="date" value={filters.from_date} onChange={e => setFilters(old => ({ ...old, from_date: e.target.value }))}/></label><label>To date<input type="date" value={filters.to_date} onChange={e => setFilters(old => ({ ...old, to_date: e.target.value }))}/></label><label>Min price (₹)<input type="number" min="0" placeholder="0" value={filters.min_price} onChange={e => setFilters(old => ({ ...old, min_price: e.target.value }))}/></label><label>Max price (₹)<input type="number" min="0" placeholder="Any" value={filters.max_price} onChange={e => setFilters(old => ({ ...old, max_price: e.target.value }))}/></label><button className="reset-filters" onClick={() => setFilters(EMPTY_FILTERS)}>Clear all</button></div>}
            <div className="category-pills">{CATEGORIES.map(category => <button key={category} className={`category-tab ${filters.category === category ? 'selected' : ''}`} onClick={() => setFilters(old => ({ ...old, category }))}>{category === 'all' ? '✦ All events' : category.charAt(0).toUpperCase() + category.slice(1)}</button>)}</div>
            {failedLoad ? <div className="empty-state"><AlertCircle size={28}/><h2>Could not load events</h2><Button onClick={() => refreshEvents().catch(err => notify(err.message, 'error'))}><RefreshCcw size={16}/> Retry</Button></div> : loading && events.length === 0 ? <div className="loading-events"><span className="loading-spinner"/>Loading experiences…</div> : shownEvents.length === 0 ? <div className="empty-state"><span className="empty-icon"><Search size={32}/></span><h2>No events found</h2><p>{activeFilters ? 'Try adjusting your search and filters.' : 'Upcoming events will appear here when an admin creates them.'}</p><Button variant="secondary" onClick={() => setFilters(EMPTY_FILTERS)}>Clear filters <ArrowRight size={16}/></Button></div> : <div className="events-grid">{shownEvents.map(event => <EventCard key={event.id} event={event} admin={isAdminPage} onBook={setBookingEvent} onEdit={setEditingEvent} onSeats={setSeatsEvent} onDelete={deleteEvent}/>)}</div>}
          </section>
        </>}
        <footer className="main-footer"><Brand/><span>Good memories start with a ticket.</span><span>Made for the moments that matter ✳</span></footer>
      </div>
    </main>
    {toast && <div role="status" className={`toast-message ${toast.kind === 'error' ? 'toast-error' : ''}`}>{toast.kind === 'error' ? <AlertCircle size={18}/> : <CheckCircle2 size={18}/>}<span>{toast.message}</span><button onClick={() => setToast(null)} aria-label="Dismiss notification"><X size={15}/></button></div>}
    {bookingEvent && <BookModal key={bookingEvent.id} event={bookingEvent} onClose={() => setBookingEvent(null)} onConfirm={book} busy={busy}/>}
    {editingEvent && <EventFormModal key={editingEvent === 'new' ? 'new' : editingEvent.id} editing={editingEvent === 'new' ? null : editingEvent} onClose={() => setEditingEvent(null)} onSave={saveEvent} busy={busy}/>}
    {seatsEvent && <SeatModal event={seatsEvent} onClose={() => setSeatsEvent(null)} onSave={addSeats} busy={busy}/>}
  </div>
}

export default App
