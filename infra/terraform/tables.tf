resource "google_bigquery_table" "eco2mix_consumption" {
  project    = var.project_id
  dataset_id = google_bigquery_dataset.analytics.dataset_id
  table_id   = "eco2mix_consumption"

  description              = "Consommation éCO2mix observée et prévue, normalisée par quart d'heure."
  deletion_protection      = true
  require_partition_filter = true
  schema                   = file("${path.module}/schemas/eco2mix_consumption.json")
  labels                   = local.labels

  time_partitioning {
    type  = "DAY"
    field = "event_time_utc"
  }

  clustering = ["source"]
}

resource "google_bigquery_table" "eco2mix_raw" {
  project    = var.project_id
  dataset_id = google_bigquery_dataset.analytics.dataset_id
  table_id   = "eco2mix_raw"

  description              = "Enregistrements ODRÉ complets accompagnés de leur provenance d'ingestion."
  deletion_protection      = true
  require_partition_filter = true
  schema                   = file("${path.module}/schemas/eco2mix_raw.json")
  labels                   = local.labels

  time_partitioning {
    type  = "DAY"
    field = "requested_date_utc"
  }

  clustering = ["dataset_id"]
}
