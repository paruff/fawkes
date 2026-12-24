---
title: Home
description: Fawkes Internal Developer Platform - Data-Driven Approach to Software Delivery Excellence
---

# Fawkes Internal Developer Platform

<figure markdown>
  ![Fawkes IDP Overview](assets/images/fawkes-idp.png){ width="400" }
  <figcaption>Fawkes Platform Overview</figcaption>
</figure>

Welcome to the Fawkes project! Fawkes is an open-source platform designed to help teams improve how they deliver software by implementing the **7 DORA AI capabilities** (plus the classic Accelerate delivery capabilities) through integrated tooling and practices. The capabilities come from "Accelerate" and the DORA reports. See the [DORA research library](research/dora/README.md) and [AI capabilities alignment](ai/dora-2025-alignment.md).

## 🎯 The Metrics Fawkes Works Toward

DORA's five software delivery metrics, as [dora.dev](https://dora.dev/guides/dora-metrics/) defines them. They show whether delivery is getting better. They aren't a target to hit.

| Metric | What it tells you |
| --- | --- |
| ![](assets/images/icons/lead-time.png){ width="24" } **Change lead time** | How long a change takes from commit to running in production |
| ![](assets/images/icons/deployment-frequency.png){ width="24" } **Deployment frequency** | How often changes are deployed to production |
| ![](assets/images/icons/mttr.png){ width="24" } **Failed deployment recovery time** | How long it takes to recover from a deployment that failed |
| ![](assets/images/icons/change-failure.png){ width="24" } **Change fail rate** | The share of deployments that need immediate attention, such as a rollback or a hotfix |
| **Deployment rework rate** | The share of deployments that were unplanned and made because of a production incident |

Fawkes doesn't measure all five yet. Its dashboard shows stand-ins for some of them.

## 🌟 DORA Capabilities & Metric Impact

DORA's research links technical capabilities to better software delivery. The grouping below, by metric, is Fawkes' own, and shows which tool covers which capability. It doesn't claim how much any one of them improves a metric.

### Deployment Frequency Drivers

Capabilities aimed at deployment frequency:

| Capability                                                                                                                     | Purpose                                           | Implementation                                         |
| ------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------- | ------------------------------------------------------ |
| ![](assets/images/icons/continuous-delivery.png){ width="24" } **Continuous Delivery**          | Ensuring software is always in a deployable state | Argo CD |
| ![](assets/images/icons/automation.png){ width="24" } **Deployment Automation**               | Automating the deployment process                 | Tekton, Argo CD                            |
| ![](assets/images/icons/continuous-integration.png){ width="24" } **Continuous Integration** | Frequently merging code changes                   | GitHub Actions                                         |
| ![](assets/images/icons/infrastructure.png){ width="24" } **Infrastructure as Code**         | Using cloud and infrastructure-as-code            | Terraform                                              |

### Lead Time Reducers

Capabilities aimed at lead time:

| Capability                                                                                                                     | Purpose                               | Implementation  |
| ------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------- | --------------- |
| ![](assets/images/icons/continuous-integration.png){ width="24" } **Continuous Integration** | Frequently merging code changes       | GitHub Actions  |
| ![](assets/images/icons/testing.png){ width="24" } **Test Automation**                              | Automated testing at all levels       | Selenium, JUnit |
| ![](assets/images/icons/architecture.png){ width="24" } **Loosely Coupled Architecture**               | Enabling independent team work        | Kubernetes      |
| ![](assets/images/icons/database.png){ width="24" } **Database Change Management**                 | Managing database changes effectively | Flyway          |

### Change Failure Rate Reducers

Capabilities aimed at change fail rate:

| Capability                                                                                                   | Purpose                               | Implementation      |
| ------------------------------------------------------------------------------------------------------------ | ------------------------------------- | ------------------- |
| ![](assets/images/icons/testing.png){ width="24" } **Test Automation**            | Automated testing at all levels       | Selenium, JUnit     |
| ![](assets/images/icons/quality.png){ width="24" } **Change Failure Rate Reduction**      | Improving code quality                | SonarQube           |
| ![](assets/images/icons/security.png){ width="24" } **Shift Left on Security**           | Early security testing                | OWASP ZAP           |
| ![](assets/images/icons/monitoring.png){ width="24" } **Monitoring and Observability** | Implementing comprehensive monitoring | Prometheus, Grafana |

### Recovery Time Improvers

Capabilities aimed at recovering faster:

| Capability                                                                                                             | Purpose                                | Implementation      |
| ---------------------------------------------------------------------------------------------------------------------- | -------------------------------------- | ------------------- |
| ![](assets/images/icons/incident.png){ width="24" } **Time to Restore Service**           | Quick incident resolution              | Grafana             |
| ![](assets/images/icons/monitoring.png){ width="24" } **Monitoring and Observability**           | Implementing comprehensive monitoring  | Prometheus, Grafana |
| ![](assets/images/icons/chaos.png){ width="24" } **Proactive Failure Management**         | Testing system resilience              | Chaos Mesh (add-on) |
| ![](assets/images/icons/infrastructure.png){ width="24" } **Infrastructure as Code** | Using cloud and infrastructure-as-code | Terraform           |

## 🔄 Capability Synergies

These capabilities build on each other. The diagram is Fawkes' own view, not a DORA finding:

```mermaid
graph TD
    A[Continuous Integration] --> B[Test Automation]
    B --> C[Continuous Delivery]
    C --> D[Deployment Automation]
    D --> E[Monitoring & Observability]
    E --> F[Incident Response]
    F --> A
    G[Infrastructure as Code] --> C
    G --> F
    H[Loosely Coupled Architecture] --> B
    H --> D
```

## 📈 Getting Started

!!! success "Start Here: Tutorials"
**New to Fawkes?** Begin with our guided tutorials to achieve your first success in under 30 minutes!

    [**Deploy Your First Service →**](tutorials/1-deploy-first-service.md){ .md-button .md-button--primary }

    Complete all 6 tutorials to master core Fawkes workflows:

    1. [Deploy Your First Service](tutorials/1-deploy-first-service.md) - 30 min
    2. [Add Distributed Tracing](tutorials/2-add-tracing-tempo.md) - 25 min
    3. [Consume Vault Secrets](tutorials/3-consume-vault-secret.md) - 30 min
    4. [Migrate to Buildpacks](tutorials/4-buildpack-migration.md) - 25 min
    5. [Create a Golden Path Template](tutorials/5-create-golden-path-template.md) - 35 min
    6. [Measure DORA Metrics](tutorials/6-measure-dora-metrics.md) - 30 min

### Alternative Learning Paths

1. [Choose your path](../README.md#-quick-start) — Docker stacks (10 min) or local k3d (20 min)
2. [Deploy your first service](tutorials/1-deploy-first-service.md)
3. [Dojo White Belt](https://github.com/paruff/uFawkesDojo) — guided curriculum

[View All Tutorials](tutorials/index.md){ .md-button }
[Explore All Capabilities](capabilities.md){ .md-button }
[Dojo Learning Path](https://github.com/paruff/uFawkesDojo){ .md-button }

---

## 📚 Documentation Navigation

### For Application Developers

Start here if you're using the Fawkes platform to build and deploy applications:

1. **[Getting Started](getting-started.md)** - Quick start guide for new users
2. **[Tutorials](tutorials/index.md)** - Step-by-step learning guides
3. **[How-To Guides](how-to/index.md)** - Task-specific instructions
4. **[Reference](reference/index.md)** - API docs, glossary, and configuration
5. **[Troubleshooting](troubleshooting.md)** - Common issues and solutions

### For Platform Engineers & Maintainers

Start here if you're building, operating, or contributing to the platform:

1. **[Architecture](architecture.md)** - Platform architecture overview
2. **[Contributing Guide](contributing.md)** - How to contribute
3. **[Development Guide](development.md)** - Development environment setup
4. **[Coding Standards](../CODING_STANDARDS.md)** - Code quality requirements
5. **[ADRs](adr/index.md)** - Architecture decision records
6. **[Operations](runbooks/index.md)** - Runbooks and procedures
7. **[Testing](testing/index.md)** - Testing strategies
8. **[Security Plane](security-plane/index.md)** - Security documentation

### By Topic Area

- **Deployment**: [Deployment Guides](deployment/index.md) | [GitOps How-Tos](how-to/gitops/onboard-service-argocd.md)
- **Observability**: [Observability Overview](observability/index.md) | [DORA Metrics](tutorials/6-measure-dora-metrics.md)
- **Security**: [Security Plane](security-plane/index.md) | [Security How-Tos](how-to/security/quality-gates-configuration.md)
- **Testing**: [Testing Overview](testing/index.md) | [Test Strategy](test-strategy.md)
- **AI/ML**: [AI Documentation](ai/index.md) | [Vector Database](ai/vector-database.md)
- **Data Platform**: [Data Platform](data-platform/index.md)
- **Design System**: [Design Documentation](design/index.md)
- **User Research**: [Research Documentation](research/index.md)

### Quick Links

- **[Glossary](reference/glossary.md)** - Terms and acronyms
- **[FAQ](faq.md)** - Frequently asked questions
- **[Playbooks](playbooks/index.md)** - Implementation playbooks
- **[Tools](tools/index.md)** - Platform tools documentation
- **[VSM](vsm/index.md)** - Value stream mapping
