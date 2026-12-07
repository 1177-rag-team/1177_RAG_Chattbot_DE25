# Source: https://github.com/giraudcgc-cpu/ci_cd_ragbit_K/blob/main/infra/random.tf

resource "random_string" "suffix" {
  length  = 6
  special = false
  upper   = false

}