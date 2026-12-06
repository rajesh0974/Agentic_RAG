# Agentic RAG frontend

This directory contains the Next.js frontend for Agentic RAG. Install Node.js 20 or newer, then run from `frontend/`:

```sh
npm install
```

Copy `.env.example` to `.env.local` and set `NEXT_PUBLIC_API_URL` to the backend URL. The example points to `http://localhost:8000`. Start the backend separately; see the [project README](../README.md).

```sh
npm run dev
```

Open http://localhost:3000. The main page is `src/app/page.js`.

To build and start the production frontend:

```sh
npm run build
npm start
```