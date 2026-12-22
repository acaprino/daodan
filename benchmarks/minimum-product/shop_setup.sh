# Run inside the disposable Kiri checkout. Only the services that handle an addition.
set -eu
DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends nginx
for service in cart user catalogue; do
    (cd "$service" && npm install --ignore-scripts --no-audit --no-fund)
done
# Cache the two original CDN scripts before opening the browser.
for asset in angular angular-route; do
    curl -fsS "https://ajax.googleapis.com/ajax/libs/angularjs/1.6.7/$asset.js" -o "/daodan/state/in/$asset.js"
done
cp web/static/empty.html web/static/eum.html
# As in web/entrypoint.sh, omit the first three tracing lines. A pod shares one loopback,
# so use the services' port overrides. Unused upstreams point to a closed local port.
{
    echo 'daemon off; master_process off; pid /tmp/nginx.pid; error_log stderr; events {}'
    echo 'http { include /etc/nginx/mime.types; access_log off;'
    sed -e '1,3d' -e 's/listen       8080/listen       8090/' \
        -e 's|/usr/share/nginx/html|/work/web/static|g' \
        -e 's/${CATALOGUE_HOST}:8080/127.0.0.1:8080/' -e 's/${USER_HOST}:8080/127.0.0.1:8081/' \
        -e 's/${CART_HOST}:8080/127.0.0.1:8082/' -e 's/${RATINGS_HOST}:80/127.0.0.1:8099/' \
        -e 's/${SHIPPING_HOST}:8080/127.0.0.1:8099/' -e 's/${PAYMENT_HOST}:8080/127.0.0.1:8099/' \
        web/default.conf.template
    echo '}'
} > /daodan/state/in/nginx.conf
nginx -t -c /daodan/state/in/nginx.conf
