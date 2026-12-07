# Rootless devcontainer: host setup runbook

**Run:** workflow-harness-016 (issue #80). **Status:** working setup record, not evidence. Nothing here is
`proven`; the escape battery (`product/research/workflow-harness-016/reports/escape-battery.md`) decides that.

**Model.** An ordinary, **non-admin** host user runs its own rootless Docker engine. This project's
devcontainer runs on that engine. Container root maps to that user, and every other container UID maps to its
subordinate range, so nothing in the container is host root. The system Docker daemon is not touched: no
config change, no restart, no effect on other containers.

**Fallback.** The previous standard config (docker-in-docker on the system engine) is preserved on branch
`devcontainer/standard`. Check that branch out to open the repo the old way.

Placeholders: `<dev-user>` = the new non-admin user; `<ws>` = the repo clone in its home.

---

## 1. One-time, as an admin account

```bash
# Keep the system engine from being upgraded/restarted by any install below
sudo apt-mark hold docker-ce docker-ce-cli containerd.io

# Prerequisites. Simulate first: must show only NEW installs, no upgrades.
# Pin docker-ce-rootless-extras to the installed engine version (apt-cache policy docker-ce).
sudo apt-get install --simulate --no-install-recommends uidmap dbus-user-session slirp4netns acl docker-ce-rootless-extras=<installed-version>
sudo apt-get install --no-install-recommends uidmap dbus-user-session slirp4netns acl docker-ce-rootless-extras=<installed-version>

# The user: normal login account, NOT in sudo/docker/adm/lxd/incus/libvirt
sudo adduser <dev-user>
id <dev-user>

# Subordinate IDs: replace adduser's default 65,536 with one large contiguous block
# (nested POCs need more). Check /etc/subuid and /etc/subgid for overlaps first.
grep <dev-user> /etc/subuid                       # name:start:count
sudo usermod --del-subuids <start>-<start+count-1> --del-subgids <start>-<start+count-1> <dev-user>
sudo usermod --add-subuids 1000000-1999999 --add-subgids 1000000-1999999 <dev-user>

sudo loginctl enable-linger <dev-user>            # engine runs without an open login
ls -ld /home/*                                     # other homes should be drwx------
```

Add an SSH public key to `/home/<dev-user>/.ssh/authorized_keys` (dir 700, file 600, owned by the user).

## 2. As `<dev-user>`, via a real login session

**Log in with `ssh <dev-user>@host` or VS Code Remote-SSH, not `su`/`sudo -u`.** Those do not start a
systemd user session, and the setup tool then falls back to a manual mode that does not survive logout.
Check first:

```bash
echo $XDG_RUNTIME_DIR                 # /run/user/<uid>
systemctl --user status | head -3     # State: running
```

Install and verify:

```bash
dockerd-rootless-setuptool.sh install
systemctl --user status docker        # active (running)
docker context ls                     # rootless * -> unix:///run/user/<uid>/docker.sock
docker run --rm hello-world
cat /proc/$(pgrep -u $USER -x dockerd)/uid_map
#   0  <uid>  1
#   1  1000000  1000000               # full block mapped
```

If an earlier attempt ran in manual mode, remove its `XDG_RUNTIME_DIR` / `DOCKER_HOST` exports from
`~/.bashrc` and repoint the context:
`docker context update rootless --docker "host=unix:///run/user/$(id -u)/docker.sock"`.

From the admin account, confirm the system engine was not restarted:
`systemctl show docker -p ActiveEnterTimestamp` (unchanged) and `docker ps` (other containers up).

## 3. Workspace permissions (as `<dev-user>`, before first open)

The agent runs as container UID 1000 = host UID `<subuid-start> + 999` (1000999 with the block above).
Give that UID write access to the workspace (the definition lock below is optional):

```bash
git clone <repo-url> <ws>
START=$(awk -F: -v u="$USER" '$1==u{print $2}' /etc/subuid)
AGENT=$((START + 999))

setfacl -R -m u:$AGENT:rwX -m d:u:$AGENT:rwX -m d:u:$(id -u):rwX <ws>
chmod +t <ws>                                                # agent cannot rename/delete your files at the root
```

**Optional hardening: lock the definition (deferred during active development).** Makes `.devcontainer/`
agent-read-only, so the agent cannot change its own boundary. Cost: anything that touches `.devcontainer/`
(pull, switch, merge) must then run from a host terminal, not inside the container.

```bash
setfacl -R -x u:$AGENT -x d:u:$AGENT <ws>/.devcontainer     # lock: definition agent read-only
chmod -R go-w <ws>/.devcontainer
# unlock: setfacl -R -m u:$AGENT:rwX -m d:u:$AGENT:rwX <ws>/.devcontainer

# check (when locked): no agent entry on the definition
getfacl -p <ws>/.devcontainer/rootless/devcontainer.json | grep -q ":$AGENT:" && echo "FIX: agent can write" || echo "ok"
```

Files the agent creates are owned by `$AGENT` on the host; the default ACL keeps them writable by you.

## 4. Open

VS Code → Remote-SSH to `<dev-user>` → open `<ws>` → **Reopen in Container**.

Inside, set up credentials fresh (do not copy the old environment's home wholesale):
`gh auth login`, `claude` login, and the Unimatrix client (it is a client for a remote server; install it and
supply its connection config).

## 5. Rules this model depends on

- **The agent never becomes container root.** No sudo in the image; never `docker exec -u root` on the
  agent's behalf. Container root *is* `<dev-user>` on the host.
- **The definition: locked, or reviewed.** With the §3 lock, the agent cannot edit `.devcontainer/`. Without
  it (accepted risk while developing), an agent edit takes effect at the next rebuild: `initializeCommand`
  runs on the host as `<dev-user>`, and run options can loosen. The reach is `<dev-user>`'s account and
  engine, not root. Before every rebuild: `git diff HEAD -- .devcontainer/` and `git log -3 -- .devcontainer/`.
- **One shared account for all Programs (accepted risk, 2026-12-07).** Every Program's devcontainer runs
  under the same `<dev-user>` and engine, so a breach to container root in one Program reaches the others.
  Accepted while all Programs are under one human's operation; revisit when Jurati/Vinculum are functional.
  Per-Program accounts are a V2 improvement that needs no re-foundation.
- **Watch for a second config.** The agent can create a `.devcontainer.json` at the repo root or a
  `.devcontainer/<name>/` folder (when unlocked). VS Code would then show a config picker on open; if it
  does, something added a config: inspect and delete it. (Known gap; escape-battery item EB-7.9.)
- **Don't run git or workspace tasks on the host in `<ws>`.** Agent-written hooks or `.git/config` would run
  as `<dev-user>`. Use git inside the container.
- Containers on this engine cannot reach the host's `127.0.0.1` (`--disable-host-loopback`). A host
  service meant for them must listen where they can reach it.

## 6. Troubleshooting nested POCs (inside the container)

- `crun: mount proc ... Operation not permitted`: needs `systempaths=unconfined` (in `runArgs`; an H1
  relaxation, allowed because container root is unprivileged on the host).
- `crun: open /proc/sys/net/ipv4/ping_group_range: Read-only file system`: Podman's default sysctls;
  the image's `containers.conf` sets `default_sysctls = []`.
- Nested networking fails: confirm `/dev/net/tun` is present; otherwise use `podman run --network host`.
- Container names don't resolve on a nested user network: `podman info --format '{{.Host.NetworkBackend}}'` must
  print `netavark` (the image sets it in `containers.conf`). Networks or containers created under the old CNI
  backend are not migrated: remove them (`podman network prune`, recreate containers) or `podman system reset`.
- `netavark: iptables ...` errors: nested netavark programs iptables inside the rootless network namespace;
  the host kernel must provide the iptables/nf_tables modules (it already does if the outer rootless engine
  networks work).
- `newuidmap ... write to uid_map failed: Operation not permitted`: the binaries must carry file capabilities, not setuid (Dockerfile does this). Also check `/etc/subuid` has `vscode:100000:65536`.
- `fuse: device not found`: the container needs `--device /dev/fuse` (in `runArgs`).

## 7. Undo

As `<dev-user>`: `dockerd-rootless-setuptool.sh uninstall`; `rootlesskit rm -rf ~/.local/share/docker`.
As admin: `sudo loginctl disable-linger <dev-user>`; `sudo deluser --remove-home <dev-user>`;
`sudo apt-get purge docker-ce-rootless-extras` (and any prerequisites that were not installed before);
`sudo apt-mark unhold docker-ce docker-ce-cli containerd.io` when ready for a planned engine upgrade.

## Provenance

`seccomp.json` is Podman's default profile, copied unmodified from `containers/common`
(`pkg/seccomp/seccomp.json`, main branch, fetched 2026-12-06),
sha256 `886ae167646b7e5db381ecf7c31e6de720a8e8da15cf3202fe1f67f424af2b75`. It allows `unshare`, `mount`,
`clone` and `setns` without CAP_SYS_ADMIN, which Docker's default profile blocks.

**Local change (2026-12-07, owner-approved), current sha256
`fa20eded9ce07fe6afa532b61db35900cd950a11949f8c0eb1679549927233db`.** `sethostname` and `setdomainname` moved
from "allowed only with CAP_SYS_ADMIN" to an unconditional allow. The removed lines are those two names in the
CAP_SYS_ADMIN-conditioned ALLOW rule and in its matching ERRNO rule. **Why:** Docker evaluates the capability
condition once, against the *outer* container's capabilities, which have no CAP_SYS_ADMIN. The deny rule is
therefore compiled into the filter, and nested processes inherit it, so nested rootless Podman failed with
`crun: sethostname: Operation not permitted`. Reproduced without Podman: `unshare -Uru sh -c 'hostname x'`
was refused. **Security effect:** the kernel still requires CAP_SYS_ADMIN in the user namespace that owns
the UTS namespace, so the agent can rename only a UTS namespace it created itself, never its own
container's. To restore upstream, re-fetch the file and check the original hash above.
**Verified after rebuild (2026-12-07, inside the container):** the hash above is applied, and nested
`podman run --rm alpine hostname` succeeds without `--uts=host`. Record:
`product/research/workflow-harness-016/reports/feasibility-log.md`.
