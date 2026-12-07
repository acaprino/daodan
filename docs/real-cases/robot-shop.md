# Stan's Robot Shop (`robot-shop`)

Written by `python tests/references/case_pages.py` from the references in `examples/robot-shop/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/instana/robot-shop |
| commit | 55292e2199f2fb00a165b1f7d3045fe7f8922038 |
| licence | Apache-2.0 |
| why | archived repository, this is its last commit: eleven services in Node.js, Java, PHP, Python, Go and AngularJS behind one nginx, half of them without a project name or any build file, joined by env-var hosts, a RabbitMQ queue and shared databases |
| made | 2026-11-29 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 59 |
| flows | 27 |
| flow steps | 169 |
| modules | 12 |
| entry points | 125 |
| routes joined to callers | 55 |
| external calls | 49 |
| stores | 15 |
| declared commands | 33 |
| proposed commands | 11 |
| environment variables | 37 |
| of which secret | 2 |
| logins | 2 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Stan's Robot Shop | altro |  |  |  | A demonstration robot shop: an AngularJS site behind nginx, six HTTP services in Node.js, Java, PHP and Python, a Go consumer of the order queue, two databases with their initial data, a load generator and four ways to deploy it. | . | `[{"at": "web/static/index.html:5", "has": "<title>Stan's Robot Shop</title>"}, {"at": "README.md:3", "has": "Stan's Robot Shop is a sample microservice application"}]` |  |  |  |  |  |  |
| Storefront | applicazione |  | Stan's Robot Shop | Browser | The shop's site: one AngularJS page with the views for search, product, login, cart, shipping and payment, served by nginx as static files. | web/static | `[{"at": "web/static/js/controller.js:4", "has": "angular.module('robotshop', ['ngRoute'])"}, {"at": "web/static/index.html:16", "has": "ng-app=\"robotshop\""}]` |  |  |  |  |  |  |
| Shop frame | schermata |  | Storefront | Browser | The page that always stays on screen: title, search box, the links Login / Register and Cart, the cart total, the list of categories with their products, the user's id in the footer. | web/static/index.html, web/static/js/controller.js::shopform | `[{"at": "web/static/index.html:17", "has": "ng-controller=\"shopform\""}, {"at": "web/static/js/controller.js:67", "has": "robotshop.controller('shopform'"}]` |  |  |  |  |  |  |
| Welcome | schermata |  | Storefront | Browser | The first view, «Welcome to Stan's Robot Shop»: fixed text with the links to Instana and to GitHub. | web/static/splash.html | `[{"at": "web/static/splash.html:3", "has": "Welcome to Stan's Robot Shop"}, {"at": "web/static/js/controller.js:21", "has": "templateUrl: 'splash.html'"}]` |  |  |  |  |  |  |
| Search results | schermata |  | Storefront | Browser | The view /search/:text: the products that match the searched text, with description and price. | web/static/search.html, web/static/js/controller.js::searchform | `[{"at": "web/static/js/controller.js:23", "has": "'/search/:text'"}, {"at": "web/static/search.html:7", "has": "match your search"}]` |  |  |  |  |  |  |
| Product page | schermata |  | Storefront | Browser | The view /product/:sku, titled with the product's name: image, description, price, average rating with five stars to vote, quantity and the button «Add to cart». | web/static/product.html, web/static/js/controller.js::productform | `[{"at": "web/static/js/controller.js:26", "has": "'/product/:sku'"}, {"at": "web/static/product.html:35", "has": "Add to cart"}]` |  |  |  |  |  |  |
| Login / Register | schermata |  | Storefront | Browser | The view /login: the two forms, to sign in and to register, and after a login the greeting with the email and the order history. | web/static/login.html, web/static/js/controller.js::loginform | `[{"at": "web/static/js/controller.js:29", "has": "'/login'"}, {"at": "web/static/index.html:32", "has": "Login / Register"}, {"at": "web/static/login.html:48", "has": "Order History"}]` |  |  |  |  |  |  |
| Shopping cart | schermata |  | Storefront | Browser | The view /cart: rows with an editable quantity, tax, total and the button «Checkout». | web/static/cart.html, web/static/js/controller.js::cartform | `[{"at": "web/static/js/controller.js:32", "has": "'/cart'"}, {"at": "web/static/cart.html:3", "has": "Shopping cart for"}]` |  |  |  |  |  |  |
| Shipping information | schermata |  | Storefront | Browser | The view /shipping: choice of the country, location with auto-completion, calculation of distance and cost, confirmation. | web/static/shipping.html, web/static/js/controller.js::shipform | `[{"at": "web/static/js/controller.js:35", "has": "'/shipping'"}, {"at": "web/static/shipping.html:3", "has": "Shipping information"}]` |  |  |  |  |  |  |
| Review your order | schermata |  | Storefront | Browser | The view /payment: the cart's rows with the shipping, the button «Pay Now» and the order number after the payment. | web/static/payment.html, web/static/js/controller.js::paymentform | `[{"at": "web/static/js/controller.js:38", "has": "'/payment'"}, {"at": "web/static/payment.html:3", "has": "Review your order"}]` |  |  |  |  |  |  |
| Web gateway | gateway |  | Stan's Robot Shop |  | nginx on port 8080: it serves the shop's files and forwards /api/<service>/ to the service of that name without the prefix; at start its entry script writes the configuration from the environment variables and the EUM fragment. | web/default.conf.template, web/entrypoint.sh, web/Dockerfile | `[{"at": "web/default.conf.template:61", "has": "proxy_pass http://${CATALOGUE_HOST}:8080/"}, {"at": "web/Dockerfile:24", "has": "FROM nginx:1.21.6"}, {"at": "web/entrypoint.sh:42", "has": "envsubst"}]` | GET /, GET /images/, GET /nginx_status, ANY /api/catalogue/, ANY /api/user/, ANY /api/cart/, ANY /api/shipping/, ANY /api/payment/, ANY /api/ratings/ |  |  |  |  |  |
| EUM page fragment | filesystem |  | Web gateway |  | The file eum.html that the entry script writes in the folder nginx serves: the Instana EUM fragment with key and address, or an empty comment; index.html includes it on the server. | web/static/eum-tmpl.html, web/static/empty.html | `[{"at": "web/entrypoint.sh:25", "has": "$BASE_DIR/eum.html"}, {"at": "web/static/index.html:4", "has": "include file=\"eum.html\""}]` |  |  |  |  |  |  |
| Catalogue service | servizio o API |  | Stan's Robot Shop |  | The Express API of the catalogue: products, categories and text search on the MongoDB collection products. | catalogue | `[{"at": "catalogue/package.json:4", "has": "product catalogue REST API"}, {"at": "catalogue/server.js:163", "has": "db.collection('products')"}]` | GET /health, GET /products, GET /product/:sku, GET /products/:cat, GET /categories, GET /search/:text |  |  |  |  |  |
| User service | servizio o API |  | Stan's Robot Shop |  | The Express API of the users: anonymous id from a Redis counter, login, registration, existence check and order history on MongoDB. | user | `[{"at": "user/package.json:4", "has": "user REST API"}, {"at": "user/server.js:118", "has": "app.post('/login'"}]` | GET /health, GET /uniqueid, GET /check/:id, GET /users, POST /login, POST /register, POST /order/:id, GET /history/:id |  |  |  |  |  |
| Anonymous user counter | entità |  | User service | Redis | The Redis key that grows by one at every visit without a login and gives the id anonymous-N. | store:redis/anonymous-counter | `[{"at": "user/server.js:72", "has": "redisClient.incr('anonymous-counter'"}]` |  |  |  |  |  |  |
| Cart service | servizio o API |  | Stan's Robot Shop |  | The Express API of the cart: adds, changes, renames and deletes the carts kept in Redis, with the price read from the catalogue and the tax worked out again. | cart | `[{"at": "cart/package.json:4", "has": "cart REST API"}, {"at": "cart/server.js:139", "has": "app.get('/add/:id/:sku/:qty'"}]` | GET /health, GET /metrics, GET /cart/:id, DELETE /cart/:id, GET /rename/:from/:to, GET /add/:id/:sku/:qty, GET /update/:id/:sku/:qty, POST /shipping/:id |  |  |  |  |  |
| Cart | entità |  | Cart service | Redis | A user's cart: rows, total and tax as JSON under the Redis key of the user's id, expiring after one hour. | cart/server.js::saveCart, store:redis/{id} | `[{"at": "cart/server.js:379", "has": "redisClient.setex(id, 3600, JSON.stringify(cart)"}]` |  |  |  |  |  |  |
| Shipping service | servizio o API |  | Stan's Robot Shop |  | The Spring Boot API of the shipping: countries and cities from the MySQL database cities, distance and cost, and the confirmation that adds the shipping to the cart. | shipping | `[{"at": "shipping/pom.xml:15", "has": "Shipping calculations"}, {"at": "shipping/src/main/java/com/instana/robotshop/shipping/Controller.java:20", "has": "@RestController"}]` | GET /memory, GET /free, GET /health, GET /count, GET /codes, GET /cities/{code}, GET /match/{code}/{text}, GET /calc/{id}, POST /confirm/{id} |  |  |  |  |  |
| Location routes | servizio o API |  | Shipping service |  | The routes that list the countries, the cities of a country and the cities that begin with a text. | shipping/src/main/java/com/instana/robotshop/shipping/Controller.java::codes, shipping/src/main/java/com/instana/robotshop/shipping/Controller.java::cities, shipping/src/main/java/com/instana/robotshop/shipping/Controller.java::match, shipping/src/main/java/com/instana/robotshop/shipping/CityRepository.java, shipping/src/main/java/com/instana/robotshop/shipping/CodeRepository.java | `[{"at": "shipping/src/main/java/com/instana/robotshop/shipping/Controller.java:87", "has": "@GetMapping(\"/match/{code}/{text}\")"}, {"at": "shipping/src/main/java/com/instana/robotshop/shipping/Controller.java:69", "has": "@GetMapping(\"/codes\")"}]` | GET /codes, GET /cities/{code}, GET /match/{code}/{text} |  |  |  |  |  |
| Cost and confirmation routes | servizio o API |  | Shipping service |  | The routes that work out distance and cost to a city and that, on confirmation, send the shipping to the cart service. | shipping/src/main/java/com/instana/robotshop/shipping/Controller.java::caclc, shipping/src/main/java/com/instana/robotshop/shipping/Controller.java::confirm, shipping/src/main/java/com/instana/robotshop/shipping/Calculator.java, shipping/src/main/java/com/instana/robotshop/shipping/Ship.java, shipping/src/main/java/com/instana/robotshop/shipping/CartHelper.java | `[{"at": "shipping/src/main/java/com/instana/robotshop/shipping/Controller.java:108", "has": "@GetMapping(\"/calc/{id}\")"}, {"at": "shipping/src/main/java/com/instana/robotshop/shipping/Controller.java:131", "has": "path = \"/confirm/{id}\""}]` | GET /calc/{id}, POST /confirm/{id} |  |  |  |  |  |
| Diagnostic routes | servizio o API |  | Shipping service |  | The service routes: health, the number of cities, and the two that fill and free memory in blocks of 25 MB. | shipping/src/main/java/com/instana/robotshop/shipping/Controller.java::memory, shipping/src/main/java/com/instana/robotshop/shipping/Controller.java::free, shipping/src/main/java/com/instana/robotshop/shipping/Controller.java::health, shipping/src/main/java/com/instana/robotshop/shipping/Controller.java::count | `[{"at": "shipping/src/main/java/com/instana/robotshop/shipping/Controller.java:41", "has": "@GetMapping(path = \"/memory\")"}, {"at": "shipping/src/main/java/com/instana/robotshop/shipping/Controller.java:57", "has": "@GetMapping(\"/health\")"}]` | GET /memory, GET /free, GET /health, GET /count |  |  |  |  |  |
| Ratings service | servizio o API |  | Stan's Robot Shop |  | The Symfony API of the ratings behind Apache on port 80: average and number of votes per product in the MySQL database ratings. | ratings | `[{"at": "ratings/Dockerfile:4", "has": "FROM php:7.4-apache"}, {"at": "ratings/html/src/Kernel.php:134", "has": "'/Controller/', '/', 'annotation'"}]` | ANY /_health, PUT /api/rate/{sku}/{score}, GET /api/fetch/{sku}, GET /info.php, GET /server-status |  |  |  |  |  |
| Rating routes | servizio o API |  | Ratings service |  | The two routes under /api: the vote for a product, after the check of the sku on the catalogue, and the reading of the average. | ratings/html/src/Controller/RatingsApiController.php, ratings/html/src/Service/RatingsService.php, ratings/html/src/Service/CatalogueService.php | `[{"at": "ratings/html/src/Controller/RatingsApiController.php:42", "has": "@Route(path=\"/rate/{sku}/{score}\", methods={\"PUT\"})"}, {"at": "ratings/html/src/Controller/RatingsApiController.php:76", "has": "@Route(\"/fetch/{sku}\", methods={\"GET\"})"}]` | PUT /api/rate/{sku}/{score}, GET /api/fetch/{sku} |  |  |  |  |  |
| Ratings health check | servizio o API |  | Ratings service |  | The route /_health: it answers 200 when a trial query to MySQL succeeds, 400 otherwise. | ratings/html/src/Controller/HealthController.php, ratings/html/src/Service/HealthCheckService.php | `[{"at": "ratings/html/src/Controller/HealthController.php:16", "has": "@Route(\"/_health\")"}]` | ANY /_health |  |  |  |  |  |
| Payment service | servizio o API |  | Stan's Robot Shop |  | The Flask API of the payments served by uWSGI: it validates the cart, calls the processor's address, queues the order, updates the history and deletes the cart. | payment | `[{"at": "payment/payment.ini:2", "has": "wsgi-file = payment.py"}, {"at": "payment/payment.py:21", "has": "app = Flask(__name__)"}]` | GET /health, GET /metrics, POST /pay/<id> |  |  |  |  |  |
| Pay route | servizio o API |  | Payment service |  | The route POST /pay/<id>: the whole payment of a cart in one function. | payment/payment.py::pay | `[{"at": "payment/payment.py:54", "has": "@app.route('/pay/<id>', methods=['POST'])"}]` | POST /pay/<id> |  |  |  |  |  |
| Order publisher | coda |  | Payment service |  | The AMQP producer: it publishes the order on the direct exchange robot-shop with the key orders and reconnects when the connection has dropped. | payment/rabbitmq.py | `[{"at": "payment/rabbitmq.py:10", "has": "ROUTING_KEY = 'orders'"}, {"at": "payment/rabbitmq.py:8", "has": "EXCHANGE='robot-shop'"}]` |  |  |  |  |  |  |
| Dispatch service | coda |  | Stan's Robot Shop |  | The Go program dispatch: it declares the exchange and the queue orders, consumes the orders and for each opens the spans getOrder and processSale; it ships nothing. | dispatch | `[{"at": "dispatch/main.go:219", "has": "rabbitChan.Consume(\"orders\""}, {"at": "dispatch/main.go:20", "has": "Service = \"dispatch\""}]` |  |  |  |  |  |  |
| MongoDB database | database |  | Stan's Robot Shop |  | The image mongo:5 with the two scripts that at the first start create the databases catalogue and users, their sample data and the indexes. | mongo | `[{"at": "mongo/Dockerfile:3", "has": "COPY *.js /docker-entrypoint-initdb.d/"}, {"at": "mongo/Dockerfile:1", "has": "FROM mongo:5"}]` |  |  |  |  |  |  |
| Product | entità |  | MongoDB database | MongoDB database | A product of the catalogue: sku, name, description, price, stock and categories; text index on name and description, unique sku. | mongo/catalogue.js, store:mongodb/catalogue.products | `[{"at": "mongo/catalogue.js:5", "has": "db.products.insertMany("}, {"at": "catalogue/server.js:163", "has": "db.collection('products')"}]` |  |  |  |  |  |  |
| User | entità |  | MongoDB database | MongoDB database | A registered user: unique name, password and email in the collection users. | mongo/users.js, store:mongodb/users.users | `[{"at": "mongo/users.js:5", "has": "db.users.insertMany("}, {"at": "user/server.js:278", "has": "db.collection('users')"}]` |  |  |  |  |  |  |
| Order | entità |  | MongoDB database | MongoDB database, RabbitMQ | A paid order: number, user and cart. It lives as a message on the queue orders and, for registered users, in the list history of the user's document in the collection orders. | store:mongodb/users.orders, store:rabbitmq/orders | `[{"at": "user/server.js:279", "has": "db.collection('orders')"}, {"at": "payment/payment.py:101", "has": "queueOrder({ 'orderid': orderid"}]` |  |  |  |  |  |  |
| MySQL database | database |  | Stan's Robot Shop |  | The image mysql:5.7 with the scripts that at the first start load the database cities from a compressed dump and create the database ratings. | mysql | `[{"at": "mysql/Dockerfile:1", "has": "FROM mysql:5.7"}, {"at": "mysql/Dockerfile:14", "has": "COPY scripts/* /docker-entrypoint-initdb.d/"}]` |  |  |  |  |  |  |
| City | entità |  | MySQL database | MySQL database | A city with country code, name, region, latitude and longitude, in the table cities. | shipping/src/main/java/com/instana/robotshop/shipping/City.java, store:mysql/cities.cities | `[{"at": "shipping/src/main/java/com/instana/robotshop/shipping/City.java:14", "has": "@Table(name = \"cities\")"}, {"at": "mysql/convert.sh:16", "has": "INSERT INTO cities(country_code, city, name, region, latitude, longitude)"}]` |  |  |  |  |  |  |
| Country | entità |  | MySQL database | MySQL database | A country with its code and its name, in the table codes. | shipping/src/main/java/com/instana/robotshop/shipping/Code.java, store:mysql/cities.codes | `[{"at": "shipping/src/main/java/com/instana/robotshop/shipping/Code.java:13", "has": "@Table(name = \"codes\")"}]` |  |  |  |  |  |  |
| Rating | entità |  | MySQL database | MySQL database | The rating of a product: sku, average and number of votes, in the table ratings. | mysql/scripts/20-ratings.sql, store:mysql/ratings.ratings | `[{"at": "mysql/scripts/20-ratings.sql:6", "has": "CREATE TABLE ratings"}, {"at": "ratings/html/src/Service/RatingsService.php:13", "has": "select avg_rating, rating_count from ratings where sku = ?"}]` |  |  |  |  |  |  |
| Load generator | altro |  | Stan's Robot Shop |  | The Locust program that simulates customers: login, browsing, voting, cart, shipping and payment through the gateway, plus a wrong payment when ERROR is 1. | load-gen | `[{"at": "load-gen/robot-shop.py:8", "has": "class UserBehavior(HttpUser)"}, {"at": "load-gen/entrypoint.sh:43", "has": "locust -f robot-shop.py"}]` |  |  |  |  |  |  |
| Log shipper | servizio o API |  | Stan's Robot Shop |  | The optional Fluentd container, with the Elasticsearch plugin, that receives the containers' logs and forwards them to Humio or to Elasticsearch. | fluentd | `[{"at": "fluentd/Dockerfile:6", "has": "fluent-gem install fluent-plugin-elasticsearch"}, {"at": "fluentd/Docker-Compose/fluent.conf:15", "has": "@type elasticsearch"}]` |  |  |  |  |  |  |
| Deployment | altro |  | Stan's Robot Shop |  | Everything that builds the shop and puts it to run: the Compose files, the GitHub workflow, the Helm chart with its OpenShift and Istio variants, the Marathon manifests and the Docker Swarm scripts. | docker-compose.yaml, docker-compose-load.yaml, .github, K8s, DCOS, Swarm, OpenShift, pullbaseimages.sh | `[{"at": "docker-compose.yaml:2", "has": "services:"}, {"at": "K8s/helm/Chart.yaml:2", "has": "name: robot-shop"}]` |  |  |  |  |  |  |
| Compose files | altro |  | Deployment |  | The two Compose files of the root: the twelve containers of the shop with their health checks and, apart, the load generator. | docker-compose.yaml, docker-compose-load.yaml | `[{"at": "docker-compose.yaml:155", "has": "8080:8080"}, {"at": "docker-compose-load.yaml:8", "has": "HOST: http://web:8080"}]` |  |  |  |  |  |  |
| CI build | altro |  | Deployment |  | The only workflow: at every push to master it builds the images with docker-compose build. | .github/workflows/push.yml | `[{"at": ".github/workflows/push.yml:19", "has": "docker-compose build"}]` |  |  |  |  |  |  |
| Helm chart | altro |  | Deployment |  | The chart robot-shop with a Deployment and a Service per workload, Redis as a StatefulSet, and beside it the files for Istio, quotas, autoscaling and load. | K8s | `[{"at": "K8s/helm/Chart.yaml:2", "has": "name: robot-shop"}, {"at": "K8s/helm/templates/web-deployment.yaml:22", "has": "rs-web:{{ .Values.image.version }}"}]` |  |  |  |  |  |  |
| Marathon manifests | altro |  | Deployment |  | One Marathon application per service, with the scripts that add them to DC/OS and remove them. | DCOS | `[{"at": "DCOS/manifest/web.json:2", "has": "/robotshop/web"}, {"at": "DCOS/deploy.sh:4", "has": "dcos marathon app add"}]` |  |  |  |  |  |  |
| Swarm scripts | altro |  | Deployment |  | The scripts that create three machines with docker-machine, join them in a swarm, deploy the Compose file to it and start the Instana agent on each. | Swarm | `[{"at": "Swarm/deploy.sh:15", "has": "docker stack deploy"}, {"at": "Swarm/create-swarm.sh:49", "has": "docker swarm init"}]` |  |  |  |  |  |  |
| Customer | attore | external |  |  | Who visits the shop from the browser, anonymous or registered. |  | `[{"at": "web/static/payment.html:31", "has": "Pay Now"}]` |  | web/static/index.html:25, web/static/login.html:18, web/static/payment.html:31 |  |  |  |  |
| Operator | attore | external |  |  | Who starts, deploys and puts the shop under load from the command line. |  | `[{"at": "README.md:57", "has": "docker-compose up"}]` |  | README.md:57, K8s/README.md:11, load-gen/README.md:12 |  |  |  |  |
| Browser | dispositivo | external |  |  | The browser that opens the shop on port 8080 of the gateway. |  | `[{"at": "web/default.conf.template:17", "has": "/usr/share/nginx/html"}, {"at": "web/default.conf.template:6", "has": "8080;"}]` |  | web/default.conf.template:17, web/static/index.html:66 |  |  |  |  |
| Redis | database | external |  |  | The Redis container of the public image: the project has no file of its own to configure it. |  | `[{"at": "docker-compose.yaml:15", "has": "image: redis:6.2-alpine"}, {"at": "cart/server.js:390", "has": "redis.createClient({"}]` |  | docker-compose.yaml:15, cart/server.js:390, user/server.js:258, K8s/helm/templates/redis-statefulset.yaml:23 | redis | provider | store of the carts and counter of the anonymous users | Redis protocol to the container redis of the shop's network |
| RabbitMQ | coda | external |  |  | The RabbitMQ container of the public image: the project has no file of its own to configure it. |  | `[{"at": "docker-compose.yaml:21", "has": "image: rabbitmq:3.8-management-alpine"}, {"at": "dispatch/main.go:76", "has": "rabbitChan.QueueDeclare(\"orders\""}]` |  | docker-compose.yaml:21, payment/rabbitmq.py:23, dispatch/main.go:41, K8s/helm/templates/rabbitmq-deployment.yaml:22 | rabbitmq | provider | queue of the orders between the payment service and dispatch | AMQP: direct exchange robot-shop, key and queue orders |
| Paypal | gateway | external |  |  | The address the payment service calls before it accepts an order; the default value is PayPal's site. |  | `[{"at": "payment/payment.py:26", "has": "os.getenv('PAYMENT_GATEWAY', 'https://paypal.com/')"}]` |  | payment/payment.py:26, payment/payment.py:84, K8s/helm/templates/payment-deployment.yaml:34 | paypal | provider | payment processor, only simulated | one GET request to the address of PAYMENT_GATEWAY, with no data of the order |
| Instana | servizio o API | external |  |  | The observability product the shop was written for: every service carries its sensor. |  | `[{"at": "cart/server.js:1", "has": "require('@instana/collector')"}, {"at": "web/static/eum-tmpl.html:6", "has": "ineum('reportingUrl'"}]` |  | cart/server.js:1, catalogue/server.js:1, user/server.js:1, payment/payment.py:3, dispatch/main.go:12, shipping/pom.xml:41, ratings/html/composer.json:17, web/default.conf.template:2, web/static/eum-tmpl.html:6, Swarm/instana-agent.sh:29 | instana | provider | request tracing and end-user monitoring | sensors in each service's libraries to the agent on the host, and the EUM script in the page |
| Google Hosted Libraries | servizio o API | external |  |  | The delivery network the page loads AngularJS 1.6.7 from. |  | `[{"at": "web/static/index.html:66", "has": "https://ajax.googleapis.com/ajax/libs/angularjs/1.6.7/angular.js"}]` |  | web/static/index.html:66, web/static/index.html:67 |  | provider | delivery of AngularJS and angular-route | scripts loaded by the browser |
| Google Fonts | servizio o API | external |  |  | The service the page imports the Orbitron font from. |  | `[{"at": "web/static/index.html:8", "has": "https://fonts.googleapis.com/css?family=Orbitron"}]` |  | web/static/index.html:8 |  | provider | the page's Orbitron font | style sheet imported by the browser |
| Humio | servizio o API | external |  |  | The destination written in Fluentd's configuration; the same output serves an Elasticsearch of one's own. |  | `[{"at": "fluentd/Docker-Compose/fluent.conf:16", "has": "host cloud.humio.com"}]` |  | fluentd/Docker-Compose/fluent.conf:16, fluentd/Kubernetes/fluentd.yaml:82, fluentd/README.md:3 | humio | provider | store of the containers' logs | Fluentd's Elasticsearch output over HTTPS |
| Docker Hub | servizio o API | external |  |  | The registry the chart and the manifests take the images robotshop/rs-* from, and the scripts publish them to. |  | `[{"at": "README.md:79", "has": "Docker Hub"}, {"at": "K8s/helm/values.yaml:4", "has": "repo: robotshop"}]` |  | README.md:79, K8s/helm/values.yaml:4, load-gen/build.sh:14, fluentd/build.sh:10 | docker-hub | provider | registry of the services' images | docker pull and docker push |
| Github Actions | servizio o API | external |  |  | The service that runs the repository's workflow. |  | `[{"at": ".github/workflows/push.yml:15", "has": "runs-on: ubuntu-latest"}]` |  | .github/workflows/push.yml | github.actions | provider | build of the images at every push | workflow in the repository |
| Kubernetes | servizio o API | external |  |  | The cluster the chart installs the shop on; OpenShift and Istio are variants of the same chart. |  | `[{"at": "K8s/helm/templates/web-deployment.yaml:2", "has": "kind: Deployment"}]` |  | K8s/helm/Chart.yaml, K8s/helm/templates/web-deployment.yaml:2, K8s/autoscale.sh:8 | kubernetes | provider | platform that runs the containers | Helm chart and kubectl |
| Docker Swarm | servizio o API | external |  |  | The swarm of three machines the scripts create and deploy the shop to. |  | `[{"at": "Swarm/create-swarm.sh:49", "has": "docker swarm init"}]` |  | Swarm/create-swarm.sh:49, Swarm/deploy.sh:15 | docker-swarm | provider | platform that runs the containers | docker stack deploy of the Compose file |
| DC/OS | servizio o API | external |  |  | The DC/OS cluster with Marathon the scripts add the shop's applications to. |  | `[{"at": "DCOS/deploy.sh:4", "has": "dcos marathon app add"}]` |  | DCOS/deploy.sh:4, DCOS/manifest/web.json:2, README.md:72 |  | provider | platform that runs the containers | Marathon applications added with the dcos command |

## 4. Flows

### Shop opening

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Customer, Web gateway, Shop frame, Welcome, Google Hosted Libraries, Google Fonts, Catalogue service, Product, User service, Anonymous user counter |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Web gateway | GET / |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | Shop frame | categories in the menu and the id anonymous-N in the footer |
| state change | Anonymous user counter | counter raised by one |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Customer | Web gateway | request for the shop's page | chiama | web/default.conf.template:16 | location / { |
| 2 | Web gateway | Shop frame | index.html with the EUM fragment included | trasferisce | web/default.conf.template:18 | index.html index.htm |
| 3 | Google Hosted Libraries | Shop frame | AngularJS scripts | legge | web/static/index.html:66 | ajax.googleapis.com/ajax/libs/angularjs/1.6.7/angular.js |
| 4 | Google Fonts | Shop frame | Orbitron font style sheet | legge | web/static/index.html:8 | https://fonts.googleapis.com/css?family=Orbitron |
| 5 | Shop frame | Welcome | view of the route / | attiva | web/static/js/controller.js:21 | templateUrl: 'splash.html' |
| 6 | Shop frame | Web gateway | request for the categories | chiama | web/static/js/controller.js:103 | url: '/api/catalogue/categories' |
| 7 | Web gateway | Catalogue service | request forwarded without the prefix /api/catalogue | chiama | web/default.conf.template:61 | proxy_pass http://${CATALOGUE_HOST}:8080/ |
| 8 | Product | Catalogue service | distinct categories of the products | legge | catalogue/server.js:127 | collection.distinct('categories') |
| 9 | Shop frame | Web gateway | request for an anonymous id | chiama | web/static/js/controller.js:117 | url: '/api/user/uniqueid' |
| 10 | Web gateway | User service | request forwarded without the prefix /api/user | chiama | web/default.conf.template:65 | proxy_pass http://${USER_HOST}:8080/ |
| 11 | User service | Anonymous user counter | increment of the counter | scrive | user/server.js:72 | redisClient.incr('anonymous-counter' |

### Category browsing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Customer, Shop frame, Web gateway, Catalogue service, Product |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Shop frame | click on the name of a category |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | Shop frame | products of the category under its name, or the list closed at the second click |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Customer | Shop frame | click on a category | attiva | web/static/index.html:43 | getProducts(cat); |
| 2 | Shop frame | Web gateway | name of the category | chiama | web/static/js/controller.js:84 | url: '/api/catalogue/products/' + category |
| 3 | Web gateway | Catalogue service | forwarded request | chiama | web/default.conf.template:61 | proxy_pass http://${CATALOGUE_HOST}:8080/ |
| 4 | Product | Catalogue service | products of the category in order of name | legge | catalogue/server.js:108 | collection.find({ categories: req.params.cat }) |

### Product search

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Customer, Shop frame, Search results, Web gateway, Catalogue service, Product |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Shop frame | button Search |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | Search results | products found with description and price, or the message that nothing matches |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Customer | Shop frame | searched text and click on Search | attiva | web/static/index.html:25 | ng-click="search();" |
| 2 | Shop frame | Search results | searched text in the address | attiva | web/static/js/controller.js:96 | $location.url('/search/' + $scope.data.searchText) |
| 3 | Search results | Web gateway | searched text | chiama | web/static/js/controller.js:176 | url: '/api/catalogue/search/' + text |
| 4 | Web gateway | Catalogue service | forwarded request | chiama | web/default.conf.template:61 | proxy_pass http://${CATALOGUE_HOST}:8080/ |
| 5 | Product | Catalogue service | text search on name and description | legge | catalogue/server.js:142 | '$search': req.params.text |

### Product page view

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Customer, Shop frame, Search results, Product page, Web gateway, Catalogue service, Product, Rating routes, Rating |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Shop frame | link to a product in the menu of the categories |
| controllo dell'interfaccia | Search results | link to a product among the search results |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | Product page | name, image, description, price, stock and average rating |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Customer | Shop frame | click on a product of the menu | attiva | web/static/index.html:46 | href="product/{{ prod.sku }}" |
| 2 | Customer | Search results | click on a product found | attiva | web/static/search.html:10 | href="/product/{{ item.sku }}" |
| 3 | Search results | Product page | sku in the address | attiva | web/static/js/controller.js:26 | '/product/:sku' |
| 4 | Shop frame | Product page | sku in the address | attiva | web/static/js/controller.js:27 | templateUrl: 'product.html' |
| 5 | Product page | Web gateway | sku of the product | chiama | web/static/js/controller.js:244 | url: '/api/catalogue/product/' + sku |
| 6 | Web gateway | Catalogue service | forwarded request | chiama | web/default.conf.template:61 | proxy_pass http://${CATALOGUE_HOST}:8080/ |
| 7 | Product | Catalogue service | product with that sku | legge | catalogue/server.js:87 | collection.findOne({sku: req.params.sku}) |
| 8 | Product page | Web gateway | sku for the rating | chiama | web/static/js/controller.js:255 | url: '/api/ratings/api/fetch/' + sku |
| 9 | Web gateway | Rating routes | request forwarded to port 80 without the prefix /api/ratings | chiama | web/default.conf.template:81 | proxy_pass http://${RATINGS_HOST}:80/ |
| 10 | Rating | Rating routes | average and number of votes | legge | ratings/html/src/Service/RatingsService.php:31 | prepare(self::QUERY_RATINGS_BY_SKU) |
| 11 | Product page | Web gateway | image of the product | chiama | web/static/product.html:9 | /images/{{ data.product.sku }}.png |

### Product rating

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Customer, Product page, Web gateway, Rating routes, Catalogue service, Product, Rating |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Product page | click on a star |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Rating | row inserted, or average and count updated |
| value shown | Product page | thanks and the rating loaded again |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Customer | Product page | click on one of the five stars | attiva | web/static/product.html:21 | ng-click="rateProduct(vote);" |
| 2 | Product page | Web gateway | sku and vote from 1 to 5 | chiama | web/static/js/controller.js:220 | '/api/ratings/api/rate/' |
| 3 | Web gateway | Rating routes | forwarded request | chiama | web/default.conf.template:81 | proxy_pass http://${RATINGS_HOST}:80/ |
| 4 | Rating routes | Catalogue service | check that the sku exists | chiama | ratings/html/src/Service/CatalogueService.php:27 | sprintf('%s/product/%s', $this->catalogueUrl, $sku) |
| 5 | Product | Catalogue service | product with that sku | legge | catalogue/server.js:87 | collection.findOne({sku: req.params.sku}) |
| 6 | Rating | Rating routes | current average and vote count | legge | ratings/html/src/Controller/RatingsApiController.php:57 | $this->ratingsService->ratingBySku($sku) |
| 7 | Rating routes | Rating | first vote, or new average and count | scrive | ratings/html/src/Controller/RatingsApiController.php:64 | updateRatingForSKU($sku, $newAvg |
| 8 | Product page | Web gateway | sku to reload the updated rating | chiama | web/static/js/controller.js:227 | loadRating($scope.data.product.sku) |

### Product addition to the cart

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Customer, Product page, Web gateway, Cart service, Catalogue service, Product, Cart, Shop frame |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Product page | button Add to cart |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Cart | row added or quantity summed, expiry set again to one hour |
| value shown | Shop frame | cart total in the menu |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Customer | Product page | quantity and click on Add to cart | attiva | web/static/product.html:35 | ng-click="addToCart();" |
| 2 | Product page | Web gateway | user's id, sku and quantity | chiama | web/static/js/controller.js:201 | '/api/cart/add/' + currentUser.uniqueid |
| 3 | Web gateway | Cart service | request forwarded without the prefix /api/cart | chiama | web/default.conf.template:69 | proxy_pass http://${CART_HOST}:8080/ |
| 4 | Cart service | Catalogue service | sku whose name, price and stock to read | chiama | cart/server.js:362 | ':8080/product/' + sku |
| 5 | Product | Catalogue service | product with that sku | legge | catalogue/server.js:87 | collection.findOne({sku: req.params.sku}) |
| 6 | Cart service | Cart | cart with the new row, total and tax | scrive | cart/server.js:197 | saveCart(req.params.id, cart) |
| 7 | Product page | Shop frame | updated cart in the shared state | trasferisce | web/static/js/controller.js:208 | currentUser.cart = res.data |

### Cart view

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Customer, Shop frame, Shopping cart, Web gateway, Cart service, Cart |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Shop frame | link Cart |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | Shopping cart | rows, tax and total, without the shipping |
| state change | Cart | shipping row removed if present |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Customer | Shop frame | click on Cart | attiva | web/static/index.html:33 | <a href="cart">Cart</a> |
| 2 | Shop frame | Shopping cart | view of the route /cart | attiva | web/static/js/controller.js:33 | templateUrl: 'cart.html' |
| 3 | Shopping cart | Web gateway | user's id | chiama | web/static/js/controller.js:300 | url: '/api/cart/cart/' + id |
| 4 | Web gateway | Cart service | forwarded request | chiama | web/default.conf.template:69 | proxy_pass http://${CART_HOST}:8080/ |
| 5 | Cart | Cart service | the user's cart | legge | cart/server.js:85 | redisClient.get(req.params.id |
| 6 | Shopping cart | Web gateway | removal of the shipping row left by an earlier checkout | chiama | web/static/js/controller.js:307 | '/SHIP/0' |
| 7 | Cart service | Cart | cart saved without the SHIP row | scrive | cart/server.js:256 | saveCart(req.params.id, cart) |
| 8 | Shopping cart | Shop frame | updated cart without shipping in the shared state | trasferisce | web/static/js/controller.js:310 | currentUser.cart = res.data |

### Cart quantity change

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Customer, Shopping cart, Web gateway, Cart service, Cart, Shop frame |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Shopping cart | quantity field of a row |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Cart | quantity and subtotal changed; the row removed at quantity zero |
| value shown | Shop frame | cart total in the menu |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Customer | Shopping cart | new quantity of a row | attiva | web/static/cart.html:16 | ng-change="change(item.sku, item.qty);" |
| 2 | Shopping cart | Web gateway | user's id, sku and quantity | chiama | web/static/js/controller.js:285 | '/api/cart/update/' + $scope.data.uniqueid |
| 3 | Web gateway | Cart service | forwarded request | chiama | web/default.conf.template:69 | proxy_pass http://${CART_HOST}:8080/ |
| 4 | Cart service | Cart | cart with the quantity changed or the row removed | scrive | cart/server.js:256 | saveCart(req.params.id, cart) |
| 5 | Shopping cart | Shop frame | updated cart in the shared state | trasferisce | web/static/js/controller.js:292 | currentUser.cart = res.data |

### User registration

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Customer, Login / Register, Web gateway, User service, User, Shop frame |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Login / Register | button Register |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | the user's document inserted |
| value shown | Login / Register | greeting with name and email, or the service's error |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Customer | Login / Register | name, email, password and click on Register | attiva | web/static/login.html:40 | ng-click="register();" |
| 2 | Login / Register | Web gateway | name, email and password | chiama | web/static/js/controller.js:521 | url: '/api/user/register' |
| 3 | Web gateway | User service | forwarded request | chiama | web/default.conf.template:65 | proxy_pass http://${USER_HOST}:8080/ |
| 4 | User | User service | search for a user with the same name | legge | user/server.js:155 | usersCollection.findOne({name: req.body.name}) |
| 5 | User service | User | new user | scrive | user/server.js:161 | usersCollection.insertOne({ |
| 6 | Login / Register | Shop frame | user's name as the current id | trasferisce | web/static/js/controller.js:535 | currentUser.uniqueid = $scope.data.user.name |

### User login

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Customer, Login / Register, Web gateway, User service, User, Cart service, Cart, Order, Shop frame |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Login / Register | button Login |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | Login / Register | greeting, email and order history, or the error |
| state change | Cart | cart saved under the user's name; the anonymous one stays until it expires |
| value shown | Shop frame | the user's name in the footer |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Customer | Login / Register | name, password and click on Login | attiva | web/static/login.html:18 | ng-click="login();" |
| 2 | Login / Register | Web gateway | name and password | chiama | web/static/js/controller.js:475 | url: '/api/user/login' |
| 3 | Web gateway | User service | forwarded request | chiama | web/default.conf.template:65 | proxy_pass http://${USER_HOST}:8080/ |
| 4 | User | User service | user with that name, to compare the password | legge | user/server.js:124 | usersCollection.findOne({ |
| 5 | Login / Register | Shop frame | user's name as the current id | trasferisce | web/static/js/controller.js:487 | currentUser.uniqueid = $scope.data.user.name |
| 6 | Login / Register | Web gateway | anonymous id and user's name | chiama | web/static/js/controller.js:490 | url: '/api/cart/rename/' + oldId |
| 7 | Web gateway | Cart service | forwarded request | chiama | web/default.conf.template:69 | proxy_pass http://${CART_HOST}:8080/ |
| 8 | Cart service | Cart | anonymous cart copied under the user's name | scrive | cart/server.js:127 | saveCart(req.params.to, cart) |
| 9 | Login / Register | Web gateway | user's name for the history | chiama | web/static/js/controller.js:545 | url: '/api/user/history/' + id |
| 10 | Order | User service | the user's order history | legge | user/server.js:239 | ordersCollection.findOne({ |

### Shipping calculation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Customer, Shopping cart, Shipping information, Web gateway, Location routes, Country, City, Cost and confirmation routes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Shopping cart | button Checkout |
| controllo dell'interfaccia | Shipping information | choice of the country, location field and button Calculate |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | Shipping information | distance in kilometres and cost, five cents per kilometre |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Customer | Shopping cart | click on Checkout | attiva | web/static/cart.html:36 | ng-click="buy();" |
| 2 | Shopping cart | Shipping information | move to the shipping view | attiva | web/static/js/controller.js:280 | $location.url('/shipping') |
| 3 | Shipping information | Web gateway | request for the countries | chiama | web/static/js/controller.js:383 | url: '/api/shipping/codes' |
| 4 | Web gateway | Location routes | request forwarded without the prefix /api/shipping | chiama | web/default.conf.template:73 | proxy_pass http://${SHIPPING_HOST}:8080/ |
| 5 | Country | Location routes | countries in order of name | legge | shipping/src/main/java/com/instana/robotshop/shipping/Controller.java:73 | coderepo.findAll( |
| 6 | Customer | Shipping information | chosen country and first letters of the location | attiva | web/static/shipping.html:8 | id="location" |
| 7 | Shipping information | Web gateway | country code and typed text | chiama | web/static/js/controller.js:399 | url: '/api/shipping/match/' |
| 8 | City | Location routes | cities of the country that begin with the text, up to ten (truncated to nine when over ten) | legge | shipping/src/main/java/com/instana/robotshop/shipping/Controller.java:95 | cityrepo.match(code, text) |
| 9 | Customer | Shipping information | click on Calculate | attiva | web/static/shipping.html:11 | ng-click="calcShipping();" |
| 10 | Shipping information | Web gateway | id of the chosen city | chiama | web/static/js/controller.js:339 | url: '/api/shipping/calc/' + uuid |
| 11 | Web gateway | Cost and confirmation routes | forwarded request | chiama | web/default.conf.template:73 | proxy_pass http://${SHIPPING_HOST}:8080/ |
| 12 | City | Cost and confirmation routes | coordinates of the city | legge | shipping/src/main/java/com/instana/robotshop/shipping/Controller.java:115 | cityrepo.findById(id) |

### Shipping confirmation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Customer, Shipping information, Web gateway, Cost and confirmation routes, Cart service, Cart, Review your order |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Shipping information | button Confirm |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Cart | shipping row added or replaced |
| value shown | Review your order | rows, tax and total to pay |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Customer | Shipping information | click on Confirm | attiva | web/static/shipping.html:18 | ng-click="confirmShipping();" |
| 2 | Shipping information | Web gateway | distance, cost and location | chiama | web/static/js/controller.js:353 | url: '/api/shipping/confirm/' + currentUser.uniqueid |
| 3 | Web gateway | Cost and confirmation routes | forwarded request | chiama | web/default.conf.template:73 | proxy_pass http://${SHIPPING_HOST}:8080/ |
| 4 | Cost and confirmation routes | Cart service | distance, cost and location for the user's cart | chiama | shipping/src/main/java/com/instana/robotshop/shipping/CartHelper.java:40 | new HttpPost(baseUrl + id) |
| 5 | Cart service | Cart | cart with the row SHIP and the total worked out again | scrive | cart/server.js:312 | saveCart(req.params.id, cart) |
| 6 | Shipping information | Review your order | complete cart in the shared state | attiva | web/static/js/controller.js:361 | $location.url('/payment') |

### Order payment

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | funzionale |
| nodes | Customer, Review your order, Web gateway, Pay route, User service, User, Paypal, Order publisher, RabbitMQ, Order, Cart service, Cart, Shop frame |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Review your order | button Pay Now |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | Review your order | «Order placed» with the order number, or the error |
| event emitted | RabbitMQ | order message on the queue orders |
| state change | Order | history of the registered user updated |
| state change | Cart | cart deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Customer | Review your order | click on Pay Now | attiva | web/static/payment.html:31 | ng-click="pay();" |
| 2 | Review your order | Web gateway | user's id and cart | chiama | web/static/js/controller.js:440 | url: '/api/payment/pay/' + $scope.data.uniqueid |
| 3 | Web gateway | Pay route | request forwarded without the prefix /api/payment | chiama | web/default.conf.template:77 | proxy_pass http://${PAYMENT_HOST}:8080/ |
| 4 | Pay route | User service | check that the user is registered | chiama | payment/payment.py:64 | requests.get('http://{user}:8080/check/{id}' |
| 5 | User | User service | user with that name | legge | user/server.js:87 | usersCollection.findOne({name: req.params.id}) |
| 6 | Pay route | Paypal | GET request with no data of the order | chiama | payment/payment.py:84 | requests.get(PAYMENT_GATEWAY) |
| 7 | Pay route | Order publisher | order number, user and cart | chiama | payment/payment.py:135 | publisher.publish(order, headers) |
| 8 | Order publisher | RabbitMQ | order message with the key orders | scrive | payment/rabbitmq.py:29 | basic_publish(exchange=self.EXCHANGE |
| 9 | Pay route | User service | order number and cart for the history of the registered user | chiama | payment/payment.py:106 | requests.post('http://{user}:8080/order/{id}' |
| 10 | User service | Order | order appended to the user's list | scrive | user/server.js:199 | ordersCollection.updateOne( |
| 11 | Pay route | Cart service | deletion of the paid cart | chiama | payment/payment.py:116 | requests.delete('http://{cart}:8080/cart/{id}' |
| 12 | Cart service | Cart | the cart's key deleted | scrive | cart/server.js:102 | redisClient.del(req.params.id |
| 13 | Review your order | Shop frame | empty cart in the shared state | trasferisce | web/static/js/controller.js:451 | currentUser.cart = $scope.data.cart |

### Order dispatch

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo |
| nodes | RabbitMQ, Dispatch service, Instana |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Dispatch service | message on the queue orders |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value shown | Dispatch service | order written to the log; no shipment starts |
| event emitted | Instana | trace of the order, marked as an error in the share DISPATCH_ERROR_PERCENT gives |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | RabbitMQ | Dispatch service | order message from the queue orders | attiva | dispatch/main.go:219 | rabbitChan.Consume("orders" |
| 2 | Dispatch service | Instana | spans getOrder and processSale with the order number | trasferisce | dispatch/main.go:125 | tracer.StartSpan("getOrder" |

### Product copy in the cart and in the order

| field | value |
| --- | --- |
| area | funzioni principali |
| types | dati |
| nodes | Product, Cart, Order |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Product | name and price read from the catalogue when the product enters the cart |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Order | the paid cart stays in the queued message and in the history, with the prices of the moment it was filled |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Product | Cart | name and price of the product, copied into the row | stessa informazione | cart/server.js:186 | name: product.name |
| 2 | Cart | Order | rows, tax and total of the cart, copied into the order | stessa informazione | payment/payment.py:101 | 'cart': cart |

### Service health checks

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Compose files, Helm chart, Catalogue service, User service, Cart service, Diagnostic routes, Ratings health check, MySQL database, Payment service, Web gateway |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Compose files | healthcheck with interval 10s in seven containers, run with curl inside the container |
| orario | Helm chart | Kubernetes readinessProbe every 5s on shipping (/health) and ratings (/_health) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value returned | Ratings health check | 200 or 400 by the connection to MySQL |
| value returned | Catalogue service | state of the application and of the connection to MongoDB |
| value returned | User service | state of the application and of the connection to MongoDB |
| value returned | Cart service | state of the application and of the connection to Redis |
| value returned | Diagnostic routes | OK |
| value returned | Payment service | OK |
| value returned | Web gateway | the first page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Compose files | Catalogue service | health request every ten seconds | attiva | docker-compose.yaml:35 | http://localhost:8080/health |
| 2 | Compose files | User service | health request every ten seconds | attiva | docker-compose.yaml:51 | http://localhost:8080/health |
| 3 | Compose files | Cart service | health request every ten seconds | attiva | docker-compose.yaml:66 | http://localhost:8080/health |
| 4 | Compose files | Diagnostic routes | health request every ten seconds | attiva | docker-compose.yaml:91 | http://localhost:8080/health |
| 5 | Helm chart | Diagnostic routes | readiness probe every five seconds | attiva | K8s/helm/templates/shipping-deployment.yaml:36 | path: /health |
| 6 | Compose files | Ratings health check | health request every ten seconds | attiva | docker-compose.yaml:108 | http://localhost/_health |
| 7 | Helm chart | Ratings health check | readiness probe every five seconds | attiva | K8s/helm/templates/ratings-deployment.yaml:35 | path: /_health |
| 8 | MySQL database | Ratings health check | trial query | legge | ratings/html/src/Service/HealthCheckService.php:27 | SELECT 1 + 1 FROM DUAL |
| 9 | Compose files | Payment service | health request every ten seconds | attiva | docker-compose.yaml:123 | http://localhost:8080/health |
| 10 | Compose files | Web gateway | request for the first page every ten seconds | attiva | docker-compose.yaml:159 | "http://localhost:8080/" |

### Load generation

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Load generator, Web gateway, User service, Catalogue service, Rating routes, Cart service, Location routes, Cost and confirmation routes, Pay route |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Load generator | entrypoint.sh starts locust headless with NUM_CLIENTS users, each with a task every 2 to 10 seconds |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Pay route | sample orders like a customer's, and 400 errors when ERROR is 1 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Load generator | Web gateway | login with the sample user | chiama | load-gen/robot-shop.py:41 | self.client.post('/api/user/login' |
| 2 | Load generator | Web gateway | first page and anonymous id | chiama | load-gen/robot-shop.py:50 | self.client.get('/api/user/uniqueid' |
| 3 | Load generator | Web gateway | categories, all products and two product pages | chiama | load-gen/robot-shop.py:56 | self.client.get('/api/catalogue/products' |
| 4 | Load generator | Web gateway | random vote three times out of ten, and reading of the rating | chiama | load-gen/robot-shop.py:66 | self.client.put('/api/ratings/api/rate/{}/{}' |
| 5 | Load generator | Web gateway | two products in the cart and one quantity changed | chiama | load-gen/robot-shop.py:70 | self.client.get('/api/cart/add/{}/{}/1' |
| 6 | Load generator | Web gateway | countries and cities of a random country | chiama | load-gen/robot-shop.py:78 | self.client.get('/api/shipping/cities/{}' |
| 7 | Load generator | Web gateway | calculation and confirmation of the shipping | chiama | load-gen/robot-shop.py:84 | self.client.post('/api/shipping/confirm/{}' |
| 8 | Load generator | Web gateway | payment of the cart | chiama | load-gen/robot-shop.py:87 | self.client.post('/api/payment/pay/{}' |
| 9 | Load generator | Web gateway | payment with a cart that is not valid, when ERROR is 1 | chiama | load-gen/robot-shop.py:96 | self.client.post('/api/payment/pay/partner-57' |
| 10 | Web gateway | User service | forwarded requests | chiama | web/default.conf.template:65 | proxy_pass http://${USER_HOST}:8080/ |
| 11 | Web gateway | Catalogue service | forwarded requests | chiama | web/default.conf.template:61 | proxy_pass http://${CATALOGUE_HOST}:8080/ |
| 12 | Web gateway | Rating routes | forwarded requests | chiama | web/default.conf.template:81 | proxy_pass http://${RATINGS_HOST}:80/ |
| 13 | Web gateway | Cart service | forwarded requests | chiama | web/default.conf.template:69 | proxy_pass http://${CART_HOST}:8080/ |
| 14 | Web gateway | Location routes | forwarded requests | chiama | web/default.conf.template:73 | proxy_pass http://${SHIPPING_HOST}:8080/ |
| 15 | Web gateway | Cost and confirmation routes | forwarded requests | chiama | web/default.conf.template:73 | proxy_pass http://${SHIPPING_HOST}:8080/ |
| 16 | Web gateway | Pay route | forwarded requests | chiama | web/default.conf.template:77 | proxy_pass http://${PAYMENT_HOST}:8080/ |

### Request tracing

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Web gateway, Catalogue service, User service, Cart service, Shipping service, Ratings service, Payment service, Dispatch service, Instana |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Web gateway | every request received |
| rotta | Catalogue service | every request served |
| rotta | User service | every request served |
| rotta | Cart service | every request served |
| rotta | Shipping service | every request served |
| rotta | Ratings service | every request served |
| rotta | Payment service | every request served |
| messaggio | Dispatch service | every order consumed |

**Effects**

| kind | node | what |
| --- | --- | --- |
| event emitted | Instana | end-to-end traces, sent to the agent on the host |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Web gateway | Instana | nginx spans, when the tracing module is in the image | trasferisce | web/default.conf.template:2 | opentracing_load_tracer /usr/local/lib/libinstana_sensor.so |
| 2 | Catalogue service | Instana | request spans with a random datacenter | trasferisce | catalogue/server.js:50 | span.annotate('custom.sdk.tags.datacenter' |
| 3 | User service | Instana | request spans with a random datacenter | trasferisce | user/server.js:53 | span.annotate('custom.sdk.tags.datacenter' |
| 4 | Cart service | Instana | request spans with a random datacenter | trasferisce | cart/server.js:60 | span.annotate('custom.sdk.tags.datacenter' |
| 5 | Shipping service | Instana | request spans with a random datacenter | trasferisce | shipping/src/main/java/com/instana/robotshop/shipping/ShippingServiceApplication.java:71 | SpanSupport.annotate("datacenter" |
| 6 | Ratings service | Instana | request spans with a random datacenter | trasferisce | ratings/html/src/EventListener/InstanaDataCenterListener.php:35 | $entry->annotate('datacenter', $dataCenter) |
| 7 | Payment service | Instana | request spans, from the sensor the import loads | trasferisce | payment/payment.py:3 | import instana |
| 8 | Dispatch service | Instana | spans of the consumed orders | trasferisce | dispatch/main.go:171 | instana.NewTracerWithOptions |

### End-user monitoring

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Web gateway, EUM page fragment, Shop frame, Instana |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Web gateway | entrypoint.sh with INSTANA_EUM_KEY and INSTANA_EUM_REPORTING_URL in the environment |

**Effects**

| kind | node | what |
| --- | --- | --- |
| event emitted | Instana | browser sessions and pages, only when the two variables are given |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Web gateway | EUM page fragment | fragment with the key and the reporting address, or an empty comment | scrive | web/entrypoint.sh:25 | cp $BASE_DIR/eum-tmpl.html $BASE_DIR/eum.html |
| 2 | EUM page fragment | Shop frame | fragment included in the page's head | trasferisce | web/static/index.html:4 | include file="eum.html" |
| 3 | Shop frame | Instana | view changes, and the user's id, name and email | trasferisce | web/static/js/controller.js:62 | ineum('page', next.loadedTemplateUrl) |

### Database initialisation

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | MongoDB database, Product, User, MySQL database, City, Rating |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | MongoDB database | first start of the container: the scripts in docker-entrypoint-initdb.d |
| avvio di un processo | MySQL database | first start of the container: the scripts in docker-entrypoint-initdb.d, in order of name |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Product | sample catalogue |
| state change | User | sample users |
| state change | City | cities loaded |
| state change | Rating | table created |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | MongoDB database | Product | eleven sample products and the two indexes | scrive | mongo/catalogue.js:5 | db.products.insertMany( |
| 2 | MongoDB database | User | three sample users and the unique index on the name | scrive | mongo/users.js:5 | db.users.insertMany( |
| 3 | MySQL database | City | compressed dump of the database cities | scrive | mysql/Dockerfile:14 | COPY scripts/* /docker-entrypoint-initdb.d/ |
| 4 | MySQL database | Rating | database ratings with the empty table and the grants | scrive | mysql/scripts/20-ratings.sql:6 | CREATE TABLE ratings |

### Log forwarding

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Operator, Log shipper, Humio |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Log shipper | fluentd/Docker-Compose/run.sh |

**Effects**

| kind | node | what |
| --- | --- | --- |
| event emitted | Humio | logs indexed in logstash format |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Log shipper | start of the Fluentd container on port 24224 | attiva | fluentd/Docker-Compose/run.sh:5 | docker run |
| 2 | Log shipper | Humio | the containers' log lines with image and container id | trasferisce | fluentd/Docker-Compose/fluent.conf:16 | host cloud.humio.com |

### CI image build

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, CI build, Compose files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI build | push to master that touches more than DCOS, K8s, load-gen, OpenShift or Swarm |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Compose files | images built on the runner, neither tested nor published |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | CI build | push to the branch master | attiva | .github/workflows/push.yml:3 | push: |
| 2 | CI build | Compose files | build of all the images | usa | .github/workflows/push.yml:19 | run: docker-compose build |

### Local start with Docker Compose

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Operator, Compose files, Web gateway |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Compose files | docker-compose up, with -f docker-compose-load.yaml to add the load |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Web gateway | shop reachable on localhost:8080 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Compose files | command docker-compose up | attiva | README.md:57 | docker-compose up |
| 2 | Compose files | Web gateway | port 8080 published on the host | attiva | docker-compose.yaml:155 | 8080:8080 |

### Release on Kubernetes

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Operator, Helm chart, Kubernetes, Docker Hub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Helm chart | helm install in the folder K8s/helm |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Kubernetes | shop installed in the namespace robot-shop, with the web service exposed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Helm chart | command helm install | attiva | K8s/README.md:11 | helm install --name robot-shop --namespace robot-shop . |
| 2 | Helm chart | Kubernetes | Deployments, Services and the StatefulSet of the twelve workloads | trasferisce | K8s/helm/templates/web-deployment.yaml:22 | rs-web:{{ .Values.image.version }} |
| 3 | Helm chart | Docker Hub | names of the images robotshop/rs-* | usa | K8s/helm/values.yaml:4 | repo: robotshop |

### Release on Docker Swarm

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Operator, Swarm scripts, Compose files, Docker Swarm, Instana |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Swarm scripts | Swarm/create-swarm.sh, then Swarm/deploy.sh |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Docker Swarm | shop running on the swarm, on port 8080 of the master |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Swarm scripts | scripts create-swarm.sh, deploy.sh and instana-agent.sh | attiva | Swarm/create-swarm.sh:6 | Usage: create-machines.sh [local\|aws] |
| 2 | Swarm scripts | Docker Swarm | three machines joined in a swarm | attiva | Swarm/create-swarm.sh:49 | docker swarm init |
| 3 | Compose files | Swarm scripts | definition of the services | legge | Swarm/deploy.sh:15 | -c ../docker-compose.yaml |
| 4 | Swarm scripts | Docker Swarm | stack robot-shop | trasferisce | Swarm/deploy.sh:15 | docker stack deploy robot-shop |
| 5 | Swarm scripts | Instana | agent started on every machine | attiva | Swarm/instana-agent.sh:29 | instana/agent |

### Release on DC/OS

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Operator, Marathon manifests, DC/OS |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Marathon manifests | DCOS/deploy.sh |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | DC/OS | eleven applications under /robotshop |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Marathon manifests | script deploy.sh | attiva | DCOS/deploy.sh:3 | cd manifest |
| 2 | Marathon manifests | DC/OS | one Marathon application per file | trasferisce | DCOS/deploy.sh:4 | dcos marathon app add $i |

### Load generator image publication

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Operator, Load generator, Docker Hub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Load generator | load-gen/build.sh push |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Docker Hub | image published in the registry of REPO |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Load generator | script build.sh with the argument push | attiva | load-gen/build.sh:9 | docker build -t ${REPO}/rs-load:${TAG} . |
| 2 | Load generator | Docker Hub | image rs-load with the tag and as latest | trasferisce | load-gen/build.sh:14 | docker push ${REPO}/rs-load:${TAG} |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | yes |
| dati dell'utente | no |
| integrazioni esterne | no |
| comunicazioni | no |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| npm-package | cart | cart/package.json |
| npm-package | catalogue | catalogue/package.json |
| npm-package | user | user/package.json |
| maven-module | shipping | shipping/pom.xml |
| composer-package | ratings/html | ratings/html/composer.json |
| python-project | payment | payment/requirements.txt |
| python-project | load-gen | load-gen/requirements.txt |
| helm-chart | K8s/helm | K8s/helm/Chart.yaml |

## 6. Modules

| name | type | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test | runnable | description | parent |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| cart | service | cart | npm | cart/package.json |  | javascript | `[{"tool": "node", "version": "14", "declared_in": "cart/Dockerfile"}]` | nodejs, express, redis, request, pino, prom-client, instana, npm, docker | `{"command": "node server.js", "declared_in": "cart/Dockerfile", "port": 8080}` |  | yes | Express service of the shopping cart: keeps each cart in Redis, adds, updates and renames carts, and takes the shipping cost. |  |
| catalogue | service | catalogue | npm | catalogue/package.json |  | javascript | `[{"tool": "node", "version": "14", "declared_in": "catalogue/Dockerfile"}]` | nodejs, express, mongodb, pino, instana, npm, docker | `{"command": "node server.js", "declared_in": "catalogue/Dockerfile", "port": 8080}` |  | yes | Express service of the product catalogue: lists, searches and returns products and categories from MongoDB. |  |
| user | service | user | npm | user/package.json |  | javascript | `[{"tool": "node", "version": "14", "declared_in": "user/Dockerfile"}]` | nodejs, express, mongodb, redis, pino, instana, npm, docker | `{"command": "node server.js", "declared_in": "user/Dockerfile", "port": 8080}` |  | yes | Express service of the users: registration, login, anonymous ids in Redis and the order history in MongoDB. |  |
| com.instana:shipping | service | shipping | maven | shipping/pom.xml |  | java | `[{"tool": "java", "version": "1.8", "declared_in": "shipping/pom.xml"}, {"tool": "java", "version": "8", "declared_in": "shipping/Dockerfile"}]` | spring-boot, spring-mvc, spring-data-jpa, hibernate, spring-retry, spring-boot-actuator, mysql, apache-httpclient, instana, maven, docker | `{"command": "java -Xmn256m -Xmx768m -jar shipping.jar", "declared_in": "shipping/Dockerfile", "port": 8080}` |  | yes | Spring Boot service of shipping: country codes and cities from MySQL, the shipping cost calculation and the confirmation into the cart. | org.springframework.boot:spring-boot-starter-parent:2.3.3.RELEASE |
|  | service | ratings/html | composer | ratings/html/composer.json |  | php | `[{"tool": "php", "version": "^7.4", "declared_in": "ratings/html/composer.json"}, {"tool": "php", "version": "7.4", "declared_in": "ratings/Dockerfile"}]` | php, symfony, doctrine-annotations, monolog, httpd, mysql, instana, composer, docker | `{"command": null, "declared_in": "ratings/Dockerfile", "port": 80, "note": "no CMD and no ENTRYPOINT: the container runs the command of its base image php:7.4-apache"}` |  | yes | Symfony micro-kernel PHP service served by Apache: stores and returns product ratings in MySQL. |  |
|  | service | payment | pip | payment/requirements.txt |  | python | `[{"tool": "python", "version": "3.9", "declared_in": "payment/Dockerfile"}]` | flask, uwsgi, requests, pika, rabbitmq, prometheus-client, opentracing, instana, pip, docker | `{"command": "uwsgi --ini payment.ini", "declared_in": "payment/Dockerfile", "port": 8080}` |  | yes | Flask service run by uWSGI that takes a payment for a cart, records the order with the user service and publishes it to the RabbitMQ orders queue. |  |
|  | cli | load-gen | pip | load-gen/requirements.txt |  | python, shell | `[{"tool": "python", "version": "3.9", "declared_in": "load-gen/Dockerfile"}]` | locust, pip, docker | `{"command": "./entrypoint.sh", "declared_in": "load-gen/Dockerfile"}` |  | yes | Locust load generator that plays shoppers against the web front end, run headless from its container entrypoint. |  |
|  | worker | dispatch | go |  |  | go | `[{"tool": "go", "version": "1.17", "declared_in": "dispatch/Dockerfile"}]` | golang, rabbitmq, opentracing, instana, docker | `{"command": "dispatch", "declared_in": "dispatch/Dockerfile"}` |  | yes | Go worker that consumes the orders queue of RabbitMQ and processes each order. |  |
|  | web | web |  |  |  | markup, javascript, css, shell |  | angularjs, nginx, opentracing, instana, docker | `{"command": "/root/entrypoint.sh", "declared_in": "web/Dockerfile", "port": 8080}` |  | yes | The storefront: AngularJS static pages served by nginx, which also proxies the API paths to the back-end services. |  |
|  | service | mongo |  |  |  | javascript |  | mongodb, docker | `{"command": null, "declared_in": "mongo/Dockerfile", "port": 27017, "note": "no CMD and no ENTRYPOINT: the container runs the command of its base image mongo:5"}` |  | yes | MongoDB image of the shop, seeded at first start with the catalogue and the users. |  |
|  | service | mysql |  |  |  | sql, shell |  | mysql, docker | `{"command": null, "declared_in": "mysql/Dockerfile", "port": 3306, "note": "no CMD and no ENTRYPOINT: the container runs the command of its base image mysql:5.7; port 3306 is declared by K8s/helm/templates/mysql-service.yaml:10, mysql-deployment.yaml:29 and DCOS/manifest/mysql.json:10"}` |  | yes | MySQL image of the shop, loaded at first start with the cities dump and the ratings schema. |  |
| robot-shop |  | K8s/helm | helm | K8s/helm/Chart.yaml |  | yaml |  | helm, kubernetes |  |  | no | Helm chart that deploys the published images of the shop's services to Kubernetes or OpenShift. |  |

## 7. Edges between modules

| kind | from | to | declared_in | at | via |
| --- | --- | --- | --- | --- | --- |
| http | web | catalogue | web/Dockerfile:28, DCOS/manifest/web.json:30 | web/default.conf.template:61 | CATALOGUE_HOST=catalogue: /api/catalogue/ is proxied to port 8080 without the prefix |
| http | web | user | web/Dockerfile:29, DCOS/manifest/web.json:28 | web/default.conf.template:65 | USER_HOST=user: /api/user/ is proxied to port 8080 without the prefix |
| http | web | cart | web/Dockerfile:30, DCOS/manifest/web.json:29 | web/default.conf.template:69 | CART_HOST=cart: /api/cart/ is proxied to port 8080 without the prefix |
| http | web | com.instana:shipping | web/Dockerfile:31, DCOS/manifest/web.json:31 | web/default.conf.template:73 | SHIPPING_HOST=shipping: /api/shipping/ is proxied to port 8080 without the prefix |
| http | web | payment | web/Dockerfile:32, DCOS/manifest/web.json:27 | web/default.conf.template:77 | PAYMENT_HOST=payment: /api/payment/ is proxied to port 8080 without the prefix |
| http | web | ratings/html | web/Dockerfile:33 | web/default.conf.template:81 | RATINGS_HOST=ratings: /api/ratings/ is proxied to port 80 without the prefix |
| http | cart | catalogue | cart/server.js:30, DCOS/manifest/cart.json:28 | cart/server.js:362 | CATALOGUE_HOST, catalogue by default, port 8080 written in the call |
| http | ratings/html | catalogue | ratings/html/src/Kernel.php:76 | ratings/html/src/Service/CatalogueService.php:27 | CATALOGUE_URL, http://catalogue:8080 by default |
| http | payment | user | payment/payment.py:25 | payment/payment.py:64 | USER_HOST, user by default, port 8080 written in the call |
| http | payment | cart | payment/payment.py:24 | payment/payment.py:116 | CART_HOST, cart by default, port 8080 written in the call |
| http | com.instana:shipping | cart | shipping/Dockerfile:24, shipping/src/main/java/com/instana/robotshop/shipping/Controller.java:24, DCOS/manifest/shipping.json:28 | shipping/src/main/java/com/instana/robotshop/shipping/CartHelper.java:40 | CART_ENDPOINT=cart:8080 in the image; the default in code is cart with no port |
| database | catalogue | mongo | catalogue/server.js:157, DCOS/manifest/catalogue.json:27 | catalogue/server.js:158 | MONGO_URL, mongodb://mongodb:27017/catalogue by default; database catalogue |
| database | user | mongo | user/server.js:272, DCOS/manifest/user.json:28 | user/server.js:273 | MONGO_URL, mongodb://mongodb:27017/users by default; database users |
| database | com.instana:shipping | mysql | shipping/Dockerfile:25, DCOS/manifest/shipping.json:27 | shipping/src/main/java/com/instana/robotshop/shipping/JpaConfig.java:16 | DB_HOST=mysql in the image and by default; JDBC, database cities |
| database | ratings/html | mysql | ratings/html/src/Kernel.php:77 | ratings/html/src/Database.php:47 | PDO_URL, mysql:host=mysql;dbname=ratings by default |
| queue | payment | dispatch | payment/rabbitmq.py:8, payment/rabbitmq.py:10, dispatch/main.go:80 | payment/rabbitmq.py:29 | RabbitMQ at AMQP_HOST (rabbitmq by default): direct exchange robot-shop, routing key orders, queue orders consumed at dispatch/main.go:219 |
| http | load-gen | web | docker-compose-load.yaml:8, load-gen/Dockerfile:4, K8s/load-deployment.yaml:20 | load-gen/entrypoint.sh:43 | HOST=http://web:8080 with Compose; http://localhost:8080/ in the image |
| image | robot-shop | cart |  | K8s/helm/templates/cart-deployment.yaml:22 | {{ .Values.image.repo }}/rs-cart |
| image | robot-shop | catalogue |  | K8s/helm/templates/catalogue-deployment.yaml:22 | {{ .Values.image.repo }}/rs-catalogue |
| image | robot-shop | user |  | K8s/helm/templates/user-deployment.yaml:22 | {{ .Values.image.repo }}/rs-user |
| image | robot-shop | com.instana:shipping |  | K8s/helm/templates/shipping-deployment.yaml:22 | {{ .Values.image.repo }}/rs-shipping |
| image | robot-shop | ratings/html |  | K8s/helm/templates/ratings-deployment.yaml:22 | {{ .Values.image.repo }}/rs-ratings |
| image | robot-shop | payment |  | K8s/helm/templates/payment-deployment.yaml:25 | {{ .Values.image.repo }}/rs-payment |
| image | robot-shop | dispatch |  | K8s/helm/templates/dispatch-deployment.yaml:22 | {{ .Values.image.repo }}/rs-dispatch |
| image | robot-shop | web |  | K8s/helm/templates/web-deployment.yaml:22 | {{ .Values.image.repo }}/rs-web |
| image | robot-shop | mongo |  | K8s/helm/templates/mongodb-deployment.yaml:22 | {{ .Values.image.repo }}/rs-mongodb |
| image | robot-shop | mysql |  | K8s/helm/templates/mysql-deployment.yaml:22 | {{ .Values.image.repo }}/rs-mysql-db |

## 8. External services and projects

| name | type | declared_in | registry | used_by | url |
| --- | --- | --- | --- | --- | --- |
|  | database | docker-compose.yaml:15, K8s/helm/templates/redis-statefulset.yaml:23, DCOS/manifest/redis.json, cart/package.json, user/package.json | redis | cart/server.js:390, user/server.js:258 |  |
|  | coda | docker-compose.yaml:21, payment/docker-compose.yaml:4, dispatch/docker-compose.yaml:4, K8s/helm/templates/rabbitmq-deployment.yaml:22, DCOS/manifest/rabbitmq.json, payment/requirements.txt | rabbitmq | payment/rabbitmq.py::Publisher, dispatch/main.go::rabbitConnector |  |
|  | database | mongo/Dockerfile:1, catalogue/package.json, user/package.json | mongodb | catalogue/server.js::mongoConnect, user/server.js::mongoConnect |  |
|  | database | mysql/Dockerfile:1, shipping/pom.xml:47, ratings/Dockerfile:7 | mysql | shipping/src/main/java/com/instana/robotshop/shipping/JpaConfig.java::JpaConfig.getDataSource, ratings/html/src/Database.php::Database.getConnection |  |
|  | gateway | payment/payment.py:26, K8s/helm/templates/payment-deployment.yaml:34 | paypal | payment/payment.py::pay | https://paypal.com/ |
|  | servizio o API | cart/package.json, catalogue/package.json, user/package.json, payment/requirements.txt, shipping/pom.xml:41, ratings/html/composer.json:17, dispatch/main.go:12, web/Dockerfile:8, Swarm/instana-agent.sh:29 | instana | cart/server.js:4, catalogue/server.js:4, user/server.js:4, payment/payment.py:3, dispatch/main.go::main, shipping/src/main/java/com/instana/robotshop/shipping/ShippingServiceApplication.java::ShippingServiceApplication.InstanaDatacenterTagInterceptor, ratings/html/src/EventListener/InstanaDataCenterListener.php::InstanaDataCenterListener, web/default.conf.template:2 |  |
| Instana EUM | servizio o API | web/static/eum-tmpl.html, web/entrypoint.sh:15, K8s/helm/values.yaml:12, K8s/helm/templates/web-deployment.yaml:26 |  | web/static/js/controller.js:62, web/static/js/controller.js:138, web/static/js/controller.js:155, web/static/index.html:4 | INSTANA_EUM_REPORTING_URL; the Helm value eum.url is https://eum-eu-west-1.instana.io |
| Google Hosted Libraries | servizio o API | web/static/index.html:66, web/static/index.html:67 |  |  | https://ajax.googleapis.com |
| Google Fonts | servizio o API | web/static/index.html:8 |  |  | https://fonts.googleapis.com |
|  | gateway | web/Dockerfile:24 | nginx | web/default.conf.template, web/entrypoint.sh |  |
|  | servizio o API | fluentd/Dockerfile:1, fluentd/Docker-Compose/run.sh, fluentd/Kubernetes/fluentd.yaml:119 | fluentd |  |  |
|  | servizio o API | fluentd/Docker-Compose/fluent.conf:16, fluentd/Kubernetes/fluentd.yaml:82, fluentd/README.md:3 | humio |  |  |
|  | database | fluentd/Dockerfile:6, fluentd/Docker-Compose/fluent.conf:15, fluentd/Kubernetes/fluentd.yaml:81 | elasticsearch |  |  |
|  | servizio o API | K8s/helm/Chart.yaml, K8s/load-deployment.yaml, K8s/resource-quota.yaml, K8s/autoscale.sh:8, fluentd/Kubernetes/fluentd.yaml | kubernetes |  |  |
|  | altro | K8s/helm/Chart.yaml, K8s/helm/values.yaml | helm |  |  |
|  | altro | K8s/Istio/gateway.yaml, K8s/Istio/canary.yaml, K8s/Istio/payment-deployment-fix.yaml | istio |  |  |
|  | servizio o API | OpenShift/setup.sh, K8s/helm/values.yaml:23, K8s/helm/templates/web-service.yaml:21, K8s/helm/templates/redis-statefulset.yaml:55 | red-hat-openshift |  |  |
|  | servizio o API | Swarm/create-swarm.sh:49, Swarm/deploy.sh:15 | docker-swarm |  |  |
| DC/OS (Marathon) | servizio o API | DCOS/deploy.sh:4, DCOS/destroy.sh, DCOS/manifest/web.json |  |  |  |
|  | altro | docker-compose.yaml, docker-compose-load.yaml, payment/docker-compose.yaml, dispatch/docker-compose.yaml | docker-compose |  |  |
|  | database | README.md:79, K8s/helm/values.yaml:4, K8s/load-deployment.yaml:28, load-gen/build.sh:14, fluentd/build.sh:10 | docker-hub |  |  |
|  | servizio o API | .github/workflows/push.yml | github.actions |  |  |
|  | servizio o API | Swarm/create-swarm.sh:15 | aws.ec2 |  |  |

## 9. Entry points

### route

| kind | module | method | path | handler | at | consumes | literal | prefix | proxies_to |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | cart | GET | /health | cart/server.js:68 | cart/server.js:68 |  |  |  |  |
|  | cart | GET | /metrics | cart/server.js:77 | cart/server.js:77 |  |  |  |  |
|  | cart | GET | /cart/:id | cart/server.js:84 | cart/server.js:84 |  |  |  |  |
|  | cart | DELETE | /cart/:id | cart/server.js:101 | cart/server.js:101 |  |  |  |  |
|  | cart | GET | /rename/:from/:to | cart/server.js:117 | cart/server.js:117 |  |  |  |  |
|  | cart | GET | /add/:id/:sku/:qty | cart/server.js:139 | cart/server.js:139 |  |  |  |  |
|  | cart | GET | /update/:id/:sku/:qty | cart/server.js:213 | cart/server.js:213 |  |  |  |  |
|  | cart | POST | /shipping/:id | cart/server.js:269 | cart/server.js:269 |  |  |  |  |
|  | catalogue | GET | /health | catalogue/server.js:58 | catalogue/server.js:58 |  |  |  |  |
|  | catalogue | GET | /products | catalogue/server.js:67 | catalogue/server.js:67 |  |  |  |  |
|  | catalogue | GET | /product/:sku | catalogue/server.js:82 | catalogue/server.js:82 |  |  |  |  |
|  | catalogue | GET | /products/:cat | catalogue/server.js:106 | catalogue/server.js:106 |  |  |  |  |
|  | catalogue | GET | /categories | catalogue/server.js:125 | catalogue/server.js:125 |  |  |  |  |
|  | catalogue | GET | /search/:text | catalogue/server.js:140 | catalogue/server.js:140 |  |  |  |  |
|  | user | GET | /health | user/server.js:61 | user/server.js:61 |  |  |  |  |
|  | user | GET | /uniqueid | user/server.js:70 | user/server.js:70 |  |  |  |  |
|  | user | GET | /check/:id | user/server.js:85 | user/server.js:85 |  |  |  |  |
|  | user | GET | /users | user/server.js:104 | user/server.js:104 |  |  |  |  |
|  | user | POST | /login | user/server.js:118 | user/server.js:118 |  |  |  |  |
|  | user | POST | /register | user/server.js:148 | user/server.js:148 |  |  |  |  |
|  | user | POST | /order/:id | user/server.js:183 | user/server.js:183 |  |  |  |  |
|  | user | GET | /history/:id | user/server.js:237 | user/server.js:237 |  |  |  |  |
|  | com.instana:shipping | GET | /memory | shipping/src/main/java/com/instana/robotshop/shipping/Controller.java::Controller.memory | shipping/src/main/java/com/instana/robotshop/shipping/Controller.java:41 |  |  |  |  |
|  | com.instana:shipping | GET | /free | shipping/src/main/java/com/instana/robotshop/shipping/Controller.java::Controller.free | shipping/src/main/java/com/instana/robotshop/shipping/Controller.java:50 |  |  |  |  |
|  | com.instana:shipping | GET | /health | shipping/src/main/java/com/instana/robotshop/shipping/Controller.java::Controller.health | shipping/src/main/java/com/instana/robotshop/shipping/Controller.java:57 |  |  |  |  |
|  | com.instana:shipping | GET | /count | shipping/src/main/java/com/instana/robotshop/shipping/Controller.java::Controller.count | shipping/src/main/java/com/instana/robotshop/shipping/Controller.java:62 |  |  |  |  |
|  | com.instana:shipping | GET | /codes | shipping/src/main/java/com/instana/robotshop/shipping/Controller.java::Controller.codes | shipping/src/main/java/com/instana/robotshop/shipping/Controller.java:69 |  |  |  |  |
|  | com.instana:shipping | GET | /cities/{code} | shipping/src/main/java/com/instana/robotshop/shipping/Controller.java::Controller.cities | shipping/src/main/java/com/instana/robotshop/shipping/Controller.java:78 |  |  |  |  |
|  | com.instana:shipping | GET | /match/{code}/{text} | shipping/src/main/java/com/instana/robotshop/shipping/Controller.java::Controller.match | shipping/src/main/java/com/instana/robotshop/shipping/Controller.java:87 |  |  |  |  |
|  | com.instana:shipping | GET | /calc/{id} | shipping/src/main/java/com/instana/robotshop/shipping/Controller.java::Controller.caclc | shipping/src/main/java/com/instana/robotshop/shipping/Controller.java:108 |  |  |  |  |
|  | com.instana:shipping | POST | /confirm/{id} | shipping/src/main/java/com/instana/robotshop/shipping/Controller.java::Controller.confirm | shipping/src/main/java/com/instana/robotshop/shipping/Controller.java:131 | application/json |  |  |  |
| Symfony route annotation on the class, no method restriction | ratings/html | ANY | /_health | ratings/html/src/Controller/HealthController.php::HealthController.__invoke | ratings/html/src/Controller/HealthController.php:16 |  |  |  |  |
|  | ratings/html | PUT | /api/rate/{sku}/{score} | ratings/html/src/Controller/RatingsApiController.php::RatingsApiController.put | ratings/html/src/Controller/RatingsApiController.php:42 |  | /rate/{sku}/{score} | /api, the class annotation at line 19 |  |
|  | ratings/html | GET | /api/fetch/{sku} | ratings/html/src/Controller/RatingsApiController.php::RatingsApiController.get | ratings/html/src/Controller/RatingsApiController.php:76 |  | /fetch/{sku} | /api, the class annotation at line 19 |  |
| a PHP file Apache serves by its name: .htaccess rewrites to index.php only what is not a file | ratings/html | GET | /info.php | ratings/html/info.php | ratings/html/info.php:3 |  | phpinfo |  |  |
| Apache mod_status, open to every host; excluded from the rewrite at ratings/html/.htaccess:7 | ratings/html | GET | /server-status | ratings/status.conf | ratings/status.conf:6 |  |  |  |  |
|  | payment | GET | /health | payment/payment.py::health | payment/payment.py:40 |  |  |  |  |
|  | payment | GET | /metrics | payment/payment.py::metrics | payment/payment.py:45 |  |  |  |  |
|  | payment | POST | /pay/<id> | payment/payment.py::pay | payment/payment.py:54 |  |  |  |  |
| nginx location: static files of /usr/share/nginx/html with server-side includes | web | GET | / | web/static/index.html | web/default.conf.template:16 |  |  |  |  |
| nginx location: product images, placeholder.png when the file is missing | web | GET | /images/ | web/static/images | web/default.conf.template:22 |  |  |  |  |
| nginx error page; no 50x.html is in web/static | web | GET | /50x.html | web/default.conf.template:33 | web/default.conf.template:33 |  |  |  |  |
| nginx proxy | web | ANY | /api/catalogue/* | web/default.conf.template:61 | web/default.conf.template:60 |  |  |  | http://${CATALOGUE_HOST}:8080/ |
| nginx proxy | web | ANY | /api/user/* | web/default.conf.template:65 | web/default.conf.template:64 |  |  |  | http://${USER_HOST}:8080/ |
| nginx proxy | web | ANY | /api/cart/* | web/default.conf.template:69 | web/default.conf.template:68 |  |  |  | http://${CART_HOST}:8080/ |
| nginx proxy | web | ANY | /api/shipping/* | web/default.conf.template:73 | web/default.conf.template:72 |  |  |  | http://${SHIPPING_HOST}:8080/ |
| nginx proxy | web | ANY | /api/payment/* | web/default.conf.template:77 | web/default.conf.template:76 |  |  |  | http://${PAYMENT_HOST}:8080/ |
| nginx proxy | web | ANY | /api/ratings/* | web/default.conf.template:81 | web/default.conf.template:80 |  |  |  | http://${RATINGS_HOST}:80/ |
| nginx stub_status | web | GET | /nginx_status | web/default.conf.template:85 | web/default.conf.template:84 |  |  |  |  |

### page

| module | template | title | rendered_by | at | route | scripts | includes | also |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| web | web/static/index.html | Stan's Robot Shop | web/static/js/controller.js::shopform | web/static/index.html:17 | every client route: the shell that holds ng-view | web/static/js/auto-complete.js, web/static/js/controller.js | web/static/eum-tmpl.html, web/static/empty.html |  |
| web | web/static/splash.html | Welcome to Stan's Robot Shop | web/static/js/controller.js::shopform | web/static/js/controller.js:20 | / |  |  | every unknown client route redirects to / (controller.js:41) |
| web | web/static/search.html | These ecellent candidates match your search | web/static/js/controller.js::searchform | web/static/js/controller.js:23 | /search/:text |  |  |  |
| web | web/static/product.html | {{ data.product.name }} | web/static/js/controller.js::productform | web/static/js/controller.js:26 | /product/:sku |  |  |  |
| web | web/static/login.html | Login / Register | web/static/js/controller.js::loginform | web/static/js/controller.js:29 | /login |  |  |  |
| web | web/static/cart.html | Shopping cart for {{ data.uniqueid }} | web/static/js/controller.js::cartform | web/static/js/controller.js:32 | /cart |  |  |  |
| web | web/static/shipping.html | Shipping information | web/static/js/controller.js::shipform | web/static/js/controller.js:35 | /shipping |  |  |  |
| web | web/static/payment.html | Review your order | web/static/js/controller.js::paymentform | web/static/js/controller.js:38 | /payment |  |  |  |

### action

| label | in | at | does | handler |
| --- | --- | --- | --- | --- |
| Stan's Robot Shop | web/static/index.html | web/static/index.html:18 | client route / |  |
| Search | web/static/index.html | web/static/index.html:25 | client route /search/{text}, which loads GET /api/catalogue/search/{text} | web/static/js/controller.js:94 |
| Login / Register | web/static/index.html | web/static/index.html:32 | client route /login |  |
| Cart | web/static/index.html | web/static/index.html:33 | client route /cart, which loads GET /api/cart/cart/{id} |  |
| {{ cat }} (a category) | web/static/index.html | web/static/index.html:43 | GET /api/catalogue/products/{category}, or closes the list when it is open | web/static/js/controller.js:79 |
| {{ prod.name }} (a product of the open category) | web/static/index.html | web/static/index.html:46 | client route /product/{sku} |  |
| {{ item.name }} (a search result) | web/static/search.html | web/static/search.html:10 | client route /product/{sku} |  |
| vote star 1 to 5 | web/static/product.html | web/static/product.html:21 | PUT /api/ratings/api/rate/{sku}/{score}, then GET /api/ratings/api/fetch/{sku}; hovering only changes the opacity of the stars | web/static/js/controller.js:218 |
| Add to cart | web/static/product.html | web/static/product.html:35 | GET /api/cart/add/{id}/{sku}/{quantity} | web/static/js/controller.js:200 |
| Login | web/static/login.html | web/static/login.html:18 | POST /api/user/login, then GET /api/cart/rename/{anonymous id}/{name} and GET /api/user/history/{name} | web/static/js/controller.js:472 |
| Register | web/static/login.html | web/static/login.html:40 | POST /api/user/register, after the check that the two passwords match | web/static/js/controller.js:506 |
| quantity of a cart row | web/static/cart.html | web/static/cart.html:16 | GET /api/cart/update/{id}/{sku}/{quantity} | web/static/js/controller.js:283 |
| Checkout | web/static/cart.html | web/static/cart.html:36 | client route /shipping, which loads GET /api/shipping/codes | web/static/js/controller.js:279 |
| Select country | web/static/shipping.html | web/static/shipping.html:5 | enables the location field and clears the result, in the browser | web/static/js/controller.js:367 |
| Enter location | web/static/shipping.html | web/static/shipping.html:8 | GET /api/shipping/match/{country code}/{text} from the vendored autoComplete; choosing a suggestion enables Calculate | web/static/js/controller.js:395 |
| Calculate | web/static/shipping.html | web/static/shipping.html:11 | GET /api/shipping/calc/{city uuid} | web/static/js/controller.js:336 |
| Confirm | web/static/shipping.html | web/static/shipping.html:18 | POST /api/shipping/confirm/{id}, then client route /payment | web/static/js/controller.js:350 |
| Pay Now | web/static/payment.html | web/static/payment.html:31 | POST /api/payment/pay/{id} with the cart | web/static/js/controller.js:437 |
| Continue shopping | web/static/payment.html | web/static/payment.html:41 | client route / |  |
| Instana | web/static/splash.html | web/static/splash.html:27 | opens https://instana.com/ in a new tab |  |
| Github | web/static/splash.html | web/static/splash.html:30 | opens https://github.com/instana/robot-shop in a new tab |  |

### hook

| module | at | runs | symbol |
| --- | --- | --- | --- |
| cart | cart/server.js:45 | on every request: CORS and Timing-Allow-Origin headers |  |
| cart | cart/server.js:51 | on every request: a random datacenter tag on the Instana span |  |
| catalogue | catalogue/server.js:35 | on every request: CORS and Timing-Allow-Origin headers |  |
| catalogue | catalogue/server.js:41 | on every request: a random datacenter tag on the Instana span |  |
| user | user/server.js:38 | on every request: CORS and Timing-Allow-Origin headers |  |
| user | user/server.js:44 | on every request: a random datacenter tag on the Instana span |  |
| com.instana:shipping | shipping/src/main/java/com/instana/robotshop/shipping/ShippingServiceApplication.java:64 | Spring MVC interceptor before every handler: a random datacenter tag on the Instana span | shipping/src/main/java/com/instana/robotshop/shipping/ShippingServiceApplication.java::ShippingServiceApplication.InstanaDatacenterTagInterceptor |
| com.instana:shipping | shipping/src/main/java/com/instana/robotshop/shipping/ShippingServiceApplication.java:51 | at start: wraps the DataSource bean so that getConnection retries up to ten times | shipping/src/main/java/com/instana/robotshop/shipping/ShippingServiceApplication.java::ShippingServiceApplication.DataSourcePostProcessor |
| ratings/html | ratings/html/src/Kernel.php:125 | on kernel.request: a random datacenter tag on the Instana entry span | ratings/html/src/EventListener/InstanaDataCenterListener.php::InstanaDataCenterListener.__invoke |
| ratings/html | ratings/html/src/Kernel.php:45 | on kernel.response: CORS headers | ratings/html/src/Kernel.php::Kernel.corsResponseFilter |
| ratings/html | ratings/html/src/Integration/InstanaHeadersLoggingProcessor.php:20 | on kernel.request and kernel.finish_request: keeps the Instana trace headers for the log records | ratings/html/src/Integration/InstanaHeadersLoggingProcessor.php::InstanaHeadersLoggingProcessor.addHeaderData |
| payment | payment/payment.py:35 | Flask error handler for every exception: logs it and answers 500 | payment/payment.py::exception_handler |
| web | web/static/js/controller.js:52 | AngularJS $viewContentLoaded: clears the template cache |  |
| web | web/static/js/controller.js:59 | AngularJS $routeChangeSuccess: reports the page to Instana EUM when ineum is loaded |  |
| web | web/static/js/controller.js:149 | AngularJS $watch on currentUser.uniqueid: shows the id and sends the user's name and email to Instana EUM after a login |  |
| web | web/static/js/controller.js:162 | AngularJS $watch on currentUser.cart.total: refreshes the cart total of the shell |  |

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| cart | cart/server.js | cart/server.js:404 | node server.js, the CMD of cart/Dockerfile; listens on CART_SERVER_PORT or 8080 |
| catalogue | catalogue/server.js | catalogue/server.js:185 | node server.js, the CMD of catalogue/Dockerfile; listens on CATALOGUE_SERVER_PORT or 8080 |
| user | user/server.js | user/server.js:300 | node server.js, the CMD of user/Dockerfile; listens on USER_SERVER_PORT or 8080 |
| com.instana:shipping | shipping/src/main/java/com/instana/robotshop/shipping/ShippingServiceApplication.java::ShippingServiceApplication.main |  | java -jar shipping.jar, the repackaged jar of spring-boot-maven-plugin |
| ratings/html | ratings/html/index.php | ratings/html/.htaccess:9 | Apache rewrites every request that is not a file to index.php, which boots the Symfony Kernel in debug mode |
| payment | payment/payment.py::app | payment/payment.ini:2 | uwsgi --ini payment.ini loads payment.py and its callable app; python payment.py (the commented CMD) runs Flask's own server on SHOP_PAYMENT_PORT |
| load-gen | load-gen/entrypoint.sh | load-gen/Dockerfile:20 | CMD of the image: checks HOST, NUM_CLIENTS and RUN_TIME, then starts locust |
| load-gen | load-gen/robot-shop.py::UserBehavior | load-gen/entrypoint.sh:43 | locust -f robot-shop.py loads the file and starts its HttpUser class |
| load-gen | load-gen/load-gen.sh |  | host script: docker run of the rs-load image with its options |
| dispatch | dispatch/main.go::main |  | the binary dispatch, built by go install inside the image |
| web | web/entrypoint.sh | web/Dockerfile:40 | ENTRYPOINT of the image: writes eum.html and default.conf, patches nginx for tracing when the module is there, then exec nginx-debug |
| web | web/static/js/controller.js | web/static/index.html:16 | ng-app="robotshop" on the body bootstraps the AngularJS module |
| mongo | mongo/catalogue.js | mongo/Dockerfile:3 | mongo shell script, run once by the image's entrypoint from /docker-entrypoint-initdb.d |
| mongo | mongo/users.js | mongo/Dockerfile:3 | mongo shell script, run once by the image's entrypoint from /docker-entrypoint-initdb.d |
| mysql | mysql/scripts/10-dump.sql.gz | mysql/Dockerfile:14 | run once by the image's entrypoint from /docker-entrypoint-initdb.d, first by name |
| mysql | mysql/scripts/20-ratings.sql | mysql/Dockerfile:14 | run once by the image's entrypoint from /docker-entrypoint-initdb.d, after the dump |
| mysql | mysql/scripts/99-finished.sh | mysql/Dockerfile:14 | run last by the image's entrypoint: touches /tmp/finished |
| mysql | mysql/config.sh | mysql/Dockerfile:12 | run at image build: moves the MySQL datadir to /data |
| mysql | mysql/convert.sh |  | developer tool, run by hand: turns a CSV of cities into INSERT statements |

### scheduled

| module | what | at | every | runs_in | symbol |
| --- | --- | --- | --- | --- | --- |
| catalogue | container healthcheck: curl of /health | docker-compose.yaml:35 | 10s | Docker Compose |  |
| user | container healthcheck: curl of /health | docker-compose.yaml:51 | 10s | Docker Compose |  |
| cart | container healthcheck: curl of /health | docker-compose.yaml:66 | 10s | Docker Compose |  |
| com.instana:shipping | container healthcheck: curl of /health | docker-compose.yaml:91 | 10s | Docker Compose |  |
| ratings/html | container healthcheck: curl of /_health | docker-compose.yaml:108 | 10s | Docker Compose |  |
| payment | container healthcheck: curl of /health | docker-compose.yaml:123 | 10s | Docker Compose |  |
| web | container healthcheck: curl of / | docker-compose.yaml:159 | 10s | Docker Compose |  |
| com.instana:shipping | Kubernetes readinessProbe: HTTP GET of /health on port 8080 | K8s/helm/templates/shipping-deployment.yaml:36 | 5s | Kubernetes |  |
| ratings/html | Kubernetes readinessProbe: HTTP GET of /_health on port 80 | K8s/helm/templates/ratings-deployment.yaml:35 | 5s | Kubernetes |  |
| load-gen | Locust tasks login, load and error, picked at random for each simulated user | load-gen/robot-shop.py:9 | 2 to 10 seconds per user |  | load-gen/robot-shop.py::UserBehavior |

### event

| module | what | symbol | at | queue | runs_in |
| --- | --- | --- | --- | --- | --- |
| dispatch | message on the queue orders (exchange robot-shop, key orders), acknowledged automatically | dispatch/main.go::main | dispatch/main.go:219 | orders |  |
|  | docker-compose-actions-workflow, on a push to master that touches more than DCOS, K8s, load-gen, OpenShift or Swarm |  | .github/workflows/push.yml:3 |  | Github Actions |

### test

None.

## 10. Routes and their callers

| module | method | path | from | caller | handler | address | through | resolves_to | built_at | when | from_docs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| catalogue | GET | /products/:cat | web | web/static/js/controller.js:83 | catalogue/server.js:106 | /api/catalogue/products/{category} | web/default.conf.template:61 | catalogue:8080 |  |  |  |
| catalogue | GET | /categories | web | web/static/js/controller.js:102 | catalogue/server.js:125 | /api/catalogue/categories | web/default.conf.template:61 | catalogue:8080 |  |  |  |
| user | GET | /uniqueid | web | web/static/js/controller.js:116 | user/server.js:70 | /api/user/uniqueid | web/default.conf.template:65 | user:8080 |  |  |  |
| catalogue | GET | /search/:text | web | web/static/js/controller.js:175 | catalogue/server.js:140 | /api/catalogue/search/{text} | web/default.conf.template:61 | catalogue:8080 |  |  |  |
| cart | GET | /add/:id/:sku/:qty | web | web/static/js/controller.js:203 | cart/server.js:139 | /api/cart/add/{uniqueid}/{sku}/{quantity} | web/default.conf.template:69 | cart:8080 | web/static/js/controller.js:201 |  |  |
| ratings/html | PUT | /api/rate/{sku}/{score} | web | web/static/js/controller.js:221 | ratings/html/src/Controller/RatingsApiController.php::RatingsApiController.put | /api/ratings/api/rate/{sku}/{score} | web/default.conf.template:81 | ratings:80 | web/static/js/controller.js:220 |  |  |
| catalogue | GET | /product/:sku | web | web/static/js/controller.js:243 | catalogue/server.js:82 | /api/catalogue/product/{sku} | web/default.conf.template:61 | catalogue:8080 |  |  |  |
| ratings/html | GET | /api/fetch/{sku} | web | web/static/js/controller.js:254 | ratings/html/src/Controller/RatingsApiController.php::RatingsApiController.get | /api/ratings/api/fetch/{sku} | web/default.conf.template:81 | ratings:80 |  |  |  |
| cart | GET | /update/:id/:sku/:qty | web | web/static/js/controller.js:287 | cart/server.js:213 | /api/cart/update/{uniqueid}/{sku}/{quantity} | web/default.conf.template:69 | cart:8080 | web/static/js/controller.js:285 |  |  |
| cart | GET | /cart/:id | web | web/static/js/controller.js:299 | cart/server.js:84 | /api/cart/cart/{uniqueid} | web/default.conf.template:69 | cart:8080 |  |  |  |
| cart | GET | /update/:id/:sku/:qty | web | web/static/js/controller.js:306 | cart/server.js:213 | /api/cart/update/{uniqueid}/SHIP/0 | web/default.conf.template:69 | cart:8080 |  |  |  |
| com.instana:shipping | GET | /calc/{id} | web | web/static/js/controller.js:338 | shipping/src/main/java/com/instana/robotshop/shipping/Controller.java::Controller.caclc | /api/shipping/calc/{city uuid} | web/default.conf.template:73 | shipping:8080 |  |  |  |
| com.instana:shipping | POST | /confirm/{id} | web | web/static/js/controller.js:352 | shipping/src/main/java/com/instana/robotshop/shipping/Controller.java::Controller.confirm | /api/shipping/confirm/{uniqueid} | web/default.conf.template:73 | shipping:8080 |  |  |  |
| com.instana:shipping | GET | /codes | web | web/static/js/controller.js:382 | shipping/src/main/java/com/instana/robotshop/shipping/Controller.java::Controller.codes | /api/shipping/codes | web/default.conf.template:73 | shipping:8080 |  |  |  |
| com.instana:shipping | GET | /match/{code}/{text} | web | web/static/js/controller.js:398 | shipping/src/main/java/com/instana/robotshop/shipping/Controller.java::Controller.match | /api/shipping/match/{country code}/{term} | web/default.conf.template:73 | shipping:8080 |  |  |  |
| payment | POST | /pay/<id> | web | web/static/js/controller.js:439 | payment/payment.py::pay | /api/payment/pay/{uniqueid} | web/default.conf.template:77 | payment:8080 |  |  |  |
| user | POST | /login | web | web/static/js/controller.js:474 | user/server.js:118 | /api/user/login | web/default.conf.template:65 | user:8080 |  |  |  |
| cart | GET | /rename/:from/:to | web | web/static/js/controller.js:489 | cart/server.js:117 | /api/cart/rename/{old id}/{name} | web/default.conf.template:69 | cart:8080 |  |  |  |
| user | POST | /register | web | web/static/js/controller.js:520 | user/server.js:148 | /api/user/register | web/default.conf.template:65 | user:8080 |  |  |  |
| user | GET | /history/:id | web | web/static/js/controller.js:544 | user/server.js:237 | /api/user/history/{name} | web/default.conf.template:65 | user:8080 |  |  |  |
| web | GET | /images/ | web | web/static/product.html:9 | web/static/images | /images/{sku}.png |  |  |  |  |  |
| catalogue | GET | /product/:sku | cart | cart/server.js:362 | catalogue/server.js:82 | http://${CATALOGUE_HOST}:8080/product/{sku} |  | catalogue:8080 | cart/server.js:30 |  |  |
| catalogue | GET | /product/:sku | ratings/html | ratings/html/src/Service/CatalogueService.php:35 | catalogue/server.js:82 | ${CATALOGUE_URL}/product/{sku} |  | catalogue:8080 | ratings/html/src/Service/CatalogueService.php:27 |  |  |
| user | GET | /check/:id | payment | payment/payment.py:64 | user/server.js:85 | http://${USER_HOST}:8080/check/{id} |  | user:8080 | payment/payment.py:25 |  |  |
| user | POST | /order/:id | payment | payment/payment.py:106 | user/server.js:183 | http://${USER_HOST}:8080/order/{id} |  | user:8080 | payment/payment.py:25 |  |  |
| cart | DELETE | /cart/:id | payment | payment/payment.py:116 | cart/server.js:101 | http://${CART_HOST}:8080/cart/{id} |  | cart:8080 | payment/payment.py:24 |  |  |
| cart | POST | /shipping/:id | com.instana:shipping | shipping/src/main/java/com/instana/robotshop/shipping/CartHelper.java:44 | cart/server.js:269 | http://${CART_ENDPOINT}/shipping/{id} |  | cart:8080 | shipping/src/main/java/com/instana/robotshop/shipping/Controller.java:24 |  |  |
| user | POST | /login | load-gen | load-gen/robot-shop.py:41 | user/server.js:118 | ${HOST}/api/user/login | web/default.conf.template:65 | user:8080 |  |  |  |
| web | GET | / | load-gen | load-gen/robot-shop.py:49 | web/static/index.html | ${HOST}/ |  | web:8080 |  |  |  |
| user | GET | /uniqueid | load-gen | load-gen/robot-shop.py:50 | user/server.js:70 | ${HOST}/api/user/uniqueid | web/default.conf.template:65 | user:8080 |  |  |  |
| catalogue | GET | /categories | load-gen | load-gen/robot-shop.py:54 | catalogue/server.js:125 | ${HOST}/api/catalogue/categories | web/default.conf.template:61 | catalogue:8080 |  |  |  |
| catalogue | GET | /products | load-gen | load-gen/robot-shop.py:56 | catalogue/server.js:67 | ${HOST}/api/catalogue/products | web/default.conf.template:61 | catalogue:8080 |  |  |  |
| ratings/html | PUT | /api/rate/{sku}/{score} | load-gen | load-gen/robot-shop.py:66 | ratings/html/src/Controller/RatingsApiController.php::RatingsApiController.put | ${HOST}/api/ratings/api/rate/{sku}/{score} | web/default.conf.template:81 | ratings:80 |  |  |  |
| catalogue | GET | /product/:sku | load-gen | load-gen/robot-shop.py:68 | catalogue/server.js:82 | ${HOST}/api/catalogue/product/{sku} | web/default.conf.template:61 | catalogue:8080 |  |  |  |
| ratings/html | GET | /api/fetch/{sku} | load-gen | load-gen/robot-shop.py:69 | ratings/html/src/Controller/RatingsApiController.php::RatingsApiController.get | ${HOST}/api/ratings/api/fetch/{sku} | web/default.conf.template:81 | ratings:80 |  |  |  |
| cart | GET | /add/:id/:sku/:qty | load-gen | load-gen/robot-shop.py:70 | cart/server.js:139 | ${HOST}/api/cart/add/{uniqueid}/{sku}/1 | web/default.conf.template:69 | cart:8080 |  |  |  |
| cart | GET | /cart/:id | load-gen | load-gen/robot-shop.py:72 | cart/server.js:84 | ${HOST}/api/cart/cart/{uniqueid} | web/default.conf.template:69 | cart:8080 |  |  |  |
| cart | GET | /update/:id/:sku/:qty | load-gen | load-gen/robot-shop.py:74 | cart/server.js:213 | ${HOST}/api/cart/update/{uniqueid}/{sku}/2 | web/default.conf.template:69 | cart:8080 |  |  |  |
| com.instana:shipping | GET | /codes | load-gen | load-gen/robot-shop.py:77 | shipping/src/main/java/com/instana/robotshop/shipping/Controller.java::Controller.codes | ${HOST}/api/shipping/codes | web/default.conf.template:73 | shipping:8080 |  |  |  |
| com.instana:shipping | GET | /cities/{code} | load-gen | load-gen/robot-shop.py:78 | shipping/src/main/java/com/instana/robotshop/shipping/Controller.java::Controller.cities | ${HOST}/api/shipping/cities/{code} | web/default.conf.template:73 | shipping:8080 |  |  |  |
| com.instana:shipping | GET | /calc/{id} | load-gen | load-gen/robot-shop.py:80 | shipping/src/main/java/com/instana/robotshop/shipping/Controller.java::Controller.caclc | ${HOST}/api/shipping/calc/{city uuid} | web/default.conf.template:73 | shipping:8080 |  |  |  |
| com.instana:shipping | POST | /confirm/{id} | load-gen | load-gen/robot-shop.py:84 | shipping/src/main/java/com/instana/robotshop/shipping/Controller.java::Controller.confirm | ${HOST}/api/shipping/confirm/{uniqueid} | web/default.conf.template:73 | shipping:8080 |  |  |  |
| payment | POST | /pay/<id> | load-gen | load-gen/robot-shop.py:87 | payment/payment.py::pay | ${HOST}/api/payment/pay/{uniqueid} | web/default.conf.template:77 | payment:8080 |  |  |  |
| payment | POST | /pay/<id> | load-gen | load-gen/robot-shop.py:96 | payment/payment.py::pay | ${HOST}/api/payment/pay/partner-57 | web/default.conf.template:77 | payment:8080 |  | ERROR is 1 |  |
| catalogue | GET | /health | container healthcheck | docker-compose.yaml:35 | catalogue/server.js:58 | http://localhost:8080/health |  |  |  |  |  |
| user | GET | /health | container healthcheck | docker-compose.yaml:51 | user/server.js:61 | http://localhost:8080/health |  |  |  |  |  |
| cart | GET | /health | container healthcheck | docker-compose.yaml:66 | cart/server.js:68 | http://localhost:8080/health |  |  |  |  |  |
| com.instana:shipping | GET | /health | container healthcheck | docker-compose.yaml:91 | shipping/src/main/java/com/instana/robotshop/shipping/Controller.java::Controller.health | http://localhost:8080/health |  |  |  |  |  |
| ratings/html | GET | /_health | container healthcheck | docker-compose.yaml:108 | ratings/html/src/Controller/HealthController.php::HealthController.__invoke | http://localhost/_health |  |  |  |  |  |
| payment | GET | /health | container healthcheck | docker-compose.yaml:123 | payment/payment.py::health | http://localhost:8080/health |  |  |  |  |  |
| web | GET | / | container healthcheck | docker-compose.yaml:159 | web/static/index.html | http://localhost:8080/ |  |  |  |  |  |
| com.instana:shipping | GET | /health | Kubernetes readinessProbe | K8s/helm/templates/shipping-deployment.yaml:36 | shipping/src/main/java/com/instana/robotshop/shipping/Controller.java::Controller.health | http://localhost:8080/health |  |  |  |  |  |
| ratings/html | GET | /_health | Kubernetes readinessProbe | K8s/helm/templates/ratings-deployment.yaml:35 | ratings/html/src/Controller/HealthController.php::HealthController.__invoke | http://localhost/_health |  |  |  |  |  |
| cart | GET | /metrics | documentation | README.md:125 | cart/server.js:77 | http://<host>:8080/api/cart/metrics | web/default.conf.template:69 |  |  |  | yes |
| payment | GET | /metrics | documentation | README.md:126 | payment/payment.py::metrics | http://<host>:8080/api/payment/metrics | web/default.conf.template:77 |  |  |  | yes |

## 11. Calls to external services

| method | path | to | what | caller |
| --- | --- | --- | --- | --- |
|  |  | redis | connection to REDIS_HOST, redis by default, default port | cart/server.js:390 |
|  |  | redis | GET of the cart by the user's id; the same at lines 118, 165, 227 and 276 | cart/server.js:85 |
|  |  | redis | SETEX of the cart JSON with 3600 seconds | cart/server.js:379 |
|  |  | redis | DEL of the cart | cart/server.js:102 |
|  |  | redis | connection to REDIS_HOST, redis by default | user/server.js:258 |
|  |  | redis | INCR anonymous-counter | user/server.js:72 |
|  |  | mongodb | connection to MONGO_URL, retried every two seconds until it succeeds | catalogue/server.js:158 |
|  |  | mongodb | connection to MONGO_URL, retried every two seconds until it succeeds | user/server.js:273 |
|  |  | mysql | JDBC data source for the database cities at DB_HOST | shipping/src/main/java/com/instana/robotshop/shipping/JpaConfig.java:23 |
|  |  | mysql | PDO connection to the database ratings at PDO_URL | ratings/html/src/Database.php:47 |
| GET | / | paypal | GET of PAYMENT_GATEWAY with no data; any status but 200 fails the payment | payment/payment.py:84 |
|  |  | rabbitmq | blocking connection to AMQP_HOST, virtual host / | payment/rabbitmq.py:23 |
|  |  | rabbitmq | declares the durable direct exchange robot-shop | payment/rabbitmq.py:25 |
|  |  | rabbitmq | publishes the order with the routing key orders | payment/rabbitmq.py:29 |
|  |  | rabbitmq | dial of AMQP_HOST on port 5672, retried every second | dispatch/main.go:41 |
|  |  | rabbitmq | declares the exchange robot-shop | dispatch/main.go:72 |
|  |  | rabbitmq | declares the durable queue orders | dispatch/main.go:76 |
|  |  | rabbitmq | binds the queue orders to the exchange with the key orders | dispatch/main.go:80 |
|  |  | rabbitmq | consumes the queue orders with automatic acknowledgement | dispatch/main.go:219 |
|  |  | instana | Node.js collector with tracing on, to the agent at INSTANA_AGENT_HOST | cart/server.js:4 |
|  |  | instana | Node.js collector with tracing on | catalogue/server.js:4 |
|  |  | instana | Node.js collector with tracing on | user/server.js:4 |
|  |  | instana | Python sensor, active on import | payment/payment.py:3 |
|  |  | instana | Go sensor as the global OpenTracing tracer, with auto profile | dispatch/main.go:171 |
|  |  | instana | datacenter annotation through the Java SDK; the spans come from the agent's own instrumentation | shipping/src/main/java/com/instana/robotshop/shipping/ShippingServiceApplication.java:71 |
|  |  | instana | datacenter annotation on the entry span through the PHP SDK | ratings/html/src/EventListener/InstanaDataCenterListener.php:32 |
|  |  | instana | nginx OpenTracing module with the Instana sensor, removed at start when the module is not in the image | web/default.conf.template:2 |
|  |  | instana | at image build: download of the nginx tracing module from artifact-public.instana.io with the build argument KEY | web/Dockerfile:11 |
|  |  | instana | docker run of the instana/agent image on every machine of the swarm | Swarm/instana-agent.sh:12 |
|  |  | Instana EUM | at start: curl of INSTANA_EUM_REPORTING_URL to see whether it redirects | web/entrypoint.sh:18 |
|  |  | Instana EUM | the browser loads eum.min.js from the reporting URL | web/static/eum-tmpl.html:11 |
|  |  | Instana EUM | page change | web/static/js/controller.js:62 |
|  |  | Instana EUM | anonymous user id and two metadata values | web/static/js/controller.js:138 |
|  |  | Instana EUM | id, name and email of the user after a login | web/static/js/controller.js:155 |
| GET | /ajax/libs/angularjs/1.6.7/angular.js | Google Hosted Libraries | AngularJS, loaded by the browser | web/static/index.html:66 |
| GET | /ajax/libs/angularjs/1.6.7/angular-route.js | Google Hosted Libraries | angular-route, loaded by the browser | web/static/index.html:67 |
| GET | /css?family=Orbitron | Google Fonts | the Orbitron font | web/static/index.html:8 |
|  |  | humio | Elasticsearch output of Fluentd to cloud.humio.com:9200 over HTTPS | fluentd/Docker-Compose/fluent.conf:16 |
|  |  | humio | the same output in the DaemonSet's ConfigMap | fluentd/Kubernetes/fluentd.yaml:82 |
|  |  | docker-hub | docker push of rs-load with the tag, and at line 15 without it, to the registry of REPO | load-gen/build.sh:14 |
|  |  | docker-hub | docker push of robotshop/fluentd:elastic | fluentd/build.sh:10 |
|  |  | docker-hub | docker pull of every base image named by a Dockerfile | pullbaseimages.sh:9 |
|  |  | kubernetes | kubectl autoscale of the eight stateless deployments | K8s/autoscale.sh:8 |
|  |  | docker-swarm | docker swarm init on the master, then the join on each worker | Swarm/create-swarm.sh:49 |
|  |  | docker-swarm | docker stack deploy of docker-compose.yaml | Swarm/deploy.sh:15 |
|  |  | aws.ec2 | docker-machine create with the amazonec2 driver, t2.medium | Swarm/create-swarm.sh:27 |
|  |  | DC/OS (Marathon) | dcos marathon app add for every manifest | DCOS/deploy.sh:4 |
|  |  | DC/OS (Marathon) | dcos marathon app remove for every application | DCOS/destroy.sh:3 |
|  |  | red-hat-openshift | oc adm new-project robot-shop and the security context constraints | OpenShift/setup.sh:6 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads | through |
| --- | --- | --- | --- | --- | --- | --- |
| mongodb/catalogue.products | MongoDB collection of the database catalogue; text index on name and description, unique index on sku | mongo/catalogue.js:5, catalogue/server.js:163 | entità | mongo/catalogue.js | catalogue/server.js:69, catalogue/server.js:87, catalogue/server.js:108, catalogue/server.js:127, catalogue/server.js:142 | `{"reads": ["cart/server.js::getProduct", "ratings/html/src/Service/CatalogueService.php::CatalogueService.checkSKU"]}` |
| mongodb/users.users | MongoDB collection of the database users; unique index on name; the password is stored and compared as written | mongo/users.js:5, user/server.js:278 | entità | mongo/users.js, user/server.js:161 | user/server.js:87, user/server.js:106, user/server.js:124, user/server.js:155, user/server.js:187 | `{"reads": ["payment/payment.py::pay"]}` |
| mongodb/users.orders | MongoDB collection of the database users, one document per user name with the list history; created by the first insert, no script declares it | user/server.js:279 | entità | user/server.js:199, user/server.js:210 | user/server.js:193, user/server.js:239 | `{"writes": ["payment/payment.py::pay"]}` |
| mysql/cities.cities | MySQL table of the database cities, loaded from the compressed dump | shipping/src/main/java/com/instana/robotshop/shipping/City.java:14, mysql/convert.sh:16, mysql/scripts/10-dump.sql.gz | entità | mysql/scripts/10-dump.sql.gz | shipping/src/main/java/com/instana/robotshop/shipping/CityRepository.java::CityRepository.findByCode, shipping/src/main/java/com/instana/robotshop/shipping/CityRepository.java::CityRepository.match, shipping/src/main/java/com/instana/robotshop/shipping/CityRepository.java::CityRepository.findById, shipping/src/main/java/com/instana/robotshop/shipping/Controller.java::Controller.count |  |
| mysql/cities.codes | MySQL table of the database cities: country codes and names | shipping/src/main/java/com/instana/robotshop/shipping/Code.java:13 | entità |  | shipping/src/main/java/com/instana/robotshop/shipping/Controller.java::Controller.codes |  |
| mysql/ratings.ratings | MySQL table of the database ratings: sku, average and count | mysql/scripts/20-ratings.sql:6 | entità | ratings/html/src/Service/RatingsService.php::RatingsService.updateRatingForSKU, ratings/html/src/Service/RatingsService.php::RatingsService.addRatingForSKU | ratings/html/src/Service/RatingsService.php::RatingsService.ratingBySku |  |
| redis/{cart id} | Redis string: the cart as JSON under the user's anonymous id or name, expiring after 3600 seconds | cart/server.js:379 | entità | cart/server.js::saveCart, cart/server.js:102 | cart/server.js:85, cart/server.js:118, cart/server.js:165, cart/server.js:227, cart/server.js:276 | `{"writes": ["payment/payment.py::pay", "shipping/src/main/java/com/instana/robotshop/shipping/CartHelper.java::CartHelper.addToCart"]}` |
| redis/anonymous-counter | Redis counter of the anonymous visitors | user/server.js:72 | entità | user/server.js:72 |  |  |
| rabbitmq/orders | durable queue orders, bound to the durable direct exchange robot-shop with the key orders; the message is the order as JSON | dispatch/main.go:76, payment/rabbitmq.py:10 | coda | payment/rabbitmq.py::Publisher._publish | dispatch/main.go:219 | `{"writes": ["payment/payment.py::queueOrder"]}` |
| browser memory/currentUser | AngularJS factory shared by the controllers: uniqueid, user and cart; lost when the page is reloaded | web/static/js/controller.js:7 | entità | web/static/js/controller.js:135, web/static/js/controller.js:208, web/static/js/controller.js:292, web/static/js/controller.js:310, web/static/js/controller.js:360, web/static/js/controller.js:451, web/static/js/controller.js:486, web/static/js/controller.js:487, web/static/js/controller.js:534, web/static/js/controller.js:535 | web/static/js/controller.js:131, web/static/js/controller.js:149, web/static/js/controller.js:162, web/static/js/controller.js:201, web/static/js/controller.js:277, web/static/js/controller.js:353, web/static/js/controller.js:434, web/static/js/controller.js:435, web/static/js/controller.js:556 |  |
| nginx html/eum.html | file /usr/share/nginx/html/eum.html, written at start from eum-tmpl.html or empty.html and included by index.html on the server | web/entrypoint.sh:25 | filesystem | web/entrypoint.sh:25, web/entrypoint.sh:30, web/entrypoint.sh:35 | web/static/index.html:4 |  |
| nginx conf/default.conf | file /etc/nginx/conf.d/default.conf, written at start from the template with the six host variables | web/Dockerfile:42 | filesystem | web/entrypoint.sh:42, web/entrypoint.sh:66 |  |  |
| mysql volume/data | volume /data, the MySQL datadir after config.sh | mysql/Dockerfile:3, mysql/config.sh:12 | filesystem |  |  |  |
| mysql tmp/finished | file /tmp/finished, the sign that the import ended; only a commented line of the Dockerfile waits for it | mysql/scripts/99-finished.sh:4 | filesystem | mysql/scripts/99-finished.sh:4 |  |  |
| shipping memory/bytesGlobal | static list of 25 MB arrays in the JVM, to fill and free memory on request | shipping/src/main/java/com/instana/robotshop/shipping/Controller.java:26 | entità | shipping/src/main/java/com/instana/robotshop/shipping/Controller.java::Controller.memory, shipping/src/main/java/com/instana/robotshop/shipping/Controller.java::Controller.free |  |  |

## 13. Configuration

| kind | declared_in | key | default | reads | note |
| --- | --- | --- | --- | --- | --- |
|  | web/Dockerfile:28, DCOS/manifest/web.json:30, DCOS/manifest/cart.json:28 | CATALOGUE_HOST | catalogue | cart/server.js:30, web/entrypoint.sh:42, web/default.conf.template:61 |  |
|  | web/Dockerfile:29, DCOS/manifest/web.json:28 | USER_HOST | user | payment/payment.py:25, web/entrypoint.sh:42, web/default.conf.template:65 |  |
|  | web/Dockerfile:30, DCOS/manifest/web.json:29 | CART_HOST | cart | payment/payment.py:24, web/entrypoint.sh:42, web/default.conf.template:69 |  |
|  | web/Dockerfile:31, DCOS/manifest/web.json:31 | SHIPPING_HOST | shipping | web/entrypoint.sh:42, web/default.conf.template:73 |  |
|  | web/Dockerfile:32, DCOS/manifest/web.json:27 | PAYMENT_HOST | payment | web/entrypoint.sh:42, web/default.conf.template:77 |  |
|  | web/Dockerfile:33 | RATINGS_HOST | ratings | web/entrypoint.sh:42, web/default.conf.template:81 |  |
|  | DCOS/manifest/cart.json:27, DCOS/manifest/user.json:27 | REDIS_HOST | redis | cart/server.js:29, user/server.js:259 |  |
|  | DCOS/manifest/catalogue.json:27, DCOS/manifest/user.json:28 | MONGO_URL | mongodb://mongodb:27017/catalogue in catalogue, mongodb://mongodb:27017/users in user | catalogue/server.js:157, user/server.js:272 |  |
|  | DCOS/manifest/payment.json:27, DCOS/manifest/dispatch.json:19 | AMQP_HOST | rabbitmq | payment/rabbitmq.py:6, dispatch/main.go:179 |  |
|  | shipping/Dockerfile:24, DCOS/manifest/shipping.json:28 | CART_ENDPOINT | cart in code, cart:8080 in the image | shipping/src/main/java/com/instana/robotshop/shipping/Controller.java:24 |  |
|  | shipping/Dockerfile:25, DCOS/manifest/shipping.json:27 | DB_HOST | mysql | shipping/src/main/java/com/instana/robotshop/shipping/JpaConfig.java:16 |  |
|  |  | CATALOGUE_URL | http://catalogue:8080 | ratings/html/src/Kernel.php:76 |  |
|  |  | PDO_URL | mysql:host=mysql;dbname=ratings;charset=utf8mb4 | ratings/html/src/Kernel.php:77 |  |
|  | docker-compose.yaml:102 | APP_ENV | dev | ratings/html/index.php:10 |  |
|  | K8s/helm/templates/payment-deployment.yaml:34, docker-compose.yaml:129 | PAYMENT_GATEWAY | https://paypal.com/ | payment/payment.py:26 | the Compose line is commented out; the Helm variable is set only when payment.gateway has a value |
|  |  | PAYMENT_DELAY_MS | 0 | payment/payment.py:131 |  |
|  |  | SHOP_PAYMENT_PORT | 8080 | payment/payment.py:155 | read only when payment.py runs as a script; uwsgi listens where payment.ini says |
|  |  | DISPATCH_ERROR_PERCENT | 0 | dispatch/main.go:187 |  |
|  |  | GO_SLOW | 0 | catalogue/server.js:85 |  |
|  |  | CART_SERVER_PORT | 8080 | cart/server.js:403 |  |
|  |  | CATALOGUE_SERVER_PORT | 8080 | catalogue/server.js:184 |  |
|  |  | USER_SERVER_PORT | 8080 | user/server.js:299 |  |
|  | load-gen/Dockerfile:4, docker-compose-load.yaml:8, K8s/load-deployment.yaml:20, load-gen/load-gen.sh:13 | HOST | http://localhost:8080/ | load-gen/entrypoint.sh:5, load-gen/entrypoint.sh:43 |  |
|  | load-gen/Dockerfile:6, K8s/load-deployment.yaml:22, load-gen/load-gen.sh:7 | NUM_CLIENTS | 1 | load-gen/entrypoint.sh:11 |  |
|  | load-gen/Dockerfile:8, load-gen/load-gen.sh:10 | RUN_TIME | 0 | load-gen/entrypoint.sh:24 |  |
|  | load-gen/Dockerfile:5, K8s/load-deployment.yaml:24, load-gen/load-gen.sh:20 | SILENT | 0 | load-gen/entrypoint.sh:39 |  |
|  | load-gen/Dockerfile:7, K8s/load-deployment.yaml:26, load-gen/load-gen.sh:16 | ERROR | 0 | load-gen/robot-shop.py:93 |  |
|  | K8s/helm/templates/web-deployment.yaml:26, docker-compose.yaml:165 | INSTANA_EUM_KEY |  | web/entrypoint.sh:15 | a key of the Instana account: the name only; the Compose line is commented out |
|  | K8s/helm/templates/web-deployment.yaml:28, docker-compose.yaml:166 | INSTANA_EUM_REPORTING_URL |  | web/entrypoint.sh:15 |  |
|  |  | INSTANA_AGENT_KEY |  | docker-compose.yaml:147 | a key of the Instana account: the name only; passed as the build argument KEY of the web image (web/Dockerfile:2) |
|  | K8s/helm/templates/cart-deployment.yaml:26, K8s/helm/templates/catalogue-deployment.yaml:25, K8s/helm/templates/dispatch-deployment.yaml:26, K8s/helm/templates/payment-deployment.yaml:29, K8s/helm/templates/user-deployment.yaml:26, K8s/Istio/payment-deployment-fix.yaml:25 | INSTANA_AGENT_HOST |  | web/entrypoint.sh:55 | read by the Instana sensors themselves, with no line of the project; the Helm templates of ratings, shipping and web do not set it |
|  |  | INSTANA_AGENT_PORT |  | web/entrypoint.sh:56 |  |
|  | web/Dockerfile:34, payment/Dockerfile:6 | INSTANA_SERVICE_NAME |  | web/entrypoint.sh:54 |  |
|  |  | INSTANA_MAX_BUFFERED_SPANS |  | web/entrypoint.sh:57 |  |
|  |  | INSTANA_DEV |  | web/entrypoint.sh:58 |  |
|  | cart/Dockerfile:3, catalogue/Dockerfile:3, user/Dockerfile:3 | INSTANA_AUTO_PROFILE |  |  |  |
|  |  | REPO |  | docker-compose.yaml:6, docker-compose-load.yaml:4, load-gen/build.sh:4, load-gen/load-gen.sh:40, Swarm/deploy.sh:7 | set in the file .env of the root, which is not a template: its name was read there, its value was not |
|  |  | TAG |  | docker-compose.yaml:6, docker-compose-load.yaml:4, load-gen/build.sh:4, load-gen/load-gen.sh:40, Swarm/deploy.sh:7 | set in the file .env of the root, which is not a template: its name was read there, its value was not |
|  | mysql/Dockerfile:6 | MYSQL_DATABASE |  |  | read by the entrypoint of the base image, with MYSQL_ALLOW_EMPTY_PASSWORD, MYSQL_USER and MYSQL_PASSWORD beside it |
| Helm value | K8s/helm/values.yaml:4 | image.repo | robotshop | K8s/helm/templates/web-deployment.yaml:22 |  |
| Helm value | K8s/helm/values.yaml:5 | image.version | latest | K8s/helm/templates/web-deployment.yaml:22 |  |
| Helm value | K8s/helm/values.yaml:11 | eum.key |  | K8s/helm/templates/web-deployment.yaml:24 |  |
| Helm value | K8s/helm/values.yaml:12 | eum.url | https://eum-eu-west-1.instana.io | K8s/helm/templates/web-deployment.yaml:29 |  |
| Helm value | K8s/helm/values.yaml:49 | payment.gateway |  | K8s/helm/templates/payment-deployment.yaml:33 |  |
| Helm value | K8s/helm/values.yaml:17 | psp.enabled | false | K8s/helm/templates/podsecuritypolicy.yaml:1, K8s/helm/templates/serviceaccount.yaml:1, K8s/helm/templates/clusterrole.yaml:1, K8s/helm/templates/clusterrolebinding.yaml:1 |  |
| Helm value | K8s/helm/values.yaml:20 | nodeport | false | K8s/helm/templates/web-service.yaml:14 |  |
| Helm value | K8s/helm/values.yaml:23 | openshift | false | K8s/helm/templates/redis-statefulset.yaml:55 |  |
| Helm value | K8s/helm/values.yaml:25 | ocCreateRoute | false | K8s/helm/templates/web-service.yaml:20 |  |
| Helm value | K8s/helm/values.yaml:58 | redis.storageClassName | standard | K8s/helm/templates/redis-statefulset.yaml:56 |  |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | whole_system | from_docs | configured_in | surface | port | port_in | ports | needs | note | in_daodan | before | shell | also_in | interactive |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts |  | Storefront |  | . | docker-compose, up | project | dichiarato | README.md:57 | $ docker-compose up | Starts the twelve containers of the shop; the site answers on localhost:8080. | yes | yes | docker-compose.yaml:2 | web | 8080 | docker-compose.yaml:155 | `[{"service": "web", "port": 8080, "port_in": "docker-compose.yaml:155"}]` | `{"env": [{"name": "REPO", "at": "docker-compose.yaml:6"}, {"name": "TAG", "at": "docker-compose.yaml:6"}], "files": [{"name": ".env", "at": "README.md:25"}], "commands": [{"name": "docker-compose build", "at": "README.md:36"}, {"name": "docker-compose pull", "at": "README.md:51"}], "tools": [{"name": "docker-compose", "at": "README.md:25"}]}` | Only the web service publishes a port. The images are built first, or pulled from the registry of REPO: one of the two, not both. Without an Instana agent the sensors only log that they cannot reach it. | not measured |  |  |  |  |
| starts |  | Storefront |  | . | docker-compose, -f, docker-compose.yaml, -f, docker-compose-load.yaml, up | project | dichiarato | README.md:63 | $ docker-compose -f docker-compose.yaml -f docker-compose-load.yaml up | Starts the shop together with the load generator, which calls it on http://web:8080. | yes | yes | docker-compose-load.yaml:3 | web | 8080 | docker-compose.yaml:155 | `[{"service": "web", "port": 8080, "port_in": "docker-compose.yaml:155"}]` | `{"env": [{"name": "REPO", "at": "docker-compose-load.yaml:4"}, {"name": "TAG", "at": "docker-compose-load.yaml:4"}], "files": [{"name": ".env", "at": "README.md:25"}], "tools": [{"name": "docker-compose", "at": "README.md:25"}]}` |  | not measured |  |  |  |  |
| builds |  |  |  | . | docker-compose, build | ci | dichiarato | .github/workflows/push.yml:19 | run: docker-compose build | Builds the ten images of the shop: it is the only step of the workflow. | yes |  |  |  |  |  |  | `{"env": [{"name": "REPO", "at": "docker-compose.yaml:6"}, {"name": "TAG", "at": "docker-compose.yaml:6"}, {"name": "INSTANA_AGENT_KEY", "at": "docker-compose.yaml:147"}], "tools": [{"name": "docker-compose", "at": ".github/workflows/push.yml:15"}]}` | The job is named test and runs no test. Its only earlier step is actions/checkout@v2; docker-compose comes with the ubuntu-latest runner. The workflow sets no variable: REPO and TAG come from the committed .env, and INSTANA_AGENT_KEY is empty, so the web image is built without the nginx tracing module. | not measured |  |  |  |  |
| builds |  |  |  | . | docker-compose, build | project | dichiarato | README.md:36 | $ docker-compose build | Builds the ten images of the shop from the Dockerfiles of the services' folders. | yes | yes | docker-compose.yaml:4 |  |  |  |  | `{"env": [{"name": "REPO", "at": "docker-compose.yaml:6"}, {"name": "TAG", "at": "docker-compose.yaml:6"}, {"name": "INSTANA_AGENT_KEY", "at": "README.md:30"}], "files": [{"name": ".env", "at": "README.md:25"}], "tools": [{"name": "docker-compose", "at": "README.md:25"}]}` | docker-compose-load.yaml is not in this command: the load image is built by load-gen/build.sh. | not measured |  |  |  |  |
| prepares |  |  |  | . | docker-compose, pull | project | dichiarato | README.md:51 | $ docker-compose pull | Pulls the published images, for who does not build them from the source. | yes | yes | docker-compose.yaml:6 |  |  |  |  | `{"env": [{"name": "REPO", "at": "docker-compose.yaml:6"}, {"name": "TAG", "at": "docker-compose.yaml:6"}], "files": [{"name": ".env", "at": "README.md:25"}], "tools": [{"name": "docker-compose", "at": "README.md:25"}]}` | An alternative to the build, not a step after it. | not measured |  |  |  |  |
| starts | cart |  |  | cart | node, server.js | project | dichiarato | cart/Dockerfile:15 | CMD ["node", "server.js"] | Starts the cart API on port 8080. |  |  |  |  | 8080 | cart/server.js:403 |  | `{"services": [{"name": "redis", "at": "cart/server.js:390"}, {"name": "catalogue", "at": "cart/server.js:362"}], "env": [{"name": "REDIS_HOST", "at": "cart/server.js:29"}, {"name": "CATALOGUE_HOST", "at": "cart/server.js:30"}, {"name": "CART_SERVER_PORT", "at": "cart/server.js:403"}], "tools": [{"name": "node 14", "at": "cart/Dockerfile:1"}]}` | It starts without Redis and logs the error; every cart route needs it. The three variables have defaults: redis, catalogue and 8080. | not measured | `[{"root": "cart", "argv": ["npm", "install"], "declared_in": "cart/Dockerfile:11"}]` |  |  |  |
| prepares | cart |  |  | cart | npm, install | project | dichiarato | cart/Dockerfile:11 | RUN npm install | Installs the dependencies of the cart service. |  |  | cart/package.json:11 |  |  |  |  |  | A RUN step of the image; there is no lockfile, so the versions are those of the day. | not measured |  |  |  |  |
| starts | catalogue |  |  | catalogue | node, server.js | project | dichiarato | catalogue/Dockerfile:15 | CMD ["node", "server.js"] | Starts the catalogue API on port 8080. |  |  |  |  | 8080 | catalogue/server.js:184 |  | `{"services": [{"name": "mongodb", "at": "catalogue/server.js:157"}], "env": [{"name": "MONGO_URL", "at": "catalogue/server.js:157"}, {"name": "CATALOGUE_SERVER_PORT", "at": "catalogue/server.js:184"}, {"name": "GO_SLOW", "at": "catalogue/server.js:85"}], "tools": [{"name": "node 14", "at": "catalogue/Dockerfile:1"}]}` | It starts without MongoDB and retries the connection every two seconds; until then every route but /health answers 500. | not measured | `[{"root": "catalogue", "argv": ["npm", "install"], "declared_in": "catalogue/Dockerfile:11"}]` |  |  |  |
| prepares | catalogue |  |  | catalogue | npm, install | project | dichiarato | catalogue/Dockerfile:11 | RUN npm install | Installs the dependencies of the catalogue service. |  |  | catalogue/package.json:11 |  |  |  |  |  | A RUN step of the image; there is no lockfile. | not measured |  |  |  |  |
| starts | user |  |  | user | node, server.js | project | dichiarato | user/Dockerfile:15 | CMD ["node", "server.js"] | Starts the user API on port 8080. |  |  |  |  | 8080 | user/server.js:299 |  | `{"services": [{"name": "mongodb", "at": "user/server.js:272"}, {"name": "redis", "at": "user/server.js:258"}], "env": [{"name": "MONGO_URL", "at": "user/server.js:272"}, {"name": "REDIS_HOST", "at": "user/server.js:259"}, {"name": "USER_SERVER_PORT", "at": "user/server.js:299"}], "tools": [{"name": "node 14", "at": "user/Dockerfile:1"}]}` | It starts without MongoDB and retries the connection every two seconds. | not measured | `[{"root": "user", "argv": ["npm", "install"], "declared_in": "user/Dockerfile:11"}]` |  |  |  |
| prepares | user |  |  | user | npm, install | project | dichiarato | user/Dockerfile:11 | RUN npm install | Installs the dependencies of the user service. |  |  | user/package.json:11 |  |  |  |  |  | A RUN step of the image; there is no lockfile. | not measured |  |  |  |  |
| starts | com.instana:shipping |  |  | shipping | java, -Xmn256m, -Xmx768m, -jar, shipping.jar | project | dichiarato | shipping/Dockerfile:29 | CMD [ "java", "-Xmn256m", "-Xmx768m", "-jar", "shipping.jar" ] | Starts the shipping API from the executable jar. |  |  |  |  | 8080 | web/default.conf.template:73 |  | `{"services": [{"name": "mysql", "at": "shipping/src/main/java/com/instana/robotshop/shipping/JpaConfig.java:16"}, {"name": "cart", "at": "shipping/src/main/java/com/instana/robotshop/shipping/Controller.java:24"}], "env": [{"name": "DB_HOST", "at": "shipping/Dockerfile:25"}, {"name": "CART_ENDPOINT", "at": "shipping/Dockerfile:24"}], "files": [{"name": "target/shipping-1.0.jar", "at": "shipping/Dockerfile:27"}], "tools": [{"name": "java 8", "at": "shipping/Dockerfile:18"}, {"name": "maven", "at": "shipping/Dockerfile:6"}]}` | shipping.jar is target/shipping-1.0.jar, copied under that name into the run stage of the image: outside the image the last word is the path of the built jar. No setting of the service writes the port: 8080 is Spring Boot's default, named by the proxy, by EXPOSE (shipping/Dockerfile:20) and by the Compose healthcheck. The data source retries the connection to MySQL up to ten times. | not measured | `[{"root": "shipping", "argv": ["mvn", "dependency:resolve"], "declared_in": "shipping/Dockerfile:11"}, {"root": "shipping", "argv": ["mvn", "package"], "declared_in": "shipping/Dockerfile:13"}]` |  |  |  |
| builds | com.instana:shipping |  |  | shipping | mvn, package | project | dichiarato | shipping/Dockerfile:13 | RUN mvn package | Compiles the shipping service and makes its executable jar target/shipping-1.0.jar. |  |  |  |  |  |  |  | `{"tools": [{"name": "maven", "at": "shipping/Dockerfile:6"}, {"name": "java 8", "at": "shipping/pom.xml:18"}]}` | A RUN step of the build stage of the image (debian:10 with the distribution's maven). The package phase would also run the tests, and there are none. | not measured | `[{"root": "shipping", "argv": ["mvn", "dependency:resolve"], "declared_in": "shipping/Dockerfile:11"}]` |  |  |  |
| prepares | com.instana:shipping |  |  | shipping | mvn, dependency:resolve | project | dichiarato | shipping/Dockerfile:11 | RUN mvn dependency:resolve | Downloads the pom's dependencies before the source is copied. |  |  | shipping/pom.xml:21 |  |  |  |  |  | A RUN step of the build stage of the image, there to cache the dependencies in a layer. | not measured |  |  |  |  |
| prepares | ratings/html |  |  | ratings/html | composer, install | project | dichiarato | ratings/Dockerfile:22 | RUN composer install | Installs the PHP dependencies of the ratings service in the folder vendor. |  |  | ratings/html/composer.json:2 |  |  |  |  | `{"tools": [{"name": "composer", "at": "ratings/Dockerfile:21"}, {"name": "php 7.4 with pdo_mysql, opcache and zip", "at": "ratings/Dockerfile:7"}]}` | A RUN step of the image, in /var/www/html where html/ is copied; there is no composer.lock. | not measured |  |  |  |  |
| starts | payment |  |  | payment | uwsgi, --ini, payment.ini | project | dichiarato | payment/Dockerfile:18 | CMD ["uwsgi", "--ini", "payment.ini"] | Starts the payment API with uWSGI on port 8080. |  |  | payment/payment.ini:2 |  | 8080 | payment/payment.ini:10 |  | `{"services": [{"name": "rabbitmq", "at": "payment/rabbitmq.py:6"}, {"name": "user", "at": "payment/payment.py:64"}, {"name": "cart", "at": "payment/payment.py:116"}, {"name": "the address of PAYMENT_GATEWAY on the public network", "at": "payment/payment.py:84"}], "env": [{"name": "AMQP_HOST", "at": "payment/rabbitmq.py:6"}, {"name": "USER_HOST", "at": "payment/payment.py:25"}, {"name": "CART_HOST", "at": "payment/payment.py:24"}, {"name": "PAYMENT_GATEWAY", "at": "payment/payment.py:26"}, {"name": "PAYMENT_DELAY_MS", "at": "payment/payment.py:131"}], "tools": [{"name": "python 3.9", "at": "payment/Dockerfile:1"}]}` | payment.ini sets uid and gid 1: uWSGI must start as root to drop to them, as it does in the image. The service starts without RabbitMQ: the publisher connects at the first order. | not measured | `[{"root": "payment", "argv": ["pip", "install", "-r", "requirements.txt"], "declared_in": "payment/Dockerfile:12"}]` |  |  |  |
| prepares | payment |  |  | payment | pip, install, -r, requirements.txt | project | dichiarato | payment/Dockerfile:12 | RUN pip install -r requirements.txt | Installs the Python dependencies of the payment service. |  |  | payment/requirements.txt:1 |  |  |  |  |  | A RUN step of the image; requirements.txt has bare names, no versions. uwsgi is compiled at install. | not measured |  |  |  |  |
| starts | load-gen |  |  | load-gen | ./entrypoint.sh | project | dichiarato | load-gen/Dockerfile:20 | CMD ["./entrypoint.sh"] | Starts the load generator: it checks the variables and runs locust. |  |  |  |  |  |  |  | `{"services": [{"name": "web", "at": "docker-compose-load.yaml:12"}], "env": [{"name": "HOST", "at": "load-gen/entrypoint.sh:5"}, {"name": "NUM_CLIENTS", "at": "load-gen/entrypoint.sh:11"}, {"name": "RUN_TIME", "at": "load-gen/entrypoint.sh:24"}, {"name": "SILENT", "at": "load-gen/entrypoint.sh:39"}, {"name": "ERROR", "at": "load-gen/robot-shop.py:93"}], "tools": [{"name": "python 3.9", "at": "load-gen/Dockerfile:1"}]}` | It exits at once when HOST is empty or NUM_CLIENTS is not a number; the image gives the five variables defaults (load-gen/Dockerfile:4). | not measured | `[{"root": "load-gen", "argv": ["pip", "install", "-r", "requirements.txt"], "declared_in": "load-gen/Dockerfile:15"}]` |  |  |  |
| starts | load-gen |  | load-gen/entrypoint.sh | load-gen | locust, -f, robot-shop.py, --host, $HOST, --headless, -r, 1, -u, $NUM_CLIENTS, $TIME | project | dichiarato | load-gen/entrypoint.sh:43 | locust -f robot-shop.py --host "$HOST" --headless -r 1 -u $NUM_CLIENTS $TIME | Runs locust headless against the gateway, with one new user per second up to NUM_CLIENTS. |  |  |  |  |  |  |  | `{"services": [{"name": "web", "at": "docker-compose-load.yaml:12"}], "env": [{"name": "HOST", "at": "load-gen/entrypoint.sh:5"}, {"name": "NUM_CLIENTS", "at": "load-gen/entrypoint.sh:11"}, {"name": "ERROR", "at": "load-gen/robot-shop.py:93"}], "tools": [{"name": "locust", "at": "load-gen/requirements.txt:1"}]}` | $TIME is -t RUN_TIME, or nothing when RUN_TIME is 0 (load-gen/entrypoint.sh:28). Line 41 is the same command with the output thrown away, for SILENT. | not measured |  | yes | load-gen/entrypoint.sh:41 |  |
| starts | load-gen |  |  | load-gen | ./load-gen.sh | project | dichiarato | load-gen/README.md:12 | $ ./load-gen.sh | Runs the load generator's image with the options given on the command line. |  | yes | load-gen/load-gen.sh:95 |  |  |  |  | `{"services": [{"name": "the shop on HOST, http://localhost:8080 by default", "at": "load-gen/load-gen.sh:13"}], "env": [{"name": "REPO", "at": "load-gen/load-gen.sh:105"}, {"name": "TAG", "at": "load-gen/load-gen.sh:105"}], "files": [{"name": "../.env", "at": "load-gen/load-gen.sh:33"}], "commands": [{"name": "./build.sh", "at": "load-gen/README.md:6"}], "tools": [{"name": "docker", "at": "load-gen/load-gen.sh:95"}]}` | Options: -e errors, -d in the background and silent, -n clients, -t run time, -h target host. The image comes from ./build.sh or from the registry of REPO. | not measured |  |  |  |  |
| starts | load-gen |  | load-gen/load-gen.sh | load-gen | docker, run, $DAEMON, --name, loadgen, --rm, --network=host, -e, HOST=$HOST, -e, NUM_CLIENTS=$NUM_CLIENTS, -e, RUN_TIME=$RUN_TIME, -e, SILENT=$SILENT, -e, ERROR=$ERROR, ${REPO}/rs-load:${TAG} | project | dichiarato | load-gen/load-gen.sh:95 | docker run \ | Runs the load generator's container on the host's network. |  |  |  |  |  |  |  | `{"env": [{"name": "REPO", "at": "load-gen/load-gen.sh:105"}, {"name": "TAG", "at": "load-gen/load-gen.sh:105"}], "files": [{"name": "../.env", "at": "load-gen/load-gen.sh:33"}], "tools": [{"name": "docker", "at": "load-gen/load-gen.sh:95"}]}` | The command spans lines 95 to 105 of the script. $DAEMON is -it, so the container stays attached to the terminal, or -d with the option -d. HOST, NUM_CLIENTS, RUN_TIME, SILENT and ERROR are the script's own variables, set from its options, not read from the environment. | not measured |  | yes |  | yes |
| builds | load-gen |  |  | load-gen | ./build.sh | project | dichiarato | load-gen/README.md:6 | $ ./build.sh | Builds the load generator's image. |  | yes | load-gen/build.sh:9 |  |  |  |  | `{"env": [{"name": "REPO", "at": "load-gen/build.sh:4"}, {"name": "TAG", "at": "load-gen/build.sh:4"}], "files": [{"name": "../.env", "at": "load-gen/build.sh:4"}], "tools": [{"name": "docker", "at": "load-gen/build.sh:9"}]}` | With the argument push it also pushes the image to the registry, which is a release. | not measured |  |  |  |  |
| builds | load-gen |  | load-gen/build.sh | load-gen | docker, build, -t, ${REPO}/rs-load:${TAG}, . | project | dichiarato | load-gen/build.sh:9 | docker build -t ${REPO}/rs-load:${TAG} . | Builds the image rs-load from the folder's Dockerfile. |  |  |  |  |  |  |  | `{"env": [{"name": "REPO", "at": "load-gen/build.sh:4"}, {"name": "TAG", "at": "load-gen/build.sh:4"}], "files": [{"name": "../.env", "at": "load-gen/build.sh:4"}], "tools": [{"name": "docker", "at": "load-gen/build.sh:9"}]}` | The line goes on with && docker tag of the same image without the tag. | not measured |  | yes |  |  |
| prepares | load-gen |  |  | load-gen | pip, install, -r, requirements.txt | project | dichiarato | load-gen/Dockerfile:15 | RUN pip install -r requirements.txt | Installs locust. |  |  | load-gen/requirements.txt:1 |  |  |  |  |  | A RUN step of the image; requirements.txt has the bare name, no version. | not measured |  |  |  |  |
| starts | dispatch |  |  | dispatch | dispatch | project | dichiarato | dispatch/Dockerfile:10 | CMD dispatch | Starts the consumer of the orders. |  |  |  |  |  |  |  | `{"services": [{"name": "rabbitmq", "at": "dispatch/main.go:179"}], "env": [{"name": "AMQP_HOST", "at": "dispatch/main.go:179"}, {"name": "DISPATCH_ERROR_PERCENT", "at": "dispatch/main.go:187"}], "tools": [{"name": "go 1.17", "at": "dispatch/Dockerfile:1"}]}` | It listens on no port: it only consumes the queue orders. The binary is the one go install puts in the Go bin folder; it retries the connection to RabbitMQ every second. | not measured | `[{"root": "dispatch", "argv": ["go", "mod", "init", "dispatch"], "declared_in": "dispatch/Dockerfile:7"}, {"root": "dispatch", "argv": ["go", "get"], "declared_in": "dispatch/Dockerfile:7"}, {"root": "dispatch", "argv": ["go", "install"], "declared_in": "dispatch/Dockerfile:8"}]` |  |  |  |
| builds | dispatch |  |  | dispatch | go, install | project | dichiarato | dispatch/Dockerfile:8 | RUN go install | Compiles dispatch and installs its binary. |  |  |  |  |  |  |  | `{"tools": [{"name": "go 1.17", "at": "dispatch/Dockerfile:1"}]}` | A RUN step of the image. | not measured | `[{"root": "dispatch", "argv": ["go", "mod", "init", "dispatch"], "declared_in": "dispatch/Dockerfile:7"}, {"root": "dispatch", "argv": ["go", "get"], "declared_in": "dispatch/Dockerfile:7"}]` |  |  |  |
| prepares | dispatch |  |  | dispatch | go, mod, init, dispatch, &&, go, get | project | dichiarato | dispatch/Dockerfile:7 | RUN go mod init dispatch && go get | Creates the go.mod the repository does not have and downloads the dependencies main.go imports. |  |  |  |  |  |  |  | `{"tools": [{"name": "go 1.17", "at": "dispatch/Dockerfile:1"}]}` | A RUN step of the image. It writes go.mod and go.sum in the folder: in a checkout it changes the tree, and the versions are the latest of the day. | not measured |  | yes |  |  |
| starts | web | Storefront |  | web | /root/entrypoint.sh | project | dichiarato | web/Dockerfile:40 | ENTRYPOINT ["/root/entrypoint.sh"] | Starts nginx with the shop's pages and the forwarding to the services, on port 8080. |  |  | web/default.conf.template:5 | web | 8080 | web/default.conf.template:6 |  | `{"services": [{"name": "catalogue", "at": "web/default.conf.template:61"}, {"name": "user", "at": "web/default.conf.template:65"}, {"name": "cart", "at": "web/default.conf.template:69"}, {"name": "shipping", "at": "web/default.conf.template:73"}, {"name": "payment", "at": "web/default.conf.template:77"}, {"name": "ratings", "at": "web/default.conf.template:81"}], "env": [{"name": "CATALOGUE_HOST", "at": "web/Dockerfile:28"}, {"name": "USER_HOST", "at": "web/Dockerfile:29"}, {"name": "CART_HOST", "at": "web/Dockerfile:30"}, {"name": "SHIPPING_HOST", "at": "web/Dockerfile:31"}, {"name": "PAYMENT_HOST", "at": "web/Dockerfile:32"}, {"name": "RATINGS_HOST", "at": "web/Dockerfile:33"}, {"name": "INSTANA_EUM_KEY", "at": "web/entrypoint.sh:15"}, {"name": "INSTANA_EUM_REPORTING_URL", "at": "web/entrypoint.sh:15"}], "tools": [{"name": "nginx 1.21.6", "at": "web/Dockerfile:24"}]}` | The script is web/entrypoint.sh copied to /root in the image, and it works only there: it writes /usr/share/nginx/html/eum.html and /etc/nginx/conf.d/default.conf before nginx. nginx resolves the six hosts at start and does not start when one is unknown. All eight screens are views of this one page. | not measured |  |  |  |  |
| starts | web | Storefront | web/entrypoint.sh | web | nginx-debug, -g, daemon off; | project | dichiarato | web/entrypoint.sh:69 | exec nginx-debug -g "daemon off;" | Runs nginx in the foreground with the configuration the script wrote. |  |  | web/default.conf.template:5 | web | 8080 | web/default.conf.template:6 |  |  | nginx-debug is the binary of the nginx image built with debug logging, not a debugger. It needs /etc/nginx/conf.d/default.conf, which line 42 of the script writes from the template. | not measured |  |  |  |  |
| prepares | mysql |  |  | mysql | /root/config.sh | project | dichiarato | mysql/Dockerfile:12 | RUN /root/config.sh | Moves MySQL's data folder under /data in the image's configuration. |  |  |  |  |  |  |  |  | A RUN step of the image: the script is mysql/config.sh copied to /root, and it edits /etc/mysql of the image, so it makes sense only there. | not measured |  |  |  |  |
| starts | robot-shop |  |  | K8s/helm | helm, install, --name, robot-shop, --namespace, robot-shop, . | project | dichiarato | K8s/README.md:11 | $ helm install --name robot-shop --namespace robot-shop . | Installs the shop on a Kubernetes cluster with Helm 2. |  | yes | K8s/helm/Chart.yaml:2 |  | 8080 | K8s/helm/templates/web-service.yaml:10 |  | `{"services": [{"name": "a Kubernetes cluster", "at": "README.md:77"}], "tools": [{"name": "helm 2", "at": "K8s/helm/README.md:5"}]}` | It installs the published images robotshop/rs-*:latest, not this checkout. The web service is a LoadBalancer, or a NodePort with --set nodeport=true. | not measured |  |  | K8s/helm/README.md:8 |  |
| starts | robot-shop |  |  | K8s/helm | helm, install, robot-shop, --namespace, robot-shop, . | project | dichiarato | K8s/helm/README.md:15 | $ helm install robot-shop --namespace robot-shop . | Installs the shop on a Kubernetes cluster with Helm 3. |  | yes | K8s/helm/Chart.yaml:2 |  | 8080 | K8s/helm/templates/web-service.yaml:10 |  | `{"services": [{"name": "a Kubernetes cluster", "at": "README.md:77"}], "tools": [{"name": "helm 3", "at": "K8s/helm/README.md:11"}, {"name": "kubectl", "at": "K8s/helm/README.md:14"}]}` | It installs the published images robotshop/rs-*:latest, not this checkout. | not measured | `[{"root": "K8s/helm", "argv": ["kubectl", "create", "ns", "robot-shop"], "declared_in": "K8s/helm/README.md:14"}]` |  |  |  |
| starts | robot-shop |  |  | K8s | helm, install, robot-shop, --set, openshift=true, --set, nodeport=true, helm | project | dichiarato | OpenShift/README.md:19 | $ helm install robot-shop --set openshift=true --set nodeport=true helm | Installs the shop on OpenShift 3 or Minishift with Helm 3. |  | yes | K8s/helm/values.yaml:23 |  | 8080 | K8s/helm/templates/web-service.yaml:10 |  | `{"services": [{"name": "an OpenShift 3 cluster or Minishift", "at": "OpenShift/README.md:11"}], "tools": [{"name": "helm 3", "at": "OpenShift/README.md:13"}, {"name": "oc", "at": "OpenShift/setup.sh:5"}]}` | It installs the published images, not this checkout. For OpenShift 4 the README gives other steps (OpenShift/README.md:39). | not measured | `[{"root": "OpenShift", "argv": ["./setup.sh"], "declared_in": "OpenShift/README.md:9"}, {"root": "K8s", "argv": ["oc", "login", "-u", "developer"], "declared_in": "OpenShift/README.md:17"}, {"root": "K8s", "argv": ["oc", "project", "robot-shop"], "declared_in": "OpenShift/README.md:18"}]` |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | root | argv | source | grade | what | why | rests_on | before | in_daodan | port | port_in | needs | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | cart | cart | node, --inspect, server.js | proposal | proposto | Starts the cart service with Node's inspector open. | node server.js is the declared start; --inspect is Node's own flag that opens the inspector for a debugger to attach, on 127.0.0.1:9229 by default. | cart/Dockerfile:15, cart/server.js:404 | `[{"root": "cart", "argv": ["npm", "install"], "declared_in": "cart/Dockerfile:11"}]` | not measured |  |  |  |  |
| debug | catalogue | catalogue | node, --inspect, server.js | proposal | proposto | Starts the catalogue service with Node's inspector open. | node server.js is the declared start; --inspect is Node's own flag that opens the inspector for a debugger to attach, on 127.0.0.1:9229 by default. | catalogue/Dockerfile:15, catalogue/server.js:185 | `[{"root": "catalogue", "argv": ["npm", "install"], "declared_in": "catalogue/Dockerfile:11"}]` | not measured |  |  |  |  |
| debug | user | user | node, --inspect, server.js | proposal | proposto | Starts the user service with Node's inspector open. | node server.js is the declared start; --inspect is Node's own flag that opens the inspector for a debugger to attach, on 127.0.0.1:9229 by default. | user/Dockerfile:15, user/server.js:300 | `[{"root": "user", "argv": ["npm", "install"], "declared_in": "user/Dockerfile:11"}]` | not measured |  |  |  |  |
| starts | com.instana:shipping | shipping | mvn, spring-boot:run | proposal | proposto | Starts the shipping API from the source, with the goal of the Spring Boot plugin. | the pom declares spring-boot-maven-plugin, whose documented goal spring-boot:run starts the application's main class from the source, without the jar the declared start needs. | shipping/pom.xml:73, shipping/src/main/java/com/instana/robotshop/shipping/ShippingServiceApplication.java:37 |  | not measured | 8080 | web/default.conf.template:73 | `{"services": [{"name": "mysql", "at": "shipping/src/main/java/com/instana/robotshop/shipping/JpaConfig.java:16"}, {"name": "cart", "at": "shipping/src/main/java/com/instana/robotshop/shipping/Controller.java:24"}], "env": [{"name": "DB_HOST", "at": "shipping/src/main/java/com/instana/robotshop/shipping/JpaConfig.java:16"}, {"name": "CART_ENDPOINT", "at": "shipping/src/main/java/com/instana/robotshop/shipping/Controller.java:24"}], "tools": [{"name": "maven", "at": "shipping/Dockerfile:6"}, {"name": "java 8", "at": "shipping/pom.xml:18"}]}` | Outside the image CART_ENDPOINT has no port unless it is set (cart:8080 comes from the Dockerfile). |
| debug | com.instana:shipping | shipping | java, -agentlib:jdwp=transport=dt_socket,server=y,suspend=n,address=5005, -jar, target/shipping-1.0.jar | proposal | proposto | Starts the shipping service with the JDWP agent listening. | java -jar of the built jar is the declared start; the JDWP agent is the JVM's own way to let a debugger attach, here on port 5005 with Java 8's address form. | shipping/Dockerfile:29, shipping/Dockerfile:27, shipping/pom.xml:18 | `[{"root": "shipping", "argv": ["mvn", "package"], "declared_in": "shipping/Dockerfile:13"}]` | not measured |  |  |  |  |
| starts | ratings/html | . | docker-compose, up, ratings | proposal | proposto | Starts the ratings service, and the MySQL it depends on, in the Compose containers. | ratings/Dockerfile has no CMD and no ENTRYPOINT: the service runs as the Apache of its base image, with html/ copied to the document root and mod_rewrite on; the Compose service ratings is the only thing in the project that says how it runs. | docker-compose.yaml:97, ratings/Dockerfile:4, ratings/Dockerfile:19, ratings/html/.htaccess:9 |  | not measured | 80 | web/default.conf.template:81 | `{"services": [{"name": "mysql", "at": "docker-compose.yaml:106"}, {"name": "catalogue", "at": "ratings/html/src/Kernel.php:76"}], "env": [{"name": "APP_ENV", "at": "docker-compose.yaml:102"}, {"name": "PDO_URL", "at": "ratings/html/src/Kernel.php:77"}, {"name": "CATALOGUE_URL", "at": "ratings/html/src/Kernel.php:76"}, {"name": "REPO", "at": "docker-compose.yaml:100"}, {"name": "TAG", "at": "docker-compose.yaml:100"}], "tools": [{"name": "docker-compose", "at": "README.md:25"}]}` | Port 80 is inside the Compose network: the service publishes none. Compose starts mysql with it (depends_on) but not catalogue, which the rating of a product needs. |
| starts | payment | payment | python, payment.py | proposal | proposto | Starts the payment API with Flask's development server. | payment.py runs Flask's own server when it is executed as a script; the Dockerfile keeps exactly this command as a commented CMD above the uWSGI one. | payment/payment.py:150, payment/payment.py:157, payment/Dockerfile:17 | `[{"root": "payment", "argv": ["pip", "install", "-r", "requirements.txt"], "declared_in": "payment/Dockerfile:12"}]` | not measured | 8080 | payment/payment.py:155 | `{"services": [{"name": "rabbitmq", "at": "payment/rabbitmq.py:6"}, {"name": "user", "at": "payment/payment.py:64"}, {"name": "cart", "at": "payment/payment.py:116"}, {"name": "the address of PAYMENT_GATEWAY on the public network", "at": "payment/payment.py:84"}], "env": [{"name": "AMQP_HOST", "at": "payment/rabbitmq.py:6"}, {"name": "USER_HOST", "at": "payment/payment.py:25"}, {"name": "CART_HOST", "at": "payment/payment.py:24"}, {"name": "PAYMENT_GATEWAY", "at": "payment/payment.py:26"}, {"name": "PAYMENT_DELAY_MS", "at": "payment/payment.py:131"}, {"name": "SHOP_PAYMENT_PORT", "at": "payment/payment.py:155"}]}` |  |
| debug | payment | payment | python, -m, debugpy, --listen, 5678, payment.py | proposal | proposto | Starts the payment service under debugpy, waiting for a debugger on port 5678. | payment.py is runnable as a script; debugpy is the documented way to let a debugger attach to a Python program, and 5678 is the port its own documentation uses. | payment/payment.py:150, payment/payment.py:157, payment/requirements.txt:2 | `[{"root": "payment", "argv": ["pip", "install", "-r", "requirements.txt"], "declared_in": "payment/Dockerfile:12"}, {"root": "payment", "argv": ["pip", "install", "debugpy"]}]` | not measured |  |  | `{"tools": [{"name": "debugpy, which requirements.txt does not list", "at": "payment/requirements.txt:1"}]}` |  |
| debug | dispatch | dispatch | dlv, debug | proposal | proposto | Builds dispatch and starts it under Delve. | dispatch is one main package; dlv debug is Delve's documented command to build and debug the package of the current folder, once the module file the Dockerfile creates is there. | dispatch/main.go:167, dispatch/Dockerfile:7 | `[{"root": "dispatch", "argv": ["go", "mod", "init", "dispatch"], "declared_in": "dispatch/Dockerfile:7"}, {"root": "dispatch", "argv": ["go", "get"], "declared_in": "dispatch/Dockerfile:7"}]` | not measured |  |  | `{"services": [{"name": "rabbitmq", "at": "dispatch/main.go:179"}], "tools": [{"name": "dlv, which no file of the project names", "at": "dispatch/Dockerfile:1"}]}` |  |
| starts | mongo | . | docker-compose, up, mongodb | proposal | proposto | Starts MongoDB with the sample catalogue and users in the Compose container. | mongo/Dockerfile has no CMD and no ENTRYPOINT: the database runs as its base image mongo:5, whose entrypoint loads the two scripts at the first start; the Compose service mongodb is the only thing in the project that says how it runs. | docker-compose.yaml:3, mongo/Dockerfile:1, mongo/Dockerfile:3 |  | not measured | 27017 | catalogue/server.js:157 | `{"env": [{"name": "REPO", "at": "docker-compose.yaml:6"}, {"name": "TAG", "at": "docker-compose.yaml:6"}], "tools": [{"name": "docker-compose", "at": "README.md:25"}]}` | Port 27017 is inside the Compose network: the service publishes none. |
| starts | mysql | . | docker-compose, up, mysql | proposal | proposto | Starts MySQL with the database of the cities and that of the ratings in the Compose container. | mysql/Dockerfile has no CMD and no ENTRYPOINT: the database runs as its base image mysql:5.7, whose entrypoint loads the scripts at the first start; the Compose service mysql is the only thing in the project that says how it runs. | docker-compose.yaml:72, mysql/Dockerfile:1, mysql/Dockerfile:14 |  | not measured | 3306 | K8s/helm/templates/mysql-service.yaml:10 | `{"env": [{"name": "REPO", "at": "docker-compose.yaml:75"}, {"name": "TAG", "at": "docker-compose.yaml:75"}], "tools": [{"name": "docker-compose", "at": "README.md:25"}]}` | The first start loads the compressed dump and takes a while; the service publishes no port and gets the NET_ADMIN capability. Port 3306 is declared by K8s/helm/templates/mysql-service.yaml:10, mysql-deployment.yaml:29 and DCOS/manifest/mysql.json:10. |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | also_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| REPO | The registry, or the namespace, of the images rs-* that Compose builds, pulls and starts. | no | load-gen | starts, builds, prepares, release | docker-compose.yaml:6 | docker-compose-load.yaml:4, load-gen/build.sh:9, load-gen/load-gen.sh:105, Swarm/deploy.sh:7 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| TAG | The version of the images rs-*. | no | load-gen | starts, builds, prepares, release | docker-compose.yaml:6 | docker-compose-load.yaml:4, load-gen/build.sh:9, load-gen/load-gen.sh:105, Swarm/deploy.sh:7 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |
| INSTANA_AGENT_KEY | The key of the Instana agent, passed as the argument KEY to the build of web to download nginx's tracing module; the README says to export it before the build (README.md:30). | yes |  | builds | docker-compose.yaml:147 | web/Dockerfile:10 | no |  |  | request tracing in nginx |
| CATALOGUE_HOST | The host name of the catalogue service for the cart and for the gateway. | no | cart, web | starts | cart/server.js:30 | web/entrypoint.sh:42, web/default.conf.template:61 | no | cart/server.js:30 | `[{"where": "dockerfile", "at": "web/Dockerfile:28", "how": "literal"}, {"where": "deployment", "at": "DCOS/manifest/cart.json:28", "how": "literal"}, {"where": "deployment", "at": "DCOS/manifest/web.json:30", "how": "literal"}]` |  |
| USER_HOST | The host name of the user service for the payments and for the gateway. | no | payment, web | starts | payment/payment.py:25 | web/entrypoint.sh:42, web/default.conf.template:65 | no | payment/payment.py:25 | `[{"where": "dockerfile", "at": "web/Dockerfile:29", "how": "literal"}, {"where": "deployment", "at": "DCOS/manifest/web.json:28", "how": "literal"}]` |  |
| CART_HOST | The host name of the cart service for the payments and for the gateway. | no | payment, web | starts | payment/payment.py:24 | web/entrypoint.sh:42, web/default.conf.template:69 | no | payment/payment.py:24 | `[{"where": "dockerfile", "at": "web/Dockerfile:30", "how": "literal"}, {"where": "deployment", "at": "DCOS/manifest/web.json:29", "how": "literal"}]` |  |
| SHIPPING_HOST | The host name of the shipping service for the gateway. | no | web | starts | web/entrypoint.sh:42 | web/default.conf.template:73 | no | web/Dockerfile:31 | `[{"where": "dockerfile", "at": "web/Dockerfile:31", "how": "literal"}, {"where": "deployment", "at": "DCOS/manifest/web.json:31", "how": "literal"}]` |  |
| PAYMENT_HOST | The host name of the payment service for the gateway. | no | web | starts | web/entrypoint.sh:42 | web/default.conf.template:77 | no | web/Dockerfile:32 | `[{"where": "dockerfile", "at": "web/Dockerfile:32", "how": "literal"}, {"where": "deployment", "at": "DCOS/manifest/web.json:27", "how": "literal"}]` |  |
| RATINGS_HOST | The host name of the ratings service for the gateway. | no | web | starts | web/entrypoint.sh:42 | web/default.conf.template:81 | no | web/Dockerfile:33 | `[{"where": "dockerfile", "at": "web/Dockerfile:33", "how": "literal"}]` |  |
| REDIS_HOST | The host name of Redis for the cart and for the users. | no | cart, user | starts | cart/server.js:29 | user/server.js:259 | no | cart/server.js:29 | `[{"where": "deployment", "at": "DCOS/manifest/cart.json:27", "how": "literal"}, {"where": "deployment", "at": "DCOS/manifest/user.json:27", "how": "literal"}]` |  |
| MONGO_URL | The address of MongoDB; the name of the database is then fixed in the code of each of the two services. | no | catalogue, user | starts | catalogue/server.js:157 | user/server.js:272 | no | catalogue/server.js:157 | `[{"where": "deployment", "at": "DCOS/manifest/catalogue.json:27", "how": "literal"}, {"where": "deployment", "at": "DCOS/manifest/user.json:28", "how": "literal"}]` |  |
| AMQP_HOST | The host name of RabbitMQ for who publishes and for who consumes the orders. | no | payment, dispatch | starts | payment/rabbitmq.py:6 | dispatch/main.go:179 | no | payment/rabbitmq.py:6 | `[{"where": "deployment", "at": "DCOS/manifest/payment.json:27", "how": "literal"}, {"where": "deployment", "at": "DCOS/manifest/dispatch.json:19", "how": "literal"}]` |  |
| CART_ENDPOINT | Host and port of the cart service for the confirmation of the shipping; the default in code has no port. | no | com.instana:shipping | starts | shipping/src/main/java/com/instana/robotshop/shipping/Controller.java:24 |  | no | shipping/src/main/java/com/instana/robotshop/shipping/Controller.java:24 | `[{"where": "dockerfile", "at": "shipping/Dockerfile:24", "how": "literal"}, {"where": "deployment", "at": "DCOS/manifest/shipping.json:28", "how": "literal"}]` |  |
| DB_HOST | The host name of MySQL for the shipping service. | no | com.instana:shipping | starts | shipping/src/main/java/com/instana/robotshop/shipping/JpaConfig.java:16 |  | no | shipping/src/main/java/com/instana/robotshop/shipping/JpaConfig.java:16 | `[{"where": "dockerfile", "at": "shipping/Dockerfile:25", "how": "literal"}, {"where": "deployment", "at": "DCOS/manifest/shipping.json:27", "how": "literal"}]` |  |
| CATALOGUE_URL | The address of the catalogue service for the check of the sku before a vote. | no | ratings/html | starts | ratings/html/src/Kernel.php:76 |  | no | ratings/html/src/Kernel.php:76 |  |  |
| PDO_URL | The DSN of MySQL for the ratings service; user and password are not part of it, they are written in the code. | no | ratings/html | starts | ratings/html/src/Kernel.php:77 |  | no | ratings/html/src/Kernel.php:77 |  |  |
| APP_ENV | The Symfony environment of the ratings service. | no | ratings/html | starts | ratings/html/index.php:10 |  | no | ratings/html/index.php:10 | `[{"where": "compose", "at": "docker-compose.yaml:102", "how": "literal"}]` |  |
| PAYMENT_GATEWAY | The address the payment calls with a GET before it accepts the order. | no | payment | starts | payment/payment.py:26 |  | no | payment/payment.py:26 | `[{"where": "deployment", "at": "K8s/helm/templates/payment-deployment.yaml:34", "how": "reference"}]` |  |
| PAYMENT_DELAY_MS | Milliseconds of wait added to every payment, for demonstrations. | no | payment | starts | payment/payment.py:131 |  | no | payment/payment.py:131 |  | artificial delay before the order is queued |
| SHOP_PAYMENT_PORT | The port of Flask's server when payment.py runs as a script; uWSGI does not read it. | no | payment | starts, debug | payment/payment.py:155 |  | no | payment/payment.py:155 |  |  |
| DISPATCH_ERROR_PERCENT | The share of orders whose span is marked as an error. | no | dispatch | starts | dispatch/main.go:187 |  | no | dispatch/main.go:186 |  | simulated errors in the dispatch of the orders |
| GO_SLOW | Milliseconds of delay of the product route, for demonstrations. | no | catalogue | starts | catalogue/server.js:85 |  | no | catalogue/server.js:85 |  | slowed answer of the product route |
| CART_SERVER_PORT | The port of the cart service. | no | cart | starts | cart/server.js:403 |  | no | cart/server.js:403 |  |  |
| CATALOGUE_SERVER_PORT | The port of the catalogue service. | no | catalogue | starts | catalogue/server.js:184 |  | no | catalogue/server.js:184 |  |  |
| USER_SERVER_PORT | The port of the user service. | no | user | starts | user/server.js:299 |  | no | user/server.js:299 |  |  |
| HOST | The address of the shop the load generator calls; the script exits when it is empty. | no | load-gen | starts | load-gen/entrypoint.sh:5 | load-gen/entrypoint.sh:43 | yes | load-gen/Dockerfile:4 | `[{"where": "dockerfile", "at": "load-gen/Dockerfile:4", "how": "literal"}, {"where": "compose", "at": "docker-compose-load.yaml:8", "how": "literal"}, {"where": "script", "at": "load-gen/load-gen.sh:100", "how": "reference"}, {"where": "deployment", "at": "K8s/load-deployment.yaml:20", "how": "literal"}]` |  |
| NUM_CLIENTS | How many simulated users; the script exits when it is not a number. | no | load-gen | starts | load-gen/entrypoint.sh:11 | load-gen/entrypoint.sh:43 | yes | load-gen/Dockerfile:6 | `[{"where": "dockerfile", "at": "load-gen/Dockerfile:6", "how": "literal"}, {"where": "script", "at": "load-gen/load-gen.sh:101", "how": "reference"}, {"where": "deployment", "at": "K8s/load-deployment.yaml:22", "how": "literal"}]` |  |
| RUN_TIME | How long the load runs, in the form 2h42m; 0 means for ever. | no | load-gen | starts | load-gen/entrypoint.sh:24 |  | no | load-gen/Dockerfile:8 | `[{"where": "dockerfile", "at": "load-gen/Dockerfile:8", "how": "literal"}, {"where": "script", "at": "load-gen/load-gen.sh:102", "how": "reference"}]` |  |
| SILENT | With 1 the output of locust is thrown away. | no | load-gen | starts | load-gen/entrypoint.sh:39 |  | no | load-gen/Dockerfile:5 | `[{"where": "dockerfile", "at": "load-gen/Dockerfile:5", "how": "literal"}, {"where": "script", "at": "load-gen/load-gen.sh:103", "how": "reference"}, {"where": "deployment", "at": "K8s/load-deployment.yaml:24", "how": "literal"}]` |  |
| ERROR | With 1 the generator also sends payments with a cart that is not valid. | no | load-gen | starts | load-gen/robot-shop.py:93 |  | no | load-gen/Dockerfile:7 | `[{"where": "dockerfile", "at": "load-gen/Dockerfile:7", "how": "literal"}, {"where": "script", "at": "load-gen/load-gen.sh:104", "how": "reference"}, {"where": "deployment", "at": "K8s/load-deployment.yaml:26", "how": "literal"}]` | wrong payment requests |
| INSTANA_EUM_KEY | The key of the site in Instana, written into the EUM fragment of the page. | yes | web | starts | web/entrypoint.sh:15 | web/entrypoint.sh:23 | no |  | `[{"where": "deployment", "at": "K8s/helm/templates/web-deployment.yaml:26", "how": "reference"}]` | end-user monitoring |
| INSTANA_EUM_REPORTING_URL | The reporting address of Instana EUM, from which the browser also loads the script. | no | web | starts | web/entrypoint.sh:15 | web/entrypoint.sh:18, web/entrypoint.sh:24 | no |  | `[{"where": "deployment", "at": "K8s/helm/templates/web-deployment.yaml:28", "how": "reference"}]` | end-user monitoring |
| INSTANA_AGENT_HOST | The host of the Instana agent; nginx lets it through to the tracing module, and in the other services the sensors read it with no line of the project. | no | web | starts | web/entrypoint.sh:55 |  | no |  | `[{"where": "deployment", "at": "K8s/helm/templates/cart-deployment.yaml:26", "how": "reference"}, {"where": "deployment", "at": "K8s/helm/templates/catalogue-deployment.yaml:25", "how": "reference"}, {"where": "deployment", "at": "K8s/helm/templates/dispatch-deployment.yaml:26", "how": "reference"}, {"where": "deployment", "at": "K8s/helm/templates/payment-deployment.yaml:29", "how": "reference"}, {"where": "deployment", "at": "K8s/helm/templates/user-deployment.yaml:26", "how": "reference"}, {"where": "deployment", "at": "K8s/Istio/payment-deployment-fix.yaml:25", "how": "reference"}]` | request tracing |
| INSTANA_AGENT_PORT | The port of the Instana agent, let through by nginx to the tracing module. | no | web | starts | web/entrypoint.sh:56 |  | no |  |  | request tracing |
| INSTANA_SERVICE_NAME | The name the service has in Instana. | no | web | starts | web/entrypoint.sh:54 |  | no | web/Dockerfile:34 | `[{"where": "dockerfile", "at": "web/Dockerfile:34", "how": "literal"}, {"where": "dockerfile", "at": "payment/Dockerfile:6", "how": "literal"}]` | request tracing |
| INSTANA_MAX_BUFFERED_SPANS | A setting of nginx's sensor, let through from the environment. | no | web | starts | web/entrypoint.sh:57 |  | no |  |  | request tracing |
| INSTANA_DEV | A setting of nginx's sensor, let through from the environment. | no | web | starts | web/entrypoint.sh:58 |  | no |  |  | request tracing |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| user | Login / Register | form | ng-click="login();" | Sign-in with name and password from the form of the page Login / Register: the MongoDB script creates the sample users at the first start. | web/static/login.html:18 | user/server.js:129 | `{"from": "seed", "env": [], "at": "mongo/users.js:5", "user": "user"}` | User login | The form posts to /api/user/login and the service compares the password as it is stored. Nothing of the shop needs a login: an anonymous visitor can buy, and only the order history is behind it. The names and passwords of the three seeded users are in mongo/users.js, lines 6 to 8; the load generator signs in as the first one (load-gen/robot-shop.py:37). |
| user | Login / Register | form | ng-click="register();" | Registration from the second form of the same page: name, email and password, with no confirmation. | web/static/login.html:40 | user/server.js:155 | `{"from": "registration", "env": [], "at": "user/server.js:161"}` | User registration | Any name not yet taken is accepted; the page then treats the visitor as signed in without calling the login route. |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| dispatch, web, mongo and mysql are not in packages | they are units without a manifest: dispatch gets its go.mod only inside the Dockerfile (go mod init), web is nginx with static files, mongo and mysql are images with initialisation scripts; packages asks for a manifest file. |
| the values of REPO and TAG, that is the registry and the version of the images | they are in the file .env of the root, which is not a template: only the names of its variables (REPO and TAG) were read, not the values; docker-compose.yaml, load-gen/build.sh, load-gen/load-gen.sh and Swarm/deploy.sh read them. That the registry is Docker Hub is said by README.md and K8s/helm/values.yaml. |
| the schema of the tables cities and codes of the database cities | it is only in the compressed dump mysql/scripts/10-dump.sql.gz, binary and not read; the columns come from City.java, Code.java and mysql/convert.sh. |
| who reads /metrics of the cart and payment services | the two Prometheus routes exist, but no file of the project configures a Prometheus server: there is neither a node nor an arrow. |
| how the containers' logs reach Fluentd with Docker Compose | docker-compose.yaml uses the json-file driver; switching to fluentd is an edit by hand that only fluentd/Docker-Compose/README.md describes. On Kubernetes the DaemonSet of fluentd/Kubernetes/fluentd.yaml does it, and it has no node of its own. |
| the Instana agent with Docker Compose | no Compose file starts it: it is only in Swarm/instana-agent.sh and as INSTANA_AGENT_HOST in the Helm templates; without an agent the sensors have nowhere to send the traces. |
| what the payment processor does with the order | the code makes one GET to the address of PAYMENT_GATEWAY with no data and looks at the status code: there is no real payment and no webhook. |
| OpenShift and Istio are not nodes | they are variants of the release on Kubernetes: OpenShift/setup.sh prepares the project and the permissions, the values openshift and ocCreateRoute change the chart, K8s/Istio adds a gateway and a canary; they are in the members of Deployment and of Helm chart. |
| whether the DC/OS manifests still match the rest | DCOS/manifest has no application for ratings and names the image rs-shipping-db where Compose and Helm use rs-mysql-db; the source cannot say whether that release still works. |
| who calls GET /users, GET /memory, GET /free, GET /count, /info.php, /server-status and /nginx_status | no file of the project calls them: they are debug and status routes for who gives the demonstration or for the monitoring agent. |
| the port of the cart service as the shipping service sees it outside the container | Controller.java uses CART_ENDPOINT with the default cart, without a port; it is shipping/Dockerfile that gives cart:8080. |
| payment/docker-compose.yaml and dispatch/docker-compose.yaml | they are partial Compose files to try the two services with RabbitMQ 3.7; no script or document uses them, and they stay in the members of the two services. |
| web/static/js/auto-complete.js and web/static/css/auto-complete.css | code of others copied into the repository; it is in the members of Storefront and has no node. |

### Of the graph

| what | class |
| --- | --- |
| seven modules have no project name (ratings/html, payment, load-gen, dispatch, web, mongo, mysql): their name is null and everything that names them (module, from, to) uses their root | unit_no_name |
| dispatch has no go.mod: dispatch/Dockerfile runs go mod init dispatch && go get, so the module path and every version of go-sensor, opentracing-go and streadway/amqp exist only inside the image build | undeclared_dependency |
| web has no manifest: AngularJS 1.6.7 and angular-route come from ajax.googleapis.com at page load, auto-complete.js and its CSS are a checked-in copy | undeclared_dependency |
| no module has a lockfile: npm install, composer install, pip install of bare names and go get resolve the versions at image build; only shipping is pinned, by the Spring Boot parent | no_lockfile |
| no test file anywhere: the test script of the three package.json files is npm's placeholder that fails, shipping declares spring-boot-starter-test and has no src/test, and the CI job named test only builds the images | no_tests |
| the values of REPO and TAG are in the file .env of the root, a tracked file of values that is not a template: only the names of its variables were read, so image names and the registry are known only as ${REPO}/rs-<service>:${TAG} | not_read |
| the schema of the database cities (tables cities and codes) is only in mysql/scripts/10-dump.sql.gz, a binary dump that was not read: columns come from City.java, Code.java and convert.sh, and nothing readable says who creates codes | binary |
| the Symfony routes are annotations read by the framework's loader (Kernel.php:134): the full list with its prefixes comes from the framework at run time, there is no bin/console in the repository; here the three routes are read from the annotations | framework_routing |
| shipping has spring-boot-starter-actuator with spring.jmx.enabled and four management endpoints enabled: the /actuator routes are the framework's defaults, written in no line, and are known only by running the service | framework_default |
| run_and_observe needs the whole system up: MongoDB, MySQL with its dump, Redis, RabbitMQ and six services behind nginx; the payment calls https://paypal.com/ on the public network and fails without it unless PAYMENT_GATEWAY points elsewhere | needs_network |
| tracing needs an Instana agent and account; the nginx tracing module is downloaded at build only with INSTANA_AGENT_KEY; website monitoring needs INSTANA_EUM_KEY and INSTANA_EUM_REPORTING_URL | needs_credentials |
| routes with no caller in the repository: GET /users of user, GET /memory, /free and /count of shipping, /info.php and /server-status of ratings, /nginx_status and /50x.html of web; /metrics of cart and payment are called only by a curl in README.md, and no Prometheus server is configured | uncalled |
| GET /products of catalogue and GET /cities/{code} of shipping are called only by the load generator, never by the shop's pages | note |
| deployment trees disagree: the Helm chart runs redis:4.0.6 and rabbitmq:3.7 where Compose runs redis:6.2 and rabbitmq:3.8; DCOS/manifest has no ratings application, does not set RATINGS_HOST and names the image rs-shipping-db; K8s/Istio/payment-deployment-fix.yaml names the image rs-payment-fix, whose source is not in the repository | note |
| the Helm chart, the Marathon manifests and the Swarm script deploy published images by name: which commit those images were built from is not in the repository | outside_repository |
| the module ratings/html is the Composer root, but its Dockerfile and Apache status.conf sit one folder above, in ratings/ | note |
| payment/docker-compose.yaml and dispatch/docker-compose.yaml are partial stacks (RabbitMQ 3.7 with payment, and with dispatch) that no script or document uses | note |
| the README names Maxmind as the source of the city data: no file of the project downloads it, the data is already inside the dump | note |
| the images of ratings, mongo and mysql set no CMD and no ENTRYPOINT: what starts them is the command of their base image, which no file of the project writes | start_from_base_image |
| fluentd/ (a Dockerfile, a build script, a run script and two configurations for an optional log shipper) is not a module: it has no package manifest and neither Docker Compose nor the Helm chart builds or includes it; it is a node of system.json | not_modelled |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
|  | the whole system has no test | no test file is in the repository and the only CI job, named test, runs docker-compose build and nothing else. | no_tests |
| cart | cart has no tests | there is no test file; the test script of cart/package.json:7 is npm's placeholder, which prints an error and exits 1. | no_tests |
| catalogue | catalogue has no tests | there is no test file; the test script of catalogue/package.json:7 is npm's placeholder, which prints an error and exits 1. | no_tests |
| user | user has no tests | there is no test file; the test script of user/package.json:7 is npm's placeholder, which prints an error and exits 1. | no_tests |
| com.instana:shipping | shipping has no tests | the pom declares spring-boot-starter-test (shipping/pom.xml:58) but there is no src/test folder: mvn test would run nothing, so the convention is not written. | no_tests |
| ratings/html | ratings has no tests | no test file and no PHPUnit in composer.json. | no_tests |
| payment | payment has no tests | no test file and no runner in requirements.txt. | no_tests |
| load-gen | load-gen has no tests | it is itself a load generator with no assertion: its run is a start, not a test of the shop. | no_tests |
| dispatch | dispatch has no tests | there is no _test.go file, and no go.mod either. | no_tests |
| web | web has no tests | static pages and an nginx template, with no test file and no manifest. | no_tests |
| web | the interface Storefront and its eight screens have no browser tests | no Playwright, Cypress, Protractor or Selenium file or dependency is in the repository; the load generator calls the API paths, never the pages' controls. | no_ui_tests |
| mongo | mongo has no tests | two initialisation scripts of a database image. | no_tests |
| mysql | mysql has no tests | initialisation scripts of a database image. | no_tests |
| robot-shop | the Helm chart has no tests | there is no templates/tests folder and no helm lint or helm test in any file. | no_tests |
| ratings/html | ratings has no debug command | none is declared, the image installs no Xdebug, and PHP is not one of the runtimes whose attach convention a proposal may rest on. | no_debug |
| load-gen | load-gen has no debug command | none is declared; it runs under the locust command, which patches the standard library with gevent: whether a debugger attached with debugpy stops in a task is not established, so no command is proposed. | no_debug |
| web | web has no debug command | none is declared: the pages are debugged in the browser's own tools and nginx has no debugger to attach; nginx-debug is only the binary with debug logging. | no_debug |
| mongo | mongo has no debug command | a database image with data scripts: nothing to attach a debugger to. | no_debug |
| mysql | mysql has no debug command | a database image with data scripts: nothing to attach a debugger to. | no_debug |
| robot-shop | the Helm chart has no debug command | none is declared and a chart is not a running program. | no_debug |
| ratings/html | ratings starts only as its container | ratings/Dockerfile has no CMD and no ENTRYPOINT: Apache with mod_rewrite, the document root and the PHP extensions are those of the image, and no file writes a command to serve html/ another way; the start is a proposal through the Compose service. | no_start_outside_containers |
| mongo | mongo starts only as its container | mongo/Dockerfile has no CMD and no ENTRYPOINT: the scripts are loaded by the entrypoint of the base image from a folder of the image; the start is a proposal through the Compose service. | no_start_outside_containers |
| mysql | mysql starts only as its container | mysql/Dockerfile has no CMD and no ENTRYPOINT: the dump and the scripts are loaded by the entrypoint of the base image, and config.sh edits the image's own configuration; the start is a proposal through the Compose service. | no_start_outside_containers |
| web | web starts only in its image | the entrypoint writes to /usr/share/nginx/html and /etc/nginx of the image and runs nginx-debug; the six back ends are reached by host name, which a variable can change but only a network that resolves it serves. | no_start_outside_containers |
|  | .env, a tracked file of values in the root: it sets REPO and TAG | it is not a template: only the names of its variables were read, its values were not, so the registry and the version of the images are not known here. | environment_file |
| dispatch | the RabbitMQ user and password in the connection address, dispatch/main.go:183 | they are written in the code, not read from a variable; only the host comes from AMQP_HOST. | secret_in_source |
| payment | the RabbitMQ user and password, payment/rabbitmq.py:17 | they are written in the code, not read from a variable. | secret_in_source |
| com.instana:shipping | the MySQL user and password of the data source, shipping/src/main/java/com/instana/robotshop/shipping/JpaConfig.java:24 and 25 | they are written in the code, not read from a variable; only the host comes from DB_HOST. | secret_in_source |
| ratings/html | the MySQL user and password and the framework secret, ratings/html/src/Kernel.php:62, 78 and 79 | they are written in the code, not read from a variable; PDO_URL carries the address only. | secret_in_source |
| mysql | the passwords of the two database users, mysql/Dockerfile:8 and mysql/scripts/20-ratings.sql:15 | they are literals of the image's ENV and of the initialisation script; the root password is empty by MYSQL_ALLOW_EMPTY_PASSWORD (mysql/Dockerfile:5). | secret_in_source |
| mongo | the passwords of the three seeded users, mongo/users.js:6 to 8 | they are written in clear in the seed script, and the user service stores and compares them as they are. | secret_in_source |
| load-gen | the password of the seeded user the load generator signs in with, load-gen/robot-shop.py:39 | it is written in the code, not read from a variable. | secret_in_source |
|  | docker-compose push (README.md:42); Swarm/create-swarm.sh, Swarm/deploy.sh and Swarm/instana-agent.sh; DCOS/deploy.sh and DCOS/destroy.sh; kubectl apply of K8s/resource-quota.yaml (K8s/README.md:19), K8s/Istio/gateway.yaml (K8s/README.md:31) and K8s/load-deployment.yaml (load-gen/README.md:46); K8s/autoscale.sh | they publish images, create machines or deploy published images to a remote cluster: releases and deployments, none of the five kinds. Only the Helm installs are written, as the start of the chart. | other_kind |
| load-gen | ./build.sh push (load-gen/build.sh:11 to 15) | it pushes the image to the registry of REPO, with and without the tag: a release. | other_kind |
| robot-shop | what the Helm chart, the Marathon manifests and K8s/load-deployment.yaml run | they name published images (robotshop/rs-*:latest, rs-payment-fix for the Istio canary): which commit those were built from is not in the checkout, so a start of the chart does not start this source. | outside_repository |
|  | fluentd/build.sh (docker build of the Fluentd image), fluentd/Docker-Compose/run.sh (docker run of it on port 24224) and kubectl apply -f fluentd.yaml (fluentd/Kubernetes/README.md:8) | fluentd is not a module of graph.json, so these commands have no unit to belong to. | not_established |
|  | whether anyone runs pullbaseimages.sh (docker pull of every base image) and mysql/convert.sh (a CSV of cities into INSERT statements) | no file or document calls them, and convert.sh needs a CSV that is not in the repository. | not_established |
| payment | a command for payment/docker-compose.yaml and dispatch/docker-compose.yaml | the two files start RabbitMQ 3.7 with payment, and with payment and dispatch, but no document or script gives a command for them, so none is written. | not_established |
|  | whether the services work without an Instana agent beyond logging | every service loads its sensor at start and no Compose file starts an agent: the sensors' behaviour without one is the libraries', known only by running. | not_established |
