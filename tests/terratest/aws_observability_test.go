package test

// AWS observability, moved from tests/bdd/features/aws-observability.feature (KL-19, #2708).
// Plan-level: the CloudWatch module is planned with a fake account, so no AWS credentials are needed.

import (
	"os"
	"path/filepath"
	"strings"
	"testing"

	"github.com/gruntwork-io/terratest/modules/terraform"
	"github.com/hashicorp/hcl/v2"
	"github.com/hashicorp/hcl/v2/hclparse"
	"github.com/stretchr/testify/assert"
	"github.com/stretchr/testify/require"
	"go.yaml.in/yaml/v3"
)

const awsCluster = "fawkes-prod"

// Plans without an account: a fake key, and a provider that skips every call it would make before apply.
const offlineAWSProvider = `provider "aws" {
  region                      = "us-east-1"
  access_key                  = "test"
  secret_key                  = "test"
  skip_credentials_validation = true
  skip_requesting_account_id  = true
  skip_metadata_api_check     = true
}
`

// copyModule copies a module's .tf and lock files to a temp dir, so overrides never touch the repo.
func copyModule(t *testing.T, src string) string {
	dir := t.TempDir()
	entries, err := os.ReadDir(src)
	require.NoError(t, err)
	for _, e := range entries {
		if e.IsDir() || (!strings.HasSuffix(e.Name(), ".tf") && e.Name() != ".terraform.lock.hcl") {
			continue
		}
		data, err := os.ReadFile(filepath.Join(src, e.Name()))
		require.NoError(t, err)
		require.NoError(t, os.WriteFile(filepath.Join(dir, e.Name()), data, 0o600))
	}
	return dir
}

func planCloudWatch(t *testing.T) *terraform.PlanStruct {
	dir := copyModule(t, "../../platform/observability/aws/cloudwatch")
	require.NoError(t, os.WriteFile(filepath.Join(dir, "provider_override.tf"), []byte(offlineAWSProvider), 0o600))
	return terraform.InitAndPlanAndShowWithStruct(t, &terraform.Options{
		TerraformDir: dir,
		PlanFilePath: filepath.Join(dir, "plan.out"),
		NoColor:      true,
		Vars: map[string]interface{}{
			"cluster_name":           awsCluster,
			"kms_key_id":             "alias/fawkes-sns",
			"mattermost_webhook_url": "https://mattermost.example/hooks/abc",
		},
	})
}

func attr(t *testing.T, plan *terraform.PlanStruct, address, name string) interface{} {
	resource, ok := plan.ResourcePlannedValuesMap[address]
	require.True(t, ok, "plan has no %s", address)
	return resource.AttributeValues[name]
}

func TestAWSCloudWatchObservabilityPlanValidation(t *testing.T) {
	t.Parallel()
	plan := planCloudWatch(t)

	t.Run("dashboards", func(t *testing.T) {
		for address, name := range map[string]string{
			"aws_cloudwatch_dashboard.eks_cluster_overview":    "eks-overview",
			"aws_cloudwatch_dashboard.eks_nodegroup":           "eks-nodegroup",
			"aws_cloudwatch_dashboard.application_performance": "app-performance",
			"aws_cloudwatch_dashboard.cost_usage":              "cost-usage",
		} {
			assert.Equal(t, awsCluster+"-"+name, attr(t, plan, address, "dashboard_name"))
		}
	})

	t.Run("encrypted alert topics with a Mattermost https subscription", func(t *testing.T) {
		for _, severity := range []string{"critical", "warning"} {
			topic := "aws_sns_topic." + severity + "_alerts"
			assert.Equal(t, awsCluster+"-"+severity+"-alerts", attr(t, plan, topic, "name"))
			assert.Equal(t, "alias/fawkes-sns", attr(t, plan, topic, "kms_master_key_id"))
			subscription := "aws_sns_topic_subscription." + severity + "_to_mattermost[0]" // count: only with a webhook URL
			assert.Equal(t, "https", attr(t, plan, subscription, "protocol"))
			assert.Equal(t, "https://mattermost.example/hooks/abc", attr(t, plan, subscription, "endpoint"))
		}
	})

	t.Run("each alarm notifies the topic of its severity", func(t *testing.T) {
		actions := map[string][]string{}
		for _, r := range plan.RawPlan.Config.RootModule.Resources {
			if r.Type == "aws_cloudwatch_metric_alarm" {
				actions[r.Name] = r.Expressions["alarm_actions"].References
			}
		}
		for alarm, severity := range map[string]string{
			"eks_control_plane_cpu_high":    "warning",
			"eks_control_plane_memory_high": "warning",
			"node_cpu_critical":             "critical",
			"node_memory_critical":          "critical",
			"pod_restart_high":              "warning",
			"api_server_error_rate_high":    "critical",
			"failed_pods_high":              "critical",
			"node_disk_space_low":           "warning",
		} {
			assert.Contains(t, actions[alarm], "aws_sns_topic."+severity+"_alerts.arn", alarm)
			name := attr(t, plan, "aws_cloudwatch_metric_alarm."+alarm, "alarm_name").(string)
			assert.True(t, strings.HasPrefix(name, awsCluster+"-"), name)
		}
	})

	t.Run("log metric filters read the control-plane log group", func(t *testing.T) {
		for _, filter := range []string{"api_server_errors", "failed_pods"} {
			address := "aws_cloudwatch_log_metric_filter." + filter
			assert.Equal(t, "/aws/eks/"+awsCluster+"/cluster", attr(t, plan, address, "log_group_name"))
		}
	})
}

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

func yamlDocs(t *testing.T, path string) map[string]map[string]interface{} {
	raw, err := os.ReadFile(path)
	require.NoError(t, err)
	docs := map[string]map[string]interface{}{}
	decoder := yaml.NewDecoder(strings.NewReader(string(raw)))
	for {
		var doc map[string]interface{}
		if decoder.Decode(&doc) != nil {
			break
		}
		if doc != nil {
			docs[doc["kind"].(string)] = doc
		}
	}
	return docs
}

func dig(node interface{}, path ...interface{}) interface{} {
	for _, key := range path {
		switch k := key.(type) {
		case string:
			node = node.(map[string]interface{})[k]
		case int:
			node = node.([]interface{})[k]
		}
	}
	return node
}

func TestAWSXRayDaemonSetValidation(t *testing.T) {
	t.Parallel()
	docs := yamlDocs(t, "../../platform/observability/aws/xray/daemon-daemonset.yaml")
	pod := dig(docs["DaemonSet"], "spec", "template", "spec")
	container := dig(pod, "containers", 0)

	assert.Equal(t, dig(docs["ServiceAccount"], "metadata", "name"), dig(pod, "serviceAccountName"))
	assert.Contains(t, dig(docs["ServiceAccount"], "metadata", "annotations"), "eks.amazonaws.com/role-arn") // IRSA
	for _, kind := range []string{"requests", "limits"} {
		assert.Contains(t, dig(container, "resources", kind), "memory", kind)
	}
	assert.NotNil(t, dig(container, "livenessProbe"))
}

// Known gaps (#2850). Each asserts the gap still exists, so it fails once fixed: then delete it.

func TestAWSObservabilityKnownGapValidation(t *testing.T) {
	t.Parallel()

	t.Run("control-plane logs are kept 7 days, not the documented 30", func(t *testing.T) {
		assert.EqualValues(t, 7, literal(t, eksModuleArgs(t), "cloudwatch_log_group_retention_in_days"))
	})

	t.Run("the CloudWatch module is not called from infra/aws, so nothing in it is deployed", func(t *testing.T) {
		mainTF, err := os.ReadFile("../../infra/aws/main.tf")
		require.NoError(t, err)
		assert.NotContains(t, string(mainTF), "observability/aws/cloudwatch")
	})

	t.Run("the ADOT config fails `validate` with its pinned v0.40.0 image", func(t *testing.T) {
		// Reproduced with `aws-otel-collector:v0.40.0 validate`: `$1:$2` must be `$$1:$$2`, and the jaeger and
		// awscloudwatch exporters do not exist in that image.
		config, err := os.ReadFile("../../platform/observability/aws/adot-config.yaml")
		require.NoError(t, err)
		assert.Contains(t, string(config), "replacement: $1:$2")
		assert.Contains(t, string(config), "exporters: [awsxray, jaeger, logging]")
	})
}
