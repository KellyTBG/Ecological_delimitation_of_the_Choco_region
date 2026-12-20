# 1) compile the Leptos application to WebAssembly
FROM rust:1.90-slim AS build
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl \
    && rm -rf /var/lib/apt/lists/*
# Trunk ships one binary per processor: Intel/AMD computers and ARM ones (Apple chips)
RUN rustup target add wasm32-unknown-unknown \
    && case "$(dpkg --print-architecture)" in \
         amd64) arch=x86_64; sum=f2b4680cd239693a646a2795e4633c625328d7b2a044fbe749fa3a2fe9e7036b ;; \
         arm64) arch=aarch64; sum=b1d8e60e454f7fc182d9a4d95d1506ffbae947d8ba90f8f6f02da93b60f980f9 ;; \
         *) echo "unsupported processor" >&2; exit 1 ;; \
       esac \
    && curl -sSLo /tmp/trunk.tgz "https://github.com/trunk-rs/trunk/releases/download/v0.21.14/trunk-$arch-unknown-linux-gnu.tar.gz" \
    && echo "$sum  /tmp/trunk.tgz" | sha256sum -c - \
    && tar -xzf /tmp/trunk.tgz -C /usr/local/bin
WORKDIR /app
COPY Cargo.toml Cargo.lock Trunk.toml index.html styles.css ./
COPY src src
COPY public public
RUN trunk build --release

# 2) final image: only nginx and the static files
FROM nginx:1.29-alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html
