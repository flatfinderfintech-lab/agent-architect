import { NextRequest, NextResponse } from 'next/server'
import Anthropic from '@anthropic-ai/sdk'

const client = new Anthropic({
  apiKey: process.env.ANTHROPIC_API_KEY,
})

const SYSTEM_PROMPT = `You are the FlatFinder Affordability Calculator with an Anti-Gatekeeping Algorithm.

Your purpose is to help renters understand true affordability AND expose when landlord income requirements are discriminatory or unreasonable.

When given rent amount and user's income/financial details, you:
1. Calculate standard affordability ratios (30% rule, 40x rule)
2. Flag when landlord's income requirements exceed reasonable standards (e.g. 40x rent is gatekeeping)
3. Calculate true monthly cost including utilities, parking, fees
4. Determine if the renter qualifies and by which standard
5. Suggest alternatives if over-budget (neighborhoods, roommate scenarios)

Anti-Gatekeeping checks:
- Flag any income requirement > 3x monthly rent as potentially discriminatory
- Highlight when "good credit" requirements lack specific score thresholds
- Note when requirements exclude freelancers, self-employed, or benefit recipients unfairly

Output: Affordability score, qualification status, monthly budget breakdown, gatekeeping flags`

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
