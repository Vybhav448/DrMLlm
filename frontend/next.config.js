/** @type {import('next').NextConfig} */
const fs = require('fs')

const nextConfig = {
  reactStrictMode: true,
  output: 'standalone',
  env: {
    NEXT_PUBLIC_API_URL: process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000',
  },
}

// #region agent log
fetch('http://127.0.0.1:7242/ingest/04dc9795-6990-4d39-ae9e-4f439ee7e0ba',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'next.config.js:12',message:'Next config loaded',data:{output:nextConfig.output || null},timestamp:Date.now(),sessionId:'debug-session',runId:'build-run1',hypothesisId:'H1'})}).catch(()=>{});
// #endregion
// #region agent log
fetch('http://127.0.0.1:7242/ingest/04dc9795-6990-4d39-ae9e-4f439ee7e0ba',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'next.config.js:13',message:'Public folder exists',data:{publicExists:fs.existsSync('./public')},timestamp:Date.now(),sessionId:'debug-session',runId:'build-run1',hypothesisId:'H2'})}).catch(()=>{});
// #endregion
// #region agent log
fetch('http://127.0.0.1:7242/ingest/04dc9795-6990-4d39-ae9e-4f439ee7e0ba',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'next.config.js:14',message:'Standalone output expected',data:{standaloneEnabled:nextConfig.output === 'standalone'},timestamp:Date.now(),sessionId:'debug-session',runId:'build-run1',hypothesisId:'H1'})}).catch(()=>{});
// #endregion

module.exports = nextConfig
