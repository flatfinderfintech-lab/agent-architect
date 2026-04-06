# FlatFinder — Affordability Calculator (Anti-Gatekeeping)

> Calculates true affordability and exposes discriminatory income thresholds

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

Send a message to the Affordability Calculator (Anti-Gatekeeping) agent.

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
| Category | financial-analysis |
| Model | claude-opus-4-6 |
| Autonomy | automated |
| Max iterations | 6 |
| Timeout | 90s |
| Monthly price | $15/mo |
| Yearly price | $150/yr |

## OpenAPI Upload

Upload `agent-config.yml` to any OpenAPI-compatible platform to register this
agent. The file contains the full system prompt, model settings, and tool
definitions.

## Project Structure

```
flatfinder-affordability-calculator-anti-gatekeeping/
├── src/
│   ├── app/
│   │   ├── api/agent/route.ts   # Claude API endpoint
│   │   ├── globals.css
│   │   ├── layout.tsx
│   │   └── page.tsx
│   ├── components/
│   │   └── AffordabilityCalculatorAntiGatekeepingChat.tsx  # Main UI component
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
