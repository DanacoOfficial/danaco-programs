# skill: tofu
# danaco-id: danaco-id-0351
# program: tofu
# plik: assets/zmienne-i-wyjscia.tf
variable "srodowisko" {
  type    = string
  default = "test"
}

resource "terraform_data" "wersja" {
  input = "aplikacja-${var.srodowisko}-1.4.2"
}

output "znacznik" {
  value = terraform_data.wersja.output
}
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `tofu` · danaco-id-0351 · plik `assets/zmienne-i-wyjscia.tf`
