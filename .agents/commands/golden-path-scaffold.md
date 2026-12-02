---
description: Scaffold new service from Fawkes golden-path template
agent: medium
---
Scaffold a new microservice from the Fawkes golden-path template.

## Usage

```
/golden-path-scaffold [--interactive] [--file <config.yaml>] [--name <name>] [--owner <team>] [--lang <lang>] [--framework <fw>] [--port <port>] [--deps <deps>]
```

## Parameters

- `--interactive` — Prompt for all parameters
- `--file` — YAML config file with all parameters
- `--name` — Service name (kebab-case)
- `--owner` — Owning team (e.g., team-platform)
- `--lang` — Language: python, go, nodejs, java, rust
- `--framework` — Framework: fastapi, gin, express, spring, actix
- `--port` — Container port (default: 8080)
- `--deps` — Comma-separated dependencies: postgresql,redis,kafka,etc.
- `--repo` — GitHub repo (e.g., github.com/acme/service)

## Examples

```
/golden-path-scaffold --interactive
/golden-path-scaffold --name payment-service --owner team-platform --lang python --framework fastapi --port 8080 --deps postgresql,redis
/golden-path-scaffold --file new-service.yaml
```

## Implementation

```bash
#!/bin/bash
set -euo pipefail

INTERACTIVE=false
CONFIG_FILE=""
SERVICE_NAME=""
OWNER=""
LANG=""
FRAMEWORK=""
PORT="8080"
DEPS=""
REPO=""

while [[ $# -gt 0 ]]; do
    case $1 in
        --interactive)
            INTERACTIVE=true
            shift
            ;;
        --file)
            CONFIG_FILE="$2"
            shift 2
            ;;
        --name)
            SERVICE_NAME="$2"
            shift 2
            ;;
        --owner)
            OWNER="$2"
            shift 2
            ;;
        --lang)
            LANG="$2"
            shift 2
            ;;
        --framework)
            FRAMEWORK="$2"
            shift 2
            ;;
        --port)
            PORT="$2"
            shift 2
            ;;
        --deps)
            DEPS="$2"
            shift 2
            ;;
        --repo)
            REPO="$2"
            shift 2
            ;;
        *)
            echo "Unknown option: $1"
            exit 1
            ;;
    esac
done

# Load from config file if provided
if [[ -n "$CONFIG_FILE" ]]; then
    if [[ ! -f "$CONFIG_FILE" ]]; then
        echo "Config file not found: $CONFIG_FILE"
        exit 1
    fi
    # Parse YAML (requires yq)
    SERVICE_NAME=$(yq -r '.service.name' "$CONFIG_FILE")
    OWNER=$(yq -r '.service.owner' "$CONFIG_FILE")
    LANG=$(yq -r '.service.language' "$CONFIG_FILE")
    FRAMEWORK=$(yq -r '.service.framework' "$CONFIG_FILE")
    PORT=$(yq -r '.service.port // 8080' "$CONFIG_FILE")
    DEPS=$(yq -r '.service.dependencies | join(",")' "$CONFIG_FILE")
    REPO=$(yq -r '.service.repo' "$CONFIG_FILE")
fi

# Interactive mode
if [[ "$INTERACTIVE" == "true" ]]; then
    read -p "Service name (kebab-case): " SERVICE_NAME
    read -p "Owner team: " OWNER
    read -p "Language (python/go/nodejs/java/rust): " LANG
    read -p "Framework: " FRAMEWORK
    read -p "Port [8080]: " PORT
    PORT=${PORT:-8080}
    read -p "Dependencies (comma-separated): " DEPS
    read -p "GitHub repo (github.com/org/repo): " REPO
fi

# Validate required
if [[ -z "$SERVICE_NAME" || -z "$OWNER" || -z "$LANG" || -z "$FRAMEWORK" ]]; then
    echo "Missing required parameters. Use --interactive or provide --name, --owner, --lang, --framework"
    exit 1
fi

# Derived values
DISPLAY_NAME=$(echo "$SERVICE_NAME" | sed 's/-/ /g' | sed 's/\b\w/\U&/g')
NAMESPACE_DEV="fawkes-dev"
NAMESPACE_STAGING="fawkes-staging"
NAMESPACE_PROD="fawkes"
ARGOCD_PROJECT="fawkes"
REPO_URL="https://$REPO.git"

TARGET_DIR="./$SERVICE_NAME"

echo "Scaffolding $SERVICE_NAME in $TARGET_DIR..."
mkdir -p "$TARGET_DIR"

# Template directory
TEMPLATE_DIR="/Users/philruff/projects/github/paruff/fawkes/templates"

# Function to render template
render() {
    local src="$1"
    local dst="$2"
    if [[ -f "$src" ]]; then
        sed \
            -e "s/{{SERVICE_NAME}}/$SERVICE_NAME/g" \
            -e "s/{{DISPLAY_NAME}}/$DISPLAY_NAME/g" \
            -e "s/{{OWNER}}/$OWNER/g" \
            -e "s/{{REPO_URL}}/$REPO_URL/g" \
            -e "s/{{LANG}}/$LANG/g" \
            -e "s/{{FRAMEWORK}}/$FRAMEWORK/g" \
            -e "s/{{PORT}}/$PORT/g" \
            -e "s/{{DEPS}}/$DEPS/g" \
            -e "s/{{NAMESPACE_DEV}}/$NAMESPACE_DEV/g" \
            -e "s/{{NAMESPACE_STAGING}}/$NAMESPACE_STAGING/g" \
            -e "s/{{NAMESPACE_PROD}}/$NAMESPACE_PROD/g" \
            -e "s/{{ARGOCD_PROJECT}}/$ARGOCD_PROJECT/g" \
            "$src" > "$dst"
    fi
}

# Generate files
echo "Generating catalog-info.yaml..."
render "$TEMPLATE_DIR/backstage-component.yaml" "$TARGET_DIR/catalog-info.yaml"

echo "Generating Tekton pipeline..."
mkdir -p "$TARGET_DIR/.tekton"
render "$TEMPLATE_DIR/tekton-pipeline.yaml" "$TARGET_DIR/.tekton/pipeline.yaml"

echo "Generating Helm chart..."
mkdir -p "$TARGET_DIR/charts/$SERVICE_NAME/templates"
render "$TEMPLATE_DIR/helm-chart/Chart.yaml" "$TARGET_DIR/charts/$SERVICE_NAME/Chart.yaml"
render "$TEMPLATE_DIR/helm-chart/values.yaml" "$TARGET_DIR/charts/$SERVICE_NAME/values.yaml"
render "$TEMPLATE_DIR/helm-chart/values-dev.yaml" "$TARGET_DIR/charts/$SERVICE_NAME/values-dev.yaml"
render "$TEMPLATE_DIR/helm-chart/values-staging.yaml" "$TARGET_DIR/charts/$SERVICE_NAME/values-staging.yaml"
render "$TEMPLATE_DIR/helm-chart/values-prod.yaml" "$TARGET_DIR/charts/$SERVICE_NAME/values-prod.yaml"
for tpl in deployment service ingress servicemonitor pdb networkpolicy; do
    render "$TEMPLATE_DIR/helm-chart/templates/$tpl.yaml" "$TARGET_DIR/charts/$SERVICE_NAME/templates/$tpl.yaml"
done

echo "Generating ArgoCD Applications..."
mkdir -p "$TARGET_DIR/argocd/base" "$TARGET_DIR/argocd/overlays/dev" "$TARGET_DIR/argocd/overlays/staging" "$TARGET_DIR/argocd/overlays/prod"
render "$TEMPLATE_DIR/argocd/base/kustomization.yaml" "$TARGET_DIR/argocd/base/kustomization.yaml"
render "$TEMPLATE_DIR/argocd/base/application.yaml" "$TARGET_DIR/argocd/base/application.yaml"
for env in dev staging prod; do
    render "$TEMPLATE_DIR/argocd/overlays/$env/kustomization.yaml" "$TARGET_DIR/argocd/overlays/$env/kustomization.yaml"
    render "$TEMPLATE_DIR/argocd/overlays/$env/application.yaml" "$TARGET_DIR/argocd/overlays/$env/application.yaml"
done

echo "Generating CI workflow..."
mkdir -p "$TARGET_DIR/.github/workflows"
render "$TEMPLATE_DIR/github-workflows/ci.yaml" "$TARGET_DIR/.github/workflows/ci.yaml"

echo "Generating Dockerfile..."
render "$TEMPLATE_DIR/Dockerfile.$LANG" "$TARGET_DIR/Dockerfile"

echo "Generating README.md..."
render "$TEMPLATE_DIR/README.md" "$TARGET_DIR/README.md"

echo "Generating .gitignore..."
render "$TEMPLATE_DIR/gitignore" "$TARGET_DIR/.gitignore"

# Initialize git
cd "$TARGET_DIR"
git init
git add .
git commit -m "chore: initial golden-path scaffold for $SERVICE_NAME"

echo ""
echo "✓ Scaffolded $SERVICE_NAME in $TARGET_DIR"
echo ""
echo "Generated structure:"
find "$TARGET_DIR" -type f | sort
echo ""
echo "Next steps:"
echo "1. cd $TARGET_DIR"
echo "2. Review generated files"
echo "3. git remote add origin $REPO_URL"
echo "4. git push -u origin main"
echo "5. ArgoCD will sync dev overlay automatically"
echo "6. Visit Backstage → Components → $SERVICE_NAME"
echo "7. Configure secrets in OpenBao (see argocd/overlays/dev/externalsecret.yaml)"
```

## Expected Output

```
Scaffolding payment-service in ./payment-service...
Generating catalog-info.yaml...
Generating Tekton pipeline...
Generating Helm chart...
Generating ArgoCD Applications...
Generating CI workflow...
Generating Dockerfile...
Generating README.md...
Generating .gitignore...

✓ Scaffolded payment-service in ./payment-service

Generated structure:
payment-service/.github/workflows/ci.yaml
payment-service/.gitignore
payment-service/.tekton/pipeline.yaml
payment-service/argocd/base/application.yaml
payment-service/argocd/base/kustomization.yaml
payment-service/argocd/overlays/dev/application.yaml
payment-service/argocd/overlays/dev/kustomization.yaml
payment-service/argocd/overlays/prod/application.yaml
payment-service/argocd/overlays/prod/kustomization.yaml
payment-service/argocd/overlays/staging/application.yaml
payment-service/argocd/overlays/staging/kustomization.yaml
payment-service/catalog-info.yaml
payment-service/charts/payment-service/Chart.yaml
payment-service/charts/payment-service/templates/deployment.yaml
payment-service/charts/payment-service/templates/ingress.yaml
payment-service/charts/payment-service/templates/networkpolicy.yaml
payment-service/charts/payment-service/templates/pdb.yaml
payment-service/charts/payment-service/templates/servicemonitor.yaml
payment-service/charts/payment-service/templates/service.yaml
payment-service/charts/payment-service/values-dev.yaml
payment-service/charts/payment-service/values-prod.yaml
payment-service/charts/payment-service/values-staging.yaml
payment-service/charts/payment-service/values.yaml
payment-service/Dockerfile
payment-service/README.md

Next steps:
1. cd payment-service
2. Review generated files
3. git remote add origin https://github.com/acme/payment-service.git
4. git push -u origin main
5. ArgoCD will sync dev overlay automatically
6. Visit Backstage → Components → payment-service
7. Configure secrets in OpenBao
```
