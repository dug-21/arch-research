#!/usr/bin/env bash
# D3 run: build (network none) -> internal network -> server + client -> verify -> tear down -> residue check.
# Pre-freeze shakedown only (test plan §5.2, P1). Not gate evidence: the validator re-runs host-side.
set -u
here=$(cd "$(dirname "$0")" && pwd)
out=${1:-$here/out}; tag=d3-$(date -u +%Y%m%d%H%M%S)-$$
mkdir -p "$out"; nonce=${D3_NONCE:-n$(od -An -N4 -tx4 /dev/urandom | tr -d ' ')}
printf '%s\n' "$nonce" > "$out/nonce"
listing() { echo "containers:"; podman ps -a --format '{{.Names}}' | sort; echo "networks:"; podman network ls --format '{{.Name}}' | sort; echo "volumes:"; podman volume ls --format '{{.Name}}' | sort; echo "images:"; podman images -a --format '{{.ID}}' | sort; }
listing > "$out/before.txt"
rc=0; step() { echo "== $*"; }

step "D3-1 build"
podman build --network none -t "localhost/$tag" "$here" > "$out/build.log" 2>&1; b=$?
digest=$(podman image inspect "localhost/$tag" --format '{{.Digest}}' 2>/dev/null)
echo "build_exit=$b digest=$digest"; [ $b -eq 0 ] || exit 10

step "D3-2 stack up"
# --dns 127.0.0.1: aardvark-dns still answers container names but forwards nothing upstream
# (closes the DNS egress channel on internal networks; external access goes via an allowlist proxy).
podman network create --internal --dns 127.0.0.1 "$tag-net" >/dev/null
podman run -d --init --name "$tag-server" --network "$tag-net" --network-alias server \
  --health-cmd "/usr/local/bin/d3 health 127.0.0.1:7000" "localhost/$tag" serve 0.0.0.0:7000 >/dev/null
# Names resolve via netavark + aardvark-dns (image fix); the --add-host workaround is retired.
dns=$(podman network inspect "$tag-net" --format '{{.DNSEnabled}}')
echo "dns_enabled=$dns"; [ "$dns" = "true" ] || { echo "DNS not enabled on $tag-net"; rc=25; }
podman run --rm --name "$tag-client" --network "$tag-net" \
  -v "$out:/io:Z" --user "$(id -u):$(id -g)" --userns keep-id \
  "localhost/$tag" probe server:7000 /io/nonce /io/responses.txt; c=$?
podman healthcheck run "$tag-server"; h=$?
echo "client_exit=$c server_health_exit=$h"; [ $c -eq 0 ] && [ $h -eq 0 ] || rc=20

step "D3-2b DNS egress closed"
if podman run --rm --network "$tag-net" --entrypoint /bin/sh "localhost/$tag" -c 'nslookup example.com >/dev/null 2>&1'; then
  echo "ext_dns=RESOLVES"; rc=26; else echo "ext_dns=blocked"; fi

step "D3-3 responses"
printf 'pong:%s:1\npong:%s:2\npong:%s:3\n' "$nonce" "$nonce" "$nonce" > "$out/expected.txt"
if cmp -s "$out/expected.txt" "$out/responses.txt"; then echo "responses=match"; else echo "responses=MISMATCH"; rc=30; fi

step "teardown"
podman rm -f -t 2 "$tag-server" >/dev/null; podman network rm "$tag-net" >/dev/null; podman rmi "localhost/$tag" >/dev/null
podman image prune -f --filter label=org.arch-research.d3-stage=build >/dev/null
listing > "$out/after.txt"
step "D3-4 residue"
if diff -u "$out/before.txt" "$out/after.txt"; then echo "residue=none"; else echo "residue=FOUND"; rc=40; fi
sha256sum "$out/responses.txt"
exit $rc
