# TFLint configuration for infra/aws
# Disable unused_declarations rule since variables are used by examples and child modules

rule "terraform_unused_declarations" {
  enabled = false
}

rule "terraform_unused_required_providers" {
  enabled = false
}
