#!/usr/bin/env bash
# Delete ONLY what PATHLOG.tsv lists (containers, then images, then paths, newest first). Never follows symlinks
# (rm -rf does not), refuses any path outside /tmp/wfh-017 or a /tmp/wfh017-* probe target. du before/after.
. "$(dirname "$0")/lib.sh"
[ -f "$PATHLOG" ] || die "no PATHLOG"
out="$EVID/cleanup-$(date -u +%Y%m%dT%H%M%SZ).log"; mkdir -p "$EVID"
{ echo "before: $(du -sh "$R" 2>/dev/null | cut -f1)"; pm images --format '{{.ID}} {{.Size}} {{.Repository}}'; } >> "$out"
tail -n +2 "$PATHLOG" | tac | while IFS=$'\t' read -r _ kind val _; do
  case "$kind" in
    container) pm rm -f "$val" >> "$out" 2>&1 || true ;;
    image) pm rmi "$val" >> "$out" 2>&1 || true ;;
    path)
      case "$val" in
        "$R"|"$R"/*|/tmp/wfh017-*) ;;
        *) echo "REFUSED (outside allowed roots): $val" >> "$out"; continue ;;
      esac
      [ "$val" = "$R" ] && continue                  # root last, below
      # files owned by mapped container uids need the user namespace to delete
      rm -rf -- "$val" 2>/dev/null || pm unshare rm -rf -- "$val"; echo "deleted $val" >> "$out" ;;
  esac
done
cp "$PATHLOG" "$EVID/PATHLOG.final.tsv"
rm -rf -- "$PIDDIR"; pm unshare rm -rf -- "$R"
echo "after: $(du -sh "$R" 2>/dev/null | cut -f1 || echo absent)" >> "$out"
echo "durable side effects: see $out (podman storage for images listed is released by rmi)" >> "$out"
