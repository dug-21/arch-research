# Rootless variant (workflow-harness-016). Everything that needs root happens here, at build time,
# because the agent has no sudo at run time.
FROM mcr.microsoft.com/devcontainers/base:noble

ARG YQ_VERSION=v4.44.3

RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      build-essential jq \
      podman buildah crun uidmap slirp4netns fuse-overlayfs catatonit libcap2-bin \
      netavark aardvark-dns \
 && rm -rf /var/lib/apt/lists/*

# yq (mikefarah): YAML evidence parsing
RUN curl -fsSL "https://github.com/mikefarah/yq/releases/download/${YQ_VERSION}/yq_linux_$(dpkg --print-architecture)" \
      -o /usr/local/bin/yq \
 && chmod +x /usr/local/bin/yq

# Nested rootless Podman for POCs: vscode gets a sub-range inside the container's own ID space.
# The outer engine maps container IDs 1..1000000, so 100000-165535 fits.
RUN echo "vscode:100000:65536" > /etc/subuid \
 && echo "vscode:100000:65536" > /etc/subgid

# newuidmap/newgidmap: file capabilities instead of setuid root (as Podman's own images do).
# Setuid root opens the map file as container root, which lacks CAP_SYS_ADMIN, so the kernel
# refuses the write. With file caps it runs as vscode, the owner of the new namespace.
RUN chmod 0755 /usr/bin/newuidmap /usr/bin/newgidmap \
 && setcap cap_setuid+ep /usr/bin/newuidmap \
 && setcap cap_setgid+ep /usr/bin/newgidmap

# No systemd in the container: use cgroupfs and file event logging for nested Podman.
# netavark + aardvark-dns instead of CNI: names resolve between containers on user networks,
# including --internal ones (CNI here has no dnsname plugin, so DNSEnabled was false). Outbound for
# rootless stays slirp4netns; pasta (passt) is not needed for this and is not installed.
RUN mkdir -p /etc/containers \
 && printf '[containers]\ndefault_sysctls = []\n\n[engine]\ncgroup_manager = "cgroupfs"\nevents_logger = "file"\n\n[network]\nnetwork_backend = "netavark"\n' > /etc/containers/containers.conf

# Remove the agent's sudo. Container root is the host user under rootless Docker.
RUN rm -f /etc/sudoers.d/vscode \
 && (gpasswd -d vscode sudo 2>/dev/null || true)

# Rust via rustup, not the devcontainers rust feature (that feature forces seccomp=unconfined).
ENV RUSTUP_HOME=/usr/local/rustup CARGO_HOME=/usr/local/cargo PATH=/usr/local/cargo/bin:$PATH
RUN curl -fsSL https://sh.rustup.rs | sh -s -- -y --no-modify-path --profile default --default-toolchain stable \
 && chown -R vscode:vscode /usr/local/rustup /usr/local/cargo
