# syntax=docker/dockerfile:1
FROM python:3.13-slim-bookworm AS base

FROM base AS build
WORKDIR /src
# Ezrian/pai, based on 3.8.1. Keep the commit and archive digest in sync.
ADD --checksum=sha256:bcf254c220d78f3d173a01d5c2168d39250b6fefaa47556b1be5c83dc93ab3b1 https://codeload.github.com/Ezrian/pai/tar.gz/fa126575f1aae1a93ad1e22dcb55c242498e0a06 /tmp/pai.tar.gz
RUN tar -xzf /tmp/pai.tar.gz --strip-components=1 \
    && python -m venv /opt/pai \
    && /opt/pai/bin/pip install --no-cache-dir . \
    && /opt/pai/bin/pip check

# CI runs this target separately. The final image contains no test dependencies.
FROM build AS test
RUN /opt/pai/bin/pip install --no-cache-dir pytest pytest-asyncio pytest-mock pyyaml
RUN /opt/pai/bin/python -m pytest -q --tb=short

FROM base AS runtime
COPY --from=build /opt/pai /opt/pai
ENV PAI_CONFIG_FILE=/data/options.json
ENV PAI_ENHANCED_VERSION=3.8.1-beta.8
CMD ["/opt/pai/bin/pai-service"]
