import { apiClient } from '../axios'

export interface DashboardOverview {
  summary: {
    total_accounts: number
    total_followers: number
    avg_engagement_rate: number
    viral_notes_count: number
    user_activity_score: number
  }
  recent_performance: {
    notes_published: number
    best_performing_note: {
      note_id: string
      title: string
      engagement_rate: number
      like_count: number
    } | null
    growth_trend: string
  }
  quick_stats: {
    accounts_need_update: number
    new_opportunities: number
    pending_analysis: number
  }
}

export interface Recommendation {
  competitor_suggestions: CompetitorSuggestion[]
  trending_topics: TrendingTopic[]
  content_opportunities: ContentOpportunity[]
  performance_insights: PerformanceInsights
  action_items: ActionItem[]
  generated_at: string
}

export interface CompetitorSuggestion {
  account_id: string
  nickname: string
  follower_count: number
  category: string
  avg_engagement_rate: number
  similarity_score: number
  recommendation_reason: string
  recent_growth_rate: number
  post_frequency: number
  avatar_url: string
}

export interface TrendingTopic {
  keyword: string
  heat_score: number
  trend_direction: string
  opportunity_score: number
  suggested_angle: string
}

export interface ContentOpportunity {
  type: string
  title: string
  description: string
  source_account?: string
  engagement_rate?: number
  suggested_action: string
  priority: 'high' | 'medium' | 'low'
}

export interface PerformanceInsights {
  growth_trend: string
  top_performer: {
    nickname: string
    engagement_rate: number
    follower_count: number
  } | null
  improvement_areas: string[]
  benchmarks: {
    industry_avg_engagement: number
    your_avg_engagement: number
    performance_vs_industry: string
  }
}

export interface ActionItem {
  type: string
  title: string
  description: string
  priority: 'high' | 'medium' | 'low'
  estimated_time: string
}

export interface ContentSuggestion {
  analysis_type: string
  suggestions: {
    theme: string
    title: string
    key_points: string[]
    expected_result: string
  }[]
  trending_topics_used: string[]
  generated_at: string
}

export interface PersonalizedInsights {
  usage_pattern: {
    pattern: string
    peak_hour: number
    avg_daily_actions: number
    days_active: number
  }
  preferred_features: string[]
  engagement_level: string
  suggestions: string[]
}

export const dashboardService = {
  async getOverview(): Promise<DashboardOverview> {
    const response = await apiClient.get('/dashboard/overview')
    return response.data.data
  },

  async getRecommendations(): Promise<Recommendation> {
    const response = await apiClient.get('/dashboard/recommendations')
    return response.data.data
  },

  async getTrendingTopics(limit = 20, category?: string): Promise<{ keywords: TrendingTopic[], updated_at: string }> {
    const params = new URLSearchParams({ limit: limit.toString() })
    if (category) params.append('category', category)

    const response = await apiClient.get(`/dashboard/trending?${params}`)
    return response.data.data
  },

  async getCompetitorSuggestions(limit = 10): Promise<{
    suggestions: CompetitorSuggestion[],
    total_available: number,
    user_profile: any
  }> {
    const response = await apiClient.get(`/dashboard/competitor-suggestions?limit=${limit}`)
    return response.data.data
  },

  async acceptCompetitorSuggestion(accountId: string): Promise<void> {
    await apiClient.post(`/dashboard/competitor-suggestions/${accountId}/accept`)
  },

  async getPersonalizedInsights(): Promise<PersonalizedInsights> {
    const response = await apiClient.get('/dashboard/insights')
    return response.data.data
  },

  async generateContentSuggestions(): Promise<ContentSuggestion> {
    const response = await apiClient.post('/dashboard/content-suggestions')
    return response.data.data
  }
}