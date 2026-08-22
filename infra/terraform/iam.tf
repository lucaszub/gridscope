resource "google_service_account" "pipeline" {
  project      = var.project_id
  account_id   = "gridscope-pipeline"
  display_name = "GridScope pipeline"
  description  = "Identité du futur Cloud Run Job quotidien."

  depends_on = [google_project_service.required]
}

resource "google_service_account" "scheduler" {
  project      = var.project_id
  account_id   = "gridscope-scheduler"
  display_name = "GridScope scheduler"
  description  = "Identité qui déclenchera uniquement le futur Cloud Run Job."

  depends_on = [google_project_service.required]
}

resource "google_storage_bucket_iam_member" "pipeline_object_admin" {
  bucket = google_storage_bucket.data.name
  role   = "roles/storage.objectAdmin"
  member = "serviceAccount:${google_service_account.pipeline.email}"
}

resource "google_project_iam_member" "pipeline_bigquery_job_user" {
  project = var.project_id
  role    = "roles/bigquery.jobUser"
  member  = "serviceAccount:${google_service_account.pipeline.email}"
}

resource "google_bigquery_dataset_iam_member" "pipeline_data_editor" {
  project    = var.project_id
  dataset_id = google_bigquery_dataset.analytics.dataset_id
  role       = "roles/bigquery.dataEditor"
  member     = "serviceAccount:${google_service_account.pipeline.email}"
}
