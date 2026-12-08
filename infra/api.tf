# --- Extended: registry access, API keys as secrets, and CD owns the image ---

#

resource "azurerm_container_app_environment" "env" {
  name                = "${var.project_name}-cae"
  resource_group_name = azurerm_resource_group.rg.name
  location            = var.apps_location

  # --- Azure adds this default profile itself; without it here, terraform tries to remove it and fails ---
  workload_profile {
    name                  = "Consumption"
    workload_profile_type = "Consumption"
  }
}

# ---------- backend (FastAPI) ----------
resource "azurerm_container_app" "api" {
  name                         = "${var.project_name}-api"
  resource_group_name          = azurerm_resource_group.rg.name
  container_app_environment_id = azurerm_container_app_environment.env.id
  revision_mode                = "Single"
  workload_profile_name        = "Consumption" # matches the environment's default profile

  # --- how the app logs in to our registry (fixes "Authentication failed when pulling") ---
  identity {
    type         = "UserAssigned"
    identity_ids = [azurerm_user_assigned_identity.apps.id]
  }

  registry {
    server   = azurerm_container_registry.acr.login_server
    identity = azurerm_user_assigned_identity.apps.id
  }

  # --- API keys: stored as Container App secrets, values from terraform.tfvars ---
  secret {
    name  = "nvidia-api"
    value = var.nvidia_api_key
  }
  secret {
    name  = "cohere-api-key"
    value = var.cohere_api_key
  }
  secret {
    name  = "logfire-token"
    value = var.logfire_token
  }
  secret {
    name  = "azure-speech-key"
    value = azurerm_cognitive_account.speech.primary_access_key
  }
template {
    container {
      name   = "api"
      image  = "mcr.microsoft.com/k8se/quickstart:latest" # placeholder, CD replaces it
      cpu    = 1.0
      memory = "2Gi" # torch + the Swedish NER model need the memory

      env {
        name        = "NVIDIA_API"
        secret_name = "nvidia-api"
      }
      env {
        name        = "COHERE_API_KEY"
        secret_name = "cohere-api-key"
      }
      env {
        name        = "LOGFIRE_TOKEN"
        secret_name = "logfire-token"
      }
      env {
        name        = "AZURE_SPEECH_KEY"
        secret_name = "azure-speech-key"
      }
      env {
        name  = "AZURE_SPEECH_REGION"
        value = azurerm_cognitive_account.speech.location
      }
    }
  }

  ingress {
    external_enabled = true
    target_port      = 8000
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