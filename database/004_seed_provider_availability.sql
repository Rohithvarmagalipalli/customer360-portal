-- Care360 Stage 3: demo appointment slots for the next 14 days.
-- Safe to re-run: provider_availability has UNIQUE(provider_id, starts_at).

INSERT INTO provider_availability (provider_id, starts_at, ends_at, status)
SELECT
    p.provider_id,
    slot_start,
    slot_start + interval '30 minutes',
    'OPEN'
FROM providers p
CROSS JOIN generate_series(1, 14) AS day_offset
CROSS JOIN (VALUES (9), (10), (11), (14), (15)) AS slot_hour(hour_value)
CROSS JOIN LATERAL (
    SELECT make_timestamptz(
        EXTRACT(YEAR FROM (CURRENT_DATE + day_offset))::int,
        EXTRACT(MONTH FROM (CURRENT_DATE + day_offset))::int,
        EXTRACT(DAY FROM (CURRENT_DATE + day_offset))::int,
        slot_hour.hour_value,
        0,
        0,
        'America/Chicago'
    ) AS slot_start
) slot
WHERE EXTRACT(ISODOW FROM (CURRENT_DATE + day_offset)) BETWEEN 1 AND 5
ON CONFLICT (provider_id, starts_at) DO NOTHING;

SELECT p.full_name, COUNT(*) AS open_slots, MIN(pa.starts_at) AS first_open_slot
FROM providers p
JOIN provider_availability pa ON pa.provider_id = p.provider_id
WHERE pa.status = 'OPEN' AND pa.starts_at > now()
GROUP BY p.full_name
ORDER BY p.full_name;
