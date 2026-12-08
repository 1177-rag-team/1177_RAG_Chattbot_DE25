# --- The new one ---
variable "resource_group_name" {
  default = "vardbotten"
  type    = string
}

variable "location" {
  type    = string
  default = "belgiumcentral"
}

# --- The Container Apps run in Norway East (where the existing environment was created) ---
variable "apps_location" {
  type    = string
  default = "norwayeast"
}

variable "project_name" {
  default = "vardbotten"
}

variable "acr_name" {
  default = "acrvardbotten"
}

# --- Secrets: values come from terraform.tfvars (gitignored), never written here ---
variable "nvidia_api_key" {
  type      = string
  sensitive = true
}

variable "cohere_api_key" {
  type      = string
  sensitive = true
}

variable "logfire_token" {
  type      = string
  sensitive = true
}

# variable "azure_speech_key" {
#   type      = string
#   sensitive = true
# }

# variable "azure_speech_region" {
#   type    = string
#   default = "belgiumcentral"
# }