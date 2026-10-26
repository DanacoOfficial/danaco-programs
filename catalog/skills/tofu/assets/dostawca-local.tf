# skill: tofu
# danaco-id: danaco-id-0351
# program: tofu
# plik: assets/dostawca-local.tf
terraform {
  required_providers {
    local = {
      source  = "hashicorp/local"
      version = "~> 2.5"
    }
  }
}

resource "local_file" "konfiguracja" {
  filename        = "${path.module}/app.env"
  content         = "SRODOWISKO=test\n"
  file_permission = "0600"
}
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `tofu` · danaco-id-0351 · plik `assets/dostawca-local.tf`
