FROM m.daocloud.io/docker.io/library/debian:trixie-slim AS binary

WORKDIR /build
COPY lookbusy-arm lookbusy-x86 entrypoint.sh ./

RUN set -eu; \
    target_arch=$(dpkg --print-architecture); \
    case "$target_arch" in \
        arm64) binary=lookbusy-arm; machine=b700 ;; \
        amd64) binary=lookbusy-x86; machine=3e00 ;; \
        *) printf 'Unsupported architecture: %s\n' "$target_arch" >&2; exit 1 ;; \
    esac; \
    if [ "$(od -An -tx1 -j 18 -N 2 "$binary" | tr -d '[:space:]')" != "$machine" ]; then \
        printf '%s does not match the target architecture %s.\n' "$binary" "$target_arch" >&2; \
        exit 1; \
    fi; \
    chmod 755 "$binary" entrypoint.sh; \
    mv "$binary" lookbusy

FROM m.daocloud.io/docker.io/library/debian:trixie-slim

WORKDIR /app/lookbusy
COPY --from=binary /build/lookbusy /build/entrypoint.sh ./

ENTRYPOINT ["/app/lookbusy/entrypoint.sh"]
