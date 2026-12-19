# 1) compile the Leptos application to WebAssembly
FROM rust:1.90-slim AS build
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl \
    && rm -rf /var/lib/apt/lists/*
RUN rustup target add wasm32-unknown-unknown \
    && curl -sSLo /tmp/trunk.tgz https://github.com/trunk-rs/trunk/releases/download/v0.21.14/trunk-x86_64-unknown-linux-gnu.tar.gz \
    && echo "f2b4680cd239693a646a2795e4633c625328d7b2a044fbe749fa3a2fe9e7036b  /tmp/trunk.tgz" | sha256sum -c - \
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
