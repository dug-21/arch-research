# Rootless variant (workflow-harness-016). Everything that needs root happens here, at build time,
# because the agent has no sudo at run time.
FROM mcr.microsoft.com/devcontainers/base:noble

ARG YQ_VERSION=v4.44.3

RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      build-essential jq \
      podman buildah crun uidmap slirp4netns fuse-overlayfs catatonit \
 && rm -rf /var/lib/apt/lists/*

# yq (mikefarah): YAML evidence parsing
RUN curl -fsSL "https://github.com/mikefarah/yq/releases/download/${YQ_VERSION}/yq_linux_$(dpkg --print-architecture)" \
      -o /usr/local/bin/yq \
 && chmod +x /usr/local/bin/yq

# Nested rootless Podman for POCs: vscode gets a sub-range inside the container's own ID space.
# The outer engine maps container IDs 1..1000000, so 100000-165535 fits.
RUN echo "vscode:100000:65536" > /etc/subuid \
 && echo "vscode:100000:65536" > /etc/subgid

# No systemd in the container: use cgroupfs and file event logging for nested Podman.
RUN mkdir -p /etc/containers \
 && printf '[engine]\ncgroup_manager = "cgroupfs"\nevents_logger = "file"\n' > /etc/containers/containers.conf

# Remove the agent's sudo. Container root is the host user under rootless Docker.
RUN rm -f /etc/sudoers.d/vscode \
 && (gpasswd -d vscode sudo 2>/dev/null || true)
