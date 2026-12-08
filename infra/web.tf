
#
resource "azurerm_container_app" "web" {
  name                         = "${var.project_name}-web"
  resource_group_name          = azurerm_resource_group.rg.name
  container_app_environment_id = azurerm_container_app_environment.env.id
  revision_mode                = "Single"
  workload_profile_name        = "Consumption" # matches the environment's default profile

  identity {
    type         = "UserAssigned"
    identity_ids = [azurerm_user_assigned_identity.apps.id]
  }

  secret {
    name  = "acr-password"
    value = azurerm_container_registry.acr.admin_password
  }

  registry {
    server               = azurerm_container_registry.acr.login_server
    username             = azurerm_container_registry.acr.admin_username
    password_secret_name = "acr-password"
  }




  template {
    container {
      name   = "web"
      image  = "mcr.microsoft.com/k8se/quickstart:latest" # placeholder, CD replaces it
      cpu    = 0.5
      memory = "1Gi"

      # the frontend finds the backend through its public address
      env {
        name  = "API_URL"
        value = "https://${azurerm_container_app.api.ingress[0].fqdn}"
      }
    }
  }

  ingress {
    external_enabled = true
    target_port      = 8501
    transport        = "http"
    traffic_weight {
      percentage      = 100
      latest_revision = true
    }
  }

  lifecycle {
    ignore_changes = [
      template[0].container[0].image,         # CD (GitHub Actions) sets the image
      template[0].http_scale_rule,            # Azure's default scaling settings,
      template[0].cooldown_period_in_seconds, # not managed by us
      template[0].polling_interval_in_seconds,
    ]
  }

  depends_on = [azurerm_role_assignment.acr_pull]
}