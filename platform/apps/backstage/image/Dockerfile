# Fawkes Backstage image: upstream Backstage plus MkDocs, so TechDocs can build docs sites
# inside the container (techdocs.builder: local, generator.runIn: local). The upstream image
# has no Python, so without this no docs site is ever generated (#1805, criterion 5).
# Nothing builds this any more: uFawkes/fawkes-backstage builds, scans and signs the image (#3463).
FROM ghcr.io/backstage/backstage:1.55.2

USER root

# Debian 13's python3 is 3.13. A venv keeps MkDocs out of the system Python.
RUN apt-get update \
  && apt-get install -y --no-install-recommends python3 python3-venv \
  && rm -rf /var/lib/apt/lists/* \
  && python3 -m venv /opt/techdocs-venv \
  && /opt/techdocs-venv/bin/pip install --no-cache-dir mkdocs-techdocs-core==2.0.0 \
  && /opt/techdocs-venv/bin/mkdocs --version

ENV PATH=/opt/techdocs-venv/bin:$PATH

USER node
