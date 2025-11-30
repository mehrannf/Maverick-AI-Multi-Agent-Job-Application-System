/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  async rewrites() {
    return [
      {
        source: '/api/:path*',
        destination: 'http://localhost:8000/api/:path*', // Proxy to Backend
      },
      {
        source: '/chat',
        destination: 'http://localhost:8000/chat', // Proxy chat endpoint
      },
      {
        source: '/health',
        destination: 'http://localhost:8000/health', // Proxy health endpoint
      },
    ]
  },
}

module.exports = nextConfig

