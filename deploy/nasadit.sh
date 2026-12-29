#!/bin/sh
# Spustí (znovu) kontejner lukaswana-web na asus-server. Obsah webu se tím nemění, ten aktualizuje tools/sync.sh.
# Použití z kořene repa: sh deploy/nasadit.sh
set -eu
ssh asus-server 'mkdir -p ~/lukaswana-conf ~/lukaswana-gate'
scp -q deploy/nginx.conf asus-server:lukaswana-conf/nginx.conf
scp -q deploy/domena.py asus-server:lukaswana-gate/domena.py
ssh asus-server sh -s <<'KONEC'
set -eu
docker rm -f lukaswana-web >/dev/null 2>&1 || true
docker run -d --name lukaswana-web --network brana_net --network-alias lukaswana-web \
  --restart unless-stopped --memory 48m --read-only \
  --tmpfs /tmp --tmpfs /var/cache/nginx --tmpfs /var/run \
  --cap-drop ALL --cap-add CHOWN --cap-add SETUID --cap-add SETGID --cap-add NET_BIND_SERVICE \
  --security-opt no-new-privileges \
  -v "$HOME/lukaswana-conf/nginx.conf:/etc/nginx/conf.d/default.conf:ro" \
  -v "$HOME/lukaswana-web/web:/usr/share/nginx/html:ro" nginx:alpine >/dev/null
sleep 2
for cesta in / /data/projekty.generated.json /.git/config; do
  printf '%s ' "$cesta"
  docker run --rm --network brana_net curlimages/curl -s -m 5 -o /dev/null -w '%{http_code} %{size_download}\n' "http://lukaswana-web$cesta"
done
printf 'index.html v klonu: '; wc -c < "$HOME/lukaswana-web/web/index.html"
docker ps --filter name=lukaswana-web --format '{{.Names}} {{.Status}} {{.Ports}}'
KONEC
