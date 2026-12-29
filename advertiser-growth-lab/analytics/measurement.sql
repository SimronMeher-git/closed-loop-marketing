-- Independent grouped counts and division semantics, not an event-level sequence.
CREATE VIEW account_device_funnel AS
SELECT account_id,device,SUM(clicks) AS clicks,SUM(landing_sessions) AS landing_sessions,
SUM(intent_events) AS intent_events,SUM(verified_outcomes) AS verified_outcomes,
SUM(verified_new_customers) AS verified_new_customers, SUM(spend) AS spend,
1.0*SUM(landing_sessions)/NULLIF(SUM(clicks),0) AS session_rate,
1.0*SUM(intent_events)/NULLIF(SUM(landing_sessions),0) AS intent_rate,
1.0*SUM(verified_outcomes)/NULLIF(SUM(intent_events),0) AS completion_rate,
1.0*SUM(verified_new_customers)/NULLIF(SUM(verified_outcomes),0) AS new_share,
1.0*SUM(spend)/NULLIF(SUM(verified_new_customers),0) AS cac
FROM measures GROUP BY account_id,device;
