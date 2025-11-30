'use client'

import { useState, useEffect } from 'react'
import { DollarSign, TrendingUp, TrendingDown, Activity, BarChart3, Calendar, Loader2 } from 'lucide-react'
import styles from './CostAnalysisDashboard.module.css'

export default function CostAnalysisDashboard() {
  const [costSummary, setCostSummary] = useState<any>(null)
  const [agentBreakdown, setAgentBreakdown] = useState<any>(null)
  const [tokenUsage, setTokenUsage] = useState<any>(null)
  const [loading, setLoading] = useState(true)
  const [dateRange, setDateRange] = useState({ start: '', end: '' })

  useEffect(() => {
    loadAnalytics()
  }, [dateRange])

  const loadAnalytics = async () => {
    setLoading(true)
    try {
      const token = localStorage.getItem('maverick_token')
      const apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

      // Load cost summary
      const summaryParams = new URLSearchParams()
      if (dateRange.start) summaryParams.append('start_date', dateRange.start)
      if (dateRange.end) summaryParams.append('end_date', dateRange.end)

      const summaryResponse = await fetch(
        `${apiUrl}/api/job-application/analytics/cost-summary?${summaryParams}`,
        {
          headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json'
          }
        }
      )

      if (summaryResponse.ok) {
        const summaryData = await summaryResponse.json()
        setCostSummary(summaryData.summary)
      }

      // Load agent breakdown
      const breakdownResponse = await fetch(
        `${apiUrl}/api/job-application/analytics/agent-breakdown`,
        {
          headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json'
          }
        }
      )

      if (breakdownResponse.ok) {
        const breakdownData = await breakdownResponse.json()
        setAgentBreakdown(breakdownData)
      }

      // Load token usage
      const usageParams = new URLSearchParams()
      if (dateRange.start) usageParams.append('start_date', dateRange.start)
      if (dateRange.end) usageParams.append('end_date', dateRange.end)

      const usageResponse = await fetch(
        `${apiUrl}/api/job-application/analytics/token-usage?${usageParams}`,
        {
          headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json'
          }
        }
      )

      if (usageResponse.ok) {
        const usageData = await usageResponse.json()
        setTokenUsage(usageData)
      }
    } catch (err) {
      console.error('Error loading analytics:', err)
    } finally {
      setLoading(false)
    }
  }

  const formatCurrency = (amount: number) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
      minimumFractionDigits: 4,
      maximumFractionDigits: 6
    }).format(amount)
  }

  const formatNumber = (num: number) => {
    return new Intl.NumberFormat('en-US').format(num)
  }

  if (loading) {
    return (
      <div className={styles.loading}>
        <Loader2 size={32} className={styles.spinner} />
        <p>Loading analytics...</p>
      </div>
    )
  }

  return (
    <div className={styles.container}>
      <div className={styles.header}>
        <div>
          <h2>Cost Analysis Dashboard</h2>
          <p>Monitor token usage and costs across all agents</p>
        </div>
        <div className={styles.dateRange}>
          <input
            type="date"
            value={dateRange.start}
            onChange={(e) => setDateRange({ ...dateRange, start: e.target.value })}
            className={styles.dateInput}
          />
          <span>to</span>
          <input
            type="date"
            value={dateRange.end}
            onChange={(e) => setDateRange({ ...dateRange, end: e.target.value })}
            className={styles.dateInput}
          />
        </div>
      </div>

      {/* Summary Cards */}
      {costSummary && (
        <div className={styles.summaryCards}>
          <div className={styles.card}>
            <div className={styles.cardHeader}>
              <DollarSign size={24} className={styles.cardIcon} />
              <h3>Total Cost</h3>
            </div>
            <div className={styles.cardValue}>
              {formatCurrency(costSummary.total_cost || 0)}
            </div>
            <div className={styles.cardSubtext}>
              {formatNumber(costSummary.total_tokens || 0)} tokens
            </div>
          </div>

          <div className={styles.card}>
            <div className={styles.cardHeader}>
              <Activity size={24} className={styles.cardIcon} />
              <h3>Operations</h3>
            </div>
            <div className={styles.cardValue}>
              {formatNumber(costSummary.record_count || 0)}
            </div>
            <div className={styles.cardSubtext}>
              {costSummary.average_cost_per_day
                ? `${formatCurrency(costSummary.average_cost_per_day)}/day`
                : 'No data'}
            </div>
          </div>

          <div className={styles.card}>
            <div className={styles.cardHeader}>
              <BarChart3 size={24} className={styles.cardIcon} />
              <h3>Average Cost</h3>
            </div>
            <div className={styles.cardValue}>
              {costSummary.record_count
                ? formatCurrency(costSummary.total_cost / costSummary.record_count)
                : formatCurrency(0)}
            </div>
            <div className={styles.cardSubtext}>per operation</div>
          </div>
        </div>
      )}

      {/* Agent Breakdown */}
      {agentBreakdown && agentBreakdown.agents && (
        <div className={styles.section}>
          <h3 className={styles.sectionTitle}>Agent Breakdown</h3>
          <div className={styles.agentList}>
            {Object.entries(agentBreakdown.agents).map(([agentName, stats]: [string, any]) => (
              <div key={agentName} className={styles.agentCard}>
                <div className={styles.agentHeader}>
                  <h4>{agentName.replace('_agent', '').replace('_', ' ').toUpperCase()}</h4>
                  <span className={styles.agentCost}>
                    {formatCurrency(stats.total_cost || 0)}
                  </span>
                </div>
                <div className={styles.agentStats}>
                  <div className={styles.statItem}>
                    <span className={styles.statLabel}>Tokens:</span>
                    <span className={styles.statValue}>
                      {formatNumber((stats.total_input_tokens || 0) + (stats.total_output_tokens || 0))}
                    </span>
                  </div>
                  <div className={styles.statItem}>
                    <span className={styles.statLabel}>Calls:</span>
                    <span className={styles.statValue}>{formatNumber(stats.call_count || 0)}</span>
                  </div>
                  <div className={styles.statItem}>
                    <span className={styles.statLabel}>Avg/Call:</span>
                    <span className={styles.statValue}>
                      {formatCurrency(stats.average_cost_per_call || 0)}
                    </span>
                  </div>
                </div>
                {costSummary?.agent_breakdown?.[agentName] && (
                  <div className={styles.agentPercentage}>
                    {costSummary.agent_breakdown[agentName].percentage.toFixed(1)}% of total cost
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Daily Breakdown */}
      {costSummary?.daily_breakdown && (
        <div className={styles.section}>
          <h3 className={styles.sectionTitle}>Daily Cost Trend</h3>
          <div className={styles.dailyChart}>
            {Object.entries(costSummary.daily_breakdown)
              .sort(([a], [b]) => a.localeCompare(b))
              .map(([date, cost]: [string, any]) => (
                <div key={date} className={styles.dailyBar}>
                  <div
                    className={styles.barFill}
                    style={{
                      height: `${(cost / (costSummary.total_cost || 1)) * 100}%`
                    }}
                  />
                  <div className={styles.barLabel}>
                    <span className={styles.barDate}>{new Date(date).toLocaleDateString('en-US', { month: 'short', day: 'numeric' })}</span>
                    <span className={styles.barCost}>{formatCurrency(cost)}</span>
                  </div>
                </div>
              ))}
          </div>
        </div>
      )}

      {/* Token Usage Stats */}
      {tokenUsage?.stats && (
        <div className={styles.section}>
          <h3 className={styles.sectionTitle}>Token Usage Statistics</h3>
          <div className={styles.tokenStats}>
            <div className={styles.tokenStatCard}>
              <div className={styles.tokenStatLabel}>Total Tokens</div>
              <div className={styles.tokenStatValue}>
                {formatNumber(tokenUsage.stats.total_tokens || 0)}
              </div>
            </div>
            <div className={styles.tokenStatCard}>
              <div className={styles.tokenStatLabel}>Input Tokens</div>
              <div className={styles.tokenStatValue}>
                {formatNumber(tokenUsage.stats.total_input_tokens || 0)}
              </div>
            </div>
            <div className={styles.tokenStatCard}>
              <div className={styles.tokenStatLabel}>Output Tokens</div>
              <div className={styles.tokenStatValue}>
                {formatNumber(tokenUsage.stats.total_output_tokens || 0)}
              </div>
            </div>
            <div className={styles.tokenStatCard}>
              <div className={styles.tokenStatLabel}>Average per Call</div>
              <div className={styles.tokenStatValue}>
                {formatNumber(tokenUsage.stats.average_tokens_per_call || 0)}
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

