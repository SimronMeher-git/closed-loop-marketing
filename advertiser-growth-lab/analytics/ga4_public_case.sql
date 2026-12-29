-- BigQuery Standard SQL; proposed public-data case (not executed in this environment).
-- Source: https://developers.google.com/analytics/bigquery/web-ecommerce-demo-dataset
-- Query aggregate event counts and session-level funnel (not causal, not Google Ads spend).
WITH raw AS (
 SELECT event_name, user_pseudo_id,
  (SELECT value.int_value FROM UNNEST(event_params) WHERE key = 'ga_session_id' LIMIT 1) AS session_id,
  device.category AS device,
  geo.country AS country,
  ecommerce.transaction_id AS transaction_id
 FROM `bigquery-public-data.ga4_obfuscated_sample_ecommerce.events_*`
 WHERE _TABLE_SUFFIX BETWEEN '20201101' AND '20210131'
), sessions AS (
 SELECT user_pseudo_id, session_id, ANY_VALUE(device) AS device, ANY_VALUE(country) AS country,
   LOGICAL_OR(event_name='view_item') AS viewed,
   LOGICAL_OR(event_name='add_to_cart') AS carted,
   LOGICAL_OR(event_name='begin_checkout') AS checkout,
   LOGICAL_OR(event_name='purchase') AS purchased
 FROM raw WHERE user_pseudo_id IS NOT NULL AND session_id IS NOT NULL
 GROUP BY user_pseudo_id, session_id
)
SELECT device,country,COUNT(*) AS sessions,COUNTIF(viewed) AS viewed_sessions,
 COUNTIF(carted) AS carted_sessions,COUNTIF(checkout) AS checkout_sessions,
 COUNTIF(purchased) AS purchase_sessions,
 SAFE_DIVIDE(COUNTIF(purchased),COUNT(*)) AS purchase_session_rate
FROM sessions GROUP BY device,country ORDER BY sessions DESC;
-- Presence flags are not a sequential funnel; time-order and deduplication require additional event-level QA.
