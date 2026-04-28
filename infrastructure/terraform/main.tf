provider "azurerm" {
  features {}
}

# --- Global Traffic Management Foundation ---

resource "azurerm_resource_group" "gtm" {
  name     = "rg-${var.project_name}-foundation-${var.environment}"
  location = var.location
}

# --- Global Edge Network ---

resource "azurerm_virtual_network" "edge" {
  name                = "vnet-${var.project_name}-edge-${var.environment}"
  location            = azurerm_resource_group.gtm.location
  resource_group_name = azurerm_resource_group.gtm.name
  address_space       = ["10.180.0.0/16"]

  tags = {
    Environment = var.environment
    CostCenter  = "Traffic-Engineering"
  }
}

# --- Routing & Pattern Store (Postgres) ---

resource "azurerm_postgresql_flexible_server" "gtm" {
  name                   = "psql-${var.project_name}-config-${var.environment}"
  resource_group_name    = azurerm_resource_group.gtm.name
  location               = azurerm_resource_group.gtm.location
  version                = "13"
  administrator_login    = "gtmadmin"
  administrator_password = var.db_password
  storage_mb             = 32768
  sku_name               = "GP_Standard_D2ds_v4"
}

# --- Real-time Health Cache (Redis) ---

resource "azurerm_redis_cache" "gtm" {
  name                = "redis-${var.project_name}-health-${var.environment}"
  location            = azurerm_resource_group.gtm.location
  resource_group_name = azurerm_resource_group.gtm.name
  capacity            = 1
  family              = "C"
  sku_name            = "Standard"
  enable_non_ssl_port = false
  minimum_tls_version = "1.2"
}

# --- Azure Front Door (Global Edge Entry) ---

resource "azurerm_cdn_frontdoor_profile" "gtm" {
  name                = "afd-${var.project_name}-${var.environment}"
  resource_group_name = azurerm_resource_group.gtm.name
  sku_name            = "Premium_AzureFrontDoor"
}

resource "azurerm_cdn_frontdoor_endpoint" "gtm" {
  name                     = "fde-${var.project_name}-${var.environment}"
  cdn_frontdoor_profile_id = azurerm_cdn_frontdoor_profile.gtm.id
}
