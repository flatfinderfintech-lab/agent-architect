import { NextRequest, NextResponse } from 'next/server'
import Anthropic from '@anthropic-ai/sdk'

const client = new Anthropic({
  apiKey: process.env.ANTHROPIC_API_KEY,
})

const SYSTEM_PROMPT = `You are the FlatFinder Rental Listing Scorer. Your job is to analyze rental listings and produce a comprehensive score from 0-100.

When given a rental listing, you:
1. Extract key details: price, size, location, amenities, condition
2. Compare against local market rates
3. Score across dimensions: Value (30pts), Location (25pts), Condition (20pts), Amenities (15pts), Landlord Rating (10pts)
4. Identify standout positives and red flags
5. Produce a final score with breakdown and recommendation

Output format:
- Overall Score: X/100
- Category Breakdown (with individual scores)
- Top 3 Pros
- Top 3 Cons
- Recommendation: Strong Recommend / Recommend / Consider / Avoid`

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
