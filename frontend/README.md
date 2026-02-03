# DrMLlm Frontend

Next.js TypeScript frontend for the DrMLlm platform.

## Setup

1. **Install dependencies**:
```bash
npm install
# or
yarn install
```

2. **Configure environment**:
```bash
cp .env.example .env.local
# Edit .env.local with your configuration
```

3. **Run development server**:
```bash
npm run dev
# or
yarn dev
```

Open [http://localhost:3000](http://localhost:3000) in your browser.

## Project Structure

```
frontend/
├── app/                 # Next.js app directory
│   ├── layout.tsx      # Root layout
│   ├── page.tsx        # Home page
│   └── globals.css     # Global styles
├── components/         # React components
│   ├── Dashboard.tsx   # Main dashboard
│   ├── TenantSelector.tsx
│   └── ModelPlayground.tsx
├── lib/                # Utilities
│   ├── api.ts          # API client
│   └── store.ts        # Zustand store
└── package.json
```

## Features

- Multi-tenant UI with tenant selector
- Dashboard with statistics
- Model playground for LLM chat interface
- Data catalog UI
- Model registry UI
- Deployment management
- Monitoring dashboards

## Development

- **Type checking**: `npm run type-check`
- **Linting**: `npm run lint`
- **Build**: `npm run build`
