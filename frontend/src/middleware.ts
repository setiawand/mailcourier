import { NextResponse } from 'next/server'
import type { NextRequest } from 'next/server'

// Define protected routes
const protectedRoutes = ['/', '/subscribers', '/campaigns', '/lists', '/templates']
const publicRoutes = ['/login']

export function middleware(request: NextRequest) {
  const { pathname } = request.nextUrl
  
  // Check if user has auth token
  const authToken = request.cookies.get('auth-storage')?.value
  let isAuthenticated = false
  
  if (authToken) {
    try {
      const authData = JSON.parse(authToken)
      isAuthenticated = authData.state?.isAuthenticated || false
    } catch (error) {
      // Invalid token format
      isAuthenticated = false
    }
  }
  
  // Redirect authenticated users away from login page
  if (isAuthenticated && publicRoutes.includes(pathname)) {
    return NextResponse.redirect(new URL('/', request.url))
  }
  
  // Redirect unauthenticated users to login page
  if (!isAuthenticated && protectedRoutes.includes(pathname)) {
    return NextResponse.redirect(new URL('/login', request.url))
  }
  
  return NextResponse.next()
}

export const config = {
  matcher: [
    /*
     * Match all request paths except for the ones starting with:
     * - api (API routes)
     * - _next/static (static files)
     * - _next/image (image optimization files)
     * - favicon.ico (favicon file)
     */
    '/((?!api|_next/static|_next/image|favicon.ico).*)',
  ],
}