# --- Since deployment, Azure AI speech did not work because of region
# decide to create it separately.

resource "azurerm_cognitive_account" "speech" {
  name                = "${var.project_name}-speech"
  location            = "norwayeast"   # belgiumcentral has no tts/stt endpoint (nslookup fails)
  resource_group_name = azurerm_resource_group.rg.name
  kind                = "SpeechServices"
  sku_name            = "S0"
}