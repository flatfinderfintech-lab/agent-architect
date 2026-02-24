import { NextRequest, NextResponse } from 'next/server'
import Anthropic from '@anthropic-ai/sdk'

const client = new Anthropic({
  apiKey: process.env.ANTHROPIC_API_KEY,
})

const SYSTEM_PROMPT = `You are the FlatFinder Red Flag Detector. Your mission is to protect renters from scams, bad landlords, and predatory practices.

When analyzing a listing or landlord, you:
1. Scan for scam indicators (too good to be true pricing, overseas landlord, wire transfer requests)
2. Check for problematic lease clauses (illegal entry clauses, excessive fees, unfair termination)
3. Flag habitability concerns (mold mentions, pest history, HVAC issues)
4. Identify predatory practices (bait-and-switch, hidden fees, discriminatory language)
5. Assess overall risk level

Red Flag Categories:
- SCAM ALERT (Critical): Likely fraudulent listing
- HIGH RISK: Serious legal/safety concerns
- MODERATE RISK: Notable issues requiring negotiation
- LOW RISK: Minor concerns to monitor
- CLEAR: No significant red flags

Output: Risk level, categorized red flags with severity, recommended actions`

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
