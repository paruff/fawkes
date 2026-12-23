#!/usr/bin/env python3
"""
SCORE to Kubernetes Manifest Generator for Fawkes

This script translates score.yaml workload specifications into Kubernetes manifests.
It serves as a reference implementation and bridge to the official score-k8s tool.

Usage:
    python generator.py --score score.yaml --environment staging --output manifests/

Author: Fawkes Platform Team
License: MIT
"""

import argparse
import re
import sys
from pathlib import Path

import yaml
from jinja2 import Environment, FileSystemLoader, select_autoescape

# A container variable such as "${resources.db.connection_string}" or "${resources.api-secret.API_KEY}".
RESOURCE_REF = re.compile(r"^\$\{resources\.([^.}]+)\.([^}]+)\}$")
# The variable a postgres or redis resource reaches the containers as when no variable refers to it.
DEFAULT_VARIABLE = {"postgres": "DATABASE_URL", "redis": "REDIS_URL"}
# The golden paths deploy every service to these namespaces (platform/bootstrap/golden-paths-applicationset.yaml).
# Each has a ClusterSecretStore, openbao-<environment>, that reads only secret/<environment>/ in OpenBao
# (platform/apps/openbao-secrets/environment-stores.yaml).
ENVIRONMENTS = ("staging", "prod")


class ScoreGenerator:
    """
    Generates Kubernetes manifests from SCORE workload specifications.
    """

    def __init__(self, score_file: str, environment: str, output_dir: str):
        if environment not in ENVIRONMENTS:
            allowed = ", ".join(ENVIRONMENTS)
            raise ValueError(f"environment must be one of {allowed} (the golden-path namespaces): {environment}")
        self.score_file = Path(score_file)
        self.environment = environment
        self.output_dir = Path(output_dir)
        self.score_data = {}
        self.templates_dir = Path(__file__).parent / "templates"

        # Setup Jinja2 environment
        self.jinja_env = Environment(
            loader=FileSystemLoader(str(self.templates_dir)),
            autoescape=select_autoescape(["yaml"]),
            trim_blocks=True,
            lstrip_blocks=True,
        )

    def load_score(self):
        """Load and validate score.yaml file."""
        if not self.score_file.exists():
            raise FileNotFoundError(f"SCORE file not found: {self.score_file}")

        with open(self.score_file, "r") as f:
            # Substituting here covers every field the templates read, not just the ingress host.
            self.score_data = yaml.safe_load(f.read().replace("${ENVIRONMENT}", self.environment))

        # Basic validation
        if "apiVersion" not in self.score_data:
            raise ValueError("score.yaml must have 'apiVersion' field")

        if not self.score_data.get("apiVersion", "").startswith("score.dev/"):
            raise ValueError("Invalid SCORE apiVersion")

        print(f"✓ Loaded SCORE file: {self.score_file}")
        print(f"  Workload: {self.score_data.get('metadata', {}).get('name', 'unknown')}")
        print(f"  Environment: {self.environment}")

    def generate_all(self):
        """Generate all Kubernetes manifests."""
        self.output_dir.mkdir(parents=True, exist_ok=True)

        manifests = []

        # Generate Deployment
        if "containers" in self.score_data:
            deployment = self.generate_deployment()
            manifests.append(("deployment.yaml", deployment))

        # Generate Service
        if "service" in self.score_data and "ports" in self.score_data["service"]:
            service = self.generate_service()
            manifests.append(("service.yaml", service))

        # Generate Ingress
        if "route" in self.score_data:
            ingress = self.generate_ingress()
            manifests.append(("ingress.yaml", ingress))

        # Generate HorizontalPodAutoscaler
        if "containers" in self.score_data and self.autoscaling().get("enabled"):
            manifests.append(("hpa.yaml", self.generate_hpa()))

        # Generate resource manifests (PVC, ExternalSecrets)
        if "resources" in self.score_data:
            resource_manifests = self.generate_resources()
            manifests.extend(resource_manifests)

        # Write all manifests
        for filename, content in manifests:
            output_file = self.output_dir / filename
            with open(output_file, "w") as f:
                f.write(content)
            print(f"✓ Generated: {output_file}")

        print(f"\n✓ Successfully generated {len(manifests)} manifests")

    def generate_deployment(self) -> str:
        """Generate Kubernetes Deployment manifest."""
        template = self.jinja_env.get_template("deployment.yaml.j2")

        containers = self.score_data["containers"]
        context = {
            "name": self.score_data["metadata"]["name"],
            "namespace": self.get_namespace(),
            "environment": self.environment,
            "containers": containers,
            "env": {name: self.container_env(spec) for name, spec in containers.items()},
            "extensions": self.score_data.get("extensions", {}),
            "team": self.get_team(),
            "volumes": self.volume_mounts(),
        }

        return template.render(**context)

    def credential_resources(self) -> dict:
        """Resources whose values come from OpenBao through an ExternalSecret."""
        resources = self.score_data.get("resources", {})
        return {name: r for name, r in resources.items() if r.get("type") in ("postgres", "redis", "secret")}

    def secret_key_ref(self, resource_name: str, resource_def: dict, field: str) -> dict:
        """The Kubernetes Secret key that a resource field is read from."""
        key = "uri" if resource_def.get("type") in DEFAULT_VARIABLE else field
        return {"name": f"{self.score_data['metadata']['name']}-{resource_name}-credentials", "key": key}

    def container_env(self, container_spec: dict) -> list[dict]:
        """Environment for one container: literal values, resource references, then unreferenced resources' defaults."""
        resources = self.credential_resources()
        env = []
        for var_name, var_value in (container_spec.get("variables") or {}).items():
            match = RESOURCE_REF.match(str(var_value))
            if match and match.group(1) in resources:
                resource_name, field = match.groups()
                env.append(
                    {"name": var_name, "secret": self.secret_key_ref(resource_name, resources[resource_name], field)}
                )
            else:
                env.append({"name": var_name, "value": var_value})

        referenced = {
            match.group(1)
            for spec in self.score_data.get("containers", {}).values()
            for value in (spec.get("variables") or {}).values()
            if (match := RESOURCE_REF.match(str(value)))
        }
        for resource_name, resource_def in resources.items():
            if resource_name in referenced:
                continue
            resource_type = resource_def.get("type")
            if resource_type in DEFAULT_VARIABLE:
                fields = {DEFAULT_VARIABLE[resource_type]: "connection_string"}
            else:
                fields = {k: k for k in resource_def.get("properties", {}).get("keys", [])}
            for var_name, field in fields.items():
                env.append({"name": var_name, "secret": self.secret_key_ref(resource_name, resource_def, field)})
        return env

    def generate_service(self) -> str:
        """Generate Kubernetes Service manifest."""
        template = self.jinja_env.get_template("service.yaml.j2")

        context = {
            "name": self.score_data["metadata"]["name"],
            "namespace": self.get_namespace(),
            "ports": self.score_data["service"]["ports"],
            "team": self.get_team(),
        }

        return template.render(**context)

    def generate_ingress(self) -> str:
        """Generate Kubernetes Ingress manifest."""
        template = self.jinja_env.get_template("ingress.yaml.j2")

        route = self.score_data["route"]
        host = route["host"].replace("${ENVIRONMENT}", self.environment)

        context = {
            "name": self.score_data["metadata"]["name"],
            "namespace": self.get_namespace(),
            "host": host,
            "path": route.get("path", "/"),
            "tls_enabled": route.get("tls", {}).get("enabled", True),
            "team": self.get_team(),
        }

        return template.render(**context)

    def autoscaling(self) -> dict:
        """The autoscaling extension: extensions.fawkes.deployment.autoscaling as documented, else
        extensions.fawkes.autoscaling."""
        fawkes = self.score_data.get("extensions", {}).get("fawkes", {})
        return fawkes.get("deployment", {}).get("autoscaling") or fawkes.get("autoscaling") or {}

    def generate_hpa(self) -> str:
        """Generate a HorizontalPodAutoscaler for the Deployment."""
        template = self.jinja_env.get_template("hpa.yaml.j2")
        autoscaling = self.autoscaling()
        targets = {"cpu": autoscaling.get("targetCPUUtilizationPercentage", 70)}
        if "targetMemoryUtilizationPercentage" in autoscaling:
            targets["memory"] = autoscaling["targetMemoryUtilizationPercentage"]

        context = {
            "name": self.score_data["metadata"]["name"],
            "namespace": self.get_namespace(),
            "team": self.get_team(),
            "min_replicas": autoscaling.get("minReplicas", 2),
            "max_replicas": autoscaling.get("maxReplicas", 10),
            "targets": targets,
        }

        return template.render(**context)

    def generate_resources(self) -> list[tuple]:
        """Generate manifests for SCORE resources (DB, cache, secrets, volumes)."""
        manifests = []
        resources = self.score_data.get("resources", {})

        for resource_name, resource_def in resources.items():
            resource_type = resource_def.get("type")

            if resource_type == "volume":
                manifest = self.generate_pvc(resource_name, resource_def)
                manifests.append((f"pvc-{resource_name}.yaml", manifest))

            elif resource_type in ["postgres", "redis", "secret"]:
                manifest = self.generate_external_secret(resource_name, resource_def)
                manifests.append((f"externalsecret-{resource_name}.yaml", manifest))

        return manifests

    def generate_pvc(self, name: str, resource_def: dict) -> str:
        """Generate PersistentVolumeClaim for volume resources."""
        template = self.jinja_env.get_template("pvc.yaml.j2")

        size = resource_def.get("properties", {}).get("size", "1Gi")
        storage_class = (
            resource_def.get("metadata", {}).get("annotations", {}).get("fawkes.dev/storage-class", "standard")
        )
        access_mode = (
            resource_def.get("metadata", {}).get("annotations", {}).get("fawkes.dev/access-mode", "ReadWriteOnce")
        )

        context = {
            "name": f"{self.score_data['metadata']['name']}-{name}",
            "app_name": self.score_data["metadata"]["name"],  # Explicit app name
            "namespace": self.get_namespace(),
            "size": size,
            "storage_class": storage_class,
            "access_mode": access_mode,
            "team": self.get_team(),
        }

        return template.render(**context)

    def volume_mounts(self) -> list[dict]:
        """Each volume resource: the PVC it claims and where every container mounts it."""
        app_name = self.score_data["metadata"]["name"]
        return [
            {
                "name": name,
                "claim": f"{app_name}-{name}",
                "mount_path": resource.get("properties", {}).get("mountPath", f"/data/{name}"),
            }
            for name, resource in self.score_data.get("resources", {}).items()
            if resource.get("type") == "volume"
        ]

    def generate_external_secret(self, name: str, resource_def: dict) -> str:
        """Generate ExternalSecret for databases, caches, and secrets."""
        # Use Jinja2 template for better maintainability
        template_str = """# ExternalSecret for {{ name }} ({{ resource_type }}), read from OpenBao (ADR-037)
apiVersion: external-secrets.io/v1
kind: ExternalSecret
metadata:
  name: {{ app_name }}-{{ name }}
  namespace: {{ namespace }}
  labels:
    app: {{ app_name }}
    team: {{ team }}
    managed-by: score
spec:
  secretStoreRef:
    name: {{ store }}
    kind: ClusterSecretStore
  target:
    name: {{ app_name }}-{{ name }}-credentials
{% if data %}
  data:
{% for key in data %}
    - secretKey: {{ key | tojson }}
      remoteRef:
        key: {{ remote_key | tojson }}
        property: {{ key | tojson }}
{% endfor %}
{% endif %}
"""
        from jinja2 import Template

        template = Template(template_str, trim_blocks=True, lstrip_blocks=True)

        app_name = self.score_data["metadata"]["name"]
        if resource_def.get("type") in DEFAULT_VARIABLE:
            # scripts/store-secrets.sh stores each login at <namespace>/<name> under the key "uri".
            remote_key, data = f"{self.get_namespace()}/{app_name}-{name}", ["uri"]
        else:
            # Without the annotation the secret sits where a login would: <namespace>/<app>-<resource>.
            default_key = f"{self.get_namespace()}/{app_name}-{name}"
            annotations = resource_def.get("metadata", {}).get("annotations", {})
            remote_key = annotations.get("fawkes.dev/vault-path", default_key)
            data = resource_def.get("properties", {}).get("keys", [])
            # The environment's store reads nothing outside secret/<environment>/, so any other path never syncs.
            if not remote_key.startswith(f"{self.environment}/"):
                raise ValueError(
                    f"resource {name}: fawkes.dev/vault-path must start with {self.environment}/ "
                    f"(write it as ${{ENVIRONMENT}}/<name>), got {remote_key!r}"
                )

        context = {
            "name": name,
            "remote_key": remote_key,
            "store": f"openbao-{self.environment}",
            "data": data,
            "resource_type": resource_def.get("type"),
            "app_name": app_name,
            "namespace": self.get_namespace(),
            "team": self.get_team(),
        }

        return template.render(**context)

    def get_namespace(self) -> str:
        """The golden-path namespace of the environment; the team stays a label."""
        return self.environment

    def get_team(self) -> str:
        """Get team name from SCORE extensions."""
        return self.score_data.get("extensions", {}).get("fawkes", {}).get("team", "default")


def main():
    parser = argparse.ArgumentParser(description="Generate Kubernetes manifests from SCORE workload specification")
    parser.add_argument("--score", required=True, help="Path to score.yaml file")
    parser.add_argument("--environment", required=True, choices=list(ENVIRONMENTS), help="Target environment")
    parser.add_argument("--output", required=True, help="Output directory for generated manifests")

    args = parser.parse_args()

    try:
        generator = ScoreGenerator(score_file=args.score, environment=args.environment, output_dir=args.output)

        generator.load_score()
        generator.generate_all()

        return 0

    except Exception as e:
        print(f"✗ Error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
