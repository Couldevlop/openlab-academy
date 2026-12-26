# Services autour de l'application : les images officielles, plus les correctifs qu'elles n'ont pas encore repris.
# Une image publiée garde les paquets du jour de sa construction ; reconstruire celles-ci les remet à jour :
#   docker compose build --pull --no-cache nginx redis mariadb
FROM nginx:1.30-alpine-slim AS nginx
RUN apk upgrade --no-cache

FROM redis:7.4-alpine AS redis
RUN apk upgrade --no-cache

FROM mariadb:11.4 AS mariadb
RUN apt-get update -qq && apt-get upgrade -y -qq && apt-get clean
# gosu, compilé avec un Go ancien, porte des dizaines d'avis : setpriv, du système, rend le même service
COPY gosu.sh /usr/local/sbin/gosu
RUN rm /usr/local/bin/gosu && chmod 0755 /usr/local/sbin/gosu

FROM golang:1.27-alpine AS caddy-compile
WORKDIR /src
ENV CGO_ENABLED=0
COPY caddy.go main.go
RUN go mod init openlab/caddy \
 && go get github.com/caddyserver/caddy/v2@v2.11.9 golang.org/x/net@latest golang.org/x/crypto@latest \
    github.com/klauspost/compress@latest go.opentelemetry.io/otel/sdk@latest go.opentelemetry.io/otel/trace@latest \
    go.opentelemetry.io/otel/sdk/log@latest \
 && go mod tidy \
 && go build -p 2 -trimpath -ldflags "-s -w" -o /caddy .

FROM caddy:2.11-alpine AS caddy
RUN apk upgrade --no-cache
COPY --from=caddy-compile /caddy /usr/bin/caddy
