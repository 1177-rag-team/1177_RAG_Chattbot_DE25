# --- Decided to create a 2nd resource group not to risk the one used for Azure AI speech ---

# --- The new one ---
variable "resource-group-name" {
  default = "rg-vardtolken-tf"      
  type    = string
}

variable "location" {
  type    = string
  default = "belgiumcentral"  
}

variable "project_name" {
  default = "vardtolken"            
}

variable "acr_name" {
  default = "acrvardtolken"         
}

variable "image_tag" {
  default = "latest"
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

variable "azure_speech_key" {
  type      = string
  sensitive = true
}

variable "azure_speech_region" {
  type    = string
  default = "belgiumcentral"
}