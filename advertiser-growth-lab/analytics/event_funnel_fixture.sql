-- SQLite independent event-fixture sequence; one checkout path per session.
WITH base AS (
 SELECT * FROM event_fixture WHERE user_id IS NOT NULL AND session_id IS NOT NULL
), purchase_rank AS (
 SELECT *, ROW_NUMBER() OVER(PARTITION BY txn ORDER BY ts,user_id,session_id,event_id) AS rn
 FROM base WHERE event_name='purchase' AND txn IS NOT NULL AND txn!='' AND txn!='(not set)'
), events AS (
 SELECT event_id,user_id,session_id,ts,event_name,txn FROM base WHERE event_name!='purchase'
 UNION ALL SELECT event_id,user_id,session_id,ts,event_name,txn FROM purchase_rank WHERE rn=1
), sessions AS (
 SELECT user_id,session_id,MIN(CASE WHEN event_name='view_item' THEN ts END) AS viewed FROM events GROUP BY user_id,session_id
), carts AS (
 SELECT s.user_id,s.session_id,s.viewed,MIN(e.ts) AS carted FROM sessions s LEFT JOIN events e
 ON s.user_id=e.user_id AND s.session_id=e.session_id AND e.event_name='add_to_cart' AND e.ts>s.viewed
 GROUP BY s.user_id,s.session_id,s.viewed
), checkout AS (
 SELECT s.user_id,s.session_id,s.viewed,s.carted,MIN(e.ts) AS checkout FROM carts s LEFT JOIN events e
 ON s.user_id=e.user_id AND s.session_id=e.session_id AND e.event_name='begin_checkout' AND e.ts>s.carted
 GROUP BY s.user_id,s.session_id,s.viewed,s.carted
), buys AS (
 SELECT s.user_id,s.session_id,s.viewed,s.carted,s.checkout,MIN(e.ts) AS bought FROM checkout s LEFT JOIN events e
 ON s.user_id=e.user_id AND s.session_id=e.session_id AND e.event_name='purchase' AND e.ts>s.checkout
 GROUP BY s.user_id,s.session_id,s.viewed,s.carted,s.checkout
)
SELECT * FROM buys ORDER BY user_id,session_id;
