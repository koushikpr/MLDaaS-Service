# MLDaaS Frontend

Modern Next.js frontend for MLDaaS (Machine Learning Data as a Service).

## Features

- 🎨 **Modern UI** - Clean, professional interface inspired by Vercel, Airbyte, and WandB
- 📊 **Dashboard** - Overview of projects, runs, and metrics
- 📁 **Projects Management** - Create and manage ML projects
- 🏃 **Runs Tracking** - Track ML experiment runs with status and filtering
- 📈 **Metrics Visualization** - Interactive charts for experiment metrics
- 🎯 **Tab Navigation** - Organized interface with sidebar and tabs
- 🔍 **Search & Filter** - Powerful search and filtering capabilities

## Tech Stack

- **Framework**: Next.js 14 (App Router)
- **Language**: TypeScript
- **Styling**: Tailwind CSS
- **Charts**: Recharts
- **Icons**: Lucide React
- **HTTP Client**: Axios

## Getting Started

### Prerequisites

- Node.js 18+ 
- npm or yarn

### Installation

1. Install dependencies:
```bash
npm install
```

2. Set up environment variables:
```bash
cp env.example .env.local
```

Edit `.env.local` and set your API URL:
```
NEXT_PUBLIC_API_URL=http://localhost:8000
```

3. Run the development server:
```bash
npm run dev
```

Open [http://localhost:3000](http://localhost:3000) in your browser.

## Project Structure

```
frontend/
├── src/
│   ├── app/              # Next.js app directory (pages)
│   ├── components/       # React components
│   │   ├── layout/      # Layout components (Sidebar, Header)
│   │   ├── dashboard/   # Dashboard components
│   │   ├── projects/    # Projects page components
│   │   ├── runs/        # Runs page components
│   │   └── metrics/     # Metrics visualization components
│   ├── lib/             # Utilities and API client
│   ├── types/           # TypeScript type definitions
│   └── hooks/           # Custom React hooks
├── public/              # Static assets
└── package.json
```

## Building for Production

```bash
npm run build
npm start
```

## Docker Deployment

```bash
docker build -t mldaas-frontend .
docker run -p 3000:3000 mldaas-frontend
```

## Features Overview

### Dashboard
- Overview statistics (projects, runs, active/completed)
- Recent runs and projects
- Quick access to key metrics

### Projects
- Create, view, edit, and delete projects
- Search and filter projects
- Project cards with descriptions

### Runs
- Tab-based filtering (All, Running, Completed, Failed)
- Table view with sorting
- Project filtering
- Search functionality
- Run status indicators

### Metrics
- Interactive line charts
- Filter by run and metric name
- Real-time metric visualization
- Multiple metric comparison

## API Integration

The frontend connects to the MLDaaS backend API. Make sure the backend is running and accessible at the URL specified in `NEXT_PUBLIC_API_URL`.

## Development

- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm run start` - Start production server
- `npm run lint` - Run ESLint

## Deployment

This frontend is designed to be deployed as part of a Kubernetes cluster alongside:
- Backend API service
- PostgreSQL database
- Redis cache

See deployment documentation for Kubernetes/Helm charts.
