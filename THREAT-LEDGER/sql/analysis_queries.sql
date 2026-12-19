-- 1. Prejuízo médio e total por tipo de ataque
SELECT
    attack_type,
    COUNT(*) AS total_incidents,
    ROUND(AVG(financial_loss_in_million_), 2) AS avg_loss_millions,
    ROUND(SUM(financial_loss_in_million_), 2) AS total_loss_millions
FROM threats
GROUP BY attack_type
ORDER BY total_loss_millions DESC;

-- 2. Tempo médio de resposta por mecanismo de defesa
SELECT
    defense_mechanism_used,
    COUNT(*) AS total_uses,
    ROUND(AVG(incident_resolution_time_in_hours), 2) AS avg_resolution_hours
FROM threats
GROUP BY defense_mechanism_used
ORDER BY avg_resolution_hours ASC;

-- 3. Setores mais afetados por vulnerabilidade explorada
SELECT
    target_industry,
    security_vulnerability_type,
    COUNT(*) AS total_attacks
FROM threats
GROUP BY target_industry, security_vulnerability_type
ORDER BY total_attacks DESC
LIMIT 10;