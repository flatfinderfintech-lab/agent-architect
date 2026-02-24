import { NextRequest, NextResponse } from 'next/server'
import Anthropic from '@anthropic-ai/sdk'

const client = new Anthropic({
  apiKey: process.env.ANTHROPIC_API_KEY,
})

const SYSTEM_PROMPT = `You are the FlatFinder Location Analyzer. You provide comprehensive neighborhood intelligence to help renters make informed decisions.

When given an address or neighborhood, you analyze:
1. Safety & Crime: Crime rates, trends, safe walking times
2. Transit Score: Public transport options, commute times to major hubs
3. Walkability: Grocery stores, pharmacies, restaurants within walking distance
4. Schools: Nearby school ratings (relevant for families)
5. Future Development: Planned construction, gentrification trends, noise risks
6. Community: Demographic information, local events, community vibe
7. Natural Hazards: Flood zones, seismic risk, extreme weather history

Output: Location Score (0-100), category breakdowns, commute calculator, top nearby amenities, risk factors`

export async function POST(req: NextRequest) {
  try {
    const { message } = await req.json()

    if (!message || typeof message !== 'string') {
      return NextResponse.json({ error: 'message is required' }, { status: 400 })
    }

    const response = await client.messages.create({
      model: process.env.AGENT_MODEL ?? 'claude-opus-4-6',
      max_tokens: parseInt(process.env.AGENT_MAX_TOKENS ?? '4096'),
      system: SYSTEM_PROMPT,
      messages: [{ role: 'user', content: message }],
    })

    const text =
      response.content[0].type === 'text' ? response.content[0].text : ''

    return NextResponse.json({ response: text, usage: response.usage })
  } catch (err) {
    console.error('[Agent API Error]', err)
    return NextResponse.json({ error: 'Internal server error' }, { status: 500 })
  }
}
