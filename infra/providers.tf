# --- Source: https://github.com/giraudcgc-cpu/ci_cd_ragbit_K/blob/main/infra/providers.tf

terraform {
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 4.4"
    }
  }
  required_version = ">= 1.13"
}

provider "azurerm" {
  features {}
} 

