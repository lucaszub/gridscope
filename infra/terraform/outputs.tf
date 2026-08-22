output "project_number" {
  description = "Numéro du projet utilisé par les politiques IAM et le budget."
  value       = data.google_project.current.number
}

output "data_bucket_name" {
  description = "Bucket privé des zones raw et curated."
  value       = google_storage_bucket.data.name
}

output "bigquery_dataset_id" {
  description = "Dataset analytique GridScope."
  value       = google_bigquery_dataset.analytics.dataset_id
}

output "bigquery_consumption_table_id" {
  description = "Table partitionnée de consommation éCO2mix."
  value       = google_bigquery_table.eco2mix_consumption.table_id
}

output "bigquery_raw_table_id" {
  description = "Table des enregistrements source ODRÉ complets."
  value       = google_bigquery_table.eco2mix_raw.table_id
}

output "artifact_registry_repository" {
  description = "Dépôt Docker du pipeline."
  value       = google_artifact_registry_repository.pipeline.name
}

output "pipeline_service_account" {
  description = "Compte de service du futur Cloud Run Job."
  value       = google_service_account.pipeline.email
}

output "scheduler_service_account" {
  description = "Compte de service du futur Cloud Scheduler."
  value       = google_service_account.scheduler.email
}
