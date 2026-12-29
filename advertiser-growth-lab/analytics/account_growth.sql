-- Independent SQLite portfolio totals. One record per account/scenario.
CREATE VIEW consolidated_forecast AS
SELECT scenario, COUNT(*) AS accounts, SUM(media) AS media, SUM(business_net) AS business_net,
SUM(customers) AS customers, SUM(media_target) AS media_target,
SUM(business_target) AS business_target, SUM(customer_target) AS customer_target,
SUM(media)-SUM(media_target) AS media_gap, SUM(business_net)-SUM(business_target) AS business_gap,
SUM(customers)-SUM(customer_target) AS customer_gap
FROM account_forecast GROUP BY scenario;
CREATE VIEW consolidated_pipeline AS
SELECT COUNT(*) AS opportunities, SUM(gross) AS gross_incremental_media,
SUM(weighted) AS weighted_incremental_media, SUM(booked) AS booked_revenue FROM opportunities;
