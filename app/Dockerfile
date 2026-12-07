FROM --platform=$BUILDPLATFORM debian:bookworm-slim AS binary

ARG TARGETARCH
WORKDIR /build
COPY --chmod=755 lookbusy-arm lookbusy-x86 ./

# ELF 文件头的 e_machine 字段偏移为 18 字节，arm64 和 amd64 均使用小端序。
RUN set -eu; \
    case "$TARGETARCH" in \
        arm64) binary=lookbusy-arm; machine=b700 ;; \
        amd64) binary=lookbusy-x86; machine=3e00 ;; \
        *) printf 'Unsupported architecture: %s\n' "$TARGETARCH" >&2; exit 1 ;; \
    esac; \
    if [ "$(od -An -tx1 -j 18 -N 2 "$binary" | tr -d '[:space:]')" != "$machine" ]; then \
        printf '%s does not match the target architecture %s.\n' "$binary" "$TARGETARCH" >&2; \
        exit 1; \
    fi; \
    mv "$binary" lookbusy

FROM debian:bookworm-slim

WORKDIR /app/lookbusy
COPY --from=binary /build/lookbusy ./lookbusy
COPY --chmod=755 entrypoint.sh ./

ENTRYPOINT ["/app/lookbusy/entrypoint.sh"]
