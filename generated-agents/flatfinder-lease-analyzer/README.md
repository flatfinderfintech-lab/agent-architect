# FlatFinder — Lease Analyzer

> Reviews lease agreements to identify unfair clauses and tenant rights violations

## Quick Start

```bash
cp .env.example .env.local
# Add your ANTHROPIC_API_KEY to .env.local

npm install
npm run dev
```

Open [http://localhost:3000](http://localhost:3000) in your browser.

## API

### POST /api/agent

Send a message to the Lease Analyzer agent.

**Request**
```json
{ "message": "Your query here" }
```

**Response**
```json
{
  "response": "Agent analysis text",
  "usage": { "input_tokens": 123, "output_tokens": 456 }
}
```

## Configuration

| Variable | Default | Description |
|---|---|---|
| `ANTHROPIC_API_KEY` | required | Your Anthropic API key |
| `AGENT_MODEL` | `claude-opus-4-6` | Claude model ID |
| `AGENT_MAX_TOKENS` | `4096` | Max response tokens |

## Agent Details

| Property | Value |
|---|---|
| Category | legal-analysis |
| Model | claude-opus-4-6 |
| Autonomy | semi-autonomous |
| Max iterations | 15 |
| Timeout | 240s |
| Monthly price | $25/mo |
| Yearly price | $250/yr |

## OpenAPI Upload

Upload `agent-config.yml` to any OpenAPI-compatible platform to register this
agent. The file contains the full system prompt, model settings, and tool
definitions.

## Project Structure

```
flatfinder-lease-analyzer/
├── src/
│   ├── app/
│   │   ├── api/agent/route.ts   # Claude API endpoint
│   │   ├── globals.css
│   │   ├── layout.tsx
│   │   └── page.tsx
│   ├── components/
│   │   └── LeaseAnalyzerChat.tsx  # Main UI component
│   └── lib/
│       └── anthropic.ts         # Anthropic client + config
├── agent-config.yml             # OpenAPI upload config
├── .env.example
├── next.config.js
├── package.json
├── postcss.config.js
├── tailwind.config.js
└── tsconfig.json
```
