# IVTECH AUTOTUBE

Autonomous YouTube Shorts production platform.

## Current scope
- Next.js control center
- Health endpoint that reports configuration without exposing secrets
- Environment template and secret-safe Git ignore rules
- Production pipeline architecture documented in the dashboard

## Required server-only environment variables
See `.env.example`. Never prefix secrets with `NEXT_PUBLIC_` or commit real `.env` files.

## Run locally
```bash
npm install
npm run dev
```

## Important
This repository is the application source foundation. Trend research, generation, rendering, scheduled workers, YouTube publishing, analytics ingestion, and end-to-end security tests must be implemented and verified before enabling unattended publishing.
