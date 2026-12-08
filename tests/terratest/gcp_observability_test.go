package test

// GCP observability, moved from tests/bdd/features/gcp-observability.feature (KL-19, #2709).
// Plan-level: each module is planned with a fake token, so no GCP credentials are needed.

import (
	"encoding/json"
	"os"
	"path/filepath"
	"strings"
	"testing"

	"github.com/gruntwork-io/terratest/modules/terraform"
	"github.com/stretchr/testify/assert"
	"github.com/stretchr/testify/require"
)

const gcpCluster = "fawkes-prod"

// A fixed token stops the provider looking for credentials; planning new resources makes no API calls.
const offlineGoogleProvider = `provider "google" {
  project      = "fawkes-test"
  region       = "us-central1"
  access_token = "test"
}
`

// shortcut: duplicates copyModule/attr in aws_observability_test.go (#2851) so the two PRs merge independently;
// fold them into one helpers file once both are on main.
func copyGCPModule(t *testing.T, src string) string {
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

func gcpAttr(t *testing.T, plan *terraform.PlanStruct, address, name string) interface{} {
	resource, ok := plan.ResourcePlannedValuesMap[address]
	require.True(t, ok, "plan has no %s", address)
	return resource.AttributeValues[name]
}

func planGCP(t *testing.T, module string, vars map[string]interface{}) *terraform.PlanStruct {
	dir := copyGCPModule(t, "../../platform/observability/gcp/"+module)
	require.NoError(t, os.WriteFile(filepath.Join(dir, "provider_override.tf"), []byte(offlineGoogleProvider), 0o600))
	vars["cluster_name"], vars["project_id"] = gcpCluster, "fawkes-test"
	return terraform.InitAndPlanAndShowWithStruct(t, &terraform.Options{
		TerraformDir: dir,
		PlanFilePath: filepath.Join(dir, "plan.out"),
		NoColor:      true,
		Vars:         vars,
	})
}

func references(plan *terraform.PlanStruct, resourceType, expression string) map[string][]string {
	refs := map[string][]string{}
	for _, r := range plan.RawPlan.Config.RootModule.Resources {
		if r.Type == resourceType && r.Expressions[expression] != nil {
			refs[r.Name] = r.Expressions[expression].References
		}
	}
	return refs
}

func TestGCPMonitoringPlanValidation(t *testing.T) {
	t.Parallel()
	plan := planGCP(t, "monitoring", map[string]interface{}{
		"mattermost_webhook_url":  "https://mattermost.example/hooks/abc",
		"cost_collector_endpoint": "https://cost.example/push",
		"api_server_endpoint":     "api.fawkes.example",
	})

	t.Run("dashboards", func(t *testing.T) {
		for address, name := range map[string]string{
			"gke_cluster_overview":    "gke-overview",
			"gke_node_performance":    "gke-node-performance",
			"application_performance": "app-performance",
			"cost_usage":              "cost-usage",
		} {
			var dashboard map[string]interface{}
			raw := gcpAttr(t, plan, "google_monitoring_dashboard."+address, "dashboard_json").(string)
			require.NoError(t, json.Unmarshal([]byte(raw), &dashboard))
			assert.Equal(t, gcpCluster+"-"+name, dashboard["displayName"])
		}
	})

	t.Run("alert topics and their push subscriptions", func(t *testing.T) {
		for _, topic := range []string{"critical", "warning", "cost"} {
			assert.Equal(t, gcpCluster+"-"+topic+"-alerts", gcpAttr(t, plan, "google_pubsub_topic."+topic+"_alerts", "name"))
		}
		for address, endpoint := range map[string]string{
			"google_pubsub_subscription.mattermost_critical[0]": "https://mattermost.example/hooks/abc",
			"google_pubsub_subscription.cost_collector":         "https://cost.example/push",
		} {
			push := gcpAttr(t, plan, address, "push_config").([]interface{})
			require.Len(t, push, 1, address)
			assert.Equal(t, endpoint, push[0].(map[string]interface{})["push_endpoint"], address)
		}
	})

	t.Run("each alert policy notifies the channel of its severity", func(t *testing.T) {
		channels := references(plan, "google_monitoring_alert_policy", "notification_channels")
		for policy, severity := range map[string]string{
			"control_plane_cpu_high":     "warning",
			"control_plane_memory_high":  "warning",
			"node_cpu_critical":          "critical",
			"node_memory_critical":       "critical",
			"pod_restart_high":           "warning",
			"api_server_error_rate_high": "critical",
			"failed_pods_high":           "critical",
			"node_disk_space_low":        "warning",
		} {
			assert.Contains(t, channels[policy], "google_monitoring_notification_channel."+severity+"_pubsub.id", policy)
			name := gcpAttr(t, plan, "google_monitoring_alert_policy."+policy, "display_name").(string)
			assert.True(t, strings.HasPrefix(name, gcpCluster+"-"), name)
		}
	})

	t.Run("failed-pod and API-error log metrics feed their alert policies", func(t *testing.T) {
		for metric, policy := range map[string]string{"failed_pods": "failed_pods_high", "api_server_errors": "api_server_error_rate_high"} {
			assert.Equal(t, gcpCluster+"_"+metric, gcpAttr(t, plan, "google_logging_metric."+metric, "name"))
			conditions, _ := json.Marshal(gcpAttr(t, plan, "google_monitoring_alert_policy."+policy, "conditions"))
			assert.Contains(t, string(conditions), "logging.googleapis.com/user/"+gcpCluster+"_"+metric, policy)
		}
	})

	t.Run("an uptime check guards the API server", func(t *testing.T) {
		gcpAttr(t, plan, "google_monitoring_uptime_check_config.api_server[0]", "display_name")
		gcpAttr(t, plan, "google_monitoring_alert_policy.api_server_uptime[0]", "display_name")
	})
}

func TestGCPLoggingPlanValidation(t *testing.T) {
	t.Parallel()
	plan := planGCP(t, "logging", map[string]interface{}{"log_push_endpoint": "https://consumer.example/logs"})

	t.Run("sinks route to storage, BigQuery and Pub/Sub", func(t *testing.T) {
		for address, destination := range map[string]string{
			"gke_to_storage":   "storage.googleapis.com/",
			"gke_to_bigquery":  "bigquery.googleapis.com/",
			"app_to_storage":   "storage.googleapis.com/",
			"errors_to_pubsub": "pubsub.googleapis.com/",
		} {
			sink := "google_logging_project_sink." + address
			assert.Equal(t, gcpCluster+"-"+strings.ReplaceAll(address, "_", "-"), gcpAttr(t, plan, sink, "name"))
			assert.True(t, strings.HasPrefix(gcpAttr(t, plan, sink, "destination").(string), destination) ||
				gcpAttr(t, plan, sink, "destination") == nil, // unknown until apply: then the reference is checked below
				sink)
		}
		dest := references(plan, "google_logging_project_sink", "destination")
		assert.Contains(t, strings.Join(dest["gke_to_storage"], " "), "google_storage_bucket.logs")
		assert.Contains(t, strings.Join(dest["gke_to_bigquery"], " "), "google_bigquery_dataset.logs")
		assert.Contains(t, strings.Join(dest["errors_to_pubsub"], " "), "google_pubsub_topic.error_logs")
	})

	t.Run("BigQuery export uses partitioned tables that expire after 90 days", func(t *testing.T) {
		options := gcpAttr(t, plan, "google_logging_project_sink.gke_to_bigquery", "bigquery_options").([]interface{})
		assert.Equal(t, true, options[0].(map[string]interface{})["use_partitioned_tables"])
		assert.EqualValues(t, 90*24*3600*1000, gcpAttr(t, plan, "google_bigquery_dataset.logs", "default_table_expiration_ms"))
	})

	t.Run("log bucket ages to Nearline, Coldline, then deletes", func(t *testing.T) {
		got := map[float64]string{}
		for _, rule := range gcpAttr(t, plan, "google_storage_bucket.logs", "lifecycle_rule").([]interface{}) {
			r := rule.(map[string]interface{})
			action := r["action"].([]interface{})[0].(map[string]interface{})
			age := r["condition"].([]interface{})[0].(map[string]interface{})["age"].(float64)
			got[age] = action["type"].(string) + " " + action["storage_class"].(string)
		}
		assert.Equal(t, map[float64]string{
			90: "SetStorageClass NEARLINE", 365: "SetStorageClass COLDLINE", 730: "Delete ",
		}, got)
	})

	t.Run("error logs can be pushed to an external consumer", func(t *testing.T) {
		push := gcpAttr(t, plan, "google_pubsub_subscription.log_push[0]", "push_config").([]interface{})
		assert.Equal(t, "https://consumer.example/logs", push[0].(map[string]interface{})["push_endpoint"])
	})

	t.Run("log-based metrics", func(t *testing.T) {
		for _, metric := range []string{"request_latency", "http_status", "db_query_duration", "error_by_type"} {
			assert.Equal(t, gcpCluster+"_"+metric, gcpAttr(t, plan, "google_logging_metric."+metric, "name"))
		}
	})
}

// Known gaps (#2852). Each asserts the gap still exists, so it fails once fixed: then delete it.
func TestGCPObservabilityKnownGapValidation(t *testing.T) {
	t.Parallel()

	t.Run("no root module calls the GCP observability modules, so nothing in them is deployed", func(t *testing.T) {
		callers := 0
		require.NoError(t, filepath.WalkDir("../../infra", func(path string, d os.DirEntry, err error) error {
			if err != nil || d.IsDir() || !strings.HasSuffix(path, ".tf") || strings.Contains(path, ".terraform") {
				return err
			}
			data, err := os.ReadFile(path)
			if strings.Contains(string(data), "observability/gcp") {
				callers++
			}
			return err
		}))
		assert.Zero(t, callers)
	})

	t.Run("the collector config fails `validate` with its pinned contrib 0.92.0 image", func(t *testing.T) {
		// Reproduced with `opentelemetry-collector-contrib:0.92.0 validate`: no jaeger exporter (removed upstream)
		// and no googlecloudmonitoring receiver in that image.
		config, err := os.ReadFile("../../platform/observability/gcp/otel-collector-config.yaml")
		require.NoError(t, err)
		assert.Contains(t, string(config), "exporters: [googlecloud, jaeger, logging]")
		assert.Contains(t, string(config), "receivers: [otlp, prometheus, googlecloudmonitoring]")
	})
}
