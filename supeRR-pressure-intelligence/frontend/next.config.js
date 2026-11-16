/** @type {import('next').NextConfig} */
const nextConfig = {
  eslint: {
    ignoreDuringBuilds: true,
  },
  typescript: {
    // Do not ignore TypeScript errors; rely on ESLint rules being disabled
    ignoreBuildErrors: false,
  },
};
module.exports = nextConfig;
