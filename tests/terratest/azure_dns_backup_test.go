package test

// Azure DNS and backup wiring, moved from tests/bdd/features/azure_*.feature (KL-19, #2710).
// infra/azure cannot be planned offline (azurerm authenticates on configure), so these read the HCL; the live AKS,
// ingress and storage claims are read-only smoke tests in tests/smoke/test_aks.py, test_ingress.py and
// test_azure_storage.py.

import (
	"testing"

	"github.com/hashicorp/hcl/v2"
	"github.com/hashicorp/hcl/v2/hclparse"
	"github.com/stretchr/testify/assert"
	"github.com/stretchr/testify/require"
)

// azureResources maps "type.name" to its attributes and nested blocks for one file under infra/.
func azureResources(t *testing.T, file string) map[string]*hcl.BodyContent {
	f, diags := hclparse.NewParser().ParseHCLFile("../../infra/" + file)
	require.False(t, diags.HasErrors(), diags.Error())
	content, _, diags := f.Body.PartialContent(&hcl.BodySchema{
		Blocks: []hcl.BlockHeaderSchema{{Type: "resource", LabelNames: []string{"type", "name"}}},
	})
	require.False(t, diags.HasErrors(), diags.Error())
	out := map[string]*hcl.BodyContent{}
	for _, b := range content.Blocks {
		attrs, _ := b.Body.JustAttributes()
		out[b.Labels[0]+"."+b.Labels[1]] = &hcl.BodyContent{Attributes: attrs}
	}
	return out
}

// refs returns the root names an attribute's expression refers to, e.g. "data.azurerm_public_ip.ingress".
func refs(t *testing.T, resources map[string]*hcl.BodyContent, address, attribute string) []string {
	resource, ok := resources[address]
	require.True(t, ok, "no %s", address)
	a, ok := resource.Attributes[attribute]
	require.True(t, ok, "%s has no %s", address, attribute)
	var out []string
	for _, traversal := range a.Expr.Variables() {
		name := traversal.RootName()
		for _, step := range traversal[1:] {
			if attr, ok := step.(hcl.TraverseAttr); ok {
				name += "." + attr.Name
			}
		}
		out = append(out, name)
	}
	return out
}

func TestAzureDNSRecordsPointAtTheIngressValidation(t *testing.T) {
	t.Parallel()
	dns := azureResources(t, "terraform/modules/azure/dns/main.tf")
	for _, record := range []string{"root", "wildcard"} {
		assert.Contains(t, refs(t, dns, "azurerm_dns_a_record."+record, "records"), "data.azurerm_public_ip.ingress.ip_address")
		assert.Contains(t, refs(t, dns, "azurerm_dns_a_record."+record, "zone_name"), "azurerm_dns_zone.fawkes.name")
	}
}

func TestAzureBackupWiringValidation(t *testing.T) {
	t.Parallel()
	backup := azureResources(t, "terraform/modules/azure/backup/main.tf")
	assert.Contains(t, refs(t, backup, "azurerm_monitor_metric_alert.backup_failure", "scopes"),
		"azurerm_recovery_services_vault.aks_backup.id")
	assert.Contains(t, refs(t, backup, "azurerm_data_protection_backup_policy_disk.disk_backup_policy", "vault_id"),
		"azurerm_data_protection_backup_vault.disk_backup_vault.id")
	for _, role := range []string{"backup_vault_disk_reader", "backup_vault_disk_snapshot"} {
		assert.Contains(t, refs(t, backup, "azurerm_role_assignment."+role, "principal_id"),
			"azurerm_data_protection_backup_vault.disk_backup_vault.identity.principal_id")
	}
}
