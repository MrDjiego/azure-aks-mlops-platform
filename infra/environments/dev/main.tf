resource "random_string" "suffix" {
  length  = 6
  special = false
  upper   = false
}

locals {
  prefix   = "mlops-aks-dev"
  acr_name = "acrmlopsdev${random_string.suffix.result}"
  tags = {
    project     = "azure-aks-mlops-platform"
    environment = "dev"
    managed_by  = "terraform"
  }
}

resource "azurerm_resource_group" "rg" {
  name     = "rg-${local.prefix}"
  location = "canadacentral"
  tags     = local.tags
}

module "aks" {
  source              = "../../modules/aks"
  resource_group_name = azurerm_resource_group.rg.name
  location            = azurerm_resource_group.rg.location
  cluster_name        = "aks-${local.prefix}"
  dns_prefix          = local.prefix
  acr_name            = local.acr_name
  node_count          = 1
  vm_size             = "Standard_B2s_v2"
  tags                = local.tags
}
