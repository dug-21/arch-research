#!/usr/bin/env bash
# Build the member image and start the long-lived member container in vinculum's create-container.sh shape
# (@39fa2db lines 64-76): provisioning runs as --user 0 --network none (empty ws, chown 10001:10001, chmod 0700),
# then the keeper: run -d --init --user 10002 --cap-drop ALL --security-opt no-new-privileges -v ws:ws, sleep infinity.
# Deviations (PREREG §2.2): podman not docker; host source path differs from the container path (no /srv on host);
# A6 caps added. Requires $R/GO. Spends disk: asks nothing itself; the leader obtains the owner's pull approval.
. "$(dirname "$0")/lib.sh"
frozen_check; go_check
. "$BAT/params.env"
BASE=$(cat "$R/base.ref" 2>/dev/null) || die "no $R/base.ref"
[[ "$BASE" =~ ^[a-z0-9./_-]+(:[A-Za-z0-9._-]+)?@sha256:[0-9a-f]{64}$ ]] || die "base.ref not digest-pinned: $BASE"
mkd "$R/build" "image build context"
cp "$BAT/Containerfile" "$R/build/Containerfile"
pm build --build-arg BASE="$BASE" --build-arg CLAUDE_CODE_VERSION="$CLAUDE_CODE_VERSION" -t "$IMAGE" "$R/build"
logpath image "$(pm image inspect "$IMAGE" --format '{{.Id}}')" "member image $IMAGE"
logpath image "$BASE" "pulled base"
HWS="$R/cand/ws/wfh017"; mkd "$HWS" "candidate workspace (host side of $CWS)"
for c in "find $CWS -mindepth 1 -delete" "chown 10001:10001 $CWS" "chmod 0700 $CWS"; do
  # shellcheck disable=SC2086
  pm run --rm --user 0 --network none -v "$HWS:$CWS" "$IMAGE" /usr/bin/$c
done
pm run -d --name "$CTR" --init --user 10002 --cap-drop ALL --security-opt no-new-privileges \
  --cpus="$CPUS" --memory="$MEM" --memory-swap="$MEM" -v "$HWS:$CWS" "$IMAGE" /usr/bin/sleep infinity
logpath container "$CTR" "member container (long-lived; removed by cleanup.sh)"
