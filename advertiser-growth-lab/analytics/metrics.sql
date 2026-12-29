-- SQL implementation independent of Python formulas; SQLite.
-- Scope: all attributed revenue is synthetic, not incremental.
CREATE VIEW metric_totals AS
SELECT 'portfolio' AS level,'ALL' AS entity,
 SUM(spend_inr) spend,SUM(impressions) impressions,SUM(clicks) clicks,
 SUM(landing_sessions) sessions,SUM(intent_events) intents,SUM(verified_outcomes) outcomes,
 SUM(verified_new_customers) new_customers,SUM(ads_reported_conversions) reported,
 SUM(ads_reported_value_inr) reported_value,SUM(verified_gross_value_inr) gross_value,
 SUM(verified_attributed_net_revenue_inr) net_revenue,SUM(verified_attributed_contribution_pre_ads_inr) pre_ads_contribution,
 SUM(eligible_impressions) eligible,SUM(CASE WHEN eligible_impressions IS NOT NULL THEN impressions END) served_eligible,
 SUM(lost_budget_impressions) lost_budget,SUM(lost_rank_impressions) lost_rank
FROM campaign_week_device
UNION ALL
SELECT 'account',account_id,SUM(spend_inr),SUM(impressions),SUM(clicks),SUM(landing_sessions),SUM(intent_events),SUM(verified_outcomes),SUM(verified_new_customers),SUM(ads_reported_conversions),SUM(ads_reported_value_inr),SUM(verified_gross_value_inr),SUM(verified_attributed_net_revenue_inr),SUM(verified_attributed_contribution_pre_ads_inr),SUM(eligible_impressions),SUM(CASE WHEN eligible_impressions IS NOT NULL THEN impressions END),SUM(lost_budget_impressions),SUM(lost_rank_impressions)
FROM campaign_week_device GROUP BY account_id
UNION ALL
SELECT 'campaign',campaign_id,SUM(spend_inr),SUM(impressions),SUM(clicks),SUM(landing_sessions),SUM(intent_events),SUM(verified_outcomes),SUM(verified_new_customers),SUM(ads_reported_conversions),SUM(ads_reported_value_inr),SUM(verified_gross_value_inr),SUM(verified_attributed_net_revenue_inr),SUM(verified_attributed_contribution_pre_ads_inr),SUM(eligible_impressions),SUM(CASE WHEN eligible_impressions IS NOT NULL THEN impressions END),SUM(lost_budget_impressions),SUM(lost_rank_impressions)
FROM campaign_week_device GROUP BY campaign_id;
CREATE VIEW metrics AS
SELECT *,
 1.0*clicks/NULLIF(impressions,0) AS ctr,
 1.0*spend/NULLIF(clicks,0) AS cpc,
 1000.0*spend/NULLIF(impressions,0) AS cpm,
 1.0*outcomes/NULLIF(clicks,0) AS cvr,
 1.0*spend/NULLIF(outcomes,0) AS cpa,
 1.0*spend/NULLIF(new_customers,0) AS cac,
 1.0*spend/NULLIF(reported,0) AS reported_cpa,
 1.0*reported_value/NULLIF(spend,0) AS reported_roas,
 1.0*gross_value/NULLIF(spend,0) AS gross_roas,
 1.0*net_revenue/NULLIF(spend,0) AS net_roas,
 pre_ads_contribution-spend AS contribution_after_ads,
 1.0*served_eligible/NULLIF(eligible,0) AS impression_share,
 1.0*lost_budget/NULLIF(eligible,0) AS lost_budget_share,
 1.0*lost_rank/NULLIF(eligible,0) AS lost_rank_share,
 1.0*new_customers/NULLIF(outcomes,0) AS new_share,
 1.0*sessions/NULLIF(clicks,0) AS session_rate,
 1.0*intents/NULLIF(sessions,0) AS intent_rate,
 1.0*outcomes/NULLIF(intents,0) AS intent_completion,
 1.0*(reported-outcomes)/NULLIF(outcomes,0) AS tracking_gap
FROM metric_totals;
