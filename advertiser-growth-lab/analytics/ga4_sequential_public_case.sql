-- Proposed BigQuery Standard SQL; public GA4 obfuscated ecommerce sample, NOT EXECUTED.
-- Session-level ordered funnel with strictly later timestamps and nonempty unique purchase ID.
-- Repeated transaction IDs are assigned to earliest eligible event globally in the window.
-- Equal timestamps are conservatively excluded from ordered progression.
-- This is a same-session funnel, not multi-session customer journeys, conversion lift or Google Ads cost.
WITH raw AS (
 SELECT event_name,event_timestamp,user_pseudo_id,
  (SELECT value.int_value FROM UNNEST(event_params) WHERE key='ga_session_id' LIMIT 1) AS session_id,
  device.category AS device,
  NULLIF(NULLIF(ecommerce.transaction_id,''),'(not set)') AS txn
 FROM `bigquery-public-data.ga4_obfuscated_sample_ecommerce.events_*`
 WHERE _TABLE_SUFFIX BETWEEN '20201101' AND '20210131'
), base AS (
 SELECT * FROM raw WHERE user_pseudo_id IS NOT NULL AND session_id IS NOT NULL
), dedup_purchase AS (
 SELECT * FROM base WHERE event_name='purchase' AND txn IS NOT NULL
 QUALIFY ROW_NUMBER() OVER(PARTITION BY txn ORDER BY event_timestamp,user_pseudo_id,session_id)=1
), events AS (
 SELECT * FROM base WHERE event_name!='purchase'
 UNION ALL SELECT * FROM dedup_purchase
), sessions AS (
 SELECT user_pseudo_id,session_id,ARRAY_AGG(device IGNORE NULLS ORDER BY event_timestamp LIMIT 1)[SAFE_OFFSET(0)] AS device,
 MIN(IF(event_name='view_item',event_timestamp,NULL)) AS viewed
 FROM events GROUP BY user_pseudo_id,session_id
), cart AS (
 SELECT s.user_pseudo_id,s.session_id,s.device,s.viewed,MIN(e.event_timestamp) AS carted
 FROM sessions s LEFT JOIN events e
 ON e.user_pseudo_id=s.user_pseudo_id AND e.session_id=s.session_id AND e.event_name='add_to_cart' AND e.event_timestamp>s.viewed
 GROUP BY 1,2,3,4
), checkout AS (
 SELECT s.user_pseudo_id,s.session_id,s.device,s.viewed,s.carted,MIN(e.event_timestamp) AS checkout
 FROM cart s LEFT JOIN events e
 ON e.user_pseudo_id=s.user_pseudo_id AND e.session_id=s.session_id AND e.event_name='begin_checkout' AND e.event_timestamp>s.carted
 GROUP BY 1,2,3,4,5
), bought AS (
 SELECT s.user_pseudo_id,s.session_id,s.device,s.viewed,s.carted,s.checkout,MIN(e.event_timestamp) AS bought
 FROM checkout s LEFT JOIN events e
 ON e.user_pseudo_id=s.user_pseudo_id AND e.session_id=s.session_id AND e.event_name='purchase' AND e.event_timestamp>s.checkout
 GROUP BY 1,2,3,4,5,6
)
SELECT device,COUNT(*) AS sessions,COUNTIF(viewed IS NOT NULL) AS viewed_sessions,
 COUNTIF(carted IS NOT NULL) AS ordered_cart_sessions,COUNTIF(checkout IS NOT NULL) AS ordered_checkout_sessions,
 COUNTIF(bought IS NOT NULL) AS ordered_purchase_sessions,
 SAFE_DIVIDE(COUNTIF(bought IS NOT NULL),COUNT(*)) AS sequential_purchase_session_rate
FROM bought GROUP BY device ORDER BY sessions DESC;
