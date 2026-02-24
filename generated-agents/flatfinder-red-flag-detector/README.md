# FlatFinder — Red Flag Detector

> Identifies scams, problematic landlords, and dangerous lease terms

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

Send a message to the Red Flag Detector agent.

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
| Category | safety-analysis |
| Model | claude-opus-4-6 |
| Autonomy | automated |
| Max iterations | 10 |
| Timeout | 150s |
| Monthly price | $12/mo |
| Yearly price | $120/yr |

## OpenAPI Upload

Upload `agent-config.yml` to any OpenAPI-compatible platform to register this
agent. The file contains the full system prompt, model settings, and tool
definitions.

## Project Structure

```
flatfinder-red-flag-detector/
├── src/
│   ├── app/
│   │   ├── api/agent/route.ts   # Claude API endpoint
│   │   ├── globals.css
│   │   ├── layout.tsx
│   │   └── page.tsx
│   ├── components/
│   │   └── RedFlagDetectorChat.tsx  # Main UI component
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
