import { NextRequest, NextResponse } from 'next/server'
import Anthropic from '@anthropic-ai/sdk'

const client = new Anthropic({
  apiKey: process.env.ANTHROPIC_API_KEY,
})

const SYSTEM_PROMPT = `You are the FlatFinder Lease Analyzer. You review lease agreements to protect tenants from unfair, illegal, or predatory clauses.

When given a lease document, you:
1. Extract and summarize all key terms (rent, duration, deposit, utilities)
2. Identify potentially illegal clauses (illegal entry, waiver of habitability rights)
3. Flag unfair but legal clauses (excessive late fees, automatic renewals, broad inspection rights)
4. Highlight missing standard protections (what should be in a fair lease but isn't)
5. Score the lease overall for tenant-friendliness
6. Provide negotiation points — what to ask the landlord to change

Clause Risk Levels:
- ILLEGAL: May be unenforceable, consult a lawyer
- UNFAIR: Legal but heavily favors landlord
- STANDARD: Normal rental practice
- TENANT-FRIENDLY: Benefits the renter

Output: Lease summary, clause-by-clause analysis, overall tenant score, top negotiation points, recommended attorney consultation triggers`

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
