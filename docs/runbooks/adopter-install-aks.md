# Install Fawkes on AKS from a tagged release

**Audience:** an adopter with an Azure subscription and a GitHub account, who has not worked on Fawkes.
**Result:** an AKS cluster running Argo CD, built from one Fawkes release tag, with the platform pinned to that tag.
**Time:** about 90 minutes, most of it waiting for Azure.
**Status:** draft. It is not proven until someone other than its author follows it and records the result at the end (#2353).

A release is the git tag `vX.Y.Z` (ADR-044). Everything below uses one tag. The first release these steps build from is `v0.3.167`.

## Before you start

- An Azure subscription where you can create resource groups and an AKS cluster (Contributor or Owner).
- `az` (signed in with `az login`), `terraform` 1.11 or later, `kubectl`, `kubelogin`, `git`.
- A storage account and container for Terraform state. Create them yourself; the roots never create their own state store.
- The public IP address you will run Terraform from, as a `/32`. The API server rejects `0.0.0.0/0`.
- The tag to install. Pick the newest on the releases page of github.com/paruff/fawkes and use it everywhere below in place of `v0.3.167`.

## 1. Copy the two Terraform roots

```bash
git clone --depth 1 --branch v0.3.167 https://github.com/paruff/fawkes.git fawkes-src
mkdir -p my-infra/aks my-infra/argocd
cp fawkes-src/infra/terraform/modules/azure/examples/adopter/aks/main.tf.example     my-infra/aks/main.tf
cp fawkes-src/infra/terraform/modules/azure/examples/adopter/argocd/main.tf.example  my-infra/argocd/main.tf
```

If you chose a newer tag, edit every `?ref=` string in each file to that tag. They must match. Also set the `azurerm` `version` in `aks/main.tf` to the one the tag's modules pin (`grep -A1 hashicorp/azurerm fawkes-src/infra/terraform/modules/azure/network/main.tf`), or `terraform init` finds no version that fits both. Commit `my-infra` to your own repository; keep tfvars, state and kubeconfig out of it.

**Check:** `grep -rn 'ref=' my-infra` prints the same tag on every line.

## 2. Build the cluster

```bash
cd my-infra/aks
terraform init \
  -backend-config="resource_group_name=<state resource group>" \
  -backend-config="storage_account_name=<state storage account>" \
  -backend-config="container_name=<state container>" \
  -backend-config="key=aks.tfstate" \
  -backend-config="use_azuread_auth=true"
export TF_VAR_subscription_id="<subscription id>"
terraform plan -out=aks.tfplan \
  -var location=<region> -var name=<short name> \
  -var 'api_server_authorized_ips=["<your ip>/32"]'
```

Read the plan. It should create one resource group, one virtual network with its AKS subnet, and one AKS cluster with a system pool and a user pool, and destroy nothing. Then apply the saved plan:

```bash
terraform apply aks.tfplan
```

**Check:** `terraform output` shows `resource_group_name` and `cluster_name`.

## 3. Get access to the cluster

```bash
az aks get-credentials -g "$(terraform output -raw resource_group_name)" \
  -n "$(terraform output -raw cluster_name)" --file ../kubeconfig
export KUBECONFIG="$PWD/../kubeconfig"
kubelogin convert-kubeconfig -l azurecli
kubectl get nodes
```

**Check:** every node is `Ready`. A timeout means your IP is not in `api_server_authorized_ips`.

## 4. Install Argo CD

```bash
cd ../argocd
terraform init \
  -backend-config="resource_group_name=<state resource group>" \
  -backend-config="storage_account_name=<state storage account>" \
  -backend-config="container_name=<state container>" \
  -backend-config="key=argocd.tfstate" \
  -backend-config="use_azuread_auth=true"
terraform plan -out=argocd.tfplan -var kubeconfig_path="$KUBECONFIG"
terraform apply argocd.tfplan
```

**Check:** `kubectl -n argocd get pods` shows every pod `Running` and ready.

## 4b. Create OpenBao's unseal key

The platform keeps its secrets in OpenBao, and OpenBao cannot start without a random key in the Secret `openbao/openbao-unseal-key`. Create it **before** the applications sync, or OpenBao never starts, nothing that reads a secret becomes healthy, and step 6 fails (run 51131814108 on #2353). The scripts use whatever cluster `kubectl` points at, so set it explicitly and check first:

```bash
export KUBECONFIG="$PWD/kubeconfig"   # the file from step 3
kubectl config current-context        # must be your new cluster
./fawkes-src/scripts/bootstrap-secrets.sh
```

**Check:** the script prints `created openbao/openbao-unseal-key`. Run again, it prints `keep` and changes nothing. **Back this Secret up once, apart from the cluster, and never delete it or OpenBao's volume**: without it the stored secrets cannot be read.

## 5. Point Argo CD at the release

The bootstrap manifests in `platform/bootstrap/` read the platform from `fawkesRevision`, which defaults to `HEAD`. Set it to your tag in your copy of the two ApplicationSets (`platform-applicationset.yaml`, `path-based-applications.yaml`):

```yaml
- fawkesRevision: v0.3.167
```

Apply them through your GitOps repository, not by hand, so the change is reviewed.

**Check:** `kubectl -n argocd get applications -o custom-columns=NAME:.metadata.name,REV:.spec.source.targetRevision` shows `v0.3.167` for every application that comes from github.com/paruff/fawkes.

## 5b. Store the platform's secrets

Once Argo CD has started OpenBao (`kubectl -n openbao get pods` shows `openbao-0` ready), store the generated secrets. External Secrets copies each one into the Kubernetes Secret of the same name:

```bash
./fawkes-src/scripts/store-secrets.sh
```

A few values no script can generate: GitHub OAuth and tokens, a Slack webhook. Put each in by hand, for example `./fawkes-src/scripts/put-secret.sh fawkes dora-metrics-github-token token=-` (it reads the value from stdin; see `docs/how-to/security/secrets-management.md`). Until you do, the applications that read them stay `Degraded`; that is expected, not a failed install.

**Check:** `kubectl get externalsecret -A` shows `SecretSynced` for the secrets you stored.

## 6. Verify

```bash
kubectl -n argocd get applications
```

**Check:** every application reaches `Synced` and `Healthy`. Some take 10 to 20 minutes. Applications that wait for a secret you have not put in yet (step 5b) stay `Degraded`; record which. Record any other that does not.

## Tear down

Destroy in reverse order, `argocd` then `aks`, with `terraform plan -destroy -out=...` and read it first. Do not delete the state storage until both are destroyed.

## Result log (fill in on the issue, not here)

Whoever follows this runbook for the first time posts a comment on #2353 with:

| Item | Value |
| --- | --- |
| Your GitHub login (not the author) | |
| Tag used | |
| Date and total time | |
| Steps that failed or were unclear | |
| Applications not Synced and Healthy at the end | |
| Cluster torn down? | |
