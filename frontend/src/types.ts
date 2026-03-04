export type DealStage =
  | 'prospecting'
  | 'discovery'
  | 'demo'
  | 'proposal'
  | 'negotiation'
  | 'closed_won'
  | 'closed_lost'

export type Sentiment = 'positive' | 'neutral' | 'negative'

export interface Deal {
  id: number
  customer_id: string | null
  contact_name: string | null
  contact_title: string | null
  company_name: string | null
  deal_stage: DealStage | null
  deal_amount: number | null
  currency: string | null
  client_concerns: string[]
  action_items: string[]
  sentiment: Sentiment | null
  next_meeting_date: string | null
  transcript?: string | null
  fingerprint?: string
  created_at: string
}

export interface AnalyzeRequest {
  transcript: string
}
