# --- Azure Container Registry: our private place for the Docker images.
# --- CD (GitHub Actions) pushes new images here with the admin username/password.

resource "azurerm_container_registry" "acr" {
  name                = "${var.acr_name}${random_string.suffix.result}"
  location            = azurerm_resource_group.rg.location
  resource_group_name = azurerm_resource_group.rg.name
  sku                 = "Basic"
  admin_enabled       = true
}


# --- Added: the Container Apps pull images with this identity (no password needed) ---
# --- Without it Azure answers "Authentication failed when pulling container image".
resource "azurerm_user_assigned_identity" "apps" {
  name                = "${var.project_name}-apps-identity"
  location            = azurerm_resource_group.rg.location
  resource_group_name = azurerm_resource_group.rg.name
}

resource "azurerm_role_assignment" "acr_pull" {
  scope                = azurerm_container_registry.acr.id
  role_definition_name = "AcrPull"
  principal_id         = azurerm_user_assigned_identity.apps.principal_id
}