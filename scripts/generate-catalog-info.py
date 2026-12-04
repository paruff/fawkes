#!/usr/bin/env python3
"""
Generate catalog-info.yaml for Fawkes services from a template.

Usage:
    python scripts/generate-catalog-info.py --name space-metrics --description "..." --tags python,fastapi,space
    python scripts/generate-catalog-info.py --config services/catalog-config.yaml
"""

import argparse
import sys
from pathlib import Path
from typing import Any

import yaml

TEMPLATE = """# Copyright (c) 2025  Philip Ruff
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND,
# EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF
# MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
# IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM,
# DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR
# OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE
# OR OTHER DEALINGS IN THE SOFTWARE.

apiVersion: backstage.io/v1alpha1
kind: Component
metadata:
  name: {name}
  description: {description}
  annotations:
    github.com/project-slug: paruff/fawkes
{golden_path_annotation}
  tags:
{tags_yaml}
spec:
  type: service
  lifecycle: {lifecycle}
  owner: {owner}
  system: {system}
"""


def generate_catalog_info(
    name: str,
    description: str,
    tags: list[str],
    lifecycle: str = "production",
    owner: str = "platform-team",
    system: str = "devex",
    golden_path: str | None = None,
) -> str:
    """Generate catalog-info.yaml content."""
    tags_yaml = "\n".join(f"    - {tag}" for tag in tags)
    golden_path_annotation = f'    fawkes.io/golden-path: "{golden_path}"' if golden_path else ""

    return TEMPLATE.format(
        name=name,
        description=description,
        tags_yaml=tags_yaml,
        lifecycle=lifecycle,
        owner=owner,
        system=system,
        golden_path_annotation=golden_path_annotation,
    )


def load_config(config_path: Path) -> dict[str, Any]:
    """Load service catalog configuration from YAML."""
    with open(config_path) as f:
        return yaml.safe_load(f)


def main():
    parser = argparse.ArgumentParser(description="Generate catalog-info.yaml for Fawkes services")
    parser.add_argument("--name", help="Service name (e.g., space-metrics)")
    parser.add_argument("--description", help="Service description")
    parser.add_argument("--tags", help="Comma-separated tags (e.g., python,fastapi,space)")
    parser.add_argument("--lifecycle", default="production", help="Lifecycle stage")
    parser.add_argument("--owner", default="platform-team", help="Owner team")
    parser.add_argument("--system", default="devex", help="System name")
    parser.add_argument("--golden-path", help="Golden path annotation value")
    parser.add_argument("--output", help="Output file path (default: stdout)")
    parser.add_argument("--config", help="YAML config file with multiple services")

    args = parser.parse_args()

    if args.config:
        config = load_config(Path(args.config))
        services = config.get("services", [])
        for svc in services:
            # Convert kebab-case keys to snake_case for function arguments
            svc_args = {k.replace("-", "_"): v for k, v in svc.items()}
            output_path = Path(svc_args.pop("output", f"services/{svc_args['name']}/catalog-info.yaml"))
            content = generate_catalog_info(**svc_args)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            with open(output_path, "w") as f:
                f.write(content)
            print(f"Generated {output_path}")
        return

    if not args.name or not args.description:
        parser.error("--name and --description are required (or use --config)")

    tags = [t.strip() for t in args.tags.split(",")] if args.tags else ["python", "fastapi"]

    content = generate_catalog_info(
        name=args.name,
        description=args.description,
        tags=tags,
        lifecycle=args.lifecycle,
        owner=args.owner,
        system=args.system,
        golden_path=args.golden_path,
    )

    if args.output:
        Path(args.output).write_text(content)
        print(f"Generated {args.output}")
    else:
        print(content)


if __name__ == "__main__":
    main()
