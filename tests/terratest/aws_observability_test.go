package test

// AWS observability, moved from tests/bdd/features/aws-observability.feature (KL-19, #2708).
// EKS control-plane logging, read from infra/aws/main.tf. The unused CloudWatch module, X-Ray
// DaemonSet and ADOT config under platform/observability/aws were deleted in #2377.

import (
	"testing"

	"github.com/hashicorp/hcl/v2"
	"github.com/hashicorp/hcl/v2/hclparse"
	"github.com/stretchr/testify/assert"
	"github.com/stretchr/testify/require"
)

// eksModuleArgs returns the literal arguments of `module "eks"` in infra/aws/main.tf.
func eksModuleArgs(t *testing.T) hcl.Attributes {
	file, diags := hclparse.NewParser().ParseHCLFile("../../infra/aws/main.tf")
	require.False(t, diags.HasErrors(), diags.Error())
	content, _, diags := file.Body.PartialContent(&hcl.BodySchema{
		Blocks: []hcl.BlockHeaderSchema{{Type: "module", LabelNames: []string{"name"}}},
	})
	require.False(t, diags.HasErrors(), diags.Error())
	for _, block := range content.Blocks {
		if block.Labels[0] == "eks" {
			attrs, _ := block.Body.JustAttributes()
			return attrs
		}
	}
	t.Fatal(`infra/aws/main.tf has no module "eks"`)
	return nil
}

func literal(t *testing.T, attrs hcl.Attributes, name string) interface{} {
	a, ok := attrs[name]
	require.True(t, ok, "module eks sets no %s", name)
	value, diags := a.Expr.Value(nil)
	require.False(t, diags.HasErrors(), diags.Error())
	switch {
	case value.Type().IsTupleType():
		var out []string
		for _, v := range value.AsValueSlice() {
			out = append(out, v.AsString())
		}
		return out
	case value.Type().FriendlyName() == "bool":
		return value.True()
	default:
		f, _ := value.AsBigFloat().Int64()
		return f
	}
}

func TestAWSEKSControlPlaneLoggingValidation(t *testing.T) {
	t.Parallel()
	attrs := eksModuleArgs(t)
	assert.ElementsMatch(t, []string{"api", "audit", "authenticator", "controllerManager", "scheduler"},
		literal(t, attrs, "enabled_log_types"))
	assert.Equal(t, true, literal(t, attrs, "create_cloudwatch_log_group"))
}

// Known gaps (#2850). Each asserts the gap still exists, so it fails once fixed: then delete it.

func TestAWSObservabilityKnownGapValidation(t *testing.T) {
	t.Parallel()

	t.Run("control-plane logs are kept 7 days, not the documented 30", func(t *testing.T) {
		assert.EqualValues(t, 7, literal(t, eksModuleArgs(t), "cloudwatch_log_group_retention_in_days"))
	})
}
