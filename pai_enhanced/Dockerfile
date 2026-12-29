# syntax=docker/dockerfile:1
FROM python:3.13-slim-bookworm AS base

FROM base AS build
WORKDIR /src
# Ezrian/pai, based on 3.8.1. Keep the commit and archive digest in sync.
ADD --checksum=sha256:d2d15fa5166e3dfe8125e409a045930d694dbdb1ebe9cb8a941c1a02cf3bac8f https://codeload.github.com/Ezrian/pai/tar.gz/99b3bd69b53173be7c5141acbf62211fc1b96d81 /tmp/pai.tar.gz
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
ENV PAI_ENHANCED_VERSION=3.8.1-beta.7
CMD ["/opt/pai/bin/pai-service"]
