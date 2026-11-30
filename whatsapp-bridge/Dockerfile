FROM golang:1.26-bookworm AS build
WORKDIR /src
COPY go.mod go.sum ./
RUN go mod download
COPY . .
RUN CGO_ENABLED=1 go build -o /out/whatsapp-bridge .

FROM debian:bookworm-slim
RUN apt-get update \
    && apt-get install -y --no-install-recommends ca-certificates tzdata \
    && rm -rf /var/lib/apt/lists/*
# bridge writes to ./store, so this is the volume
WORKDIR /app
COPY --from=build /out/whatsapp-bridge /app/whatsapp-bridge
VOLUME /app/store
CMD ["/app/whatsapp-bridge"]
