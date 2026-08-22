-- Toutes les colonnes originales exposées dynamiquement depuis le raw JSON.
DESCRIBE eco2mix_raw;
SELECT * FROM eco2mix_raw LIMIT 20;

-- Couverture, volume, valeurs manquantes et doublons.
SELECT * FROM eco2mix_data_quality;

-- Types exposés par la vue normalisée.
DESCRIBE eco2mix_consumption;

-- Distribution de la consommation et MAE sur la période.
SELECT
    min(actual_consumption_mw) AS minimum_consumption_mw,
    max(actual_consumption_mw) AS maximum_consumption_mw,
    avg(actual_consumption_mw) AS average_consumption_mw,
    avg(absolute_error_mw) AS mae_mw
FROM eco2mix_forecast_errors;

-- Heures présentant les plus grands écarts prévision/réalisation.
SELECT
    event_time_utc,
    event_time_local,
    actual_consumption_mw,
    forecast_consumption_mw,
    forecast_error_mw,
    absolute_error_mw
FROM eco2mix_forecast_errors
ORDER BY absolute_error_mw DESC NULLS LAST
LIMIT 10;

-- Série prête pour un graphique en lignes dans DuckDB UI.
SELECT
    event_time_local,
    actual_consumption_mw,
    forecast_consumption_mw
FROM eco2mix_consumption
ORDER BY event_time_utc;
