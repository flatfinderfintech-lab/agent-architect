#!/usr/bin/env python3
"""
FlatFinder Agent Architect Batch Processor
Reads agents_config.yaml and generates 5 complete Next.js microservices,
one per FlatFinder agent. Each microservice includes 14 files, a ZIP archive,
and a final batch_report.json summary.
"""

import os
import json
import yaml
import zipfile
import shutil
from datetime import datetime, timezone
from pathlib import Path


# ---------------------------------------------------------------------------
# Template helpers
# ---------------------------------------------------------------------------

def slugify(name: str) -> str:
    return name.lower().replace(" ", "-").replace("(", "").replace(")", "").replace("/", "-")


def pascal_case(name: str) -> str:
    return "".join(word.capitalize() for word in name.replace("-", " ").replace("(", "").replace(")", "").split())


# ---------------------------------------------------------------------------
# File generators  (14 files per agent)
# ---------------------------------------------------------------------------

def gen_package_json(agent: dict) -> str:
    slug = slugify(agent["name"])
    return json.dumps({
        "name": f"flatfinder-{slug}",
        "version": "1.0.0",
        "private": True,
        "scripts": {
            "dev": "next dev",
            "build": "next build",
            "start": "next start",
            "lint": "next lint"
        },
        "dependencies": {
            "@anthropic-ai/sdk": "^0.27.0",
            "next": "14.2.3",
            "react": "^18",
            "react-dom": "^18"
        },
        "devDependencies": {
            "@types/node": "^20",
            "@types/react": "^18",
            "@types/react-dom": "^18",
            "autoprefixer": "^10.0.1",
            "eslint": "^8",
            "eslint-config-next": "14.2.3",
            "postcss": "^8",
            "tailwindcss": "^3.3.0",
            "typescript": "^5"
        }
    }, indent=2)


def gen_next_config() -> str:
    return """\
/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
}

module.exports = nextConfig
"""


def gen_tsconfig() -> str:
    return json.dumps({
        "compilerOptions": {
            "target": "es5",
            "lib": ["dom", "dom.iterable", "esnext"],
            "allowJs": True,
            "skipLibCheck": True,
            "strict": True,
            "noEmit": True,
            "esModuleInterop": True,
            "module": "esnext",
            "moduleResolution": "bundler",
            "resolveJsonModule": True,
            "isolatedModules": True,
            "jsx": "preserve",
            "incremental": True,
            "plugins": [{"name": "next"}],
            "paths": {"@/*": ["./src/*"]}
        },
        "include": ["next-env.d.ts", "**/*.ts", "**/*.tsx", ".next/types/**/*.ts"],
        "exclude": ["node_modules"]
    }, indent=2)


def gen_tailwind_config(agent: dict) -> str:
    return """\
import type { Config } from 'tailwindcss'

const config: Config = {
  content: [
    './src/pages/**/*.{js,ts,jsx,tsx,mdx}',
    './src/components/**/*.{js,ts,jsx,tsx,mdx}',
    './src/app/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  theme: {
    extend: {},
  },
  plugins: [],
}
export default config
"""


def gen_postcss_config() -> str:
    return """\
module.exports = {
  plugins: {
    tailwindcss: {},
    autoprefixer: {},
  },
}
"""


def gen_env_example(agent: dict) -> str:
    return f"""\
# FlatFinder {agent['name']} — Environment Variables
ANTHROPIC_API_KEY=your_anthropic_api_key_here

# Optional: override default model
AGENT_MODEL={agent['configuration']['model']}
AGENT_MAX_TOKENS=4096
"""


def gen_app_page(agent: dict) -> str:
    component = pascal_case(agent["name"])
    return f"""\
import {component}Chat from '@/components/{component}Chat'

export default function Home() {{
  return (
    <main className="min-h-screen bg-gray-50">
      <div className="container mx-auto px-4 py-8">
        <div className="mb-8 text-center">
          <h1 className="text-3xl font-bold text-gray-900">{agent['name']}</h1>
          <p className="mt-2 text-gray-600">{agent['description']}</p>
        </div>
        <{component}Chat />
      </div>
    </main>
  )
}}
"""


def gen_app_layout(agent: dict) -> str:
    return f"""\
import type {{ Metadata }} from 'next'
import {{ Inter }} from 'next/font/google'
import './globals.css'

const inter = Inter({{ subsets: ['latin'] }})

export const metadata: Metadata = {{
  title: 'FlatFinder — {agent['name']}',
  description: '{agent['description']}',
}}

export default function RootLayout({{
  children,
}}: {{
  children: React.ReactNode
}}) {{
  return (
    <html lang="en">
      <body className={{inter.className}}>{{children}}</body>
    </html>
  )
}}
"""


def gen_globals_css() -> str:
    return """\
@tailwind base;
@tailwind components;
@tailwind utilities;
"""


def gen_api_route(agent: dict) -> str:
    return f"""\
import {{ NextRequest, NextResponse }} from 'next/server'
import Anthropic from '@anthropic-ai/sdk'

const client = new Anthropic({{
  apiKey: process.env.ANTHROPIC_API_KEY,
}})

const SYSTEM_PROMPT = `{agent['system_prompt'].strip()}`

export async function POST(req: NextRequest) {{
  try {{
    const {{ message }} = await req.json()

    if (!message || typeof message !== 'string') {{
      return NextResponse.json({{ error: 'message is required' }}, {{ status: 400 }})
    }}

    const response = await client.messages.create({{
      model: process.env.AGENT_MODEL ?? '{agent['configuration']['model']}',
      max_tokens: parseInt(process.env.AGENT_MAX_TOKENS ?? '4096'),
      system: SYSTEM_PROMPT,
      messages: [{{ role: 'user', content: message }}],
    }})

    const text =
      response.content[0].type === 'text' ? response.content[0].text : ''

    return NextResponse.json({{ response: text, usage: response.usage }})
  }} catch (err) {{
    console.error('[Agent API Error]', err)
    return NextResponse.json({{ error: 'Internal server error' }}, {{ status: 500 }})
  }}
}}
"""


def gen_agent_component(agent: dict) -> str:
    component = pascal_case(agent["name"])
    placeholder = {
        "rental-listing-scorer": "Paste a rental listing URL or description...",
        "affordability-calculator": "Enter your income and the monthly rent amount...",
        "red-flag-detector": "Paste the listing text, landlord info, or lease excerpt...",
        "location-analyzer": "Enter an address or neighborhood name...",
        "lease-analyzer": "Paste your lease agreement text here...",
    }.get(agent["id"], "Enter your query...")

    return f"""\
'use client'

import {{ useState }} from 'react'

export default function {component}Chat() {{
  const [input, setInput] = useState('')
  const [response, setResponse] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  async function handleSubmit(e: React.FormEvent) {{
    e.preventDefault()
    if (!input.trim()) return

    setLoading(true)
    setError('')
    setResponse('')

    try {{
      const res = await fetch('/api/agent', {{
        method: 'POST',
        headers: {{ 'Content-Type': 'application/json' }},
        body: JSON.stringify({{ message: input }}),
      }})

      const data = await res.json()

      if (!res.ok) {{
        setError(data.error ?? 'Something went wrong')
      }} else {{
        setResponse(data.response)
      }}
    }} catch {{
      setError('Network error — please try again')
    }} finally {{
      setLoading(false)
    }}
  }}

  return (
    <div className="mx-auto max-w-2xl">
      <form onSubmit={{handleSubmit}} className="space-y-4">
        <textarea
          value={{input}}
          onChange={{(e) => setInput(e.target.value)}}
          placeholder="{placeholder}"
          rows={{6}}
          className="w-full rounded-lg border border-gray-300 p-3 text-sm shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
        />
        <button
          type="submit"
          disabled={{loading}}
          className="w-full rounded-lg bg-blue-600 px-4 py-2 text-white font-medium hover:bg-blue-700 disabled:opacity-50"
        >
          {{loading ? 'Analyzing...' : 'Analyze'}}
        </button>
      </form>

      {{error && (
        <div className="mt-4 rounded-lg bg-red-50 p-4 text-sm text-red-700">
          {{error}}
        </div>
      )}}

      {{response && (
        <div className="mt-6 rounded-lg bg-white border border-gray-200 p-6 shadow-sm">
          <h2 className="mb-3 text-sm font-semibold uppercase tracking-wide text-gray-500">
            Analysis Result
          </h2>
          <pre className="whitespace-pre-wrap text-sm text-gray-800">{{response}}</pre>
        </div>
      )}}
    </div>
  )
}}
"""


def gen_anthropic_lib(agent: dict) -> str:
    return f"""\
import Anthropic from '@anthropic-ai/sdk'

export const anthropic = new Anthropic({{
  apiKey: process.env.ANTHROPIC_API_KEY,
}})

export const AGENT_CONFIG = {{
  model: '{agent['configuration']['model']}',
  maxIterations: {agent['configuration']['max_iterations']},
  timeoutSeconds: {agent['configuration']['timeout_seconds']},
  autonomyLevel: '{agent['configuration']['autonomy_level']}',
}} as const
"""


def gen_agent_config_yml(agent: dict) -> str:
    return yaml.dump({
        "agent": {
            "id": agent["id"],
            "name": agent["name"],
            "description": agent["description"],
            "category": agent["category"],
            "version": "1.0.0",
            "model": agent["configuration"]["model"],
            "max_iterations": agent["configuration"]["max_iterations"],
            "timeout_seconds": agent["configuration"]["timeout_seconds"],
            "autonomy_level": agent["configuration"]["autonomy_level"],
            "tools": agent.get("tools", []),
            "pricing": agent.get("pricing", {}),
            "system_prompt": agent["system_prompt"].strip(),
        }
    }, default_flow_style=False, allow_unicode=True)


def gen_readme(agent: dict) -> str:
    slug = slugify(agent["name"])
    component = pascal_case(agent["name"])
    return f"""\
# FlatFinder — {agent['name']}

> {agent['description']}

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

Send a message to the {agent['name']} agent.

**Request**
```json
{{ "message": "Your query here" }}
```

**Response**
```json
{{
  "response": "Agent analysis text",
  "usage": {{ "input_tokens": 123, "output_tokens": 456 }}
}}
```

## Configuration

| Variable | Default | Description |
|---|---|---|
| `ANTHROPIC_API_KEY` | required | Your Anthropic API key |
| `AGENT_MODEL` | `{agent['configuration']['model']}` | Claude model ID |
| `AGENT_MAX_TOKENS` | `4096` | Max response tokens |

## Agent Details

| Property | Value |
|---|---|
| Category | {agent['category']} |
| Model | {agent['configuration']['model']} |
| Autonomy | {agent['configuration']['autonomy_level']} |
| Max iterations | {agent['configuration']['max_iterations']} |
| Timeout | {agent['configuration']['timeout_seconds']}s |
| Monthly price | ${agent['pricing']['monthly']}/mo |
| Yearly price | ${agent['pricing']['yearly']}/yr |

## OpenAPI Upload

Upload `agent-config.yml` to any OpenAPI-compatible platform to register this
agent. The file contains the full system prompt, model settings, and tool
definitions.

## Project Structure

```
flatfinder-{slug}/
├── src/
│   ├── app/
│   │   ├── api/agent/route.ts   # Claude API endpoint
│   │   ├── globals.css
│   │   ├── layout.tsx
│   │   └── page.tsx
│   ├── components/
│   │   └── {component}Chat.tsx  # Main UI component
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
"""


# ---------------------------------------------------------------------------
# Microservice generator
# ---------------------------------------------------------------------------

FILE_GENERATORS = [
    ("package.json",                    lambda a: gen_package_json(a)),
    ("next.config.js",                  lambda a: gen_next_config()),
    ("tsconfig.json",                   lambda a: gen_tsconfig()),
    ("tailwind.config.ts",              lambda a: gen_tailwind_config(a)),
    ("postcss.config.js",               lambda a: gen_postcss_config()),
    (".env.example",                    lambda a: gen_env_example(a)),
    ("src/app/page.tsx",                lambda a: gen_app_page(a)),
    ("src/app/layout.tsx",              lambda a: gen_app_layout(a)),
    ("src/app/globals.css",             lambda a: gen_globals_css()),
    ("src/app/api/agent/route.ts",      lambda a: gen_api_route(a)),
    (lambda a: f"src/components/{pascal_case(a['name'])}Chat.tsx",
                                        lambda a: gen_agent_component(a)),
    ("src/lib/anthropic.ts",            lambda a: gen_anthropic_lib(a)),
    ("agent-config.yml",                lambda a: gen_agent_config_yml(a)),
    ("README.md",                       lambda a: gen_readme(a)),
]


def generate_microservice(agent: dict, output_root: Path) -> dict:
    slug = slugify(agent["name"])
    service_dir = output_root / f"flatfinder-{slug}"
    service_dir.mkdir(parents=True, exist_ok=True)

    files_written = []

    for path_spec, content_fn in FILE_GENERATORS:
        rel_path = path_spec(agent) if callable(path_spec) else path_spec
        abs_path = service_dir / rel_path
        abs_path.parent.mkdir(parents=True, exist_ok=True)
        abs_path.write_text(content_fn(agent), encoding="utf-8")
        files_written.append(rel_path)

    # Create ZIP
    zip_path = output_root / f"flatfinder-{slug}.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for file_rel in files_written:
            zf.write(service_dir / file_rel, arcname=f"flatfinder-{slug}/{file_rel}")

    return {
        "agent_id": agent["id"],
        "agent_name": agent["name"],
        "service_directory": str(service_dir),
        "zip_archive": str(zip_path),
        "files_generated": len(files_written),
        "file_list": files_written,
        "pricing": agent.get("pricing", {}),
        "model": agent["configuration"]["model"],
        "status": "success",
    }


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    config_path = Path(__file__).parent / "agents_config.yaml"
    if not config_path.exists():
        raise FileNotFoundError(f"Config not found: {config_path}")

    with open(config_path, encoding="utf-8") as f:
        config = yaml.safe_load(f)

    project = config["project"]
    agents = config["agents"]
    output_root = Path(__file__).parent / project["output_dir"]

    # Clean previous output
    if output_root.exists():
        shutil.rmtree(output_root)
    output_root.mkdir(parents=True)

    print(f"\n{'='*60}")
    print(f"  FlatFinder Agent Architect Batch Processor")
    print(f"  Generating {len(agents)} microservices...")
    print(f"{'='*60}\n")

    results = []
    for i, agent in enumerate(agents, 1):
        print(f"[{i}/{len(agents)}] Generating: {agent['name']} ...", end=" ", flush=True)
        result = generate_microservice(agent, output_root)
        results.append(result)
        print(f"OK  ({result['files_generated']} files)")

    # Write batch_report.json
    report = {
        "project": project["name"],
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "output_directory": str(output_root),
        "total_agents": len(agents),
        "total_files": sum(r["files_generated"] for r in results),
        "agents": results,
    }
    report_path = output_root / "batch_report.json"
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

    print(f"\n{'='*60}")
    print(f"  Done! Output written to: {output_root}")
    print(f"  Agents generated : {len(agents)}")
    print(f"  Total files      : {report['total_files']}")
    print(f"  Report           : {report_path}")
    print(f"{'='*60}\n")

    print("ZIP archives:")
    for r in results:
        print(f"  {r['zip_archive']}")

    print("\nNext steps:")
    print("  1. cd into any generated directory and run: npm install && npm run dev")
    print("  2. Upload agent-config.yml to your OpenAPI platform")
    print("  3. Set ANTHROPIC_API_KEY in .env.local\n")


if __name__ == "__main__":
    main()
