variable "project_id" {
  description = "Identifiant du projet GCP GridScope existant et lié à un compte de facturation."
  type        = string

  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{4,28}[a-z0-9]$", var.project_id))
    error_message = "project_id doit être un identifiant de projet GCP valide."
  }
}

variable "billing_account_id" {
  description = "Identifiant du compte de facturation, sans le préfixe billingAccounts/."
  type        = string
  sensitive   = true

  validation {
    condition     = can(regex("^[0-9A-F]{6}-[0-9A-F]{6}-[0-9A-F]{6}$", var.billing_account_id))
    error_message = "billing_account_id doit respecter le format 000000-000000-000000."
  }
}

variable "region" {
  description = "Région commune aux ressources GridScope."
  type        = string
  default     = "us-central1"
}

variable "environment" {
  description = "Environnement déployé."
  type        = string
  default     = "dev"

  validation {
    condition     = contains(["dev", "prod"], var.environment)
    error_message = "environment doit être dev ou prod."
  }
}

variable "monthly_budget_units" {
  description = "Budget mensuel indicatif dans la devise du compte de facturation."
  type        = number
  default     = 20

  validation {
    condition     = var.monthly_budget_units > 0
    error_message = "monthly_budget_units doit être strictement positif."
  }
}

variable "budget_notification_email" {
  description = "Adresse qui reçoit les alertes de budget GridScope."
  type        = string

  validation {
    condition     = can(regex("^[^@[:space:]]+@[^@[:space:]]+\\.[^@[:space:]]+$", var.budget_notification_email))
    error_message = "budget_notification_email doit être une adresse e-mail valide."
  }
}
