

#
output "acr_login_server" {
  value = azurerm_container_registry.acr.login_server # -> secret REGISTRY_LOGIN_SERVER
}

output "acr_name" {
  value = azurerm_container_registry.acr.name
}

output "acr_admin_username" {
  value = azurerm_container_registry.acr.admin_username # -> secret REGISTRY_USERNAME
}

output "acr_admin_password" {
  value     = azurerm_container_registry.acr.admin_password # -> secret REGISTRY_PASSWORD
  sensitive = true                                          # show with: terraform output -raw acr_admin_password
}

output "resource_group_name" {
  value = azurerm_resource_group.rg.name # -> RESOURCE_GROUP in cd.yaml
}

output "container_app_name" {
  value = azurerm_container_app.api.name # -> BACKEND_APP in cd.yaml
}

output "frontend_app_name" {
  value = azurerm_container_app.web.name # -> FRONTEND_APP in cd.yaml
}

output "backend_url" {
  value = "https://${azurerm_container_app.api.ingress[0].fqdn}"
}

output "frontend_url" {
  value = "https://${azurerm_container_app.web.ingress[0].fqdn}" # the app for the presentation
}

output "speech_key" {
  value     = azurerm_cognitive_account.speech.primary_access_key
  sensitive = true
}