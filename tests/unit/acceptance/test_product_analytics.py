"""Steps for product_analytics.feature: the real Plausible and Backstage manifests."""

import re
from pathlib import Path
from urllib.parse import urlparse

import yaml
from pytest_bdd import parsers, scenarios, then, when

scenarios("product_analytics.feature")

ROOT = Path(__file__).resolve().parents[3]


def manifests() -> dict[str, dict]:
    docs = yaml.safe_load_all((ROOT / "platform/apps-deferred/plausible/deployment.yaml").read_text())
    return {f"{d['kind']}/{d['metadata']['name']}": d for d in docs if d}


@when("I look at the analytics configuration", target_fixture="plausible")
def plausible_manifests() -> dict[str, dict]:
    return manifests()


@when("I look at the Backstage configuration", target_fixture="backstage")
def backstage_config() -> dict:
    configmap = yaml.safe_load((ROOT / "platform/apps/backstage/app-config.yaml").read_text())
    return yaml.safe_load(configmap["data"]["app-config.yaml"])


@then("public sign-up is disabled and logins are required")
def no_public_signup(plausible: dict[str, dict]) -> None:
    config = plausible["ConfigMap/plausible-config"]["data"]
    assert (config["DISABLE_REGISTRATION"], config["DISABLE_AUTH"]) == ("true", "false")


@then("failed login attempts are not logged")
def no_login_logging(plausible: dict[str, dict]) -> None:
    assert plausible["ConfigMap/plausible-config"]["data"]["LOG_FAILED_LOGIN_ATTEMPTS"] == "false"


@then(parsers.parse('Backstage reports as "{domain}" using the script from Plausible\'s own address'))
def backstage_reports(backstage: dict, domain: str) -> None:
    plausible = backstage["app"]["analytics"]["plausible"]
    base = manifests()["ConfigMap/plausible-config"]["data"]["BASE_URL"]
    assert plausible["domain"] == domain
    assert plausible["src"] == f"{base}/js/script.js"


@then(parsers.parse('Backstage forwards "{path}" to the Plausible service'))
def backstage_proxies(backstage: dict, path: str) -> None:
    target = urlparse(backstage["proxy"]["endpoints"][path]["target"])
    service = manifests()["Service/plausible"]
    assert target.hostname == f"{service['metadata']['name']}.{service['metadata']['namespace']}.svc"
    assert target.port in {p["port"] for p in service["spec"]["ports"]}


@then(
    parsers.parse('Plausible keeps its accounts in the shared Postgres database "{database}" with its own stored login')
)
def accounts_in_postgres(plausible: dict[str, dict], database: str) -> None:
    config = plausible["ConfigMap/plausible-config"]["data"]
    assert (config["DATABASE_HOST"], config["DATABASE_NAME"]) == ("db-shared-dev-rw.fawkes.svc.cluster.local", database)
    stored = (ROOT / "scripts/store-secrets.sh").read_text()
    assert re.search(
        rf"^store fawkes db-plausible-credentials db_login plausible_user {database}$", stored, re.MULTILINE
    )


@then("it keeps its events in the bundled ClickHouse")
def events_in_clickhouse(plausible: dict[str, dict]) -> None:
    url = urlparse(plausible["ConfigMap/plausible-config"]["data"]["CLICKHOUSE_DATABASE_URL"])
    clickhouse = plausible["Service/plausible-clickhouse"]
    assert url.hostname == clickhouse["metadata"]["name"]
    assert url.port in {p["port"] for p in clickhouse["spec"]["ports"]}


@then("its admin password and secret key come from the secret store, not the repository")
def no_committed_credentials(plausible: dict[str, dict]) -> None:
    assert "Secret/plausible-secret" not in plausible
