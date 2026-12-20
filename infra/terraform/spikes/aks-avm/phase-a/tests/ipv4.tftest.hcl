# AKS takes IPv4 ranges only; an IPv6 address should fail here, not at apply.
# Run: terraform init -backend=false && terraform test

mock_provider "azurerm" {}

variables {
  subscription_id = "00000000-0000-0000-0000-000000000003"
}

run "accepts_an_ipv4_cidr" {
  command = plan

  variables {
    authorized_ip_ranges = ["203.0.113.7/32"]
  }
}

run "rejects_an_ipv6_address" {
  command = plan

  variables {
    authorized_ip_ranges = ["2001:db8::1/32"]
  }

  expect_failures = [var.authorized_ip_ranges]
}
