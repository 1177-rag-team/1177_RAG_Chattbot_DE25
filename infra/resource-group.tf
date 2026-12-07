# --- Source: https://github.com/giraudcgc-cpu/ci_cd_ragbit_K/blob/main/infra/resource-group.tf

resource "azurerm_resource_group" "rg" {
  name     = "rg-${var.resource_group_name}"
  location = var.location
}