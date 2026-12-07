# mall (`mall`)

Written by `python tests/references/case_pages.py` from the references in `examples/mall/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/macrozheng/mall |
| commit | dcaa93b3150352e5044708d7211b5bed0af4509f |
| licence | Apache-2.0 |
| why | Spring Boot e-commerce in seven Maven modules whose frameworks come from starters declared per module, with ten services in one compose file |
| made | 2026-11-29 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 142 |
| flows | 73 |
| flow steps | 328 |
| modules | 8 |
| entry points | 275 |
| routes joined to callers | 32 |
| external calls | 17 |
| stores | 62 |
| declared commands | 32 |
| proposed commands | 9 |
| environment variables | 14 |
| of which secret | 2 |
| logins | 6 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | where | evidence | registry | family | role | mode | routes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| mall | altro |  |  |  | An e-commerce system: a back-office API for the shop's staff, a portal API for the shoppers of the mobile shop, a product search API on Elasticsearch, and the shared modules they are built from. | . | `[{"at": "pom.xml:8", "has": "<artifactId>mall</artifactId>"}, {"at": "README.md:58", "has": "mall-admin"}]` |  |  |  |  |  |  |  |
| Admin API | servizio o API |  | mall | Docker | The back-office server (module mall-admin, port 8080): products, orders, promotions, content, staff accounts and permissions, and image upload. | mall-admin | `[{"at": "mall-admin/src/main/java/com/macro/mall/MallAdminApplication.java:13", "has": "SpringApplication.run(MallAdminApplication.class"}, {"at": "document/docker/docker-compose-app.yml:7", "has": "8080:8080"}]` |  |  |  |  |  |  |  |
| Portal API | servizio o API |  | mall | Docker | The shop server for members (module mall-portal, port 8085): sign-in, home content, catalogue, cart, orders, coupons, favorites, payment with Alipay. | mall-portal | `[{"at": "mall-portal/src/main/java/com/macro/mall/portal/MallPortalApplication.java:10", "has": "SpringApplication.run(MallPortalApplication.class"}, {"at": "mall-portal/src/main/resources/application-dev.yml:2", "has": "port: 8085"}]` |  |  |  |  |  |  |  |
| Search API | servizio o API |  | mall | Docker | The product search server (module mall-search, port 8081): it copies products from MySQL into an Elasticsearch index and searches it. | mall-search | `[{"at": "mall-search/src/main/java/com/macro/mall/search/MallSearchApplication.java:10", "has": "SpringApplication.run(MallSearchApplication.class"}, {"at": "mall-search/src/main/resources/application.yml:11", "has": "port: 8081"}]` |  |  |  |  |  |  |  |
| Demo application | servizio o API |  | mall |  | A sample server kept from the time the framework was set up (module mall-demo, port 8082): brand routes on the generated mappers and RestTemplate calls to the Admin API. It is not deployed. | mall-demo | `[{"at": "mall-demo/src/main/java/com/macro/mall/demo/MallDemoApplication.java:9", "has": "SpringApplication.run(MallDemoApplication.class"}, {"at": "mall-demo/src/main/resources/application.yml:2", "has": "port: 8082"}]` |  |  |  |  |  |  |  |
| Security module | autenticazione |  | mall |  | The shared Spring Security library (module mall-security): the filter chain, the JWT filter and token utility, the path-based permission check and the Redis cache configuration. The Admin API and the Portal API include it. | mall-security | `[{"at": "mall-security/src/main/java/com/macro/mall/security/config/SecurityConfig.java:40", "has": "SecurityFilterChain filterChain"}, {"at": "mall-security/pom.xml:30", "has": "spring-boot-starter-security"}]` |  |  |  |  |  |  |  |
| Common module | altro |  | mall |  | The shared library (module mall-common): the response envelope, the error handler, the request log aspect, the Redis access service and the log configuration. | mall-common | `[{"at": "mall-common/pom.xml:8", "has": "<artifactId>mall-common</artifactId>"}, {"at": "mall-common/src/main/java/com/macro/mall/common/log/WebLogAspect.java:39", "has": "public class WebLogAspect"}]` |  |  |  |  |  |  |  |
| MyBatis generator | altro |  | mall |  | The development tool of module mall-mbg that reads the tables of the database and writes the model classes and mappers of the same module. | mall-mbg/src/main/java/com/macro/mall/Generator.java, mall-mbg/src/main/java/com/macro/mall/CommentGenerator.java, mall-mbg/src/main/resources/generatorConfig.xml | `[{"at": "mall-mbg/src/main/java/com/macro/mall/Generator.java:32", "has": "myBatisGenerator.generate(null)"}]` |  |  |  |  |  |  |  |
| Maven build | altro |  | mall |  | The root project of the seven modules: versions, the shared dependencies and the plugin that builds a container image of a server when it is packaged. | pom.xml | `[{"at": "pom.xml:13", "has": "<module>mall-common</module>"}, {"at": "pom.xml:220", "has": "docker-maven-plugin"}]` |  |  |  |  |  |  |  |
| Deployment | altro |  | mall |  | The files that run the system on a server: two Docker Compose files, the Nginx configuration, the container scripts and the Logstash pipeline. | document/docker, document/sh, document/elk | `[{"at": "document/docker/docker-compose-app.yml:3", "has": "mall-admin:"}, {"at": "document/sh/run.sh:18", "has": "docker build -t"}]` |  |  |  |  |  |  |  |
| Relational database | database |  | mall | MySQL | The MySQL schema mall, 76 tables in five groups by prefix (pms, oms, sms, ums, cms), with the model classes and mappers MyBatis Generator wrote from it. | document/sql/mall.sql, mall-mbg/src/main/java/com/macro/mall/model, mall-mbg/src/main/java/com/macro/mall/mapper, mall-mbg/src/main/resources/com/macro/mall/mapper | `[{"at": "document/sql/mall.sql:1085", "has": "CREATE TABLE `pms_product`"}, {"at": "mall-admin/src/main/resources/application-dev.yml:3", "has": "jdbc:mysql://localhost:3306/mall"}]` |  |  |  |  |  |  |  |
| Member activity database | database |  | mall | MongoDB | The MongoDB database mall-port of the Portal API: the brands a member follows, the products a member saved and the products a member viewed. | mall-portal/src/main/java/com/macro/mall/portal/repository, mall-portal/src/main/java/com/macro/mall/portal/domain/MemberBrandAttention.java, mall-portal/src/main/java/com/macro/mall/portal/domain/MemberProductCollection.java, mall-portal/src/main/java/com/macro/mall/portal/domain/MemberReadHistory.java | `[{"at": "mall-portal/src/main/resources/application-dev.yml:22", "has": "database: mall-port"}, {"at": "mall-portal/src/main/java/com/macro/mall/portal/repository/MemberReadHistoryRepository.java:12", "has": "extends MongoRepository<MemberReadHistory, String>"}]` |  |  |  |  |  |  |  |
| Product search index | database |  | mall | Elasticsearch | The Elasticsearch index pms of the Search API, one document per product. | mall-search/src/main/java/com/macro/mall/search/domain, mall-search/src/main/java/com/macro/mall/search/repository | `[{"at": "mall-search/src/main/java/com/macro/mall/search/domain/EsProduct.java:21", "has": "@Document(indexName"}, {"at": "mall-search/src/main/java/com/macro/mall/search/repository/EsProductRepository.java:12", "has": "extends ElasticsearchRepository<EsProduct, Long>"}]` |  |  |  |  |  |  |  |
| Cache store | database |  | mall | Redis | The Redis keys of the Admin API and the Portal API under the prefix mall: cached administrators, members and resource lists, verification codes and the daily order counter. | mall-common/src/main/java/com/macro/mall/common/service, mall-common/src/main/java/com/macro/mall/common/config/BaseRedisConfig.java, mall-security/src/main/java/com/macro/mall/security/config/RedisConfig.java | `[{"at": "mall-common/src/main/java/com/macro/mall/common/service/impl/RedisServiceImpl.java:22", "has": "redisTemplate.opsForValue().set(key, value, time, TimeUnit.SECONDS)"}, {"at": "mall-admin/src/main/resources/application.yml:26", "has": "database: mall"}]` |  |  |  |  |  |  |  |
| Admin web | applicazione | unseen | mall | Browser | The back-office web application the shop's staff opens; it calls the Admin API. |  | `[{"at": "README.md:37", "has": "https://github.com/macrozheng/mall-admin-web"}]` | https://github.com/macrozheng/mall-admin-web (another repository) |  |  |  |  |  |  |
| Mobile mall app | applicazione | unseen | mall | Browser | The shop the members open, a mobile web application; it calls the Portal API. |  | `[{"at": "README.md:45", "has": "https://github.com/macrozheng/mall-app-web"}, {"at": "mall-portal/src/main/resources/application-dev.yml:50", "has": "pages/money/paySuccess"}]` | https://github.com/macrozheng/mall-app-web (another repository) |  |  |  |  |  |  |
| Administrator | attore | external |  |  | A member of the shop's staff who works in the back office. |  | `[{"at": "mall-admin/src/main/java/com/macro/mall/controller/UmsAdminController.java:58", "has": "/login"}]` |  | mall-admin/src/main/java/com/macro/mall/controller/UmsAdminController.java:58, document/sql/mall.sql:2156 |  |  |  |  |  |
| Member | attore | external |  |  | A registered shopper who buys in the mobile shop. |  | `[{"at": "mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberController.java:37", "has": "/register"}]` |  | mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberController.java:37, document/sql/mall.sql:2712 |  |  |  |  |  |
| Developer | attore | external |  |  | Who builds the images, starts the containers, runs the code generator and reads the API documentation. |  | `[{"at": "mall-mbg/src/main/java/com/macro/mall/Generator.java:17", "has": "public static void main"}]` |  | document/sh/run.sh:18, mall-mbg/src/main/java/com/macro/mall/Generator.java:17 |  |  |  |  |  |
| Browser | dispositivo | external |  |  | The web browser that shows the two front ends and the API documentation pages. |  | `[{"at": "mall-admin/src/main/resources/application.yml:55", "has": "path: /swagger-ui.html"}]` |  | README.md:47, mall-admin/src/main/resources/application.yml:55 |  |  |  |  |  |
| Log files | filesystem | external |  |  | The rolling log files each server writes: debug and error folders under the temporary folder in development, under /var/logs in production, mounted from the host by the compose file. |  | `[{"at": "mall-common/src/main/resources/logback-spring.xml:33", "has": "${LOG_FILE_PATH}/debug/${APP_NAME}"}]` |  | mall-common/src/main/resources/logback-spring.xml:33, mall-admin/src/main/resources/application-prod.yml:31, document/docker/docker-compose-app.yml:9 |  |  |  |  |  |
| MySQL | database | external |  |  | The MySQL server that hosts the schema mall. |  | `[{"at": "document/docker/docker-compose-env.yml:4", "has": "image: mysql:5.7"}]` |  | document/docker/docker-compose-env.yml:4, mall-mbg/pom.xml:45, mall-admin/src/main/resources/application-dev.yml:3, mall-portal/src/main/resources/application-dev.yml:6, mall-search/src/main/resources/application-dev.yml:3 | mysql | provider | relational database of the three servers | JDBC connection through a Druid pool and MyBatis |  |
| Redis | database | external |  |  | The Redis server of the Admin API and the Portal API. |  | `[{"at": "document/docker/docker-compose-env.yml:17", "has": "image: redis:7"}]` |  | document/docker/docker-compose-env.yml:17, mall-common/pom.xml:32, mall-admin/src/main/resources/application-dev.yml:17, mall-portal/src/main/resources/application-dev.yml:24 | redis | provider | cache of accounts and permissions, verification codes and counters | Spring Data Redis connection |  |
| MongoDB | database | external |  |  | The MongoDB server of the Portal API. |  | `[{"at": "document/docker/docker-compose-env.yml:82", "has": "image: mongo:4"}]` |  | document/docker/docker-compose-env.yml:82, mall-portal/pom.xml:32, mall-portal/src/main/resources/application-dev.yml:19 | mongodb | provider | document database of the members' follows, favorites and browsing history | Spring Data MongoDB connection |  |
| RabbitMQ | coda | external |  |  | The RabbitMQ broker of the Portal API. |  | `[{"at": "document/docker/docker-compose-env.yml:34", "has": "image: rabbitmq:3.9.11-management"}]` |  | document/docker/docker-compose-env.yml:34, mall-portal/pom.xml:42, mall-portal/src/main/resources/application-dev.yml:29 | rabbitmq | provider | message broker that delays the cancellation of unpaid orders | AMQP connection, a queue with a time to live and a dead-letter exchange |  |
| Elasticsearch | database | external |  |  | The Elasticsearch node the Search API and Logstash write to. |  | `[{"at": "document/docker/docker-compose-env.yml:42", "has": "image: elasticsearch:7.17.3"}]` |  | document/docker/docker-compose-env.yml:42, mall-search/pom.xml:33, mall-search/src/main/resources/application-dev.yml:20, document/elk/logstash.conf:46 | elasticsearch | provider | search engine of the products and store of the shipped logs | Spring Data Elasticsearch client; Logstash output |  |
| Logstash | servizio o API | external |  |  | The Logstash instance that receives the logs and indexes them in Elasticsearch. |  | `[{"at": "document/docker/docker-compose-env.yml:55", "has": "image: logstash:7.17.3"}]` |  | document/docker/docker-compose-env.yml:55, mall-common/pom.xml:40, mall-common/src/main/resources/logback-spring.xml:78, document/elk/logstash.conf:5 | logstash | provider | collector of the servers' logs | JSON lines over TCP on ports 4560 to 4563, when logstash.enableInnerLog is true |  |
| Kibana | servizio o API | external |  |  | The Kibana instance of the infrastructure stack. |  | `[{"at": "document/docker/docker-compose-env.yml:71", "has": "image: kibana:7.17.3"}]` |  | document/docker/docker-compose-env.yml:71 | kibana | provider | viewer of the shipped logs | it reads Elasticsearch; the code never calls it |  |
| Nginx | servizio o API | external |  |  | The Nginx container of the infrastructure stack. |  | `[{"at": "document/docker/docker-compose-env.yml:25", "has": "image: nginx:1.22"}]` |  | document/docker/docker-compose-env.yml:25, document/docker/nginx.conf:36 | nginx | provider | static web server of the infrastructure stack | it serves /usr/share/nginx/html on port 80; the code never calls it |  |
| MinIO | servizio o API | external |  |  | The MinIO server the Admin API uploads files to. |  | `[{"at": "document/docker/docker-compose-env.yml:89", "has": "image: minio/minio"}]` |  | document/docker/docker-compose-env.yml:89, mall-admin/pom.xml:40, mall-admin/src/main/java/com/macro/mall/controller/MinioController.java:47, mall-admin/src/main/resources/application-dev.yml:24 | minio | provider | object storage of the uploaded images | MinIO Java client calls from the Admin API |  |
| Aliyun OSS | servizio o API | external |  |  | Alibaba Cloud's object storage service. |  | `[{"at": "mall-admin/src/main/java/com/macro/mall/config/OssConfig.java:22", "has": "new OSSClient("}]` |  | mall-admin/pom.xml:30, mall-admin/src/main/java/com/macro/mall/config/OssConfig.java:22, mall-admin/src/main/resources/application.yml:72 | aliyun-oss | provider | object storage of the uploaded images, as an alternative to MinIO | the Admin API signs an upload policy, the browser uploads, the service calls a route back |  |
| Alipay | servizio o API | external |  |  | The Alipay payment gateway (the sandbox address is the configured one). |  | `[{"at": "mall-portal/src/main/java/com/macro/mall/portal/config/AlipayClientConfig.java:19", "has": "new DefaultAlipayClient("}]` |  | mall-portal/pom.xml:47, mall-portal/src/main/java/com/macro/mall/portal/config/AlipayClientConfig.java:19, mall-portal/src/main/resources/application-dev.yml:46 | alipay | provider | payment processor of the orders | signed payment form for the gateway, trade query through the SDK, asynchronous notification to a route |  |
| Docker | servizio o API | external |  |  | The Docker daemon of the server the system is deployed on. |  | `[{"at": "pom.xml:234", "has": "<dockerHost>${docker.host}</dockerHost>"}]` |  | pom.xml:36, pom.xml:220, document/sh/run.sh:18, document/docker/docker-compose-app.yml:4 | docker | provider | container engine that builds the images and runs the servers and the infrastructure | remote API of the daemon from the Maven plugin; docker commands in the scripts; compose files |  |
| Product management | funzionalità |  | Admin API |  | The back-office routes on the catalogue: brands, categories, attributes, products and stock. | mall-admin/src/main/java/com/macro/mall/controller/PmsBrandController.java, mall-admin/src/main/java/com/macro/mall/controller/PmsProductAttributeCategoryController.java, mall-admin/src/main/java/com/macro/mall/controller/PmsProductAttributeController.java, mall-admin/src/main/java/com/macro/mall/controller/PmsProductCategoryController.java, mall-admin/src/main/java/com/macro/mall/controller/PmsProductController.java, mall-admin/src/main/java/com/macro/mall/controller/PmsSkuStockController.java | `[{"at": "README.md:130", "has": "mind_product.jpg"}, {"at": "mall-admin/src/main/java/com/macro/mall/controller/PmsProductController.java:24", "has": "/product"}]` |  |  |  |  |  |  |  |
| Order management | funzionalità |  | Admin API |  | The back-office routes on orders: the order list and its updates, return requests, return reasons, the shop's addresses and the order time limits. | mall-admin/src/main/java/com/macro/mall/controller/OmsCompanyAddressController.java, mall-admin/src/main/java/com/macro/mall/controller/OmsOrderController.java, mall-admin/src/main/java/com/macro/mall/controller/OmsOrderReturnApplyController.java, mall-admin/src/main/java/com/macro/mall/controller/OmsOrderReturnReasonController.java, mall-admin/src/main/java/com/macro/mall/controller/OmsOrderSettingController.java | `[{"at": "README.md:131", "has": "mind_order.jpg"}, {"at": "mall-admin/src/main/java/com/macro/mall/controller/OmsOrderController.java:22", "has": "/order"}]` |  |  |  |  |  |  |  |
| Promotion management | funzionalità |  | Admin API |  | The back-office routes on promotions: coupons, flash promotions and what the home page of the shop recommends. | mall-admin/src/main/java/com/macro/mall/controller/SmsCouponController.java, mall-admin/src/main/java/com/macro/mall/controller/SmsCouponHistoryController.java, mall-admin/src/main/java/com/macro/mall/controller/SmsFlashPromotionController.java, mall-admin/src/main/java/com/macro/mall/controller/SmsFlashPromotionProductRelationController.java, mall-admin/src/main/java/com/macro/mall/controller/SmsFlashPromotionSessionController.java, mall-admin/src/main/java/com/macro/mall/controller/SmsHomeAdvertiseController.java, mall-admin/src/main/java/com/macro/mall/controller/SmsHomeBrandController.java, mall-admin/src/main/java/com/macro/mall/controller/SmsHomeNewProductController.java, mall-admin/src/main/java/com/macro/mall/controller/SmsHomeRecommendProductController.java, mall-admin/src/main/java/com/macro/mall/controller/SmsHomeRecommendSubjectController.java | `[{"at": "README.md:132", "has": "mind_sale.jpg"}, {"at": "mall-admin/src/main/java/com/macro/mall/controller/SmsCouponController.java:22", "has": "/coupon"}]` |  |  |  |  |  |  |  |
| Content management | funzionalità |  | Admin API |  | The back-office routes that list the subjects and the preference areas a product can be attached to. | mall-admin/src/main/java/com/macro/mall/controller/CmsPrefrenceAreaController.java, mall-admin/src/main/java/com/macro/mall/controller/CmsSubjectController.java | `[{"at": "README.md:133", "has": "mind_content.jpg"}, {"at": "mall-admin/src/main/java/com/macro/mall/controller/CmsSubjectController.java:24", "has": "/subject"}]` |  |  |  |  |  |  |  |
| Staff and permission management | funzionalità |  | Admin API |  | The back-office routes on staff accounts, roles, menus, resources (the URL patterns a role may call) and member levels. | mall-admin/src/main/java/com/macro/mall/controller/UmsAdminController.java, mall-admin/src/main/java/com/macro/mall/controller/UmsMemberLevelController.java, mall-admin/src/main/java/com/macro/mall/controller/UmsMenuController.java, mall-admin/src/main/java/com/macro/mall/controller/UmsResourceCategoryController.java, mall-admin/src/main/java/com/macro/mall/controller/UmsResourceController.java, mall-admin/src/main/java/com/macro/mall/controller/UmsRoleController.java | `[{"at": "README.md:134", "has": "mind_member.jpg"}, {"at": "mall-admin/src/main/java/com/macro/mall/controller/UmsAdminController.java:35", "has": "/admin"}]` |  |  |  |  |  |  |  |
| File upload | funzionalità |  | Admin API |  | The back-office routes that store an image in MinIO or prepare a direct upload to Aliyun OSS. | mall-admin/src/main/java/com/macro/mall/controller/MinioController.java, mall-admin/src/main/java/com/macro/mall/controller/OssController.java, mall-admin/src/main/java/com/macro/mall/config/OssConfig.java | `[{"at": "mall-admin/src/main/java/com/macro/mall/controller/MinioController.java:28", "has": "/minio"}, {"at": "mall-admin/src/main/java/com/macro/mall/controller/OssController.java:24", "has": "/aliyun/oss"}]` |  |  |  |  |  |  |  |
| Admin API documentation | schermata |  | Admin API | Browser | The Swagger UI page of the Admin API, titled «mall back-office system», at /swagger-ui.html. | mall-admin/src/main/java/com/macro/mall/config/SpringDocConfig.java | `[{"at": "mall-admin/src/main/resources/application.yml:55", "has": "path: /swagger-ui.html"}, {"at": "mall-admin/src/main/java/com/macro/mall/config/SpringDocConfig.java:28", "has": "new Info().title("}]` |  |  |  |  |  |  | GET /swagger-ui.html, GET /v3/api-docs |
| Brand management routes | servizio o API |  | Product management |  | Lists, creates, updates and deletes brands and switches their show and factory status. | mall-admin/src/main/java/com/macro/mall/controller/PmsBrandController.java, mall-admin/src/main/java/com/macro/mall/service/PmsBrandService.java, mall-admin/src/main/java/com/macro/mall/service/impl/PmsBrandServiceImpl.java | `[{"at": "mall-admin/src/main/java/com/macro/mall/controller/PmsBrandController.java:23", "has": "/brand"}]` |  |  |  |  |  |  | GET /brand/listAll, POST /brand/create, POST /brand/update/{id}, GET /brand/delete/{id}, GET /brand/list, GET /brand/{id}, POST /brand/delete/batch, POST /brand/update/showStatus, POST /brand/update/factoryStatus |
| Product attribute category management routes | servizio o API |  | Product management |  | Maintains the categories that group product attributes, with or without their attributes. | mall-admin/src/main/java/com/macro/mall/controller/PmsProductAttributeCategoryController.java, mall-admin/src/main/java/com/macro/mall/service/PmsProductAttributeCategoryService.java, mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductAttributeCategoryServiceImpl.java | `[{"at": "mall-admin/src/main/java/com/macro/mall/controller/PmsProductAttributeCategoryController.java:22", "has": "/productAttribute/category"}]` |  |  |  |  |  |  | POST /productAttribute/category/create, POST /productAttribute/category/update/{id}, GET /productAttribute/category/delete/{id}, GET /productAttribute/category/{id}, GET /productAttribute/category/list, GET /productAttribute/category/list/withAttr |
| Product attribute management routes | servizio o API |  | Product management |  | Maintains the attributes and parameters of a product attribute category. | mall-admin/src/main/java/com/macro/mall/controller/PmsProductAttributeController.java, mall-admin/src/main/java/com/macro/mall/service/PmsProductAttributeService.java, mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductAttributeServiceImpl.java | `[{"at": "mall-admin/src/main/java/com/macro/mall/controller/PmsProductAttributeController.java:27", "has": "/productAttribute"}]` |  |  |  |  |  |  | GET /productAttribute/list/{cid}, POST /productAttribute/create, POST /productAttribute/update/{id}, GET /productAttribute/{id}, POST /productAttribute/delete, GET /productAttribute/attrInfo/{productCategoryId} |
| Product category management routes | servizio o API |  | Product management |  | Maintains the two-level tree of product categories and their navigation and show status. | mall-admin/src/main/java/com/macro/mall/controller/PmsProductCategoryController.java, mall-admin/src/main/java/com/macro/mall/service/PmsProductCategoryService.java, mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductCategoryServiceImpl.java | `[{"at": "mall-admin/src/main/java/com/macro/mall/controller/PmsProductCategoryController.java:24", "has": "/productCategory"}]` |  |  |  |  |  |  | POST /productCategory/create, POST /productCategory/update/{id}, GET /productCategory/list/{parentId}, GET /productCategory/{id}, POST /productCategory/delete/{id}, POST /productCategory/update/navStatus, POST /productCategory/update/showStatus, GET /productCategory/list/withChildren |
| Product management routes | servizio o API |  | Product management |  | Creates and updates a product with its prices, stock units, attribute values and relations, lists products and switches their review, publish, recommend, new and delete status. | mall-admin/src/main/java/com/macro/mall/controller/PmsProductController.java, mall-admin/src/main/java/com/macro/mall/service/PmsProductService.java, mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductServiceImpl.java | `[{"at": "mall-admin/src/main/java/com/macro/mall/controller/PmsProductController.java:24", "has": "/product"}]` |  |  |  |  |  |  | POST /product/create, GET /product/updateInfo/{id}, POST /product/update/{id}, GET /product/list, GET /product/simpleList, POST /product/update/verifyStatus, POST /product/update/publishStatus, POST /product/update/recommendStatus, POST /product/update/newStatus, POST /product/update/deleteStatus |
| Stock unit management routes | servizio o API |  | Product management |  | Lists the stock units (SKU) of a product and updates them in a batch. | mall-admin/src/main/java/com/macro/mall/controller/PmsSkuStockController.java, mall-admin/src/main/java/com/macro/mall/service/PmsSkuStockService.java, mall-admin/src/main/java/com/macro/mall/service/impl/PmsSkuStockServiceImpl.java | `[{"at": "mall-admin/src/main/java/com/macro/mall/controller/PmsSkuStockController.java:20", "has": "/sku"}]` |  |  |  |  |  |  | GET /sku/{pid}, POST /sku/update/{pid} |
| Company address routes | servizio o API |  | Order management |  | Lists the shop's own shipping and return addresses. | mall-admin/src/main/java/com/macro/mall/controller/OmsCompanyAddressController.java, mall-admin/src/main/java/com/macro/mall/service/OmsCompanyAddressService.java, mall-admin/src/main/java/com/macro/mall/service/impl/OmsCompanyAddressServiceImpl.java | `[{"at": "mall-admin/src/main/java/com/macro/mall/controller/OmsCompanyAddressController.java:22", "has": "/companyAddress"}]` |  |  |  |  |  |  | GET /companyAddress/list |
| Order management routes | servizio o API |  | Order management |  | Lists orders and their detail, ships and closes them in a batch, deletes them, and changes the receiver, the amounts and the note, recording each operation. | mall-admin/src/main/java/com/macro/mall/controller/OmsOrderController.java, mall-admin/src/main/java/com/macro/mall/service/OmsOrderService.java, mall-admin/src/main/java/com/macro/mall/service/impl/OmsOrderServiceImpl.java | `[{"at": "mall-admin/src/main/java/com/macro/mall/controller/OmsOrderController.java:22", "has": "/order"}]` |  |  |  |  |  |  | GET /order/list, POST /order/update/delivery, POST /order/update/close, POST /order/delete, GET /order/{id}, POST /order/update/receiverInfo, POST /order/update/moneyInfo, POST /order/update/note |
| Return request management routes | servizio o API |  | Order management |  | Lists the members' return requests, shows one, deletes them and changes their status (confirmed, received, refused). | mall-admin/src/main/java/com/macro/mall/controller/OmsOrderReturnApplyController.java, mall-admin/src/main/java/com/macro/mall/service/OmsOrderReturnApplyService.java, mall-admin/src/main/java/com/macro/mall/service/impl/OmsOrderReturnApplyServiceImpl.java | `[{"at": "mall-admin/src/main/java/com/macro/mall/controller/OmsOrderReturnApplyController.java:24", "has": "/returnApply"}]` |  |  |  |  |  |  | GET /returnApply/list, POST /returnApply/delete, GET /returnApply/{id}, POST /returnApply/update/status/{id} |
| Return reason routes | servizio o API |  | Order management |  | Maintains the list of reasons a member can choose for a return. | mall-admin/src/main/java/com/macro/mall/controller/OmsOrderReturnReasonController.java, mall-admin/src/main/java/com/macro/mall/service/OmsOrderReturnReasonService.java, mall-admin/src/main/java/com/macro/mall/service/impl/OmsOrderReturnReasonServiceImpl.java | `[{"at": "mall-admin/src/main/java/com/macro/mall/controller/OmsOrderReturnReasonController.java:21", "has": "/returnReason"}]` |  |  |  |  |  |  | POST /returnReason/create, POST /returnReason/update/{id}, POST /returnReason/delete, GET /returnReason/list, GET /returnReason/{id}, POST /returnReason/update/status |
| Order setting routes | servizio o API |  | Order management |  | Reads and updates the time limits of an order: payment timeout, automatic receipt, automatic completion. | mall-admin/src/main/java/com/macro/mall/controller/OmsOrderSettingController.java, mall-admin/src/main/java/com/macro/mall/service/OmsOrderSettingService.java, mall-admin/src/main/java/com/macro/mall/service/impl/OmsOrderSettingServiceImpl.java | `[{"at": "mall-admin/src/main/java/com/macro/mall/controller/OmsOrderSettingController.java:18", "has": "/orderSetting"}]` |  |  |  |  |  |  | GET /orderSetting/{id}, POST /orderSetting/update/{id} |
| Coupon management routes | servizio o API |  | Promotion management |  | Creates, updates, deletes and lists coupons with the products and categories they apply to. | mall-admin/src/main/java/com/macro/mall/controller/SmsCouponController.java, mall-admin/src/main/java/com/macro/mall/service/SmsCouponService.java, mall-admin/src/main/java/com/macro/mall/service/impl/SmsCouponServiceImpl.java | `[{"at": "mall-admin/src/main/java/com/macro/mall/controller/SmsCouponController.java:22", "has": "/coupon"}]` |  |  |  |  |  |  | POST /coupon/create, POST /coupon/delete/{id}, POST /coupon/update/{id}, GET /coupon/list, GET /coupon/{id} |
| Coupon history routes | servizio o API |  | Promotion management |  | Lists who claimed and used a coupon. | mall-admin/src/main/java/com/macro/mall/controller/SmsCouponHistoryController.java, mall-admin/src/main/java/com/macro/mall/service/SmsCouponHistoryService.java, mall-admin/src/main/java/com/macro/mall/service/impl/SmsCouponHistoryServiceImpl.java | `[{"at": "mall-admin/src/main/java/com/macro/mall/controller/SmsCouponHistoryController.java:24", "has": "/couponHistory"}]` |  |  |  |  |  |  | GET /couponHistory/list |
| Flash promotion routes | servizio o API |  | Promotion management |  | Creates, updates, deletes and lists flash promotions and switches them on and off. | mall-admin/src/main/java/com/macro/mall/controller/SmsFlashPromotionController.java, mall-admin/src/main/java/com/macro/mall/service/SmsFlashPromotionService.java, mall-admin/src/main/java/com/macro/mall/service/impl/SmsFlashPromotionServiceImpl.java | `[{"at": "mall-admin/src/main/java/com/macro/mall/controller/SmsFlashPromotionController.java:21", "has": "/flash"}]` |  |  |  |  |  |  | POST /flash/create, POST /flash/update/{id}, POST /flash/delete/{id}, POST /flash/update/status/{id}, GET /flash/{id}, GET /flash/list |
| Flash promotion product routes | servizio o API |  | Promotion management |  | Attaches products to a session of a flash promotion with their price and quantity. | mall-admin/src/main/java/com/macro/mall/controller/SmsFlashPromotionProductRelationController.java, mall-admin/src/main/java/com/macro/mall/service/SmsFlashPromotionProductRelationService.java, mall-admin/src/main/java/com/macro/mall/service/impl/SmsFlashPromotionProductRelationServiceImpl.java | `[{"at": "mall-admin/src/main/java/com/macro/mall/controller/SmsFlashPromotionProductRelationController.java:22", "has": "/flashProductRelation"}]` |  |  |  |  |  |  | POST /flashProductRelation/create, POST /flashProductRelation/update/{id}, POST /flashProductRelation/delete/{id}, GET /flashProductRelation/{id}, GET /flashProductRelation/list |
| Flash promotion session routes | servizio o API |  | Promotion management |  | Maintains the daily time slots of the flash promotions. | mall-admin/src/main/java/com/macro/mall/controller/SmsFlashPromotionSessionController.java, mall-admin/src/main/java/com/macro/mall/service/SmsFlashPromotionSessionService.java, mall-admin/src/main/java/com/macro/mall/service/impl/SmsFlashPromotionSessionServiceImpl.java | `[{"at": "mall-admin/src/main/java/com/macro/mall/controller/SmsFlashPromotionSessionController.java:21", "has": "/flashSession"}]` |  |  |  |  |  |  | POST /flashSession/create, POST /flashSession/update/{id}, POST /flashSession/update/status/{id}, POST /flashSession/delete/{id}, GET /flashSession/{id}, GET /flashSession/list, GET /flashSession/selectList |
| Home advertisement routes | servizio o API |  | Promotion management |  | Maintains the carousel advertisements of the shop's home page. | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeAdvertiseController.java, mall-admin/src/main/java/com/macro/mall/service/SmsHomeAdvertiseService.java, mall-admin/src/main/java/com/macro/mall/service/impl/SmsHomeAdvertiseServiceImpl.java | `[{"at": "mall-admin/src/main/java/com/macro/mall/controller/SmsHomeAdvertiseController.java:21", "has": "/home/advertise"}]` |  |  |  |  |  |  | POST /home/advertise/create, POST /home/advertise/delete, POST /home/advertise/update/status/{id}, GET /home/advertise/{id}, POST /home/advertise/update/{id}, GET /home/advertise/list |
| Home brand recommendation routes | servizio o API |  | Promotion management |  | Chooses and orders the brands recommended on the home page. | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeBrandController.java, mall-admin/src/main/java/com/macro/mall/service/SmsHomeBrandService.java, mall-admin/src/main/java/com/macro/mall/service/impl/SmsHomeBrandServiceImpl.java | `[{"at": "mall-admin/src/main/java/com/macro/mall/controller/SmsHomeBrandController.java:21", "has": "/home/brand"}]` |  |  |  |  |  |  | POST /home/brand/create, POST /home/brand/update/sort/{id}, POST /home/brand/delete, POST /home/brand/update/recommendStatus, GET /home/brand/list |
| Home new product routes | servizio o API |  | Promotion management |  | Chooses and orders the new products shown on the home page. | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeNewProductController.java, mall-admin/src/main/java/com/macro/mall/service/SmsHomeNewProductService.java, mall-admin/src/main/java/com/macro/mall/service/impl/SmsHomeNewProductServiceImpl.java | `[{"at": "mall-admin/src/main/java/com/macro/mall/controller/SmsHomeNewProductController.java:21", "has": "/home/newProduct"}]` |  |  |  |  |  |  | POST /home/newProduct/create, POST /home/newProduct/update/sort/{id}, POST /home/newProduct/delete, POST /home/newProduct/update/recommendStatus, GET /home/newProduct/list |
| Home popular product routes | servizio o API |  | Promotion management |  | Chooses and orders the popular products recommended on the home page. | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeRecommendProductController.java, mall-admin/src/main/java/com/macro/mall/service/SmsHomeRecommendProductService.java, mall-admin/src/main/java/com/macro/mall/service/impl/SmsHomeRecommendProductServiceImpl.java | `[{"at": "mall-admin/src/main/java/com/macro/mall/controller/SmsHomeRecommendProductController.java:21", "has": "/home/recommendProduct"}]` |  |  |  |  |  |  | POST /home/recommendProduct/create, POST /home/recommendProduct/update/sort/{id}, POST /home/recommendProduct/delete, POST /home/recommendProduct/update/recommendStatus, GET /home/recommendProduct/list |
| Home subject recommendation routes | servizio o API |  | Promotion management |  | Chooses and orders the subjects recommended on the home page. | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeRecommendSubjectController.java, mall-admin/src/main/java/com/macro/mall/service/SmsHomeRecommendSubjectService.java, mall-admin/src/main/java/com/macro/mall/service/impl/SmsHomeRecommendSubjectServiceImpl.java | `[{"at": "mall-admin/src/main/java/com/macro/mall/controller/SmsHomeRecommendSubjectController.java:21", "has": "/home/recommendSubject"}]` |  |  |  |  |  |  | POST /home/recommendSubject/create, POST /home/recommendSubject/update/sort/{id}, POST /home/recommendSubject/delete, POST /home/recommendSubject/update/recommendStatus, GET /home/recommendSubject/list |
| Preference area routes | servizio o API |  | Content management |  | Lists the preference areas a product can be attached to. | mall-admin/src/main/java/com/macro/mall/controller/CmsPrefrenceAreaController.java, mall-admin/src/main/java/com/macro/mall/service/CmsPrefrenceAreaService.java, mall-admin/src/main/java/com/macro/mall/service/impl/CmsPrefrenceAreaServiceImpl.java | `[{"at": "mall-admin/src/main/java/com/macro/mall/controller/CmsPrefrenceAreaController.java:22", "has": "/prefrenceArea"}]` |  |  |  |  |  |  | GET /prefrenceArea/listAll |
| Subject routes | servizio o API |  | Content management |  | Lists the subjects (editorial collections of products), all or by name. | mall-admin/src/main/java/com/macro/mall/controller/CmsSubjectController.java, mall-admin/src/main/java/com/macro/mall/service/CmsSubjectService.java, mall-admin/src/main/java/com/macro/mall/service/impl/CmsSubjectServiceImpl.java | `[{"at": "mall-admin/src/main/java/com/macro/mall/controller/CmsSubjectController.java:24", "has": "/subject"}]` |  |  |  |  |  |  | GET /subject/listAll, GET /subject/list |
| Administrator routes | servizio o API |  | Staff and permission management |  | Registers and signs in an administrator, refreshes the token, returns the signed-in administrator with menus and roles, and maintains staff accounts and their roles; it holds the cache of administrators and of their resource lists. | mall-admin/src/main/java/com/macro/mall/controller/UmsAdminController.java, mall-admin/src/main/java/com/macro/mall/service/UmsAdminService.java, mall-admin/src/main/java/com/macro/mall/service/impl/UmsAdminServiceImpl.java, mall-admin/src/main/java/com/macro/mall/service/UmsAdminCacheService.java, mall-admin/src/main/java/com/macro/mall/service/impl/UmsAdminCacheServiceImpl.java, mall-admin/src/main/java/com/macro/mall/bo/AdminUserDetails.java, mall-admin/src/main/java/com/macro/mall/config/MallSecurityConfig.java | `[{"at": "mall-admin/src/main/java/com/macro/mall/controller/UmsAdminController.java:35", "has": "/admin"}]` |  |  |  |  |  |  | POST /admin/register, POST /admin/login, GET /admin/refreshToken, GET /admin/info, POST /admin/logout, GET /admin/list, GET /admin/{id}, POST /admin/update/{id}, POST /admin/updatePassword, POST /admin/delete/{id}, POST /admin/updateStatus/{id}, POST /admin/role/update, GET /admin/role/{adminId} |
| Member level routes | servizio o API |  | Staff and permission management |  | Lists the member levels. | mall-admin/src/main/java/com/macro/mall/controller/UmsMemberLevelController.java, mall-admin/src/main/java/com/macro/mall/service/UmsMemberLevelService.java, mall-admin/src/main/java/com/macro/mall/service/impl/UmsMemberLevelServiceImpl.java | `[{"at": "mall-admin/src/main/java/com/macro/mall/controller/UmsMemberLevelController.java:23", "has": "/memberLevel"}]` |  |  |  |  |  |  | GET /memberLevel/list |
| Menu routes | servizio o API |  | Staff and permission management |  | Maintains the tree of back-office menus. | mall-admin/src/main/java/com/macro/mall/controller/UmsMenuController.java, mall-admin/src/main/java/com/macro/mall/service/UmsMenuService.java, mall-admin/src/main/java/com/macro/mall/service/impl/UmsMenuServiceImpl.java | `[{"at": "mall-admin/src/main/java/com/macro/mall/controller/UmsMenuController.java:22", "has": "/menu"}]` |  |  |  |  |  |  | POST /menu/create, POST /menu/update/{id}, GET /menu/{id}, POST /menu/delete/{id}, GET /menu/list/{parentId}, GET /menu/treeList, POST /menu/updateHidden/{id} |
| Resource category routes | servizio o API |  | Staff and permission management |  | Maintains the categories of the back-office resources. | mall-admin/src/main/java/com/macro/mall/controller/UmsResourceCategoryController.java, mall-admin/src/main/java/com/macro/mall/service/UmsResourceCategoryService.java, mall-admin/src/main/java/com/macro/mall/service/impl/UmsResourceCategoryServiceImpl.java | `[{"at": "mall-admin/src/main/java/com/macro/mall/controller/UmsResourceCategoryController.java:20", "has": "/resourceCategory"}]` |  |  |  |  |  |  | GET /resourceCategory/listAll, POST /resourceCategory/create, POST /resourceCategory/update/{id}, POST /resourceCategory/delete/{id} |
| Resource routes | servizio o API |  | Staff and permission management |  | Maintains the resources, the URL patterns the permission check matches a request against; any change clears the loaded rules, which are read again at the next check, and an update or a deletion also drops the cached resource lists. | mall-admin/src/main/java/com/macro/mall/controller/UmsResourceController.java, mall-admin/src/main/java/com/macro/mall/service/UmsResourceService.java, mall-admin/src/main/java/com/macro/mall/service/impl/UmsResourceServiceImpl.java | `[{"at": "mall-admin/src/main/java/com/macro/mall/controller/UmsResourceController.java:22", "has": "/resource"}]` |  |  |  |  |  |  | POST /resource/create, POST /resource/update/{id}, GET /resource/{id}, POST /resource/delete/{id}, GET /resource/list, GET /resource/listAll |
| Role routes | servizio o API |  | Staff and permission management |  | Maintains the roles and assigns them menus and resources. | mall-admin/src/main/java/com/macro/mall/controller/UmsRoleController.java, mall-admin/src/main/java/com/macro/mall/service/UmsRoleService.java, mall-admin/src/main/java/com/macro/mall/service/impl/UmsRoleServiceImpl.java | `[{"at": "mall-admin/src/main/java/com/macro/mall/controller/UmsRoleController.java:21", "has": "/role"}]` |  |  |  |  |  |  | POST /role/create, POST /role/update/{id}, POST /role/delete, GET /role/listAll, GET /role/list, POST /role/updateStatus/{id}, GET /role/listMenu/{roleId}, GET /role/listResource/{roleId}, POST /role/allocMenu, POST /role/allocResource |
| MinIO upload routes | servizio o API |  | File upload |  | Stores an uploaded file in the MinIO bucket, creating the bucket with a public read policy when it is missing, and deletes an object. | mall-admin/src/main/java/com/macro/mall/controller/MinioController.java, mall-admin/src/main/java/com/macro/mall/dto/MinioUploadDto.java, mall-admin/src/main/java/com/macro/mall/dto/BucketPolicyConfigDto.java | `[{"at": "mall-admin/src/main/java/com/macro/mall/controller/MinioController.java:74", "has": "minioClient.putObject(putObjectArgs)"}]` |  |  |  |  |  |  | POST /minio/upload, POST /minio/delete |
| Aliyun OSS upload routes | servizio o API |  | File upload |  | Signs the policy a browser needs to upload a file straight to Aliyun OSS and answers the callback the service sends after the upload. | mall-admin/src/main/java/com/macro/mall/controller/OssController.java, mall-admin/src/main/java/com/macro/mall/service/OssService.java, mall-admin/src/main/java/com/macro/mall/service/impl/OssServiceImpl.java, mall-admin/src/main/java/com/macro/mall/config/OssConfig.java | `[{"at": "mall-admin/src/main/java/com/macro/mall/service/impl/OssServiceImpl.java:74", "has": "ossClient.calculatePostSignature(postPolicy)"}]` |  |  |  |  |  |  | GET /aliyun/oss/policy, POST /aliyun/oss/callback |
| Member account routes | servizio o API |  | Portal API |  | Registers a member with a verification code, signs a member in, issues the verification code, resets the password and refreshes the token; it holds the cache of members. | mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberController.java, mall-portal/src/main/java/com/macro/mall/portal/service/UmsMemberService.java, mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberServiceImpl.java, mall-portal/src/main/java/com/macro/mall/portal/service/UmsMemberCacheService.java, mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberCacheServiceImpl.java, mall-portal/src/main/java/com/macro/mall/portal/domain/MemberDetails.java, mall-portal/src/main/java/com/macro/mall/portal/config/MallSecurityConfig.java | `[{"at": "mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberController.java:27", "has": "/sso"}]` |  |  |  |  |  |  | POST /sso/register, POST /sso/login, GET /sso/info, GET /sso/getAuthCode, POST /sso/updatePassword, GET /sso/refreshToken |
| Home content routes | servizio o API |  | Portal API |  | Returns what the shop's home page shows: advertisements, recommended brands, the current flash promotion, new and popular products, subjects, and the paged lists behind them. | mall-portal/src/main/java/com/macro/mall/portal/controller/HomeController.java, mall-portal/src/main/java/com/macro/mall/portal/service/HomeService.java, mall-portal/src/main/java/com/macro/mall/portal/service/impl/HomeServiceImpl.java, mall-portal/src/main/java/com/macro/mall/portal/dao/HomeDao.java, mall-portal/src/main/resources/dao/HomeDao.xml | `[{"at": "mall-portal/src/main/java/com/macro/mall/portal/controller/HomeController.java:23", "has": "/home"}]` |  |  |  |  |  |  | GET /home/content, GET /home/recommendProductList, GET /home/productCateList/{parentId}, GET /home/subjectList, GET /home/hotProductList, GET /home/newProductList |
| Product browsing routes | servizio o API |  | Portal API |  | Searches the published products in MySQL by keyword, brand and category, returns the category tree and the detail of a product with its stock units, promotions and coupons. | mall-portal/src/main/java/com/macro/mall/portal/controller/PmsPortalProductController.java, mall-portal/src/main/java/com/macro/mall/portal/service/PmsPortalProductService.java, mall-portal/src/main/java/com/macro/mall/portal/service/impl/PmsPortalProductServiceImpl.java, mall-portal/src/main/java/com/macro/mall/portal/dao/PortalProductDao.java, mall-portal/src/main/resources/dao/PortalProductDao.xml | `[{"at": "mall-portal/src/main/java/com/macro/mall/portal/controller/PmsPortalProductController.java:26", "has": "/product"}]` |  |  |  |  |  |  | GET /product/search, GET /product/categoryTreeList, GET /product/detail/{id} |
| Brand browsing routes | servizio o API |  | Portal API |  | Returns the recommended brands, the detail of a brand and its products. | mall-portal/src/main/java/com/macro/mall/portal/controller/PmsPortalBrandController.java, mall-portal/src/main/java/com/macro/mall/portal/service/PmsPortalBrandService.java, mall-portal/src/main/java/com/macro/mall/portal/service/impl/PmsPortalBrandServiceImpl.java | `[{"at": "mall-portal/src/main/java/com/macro/mall/portal/controller/PmsPortalBrandController.java:22", "has": "/brand"}]` |  |  |  |  |  |  | GET /brand/recommendList, GET /brand/detail/{brandId}, GET /brand/productList |
| Cart routes | servizio o API |  | Portal API |  | Adds a product to the member's cart, lists the cart with or without the promotions that apply, and changes quantity, specification or content. | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsCartItemController.java, mall-portal/src/main/java/com/macro/mall/portal/service/OmsCartItemService.java, mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsCartItemServiceImpl.java, mall-portal/src/main/java/com/macro/mall/portal/service/OmsPromotionService.java, mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPromotionServiceImpl.java | `[{"at": "mall-portal/src/main/java/com/macro/mall/portal/controller/OmsCartItemController.java:23", "has": "/cart"}]` |  |  |  |  |  |  | POST /cart/add, GET /cart/list, GET /cart/list/promotion, GET /cart/update/quantity, GET /cart/getProduct/{productId}, POST /cart/update/attr, POST /cart/delete, POST /cart/clear |
| Member order routes | servizio o API |  | Portal API |  | Prepares and places an order from the cart, marks it paid, cancels it (by the member, when the delayed message arrives, or all the expired ones), schedules the delayed cancellation, confirms the receipt, lists and deletes the member's orders. | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsPortalOrderController.java, mall-portal/src/main/java/com/macro/mall/portal/service/OmsPortalOrderService.java, mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java, mall-portal/src/main/java/com/macro/mall/portal/dao/PortalOrderDao.java, mall-portal/src/main/java/com/macro/mall/portal/dao/PortalOrderItemDao.java, mall-portal/src/main/resources/dao/PortalOrderDao.xml, mall-portal/src/main/resources/dao/PortalOrderItemDao.xml | `[{"at": "mall-portal/src/main/java/com/macro/mall/portal/controller/OmsPortalOrderController.java:27", "has": "/order"}]` |  |  |  |  |  |  | POST /order/generateConfirmOrder, POST /order/generateOrder, POST /order/paySuccess, POST /order/cancelTimeOutOrder, POST /order/cancelOrder, GET /order/list, GET /order/detail/{orderId}, POST /order/cancelUserOrder, POST /order/confirmReceiveOrder, POST /order/deleteOrder |
| Return request submission route | servizio o API |  | Portal API |  | Records a member's request to return the goods of an order. | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsPortalOrderReturnApplyController.java, mall-portal/src/main/java/com/macro/mall/portal/service/OmsPortalOrderReturnApplyService.java, mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderReturnApplyServiceImpl.java | `[{"at": "mall-portal/src/main/java/com/macro/mall/portal/controller/OmsPortalOrderReturnApplyController.java:21", "has": "/returnApply"}]` |  |  |  |  |  |  | POST /returnApply/create |
| Alipay payment routes | servizio o API |  | Portal API |  | Returns the signed Alipay payment form for an order (desktop or mobile web), receives Alipay's asynchronous notification and queries the state of a trade. | mall-portal/src/main/java/com/macro/mall/portal/controller/AlipayController.java, mall-portal/src/main/java/com/macro/mall/portal/service/AlipayService.java, mall-portal/src/main/java/com/macro/mall/portal/service/impl/AlipayServiceImpl.java, mall-portal/src/main/java/com/macro/mall/portal/config/AlipayConfig.java, mall-portal/src/main/java/com/macro/mall/portal/config/AlipayClientConfig.java, mall-portal/src/main/java/com/macro/mall/portal/domain/AliPayParam.java | `[{"at": "mall-portal/src/main/java/com/macro/mall/portal/controller/AlipayController.java:29", "has": "/alipay"}]` |  |  |  |  |  |  | GET /alipay/pay, GET /alipay/webPay, POST /alipay/notify, GET /alipay/query |
| Brand follow routes | servizio o API |  | Portal API |  | Lets a member follow and unfollow a brand and list the followed brands. | mall-portal/src/main/java/com/macro/mall/portal/controller/MemberAttentionController.java, mall-portal/src/main/java/com/macro/mall/portal/service/MemberAttentionService.java, mall-portal/src/main/java/com/macro/mall/portal/service/impl/MemberAttentionServiceImpl.java | `[{"at": "mall-portal/src/main/java/com/macro/mall/portal/controller/MemberAttentionController.java:20", "has": "/member/attention"}]` |  |  |  |  |  |  | POST /member/attention/add, POST /member/attention/delete, GET /member/attention/list, GET /member/attention/detail, POST /member/attention/clear |
| Product favorite routes | servizio o API |  | Portal API |  | Lets a member save a product as a favorite, remove it and list the favorites. | mall-portal/src/main/java/com/macro/mall/portal/controller/MemberProductCollectionController.java, mall-portal/src/main/java/com/macro/mall/portal/service/MemberCollectionService.java, mall-portal/src/main/java/com/macro/mall/portal/service/impl/MemberCollectionServiceImpl.java | `[{"at": "mall-portal/src/main/java/com/macro/mall/portal/controller/MemberProductCollectionController.java:20", "has": "/member/productCollection"}]` |  |  |  |  |  |  | POST /member/productCollection/add, POST /member/productCollection/delete, GET /member/productCollection/list, GET /member/productCollection/detail, POST /member/productCollection/clear |
| Browsing history routes | servizio o API |  | Portal API |  | Records the products a member viewed, lists them and deletes them. | mall-portal/src/main/java/com/macro/mall/portal/controller/MemberReadHistoryController.java, mall-portal/src/main/java/com/macro/mall/portal/service/MemberReadHistoryService.java, mall-portal/src/main/java/com/macro/mall/portal/service/impl/MemberReadHistoryServiceImpl.java | `[{"at": "mall-portal/src/main/java/com/macro/mall/portal/controller/MemberReadHistoryController.java:22", "has": "/member/readHistory"}]` |  |  |  |  |  |  | POST /member/readHistory/create, POST /member/readHistory/delete, POST /member/readHistory/clear, GET /member/readHistory/list |
| Member coupon routes | servizio o API |  | Portal API |  | Lets a member claim a coupon and lists the member's coupons, those usable for the cart and those of a product. | mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberCouponController.java, mall-portal/src/main/java/com/macro/mall/portal/service/UmsMemberCouponService.java, mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberCouponServiceImpl.java, mall-portal/src/main/java/com/macro/mall/portal/dao/SmsCouponHistoryDao.java, mall-portal/src/main/resources/dao/SmsCouponHistoryDao.xml | `[{"at": "mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberCouponController.java:28", "has": "/member/coupon"}]` |  |  |  |  |  |  | POST /member/coupon/add/{couponId}, GET /member/coupon/listHistory, GET /member/coupon/list, GET /member/coupon/list/cart/{type}, GET /member/coupon/listByProduct/{productId} |
| Shipping address routes | servizio o API |  | Portal API |  | Maintains the member's shipping addresses. | mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberReceiveAddressController.java, mall-portal/src/main/java/com/macro/mall/portal/service/UmsMemberReceiveAddressService.java, mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberReceiveAddressServiceImpl.java | `[{"at": "mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberReceiveAddressController.java:20", "has": "/member/address"}]` |  |  |  |  |  |  | POST /member/address/add, POST /member/address/delete/{id}, POST /member/address/update/{id}, GET /member/address/list, GET /member/address/{id} |
| Order cancellation queue | coda |  | Portal API | RabbitMQ | The sender and the listener of the delayed cancellation: a message waits in mall.order.cancel.ttl for the payment timeout, is dead-lettered to mall.order.cancel and the listener cancels the order. | mall-portal/src/main/java/com/macro/mall/portal/component/CancelOrderSender.java, mall-portal/src/main/java/com/macro/mall/portal/component/CancelOrderReceiver.java, mall-portal/src/main/java/com/macro/mall/portal/config/RabbitMqConfig.java, mall-portal/src/main/java/com/macro/mall/portal/domain/QueueEnum.java | `[{"at": "mall-portal/src/main/java/com/macro/mall/portal/component/CancelOrderReceiver.java:16", "has": "@RabbitListener(queues"}, {"at": "mall-portal/src/main/java/com/macro/mall/portal/config/RabbitMqConfig.java:52", "has": "x-dead-letter-exchange"}]` |  |  |  |  |  |  |  |
| Portal API documentation | schermata |  | Portal API | Browser | The Swagger UI page of the Portal API, titled «mall front system», at /swagger-ui.html. | mall-portal/src/main/java/com/macro/mall/portal/config/SpringDocConfig.java | `[{"at": "mall-portal/src/main/resources/application.yml:42", "has": "path: /swagger-ui.html"}, {"at": "mall-portal/src/main/java/com/macro/mall/portal/config/SpringDocConfig.java:27", "has": "new Info().title("}]` |  |  |  |  |  |  | GET /swagger-ui.html, GET /v3/api-docs |
| Product search routes | servizio o API |  | Search API |  | Imports all products or one from MySQL into the index, deletes them from it, and searches the index: simple, with filters and sort, related products, and the brands, categories and attributes of a result. | mall-search/src/main/java/com/macro/mall/search/controller/EsProductController.java, mall-search/src/main/java/com/macro/mall/search/service/EsProductService.java, mall-search/src/main/java/com/macro/mall/search/service/impl/EsProductServiceImpl.java, mall-search/src/main/java/com/macro/mall/search/dao/EsProductDao.java, mall-search/src/main/resources/dao/EsProductDao.xml | `[{"at": "mall-search/src/main/java/com/macro/mall/search/controller/EsProductController.java:26", "has": "/esProduct"}]` |  |  |  |  |  |  | POST /esProduct/importAll, GET /esProduct/delete/{id}, POST /esProduct/delete/batch, POST /esProduct/create/{id}, GET /esProduct/search/simple, GET /esProduct/search, GET /esProduct/recommend/{id}, GET /esProduct/search/relate |
| Search API documentation | schermata |  | Search API | Browser | The Swagger UI page of the Search API, titled «mall search system», at /swagger-ui.html. | mall-search/src/main/java/com/macro/mall/search/config/SpringDocConfig.java | `[{"at": "mall-search/src/main/resources/application.yml:21", "has": "path: /swagger-ui.html"}, {"at": "mall-search/src/main/java/com/macro/mall/search/config/SpringDocConfig.java:22", "has": "new Info().title("}]` |  |  |  |  |  |  | GET /swagger-ui.html, GET /v3/api-docs |
| Demo brand routes | servizio o API |  | Demo application |  | Sample routes that list, create, update and delete brands straight on the generated mapper. | mall-demo/src/main/java/com/macro/mall/demo/controller/DemoController.java, mall-demo/src/main/java/com/macro/mall/demo/service/DemoService.java, mall-demo/src/main/java/com/macro/mall/demo/service/impl/DemoServiceImpl.java, mall-demo/src/main/java/com/macro/mall/demo/dto/PmsBrandDto.java | `[{"at": "mall-demo/src/main/java/com/macro/mall/demo/controller/DemoController.java:32", "has": "/brand/listAll"}]` |  |  |  |  |  |  | GET /brand/listAll, POST /brand/create, POST /brand/update/{id}, GET /brand/delete/{id}, GET /brand/list, GET /brand/{id} |
| RestTemplate demo routes | servizio o API |  | Demo application |  | Sample routes that forward a request to the Admin API with RestTemplate, in the several ways the client offers. | mall-demo/src/main/java/com/macro/mall/demo/controller/RestTemplateDemoController.java, mall-demo/src/main/java/com/macro/mall/demo/config/RestTemplateConfig.java | `[{"at": "mall-demo/src/main/java/com/macro/mall/demo/controller/RestTemplateDemoController.java:30", "has": "/template"}]` |  |  |  |  |  |  | GET /template/get/{id}, GET /template/get2/{id}, GET /template/get3/{id}, GET /template/get4/{id}, POST /template/post, POST /template/post2, POST /template/post3 |
| Demo API documentation | schermata |  | Demo application | Browser | The Swagger UI page of the demo application, titled «mall-demo system», at /swagger-ui.html. | mall-demo/src/main/java/com/macro/mall/demo/config/SpringDocConfig.java | `[{"at": "mall-demo/src/main/resources/application.yml:38", "has": "path: /swagger-ui.html"}, {"at": "mall-demo/src/main/java/com/macro/mall/demo/config/SpringDocConfig.java:27", "has": "new Info().title("}]` |  |  |  |  |  |  | GET /swagger-ui.html, GET /v3/api-docs |
| Security filter chain | autenticazione |  | Security module |  | The Spring Security configuration both servers share: the white list of paths open to everyone, stateless sessions, the JSON answers for a missing or insufficient authorization, and the place of the JWT filter. | mall-security/src/main/java/com/macro/mall/security/config/SecurityConfig.java, mall-security/src/main/java/com/macro/mall/security/config/CommonSecurityConfig.java, mall-security/src/main/java/com/macro/mall/security/config/IgnoreUrlsConfig.java, mall-security/src/main/java/com/macro/mall/security/component/RestAuthenticationEntryPoint.java, mall-security/src/main/java/com/macro/mall/security/component/RestfulAccessDeniedHandler.java | `[{"at": "mall-security/src/main/java/com/macro/mall/security/config/SecurityConfig.java:62", "has": "addFilterBefore(jwtAuthenticationTokenFilter"}]` |  |  |  |  |  |  |  |
| JWT authentication filter | autenticazione |  | Security module |  | Reads the bearer token of a request, takes the user name from it, loads the user and, when the token is valid, marks the request as authenticated; with it the utility that signs, reads and refreshes tokens. | mall-security/src/main/java/com/macro/mall/security/component/JwtAuthenticationTokenFilter.java, mall-security/src/main/java/com/macro/mall/security/util/JwtTokenUtil.java | `[{"at": "mall-security/src/main/java/com/macro/mall/security/component/JwtAuthenticationTokenFilter.java:25", "has": "extends OncePerRequestFilter"}]` |  |  |  |  |  |  |  |
| Dynamic permission check | autenticazione |  | Security module |  | Allows a request when the signed-in user holds a resource whose URL pattern matches the path; active only where a server supplies the rules, which the Admin API does from its resources. | mall-security/src/main/java/com/macro/mall/security/component/DynamicAuthorizationManager.java, mall-security/src/main/java/com/macro/mall/security/component/DynamicSecurityMetadataSource.java, mall-security/src/main/java/com/macro/mall/security/component/DynamicSecurityService.java | `[{"at": "mall-security/src/main/java/com/macro/mall/security/component/DynamicAuthorizationManager.java:26", "has": "implements AuthorizationManager<RequestAuthorizationContext>"}, {"at": "mall-security/src/main/java/com/macro/mall/security/config/CommonSecurityConfig.java:55", "has": "dynamicSecurityService"}]` |  |  |  |  |  |  |  |
| Cache failure guard | funzionalità |  | Security module |  | An aspect around every cache service: a failure of Redis is logged and the caller goes on without the cache, unless the method asks for the error. | mall-security/src/main/java/com/macro/mall/security/aspect/RedisCacheAspect.java, mall-security/src/main/java/com/macro/mall/security/annotation/CacheException.java | `[{"at": "mall-security/src/main/java/com/macro/mall/security/aspect/RedisCacheAspect.java:27", "has": "CacheService.*(..))"}]` |  |  |  |  |  |  |  |
| Request log aspect | funzionalità |  | Common module |  | An aspect around every controller method of the Admin, Portal and Search APIs (the demo application scans only its own package): it logs one record per request with user, address, parameters, result and time spent. | mall-common/src/main/java/com/macro/mall/common/log/WebLogAspect.java, mall-common/src/main/java/com/macro/mall/common/domain/WebLog.java | `[{"at": "mall-common/src/main/java/com/macro/mall/common/log/WebLogAspect.java:42", "has": "com.macro.mall.controller.*.*(..)"}]` |  |  |  |  |  |  |  |
| Error handling | funzionalità |  | Common module |  | The response envelope the JSON routes return and the handler that turns business, validation and SQL errors into it; the handler is active in the Admin, Portal and Search APIs, which scan the package com.macro.mall. | mall-common/src/main/java/com/macro/mall/common/exception, mall-common/src/main/java/com/macro/mall/common/api | `[{"at": "mall-common/src/main/java/com/macro/mall/common/exception/GlobalExceptionHandler.java:19", "has": "@ControllerAdvice"}]` |  |  |  |  |  |  |  |
| Log configuration | funzionalità |  | Common module |  | The Logback configuration of every server: the console, two rolling files and, when logstash.enableInnerLog is true, four TCP appenders to Logstash. | mall-common/src/main/resources/logback-spring.xml | `[{"at": "mall-common/src/main/resources/logback-spring.xml:74", "has": "LogstashTcpSocketAppender"}]` |  |  |  |  |  |  |  |
| Infrastructure stack definition | altro |  | Deployment |  | The Docker Compose file of the nine services the servers need (MySQL, Redis, Nginx, RabbitMQ, Elasticsearch, Logstash, Kibana, MongoDB, MinIO) and the Nginx configuration. | document/docker/docker-compose-env.yml, document/docker/nginx.conf | `[{"at": "document/docker/docker-compose-env.yml:3", "has": "mysql:"}]` |  |  |  |  |  |  |  |
| Application stack definition | altro |  | Deployment |  | The Docker Compose file of the three servers, from the images the Maven build makes, linked to the infrastructure containers by name. | document/docker/docker-compose-app.yml | `[{"at": "document/docker/docker-compose-app.yml:4", "has": "image: mall/mall-admin:1.0-SNAPSHOT"}]` |  |  |  |  |  |  |  |
| Container scripts | altro |  | Deployment |  | Shell scripts that stop, remove and start the container of a server, one of which also builds the image from a Dockerfile. | document/sh | `[{"at": "document/sh/mall-admin.sh:9", "has": "docker run -p 8080:8080"}]` |  |  |  |  |  |  |  |
| Logstash pipeline | altro |  | Deployment |  | The Logstash configuration: four TCP inputs, one per kind of log, and the output to daily Elasticsearch indices. | document/elk/logstash.conf | `[{"at": "document/elk/logstash.conf:47", "has": "mall-%{type}"}]` |  |  |  |  |  |  |  |
| Product data | entità |  | Relational database | Relational database | The 18 tables with the prefix pms: products, brands, categories, attributes and their values, stock units, tiered and member prices, albums, comments, review and operation records. | mall-mbg/src/main/java/com/macro/mall/model/PmsAlbum.java, mall-mbg/src/main/java/com/macro/mall/model/PmsAlbumPic.java, mall-mbg/src/main/java/com/macro/mall/model/PmsBrand.java, mall-mbg/src/main/java/com/macro/mall/model/PmsComment.java, mall-mbg/src/main/java/com/macro/mall/model/PmsCommentReplay.java, mall-mbg/src/main/java/com/macro/mall/model/PmsFeightTemplate.java, mall-mbg/src/main/java/com/macro/mall/model/PmsMemberPrice.java, mall-mbg/src/main/java/com/macro/mall/model/PmsProduct.java, mall-mbg/src/main/java/com/macro/mall/model/PmsProductAttribute.java, mall-mbg/src/main/java/com/macro/mall/model/PmsProductAttributeCategory.java, mall-mbg/src/main/java/com/macro/mall/model/PmsProductAttributeValue.java, mall-mbg/src/main/java/com/macro/mall/model/PmsProductCategory.java, mall-mbg/src/main/java/com/macro/mall/model/PmsProductCategoryAttributeRelation.java, mall-mbg/src/main/java/com/macro/mall/model/PmsProductFullReduction.java, mall-mbg/src/main/java/com/macro/mall/model/PmsProductLadder.java, mall-mbg/src/main/java/com/macro/mall/model/PmsProductOperateLog.java, mall-mbg/src/main/java/com/macro/mall/model/PmsProductVertifyRecord.java, mall-mbg/src/main/java/com/macro/mall/model/PmsSkuStock.java | `[{"at": "document/sql/mall.sql:1085", "has": "CREATE TABLE `pms_product`"}]` |  |  |  |  |  |  |  |
| Order data | entità |  | Relational database | Relational database | The 8 tables with the prefix oms: cart items, orders and their items, operation records, return requests and reasons, the shop's addresses and the order time limits. | mall-mbg/src/main/java/com/macro/mall/model/OmsCartItem.java, mall-mbg/src/main/java/com/macro/mall/model/OmsCompanyAddress.java, mall-mbg/src/main/java/com/macro/mall/model/OmsOrder.java, mall-mbg/src/main/java/com/macro/mall/model/OmsOrderItem.java, mall-mbg/src/main/java/com/macro/mall/model/OmsOrderOperateHistory.java, mall-mbg/src/main/java/com/macro/mall/model/OmsOrderReturnApply.java, mall-mbg/src/main/java/com/macro/mall/model/OmsOrderReturnReason.java, mall-mbg/src/main/java/com/macro/mall/model/OmsOrderSetting.java | `[{"at": "document/sql/mall.sql:444", "has": "CREATE TABLE `oms_order`"}]` |  |  |  |  |  |  |  |
| Promotion data | entità |  | Relational database | Relational database | The 13 tables with the prefix sms: coupons, who claimed them and what they apply to, flash promotions with their sessions and products, and what the home page recommends. | mall-mbg/src/main/java/com/macro/mall/model/SmsCoupon.java, mall-mbg/src/main/java/com/macro/mall/model/SmsCouponHistory.java, mall-mbg/src/main/java/com/macro/mall/model/SmsCouponProductCategoryRelation.java, mall-mbg/src/main/java/com/macro/mall/model/SmsCouponProductRelation.java, mall-mbg/src/main/java/com/macro/mall/model/SmsFlashPromotion.java, mall-mbg/src/main/java/com/macro/mall/model/SmsFlashPromotionLog.java, mall-mbg/src/main/java/com/macro/mall/model/SmsFlashPromotionProductRelation.java, mall-mbg/src/main/java/com/macro/mall/model/SmsFlashPromotionSession.java, mall-mbg/src/main/java/com/macro/mall/model/SmsHomeAdvertise.java, mall-mbg/src/main/java/com/macro/mall/model/SmsHomeBrand.java, mall-mbg/src/main/java/com/macro/mall/model/SmsHomeNewProduct.java, mall-mbg/src/main/java/com/macro/mall/model/SmsHomeRecommendProduct.java, mall-mbg/src/main/java/com/macro/mall/model/SmsHomeRecommendSubject.java | `[{"at": "document/sql/mall.sql:1779", "has": "CREATE TABLE `sms_coupon`"}]` |  |  |  |  |  |  |  |
| Member and staff data | entità |  | Relational database | Relational database | The 25 tables with the prefix ums: members with their levels, addresses, points and tags; administrators with their login records, roles, menus, resources and the relations between them. | mall-mbg/src/main/java/com/macro/mall/model/UmsAdmin.java, mall-mbg/src/main/java/com/macro/mall/model/UmsAdminLoginLog.java, mall-mbg/src/main/java/com/macro/mall/model/UmsAdminPermissionRelation.java, mall-mbg/src/main/java/com/macro/mall/model/UmsAdminRoleRelation.java, mall-mbg/src/main/java/com/macro/mall/model/UmsGrowthChangeHistory.java, mall-mbg/src/main/java/com/macro/mall/model/UmsIntegrationChangeHistory.java, mall-mbg/src/main/java/com/macro/mall/model/UmsIntegrationConsumeSetting.java, mall-mbg/src/main/java/com/macro/mall/model/UmsMember.java, mall-mbg/src/main/java/com/macro/mall/model/UmsMemberLevel.java, mall-mbg/src/main/java/com/macro/mall/model/UmsMemberLoginLog.java, mall-mbg/src/main/java/com/macro/mall/model/UmsMemberMemberTagRelation.java, mall-mbg/src/main/java/com/macro/mall/model/UmsMemberProductCategoryRelation.java, mall-mbg/src/main/java/com/macro/mall/model/UmsMemberReceiveAddress.java, mall-mbg/src/main/java/com/macro/mall/model/UmsMemberRuleSetting.java, mall-mbg/src/main/java/com/macro/mall/model/UmsMemberStatisticsInfo.java, mall-mbg/src/main/java/com/macro/mall/model/UmsMemberTag.java, mall-mbg/src/main/java/com/macro/mall/model/UmsMemberTask.java, mall-mbg/src/main/java/com/macro/mall/model/UmsMenu.java, mall-mbg/src/main/java/com/macro/mall/model/UmsPermission.java, mall-mbg/src/main/java/com/macro/mall/model/UmsResource.java, mall-mbg/src/main/java/com/macro/mall/model/UmsResourceCategory.java, mall-mbg/src/main/java/com/macro/mall/model/UmsRole.java, mall-mbg/src/main/java/com/macro/mall/model/UmsRoleMenuRelation.java, mall-mbg/src/main/java/com/macro/mall/model/UmsRolePermissionRelation.java, mall-mbg/src/main/java/com/macro/mall/model/UmsRoleResourceRelation.java | `[{"at": "document/sql/mall.sql:2712", "has": "CREATE TABLE `ums_member`"}, {"at": "document/sql/mall.sql:2156", "has": "CREATE TABLE `ums_admin`"}]` |  |  |  |  |  |  |  |
| Content data | entità |  | Relational database | Relational database | The 12 tables with the prefix cms: subjects, topics, help pages, preference areas, their categories, comments and relations to products, and member reports. | mall-mbg/src/main/java/com/macro/mall/model/CmsHelp.java, mall-mbg/src/main/java/com/macro/mall/model/CmsHelpCategory.java, mall-mbg/src/main/java/com/macro/mall/model/CmsMemberReport.java, mall-mbg/src/main/java/com/macro/mall/model/CmsPrefrenceArea.java, mall-mbg/src/main/java/com/macro/mall/model/CmsPrefrenceAreaProductRelation.java, mall-mbg/src/main/java/com/macro/mall/model/CmsSubject.java, mall-mbg/src/main/java/com/macro/mall/model/CmsSubjectCategory.java, mall-mbg/src/main/java/com/macro/mall/model/CmsSubjectComment.java, mall-mbg/src/main/java/com/macro/mall/model/CmsSubjectProductRelation.java, mall-mbg/src/main/java/com/macro/mall/model/CmsTopic.java, mall-mbg/src/main/java/com/macro/mall/model/CmsTopicCategory.java, mall-mbg/src/main/java/com/macro/mall/model/CmsTopicComment.java | `[{"at": "document/sql/mall.sql:126", "has": "CREATE TABLE `cms_subject`"}]` |  |  |  |  |  |  |  |
| Product | entità |  | Product data | Relational database | A product of the catalogue with its prices, stock, statuses and descriptions. | mall-mbg/src/main/java/com/macro/mall/model/PmsProduct.java, mall-mbg/src/main/java/com/macro/mall/mapper/PmsProductMapper.java, mall-mbg/src/main/resources/com/macro/mall/mapper/PmsProductMapper.xml, store:mysql/pms_product | `[{"at": "document/sql/mall.sql:1085", "has": "CREATE TABLE `pms_product`"}]` |  |  |  |  |  |  |  |
| Brand | entità |  | Product data | Relational database | A brand of products. | mall-mbg/src/main/java/com/macro/mall/model/PmsBrand.java, mall-mbg/src/main/java/com/macro/mall/mapper/PmsBrandMapper.java, mall-mbg/src/main/resources/com/macro/mall/mapper/PmsBrandMapper.xml, store:mysql/pms_brand | `[{"at": "document/sql/mall.sql:887", "has": "CREATE TABLE `pms_brand`"}]` |  |  |  |  |  |  |  |
| Product category | entità |  | Product data | Relational database | A category of the two-level product tree. | mall-mbg/src/main/java/com/macro/mall/model/PmsProductCategory.java, mall-mbg/src/main/java/com/macro/mall/mapper/PmsProductCategoryMapper.java, mall-mbg/src/main/resources/com/macro/mall/mapper/PmsProductCategoryMapper.xml, store:mysql/pms_product_category | `[{"at": "document/sql/mall.sql:1428", "has": "CREATE TABLE `pms_product_category`"}]` |  |  |  |  |  |  |  |
| Product attribute | entità |  | Product data | Relational database | A specification or parameter a product of a category can have. | mall-mbg/src/main/java/com/macro/mall/model/PmsProductAttribute.java, mall-mbg/src/main/java/com/macro/mall/mapper/PmsProductAttributeMapper.java, mall-mbg/src/main/resources/com/macro/mall/mapper/PmsProductAttributeMapper.xml, store:mysql/pms_product_attribute | `[{"at": "document/sql/mall.sql:1177", "has": "CREATE TABLE `pms_product_attribute`"}]` |  |  |  |  |  |  |  |
| Stock unit | entità |  | Product data | Relational database | A stock unit (SKU) of a product: its price, the stock and the stock locked by unpaid orders. | mall-mbg/src/main/java/com/macro/mall/model/PmsSkuStock.java, mall-mbg/src/main/java/com/macro/mall/mapper/PmsSkuStockMapper.java, mall-mbg/src/main/resources/com/macro/mall/mapper/PmsSkuStockMapper.xml, store:mysql/pms_sku_stock | `[{"at": "document/sql/mall.sql:1660", "has": "CREATE TABLE `pms_sku_stock`"}]` |  |  |  |  |  |  |  |
| Order | entità |  | Order data | Relational database | An order of a member: amounts, receiver, payment, status from waiting for payment to closed. | mall-mbg/src/main/java/com/macro/mall/model/OmsOrder.java, mall-mbg/src/main/java/com/macro/mall/mapper/OmsOrderMapper.java, mall-mbg/src/main/resources/com/macro/mall/mapper/OmsOrderMapper.xml, store:mysql/oms_order | `[{"at": "document/sql/mall.sql:444", "has": "CREATE TABLE `oms_order`"}]` |  |  |  |  |  |  |  |
| Order item | entità |  | Order data | Relational database | A product line of an order with the amounts of promotion, coupon and points spread on it. | mall-mbg/src/main/java/com/macro/mall/model/OmsOrderItem.java, mall-mbg/src/main/java/com/macro/mall/mapper/OmsOrderItemMapper.java, mall-mbg/src/main/resources/com/macro/mall/mapper/OmsOrderItemMapper.xml, store:mysql/oms_order_item | `[{"at": "document/sql/mall.sql:565", "has": "CREATE TABLE `oms_order_item`"}]` |  |  |  |  |  |  |  |
| Cart item | entità |  | Order data | Relational database | A product a member put in the cart. | mall-mbg/src/main/java/com/macro/mall/model/OmsCartItem.java, mall-mbg/src/main/java/com/macro/mall/mapper/OmsCartItemMapper.java, mall-mbg/src/main/resources/com/macro/mall/mapper/OmsCartItemMapper.xml, store:mysql/oms_cart_item | `[{"at": "document/sql/mall.sql:288", "has": "CREATE TABLE `oms_cart_item`"}]` |  |  |  |  |  |  |  |
| Return request | entità |  | Order data | Relational database | A member's request to return goods of an order, with its status. | mall-mbg/src/main/java/com/macro/mall/model/OmsOrderReturnApply.java, mall-mbg/src/main/java/com/macro/mall/mapper/OmsOrderReturnApplyMapper.java, mall-mbg/src/main/resources/com/macro/mall/mapper/OmsOrderReturnApplyMapper.xml, store:mysql/oms_order_return_apply | `[{"at": "document/sql/mall.sql:749", "has": "CREATE TABLE `oms_order_return_apply`"}]` |  |  |  |  |  |  |  |
| Order setting | entità |  | Order data | Relational database | The time limits of orders; the payment timeout decides when an unpaid order is cancelled. | mall-mbg/src/main/java/com/macro/mall/model/OmsOrderSetting.java, mall-mbg/src/main/java/com/macro/mall/mapper/OmsOrderSettingMapper.java, mall-mbg/src/main/resources/com/macro/mall/mapper/OmsOrderSettingMapper.xml, store:mysql/oms_order_setting | `[{"at": "document/sql/mall.sql:835", "has": "CREATE TABLE `oms_order_setting`"}]` |  |  |  |  |  |  |  |
| Order operation record | entità |  | Order data | Relational database | A line of the history of an order: who changed it, when and to which status. | mall-mbg/src/main/java/com/macro/mall/model/OmsOrderOperateHistory.java, mall-mbg/src/main/java/com/macro/mall/mapper/OmsOrderOperateHistoryMapper.java, mall-mbg/src/main/resources/com/macro/mall/mapper/OmsOrderOperateHistoryMapper.xml, store:mysql/oms_order_operate_history | `[{"at": "document/sql/mall.sql:692", "has": "CREATE TABLE `oms_order_operate_history`"}]` |  |  |  |  |  |  |  |
| Coupon | entità |  | Promotion data | Relational database | A coupon: amount, conditions, period, how many were issued and claimed. | mall-mbg/src/main/java/com/macro/mall/model/SmsCoupon.java, mall-mbg/src/main/java/com/macro/mall/mapper/SmsCouponMapper.java, mall-mbg/src/main/resources/com/macro/mall/mapper/SmsCouponMapper.xml, store:mysql/sms_coupon | `[{"at": "document/sql/mall.sql:1779", "has": "CREATE TABLE `sms_coupon`"}]` |  |  |  |  |  |  |  |
| Coupon claim | entità |  | Promotion data | Relational database | A coupon in the hands of a member: claimed, used on an order or expired. | mall-mbg/src/main/java/com/macro/mall/model/SmsCouponHistory.java, mall-mbg/src/main/java/com/macro/mall/mapper/SmsCouponHistoryMapper.java, mall-mbg/src/main/resources/com/macro/mall/mapper/SmsCouponHistoryMapper.xml, store:mysql/sms_coupon_history | `[{"at": "document/sql/mall.sql:1814", "has": "CREATE TABLE `sms_coupon_history`"}]` |  |  |  |  |  |  |  |
| Flash promotion | entità |  | Promotion data | Relational database | A flash promotion with its dates and status. | mall-mbg/src/main/java/com/macro/mall/model/SmsFlashPromotion.java, mall-mbg/src/main/java/com/macro/mall/mapper/SmsFlashPromotionMapper.java, mall-mbg/src/main/resources/com/macro/mall/mapper/SmsFlashPromotionMapper.xml, store:mysql/sms_flash_promotion | `[{"at": "document/sql/mall.sql:1894", "has": "CREATE TABLE `sms_flash_promotion`"}]` |  |  |  |  |  |  |  |
| Home advertisement | entità |  | Promotion data | Relational database | An advertisement of the home page carousel. | mall-mbg/src/main/java/com/macro/mall/model/SmsHomeAdvertise.java, mall-mbg/src/main/java/com/macro/mall/mapper/SmsHomeAdvertiseMapper.java, mall-mbg/src/main/resources/com/macro/mall/mapper/SmsHomeAdvertiseMapper.xml, store:mysql/sms_home_advertise | `[{"at": "document/sql/mall.sql:2024", "has": "CREATE TABLE `sms_home_advertise`"}]` |  |  |  |  |  |  |  |
| Member account | entità |  | Member and staff data | Relational database | A member of the shop: user name, hashed password, telephone, level, points. | mall-mbg/src/main/java/com/macro/mall/model/UmsMember.java, mall-mbg/src/main/java/com/macro/mall/mapper/UmsMemberMapper.java, mall-mbg/src/main/resources/com/macro/mall/mapper/UmsMemberMapper.xml, store:mysql/ums_member | `[{"at": "document/sql/mall.sql:2712", "has": "CREATE TABLE `ums_member`"}]` |  |  |  |  |  |  |  |
| Shipping address | entità |  | Member and staff data | Relational database | A shipping address of a member. | mall-mbg/src/main/java/com/macro/mall/model/UmsMemberReceiveAddress.java, mall-mbg/src/main/java/com/macro/mall/mapper/UmsMemberReceiveAddressMapper.java, mall-mbg/src/main/resources/com/macro/mall/mapper/UmsMemberReceiveAddressMapper.xml, store:mysql/ums_member_receive_address | `[{"at": "document/sql/mall.sql:2833", "has": "CREATE TABLE `ums_member_receive_address`"}]` |  |  |  |  |  |  |  |
| Member level | entità |  | Member and staff data | Relational database | A level of members; a new member gets the default one. | mall-mbg/src/main/java/com/macro/mall/model/UmsMemberLevel.java, mall-mbg/src/main/java/com/macro/mall/mapper/UmsMemberLevelMapper.java, mall-mbg/src/main/resources/com/macro/mall/mapper/UmsMemberLevelMapper.xml, store:mysql/ums_member_level | `[{"at": "document/sql/mall.sql:2755", "has": "CREATE TABLE `ums_member_level`"}]` |  |  |  |  |  |  |  |
| Points rule | entità |  | Member and staff data | Relational database | How many points make a unit of money, how much of an order they can pay and whether they go with a coupon. | mall-mbg/src/main/java/com/macro/mall/model/UmsIntegrationConsumeSetting.java, mall-mbg/src/main/java/com/macro/mall/mapper/UmsIntegrationConsumeSettingMapper.java, mall-mbg/src/main/resources/com/macro/mall/mapper/UmsIntegrationConsumeSettingMapper.xml, store:mysql/ums_integration_consume_setting | `[{"at": "document/sql/mall.sql:2694", "has": "CREATE TABLE `ums_integration_consume_setting`"}]` |  |  |  |  |  |  |  |
| Administrator account | entità |  | Member and staff data | Relational database | A staff account of the back office: user name, hashed password, status. | mall-mbg/src/main/java/com/macro/mall/model/UmsAdmin.java, mall-mbg/src/main/java/com/macro/mall/mapper/UmsAdminMapper.java, mall-mbg/src/main/resources/com/macro/mall/mapper/UmsAdminMapper.xml, store:mysql/ums_admin | `[{"at": "document/sql/mall.sql:2156", "has": "CREATE TABLE `ums_admin`"}]` |  |  |  |  |  |  |  |
| Administrator login record | entità |  | Member and staff data | Relational database | One sign-in of an administrator, with time and address. | mall-mbg/src/main/java/com/macro/mall/model/UmsAdminLoginLog.java, mall-mbg/src/main/java/com/macro/mall/mapper/UmsAdminLoginLogMapper.java, mall-mbg/src/main/resources/com/macro/mall/mapper/UmsAdminLoginLogMapper.xml, store:mysql/ums_admin_login_log | `[{"at": "document/sql/mall.sql:2186", "has": "CREATE TABLE `ums_admin_login_log`"}]` |  |  |  |  |  |  |  |
| Role | entità |  | Member and staff data | Relational database | A role of the staff with the menus and resources it grants. | mall-mbg/src/main/java/com/macro/mall/model/UmsRole.java, mall-mbg/src/main/java/com/macro/mall/mapper/UmsRoleMapper.java, mall-mbg/src/main/resources/com/macro/mall/mapper/UmsRoleMapper.xml, mall-mbg/src/main/java/com/macro/mall/mapper/UmsRoleResourceRelationMapper.java, mall-mbg/src/main/java/com/macro/mall/mapper/UmsRoleMenuRelationMapper.java, store:mysql/ums_role, store:mysql/ums_role_resource_relation, store:mysql/ums_role_menu_relation | `[{"at": "document/sql/mall.sql:3096", "has": "CREATE TABLE `ums_role`"}]` |  |  |  |  |  |  |  |
| Menu | entità |  | Member and staff data | Relational database | A menu entry of the back-office web application. | mall-mbg/src/main/java/com/macro/mall/model/UmsMenu.java, mall-mbg/src/main/java/com/macro/mall/mapper/UmsMenuMapper.java, mall-mbg/src/main/resources/com/macro/mall/mapper/UmsMenuMapper.xml, store:mysql/ums_menu | `[{"at": "document/sql/mall.sql:2940", "has": "CREATE TABLE `ums_menu`"}]` |  |  |  |  |  |  |  |
| Resource | entità |  | Member and staff data | Relational database | A URL pattern of the Admin API that a role can be allowed to call. | mall-mbg/src/main/java/com/macro/mall/model/UmsResource.java, mall-mbg/src/main/java/com/macro/mall/mapper/UmsResourceMapper.java, mall-mbg/src/main/resources/com/macro/mall/mapper/UmsResourceMapper.xml, store:mysql/ums_resource | `[{"at": "document/sql/mall.sql:3025", "has": "CREATE TABLE `ums_resource`"}]` |  |  |  |  |  |  |  |
| Subject | entità |  | Content data | Relational database | An editorial collection of products shown in the shop. | mall-mbg/src/main/java/com/macro/mall/model/CmsSubject.java, mall-mbg/src/main/java/com/macro/mall/mapper/CmsSubjectMapper.java, mall-mbg/src/main/resources/com/macro/mall/mapper/CmsSubjectMapper.xml, store:mysql/cms_subject | `[{"at": "document/sql/mall.sql:126", "has": "CREATE TABLE `cms_subject`"}]` |  |  |  |  |  |  |  |
| Preference area | entità |  | Content data | Relational database | A themed selection a product can belong to. | mall-mbg/src/main/java/com/macro/mall/model/CmsPrefrenceArea.java, mall-mbg/src/main/java/com/macro/mall/mapper/CmsPrefrenceAreaMapper.java, mall-mbg/src/main/resources/com/macro/mall/mapper/CmsPrefrenceAreaMapper.xml, store:mysql/cms_prefrence_area | `[{"at": "document/sql/mall.sql:81", "has": "CREATE TABLE `cms_prefrence_area`"}]` |  |  |  |  |  |  |  |
| Followed brand | entità |  | Member activity database | Member activity database | A brand a member follows, with a copy of its name, logo and city. | mall-portal/src/main/java/com/macro/mall/portal/domain/MemberBrandAttention.java, mall-portal/src/main/java/com/macro/mall/portal/repository/MemberBrandAttentionRepository.java, store:mongodb/memberBrandAttention | `[{"at": "mall-portal/src/main/java/com/macro/mall/portal/repository/MemberBrandAttentionRepository.java:12", "has": "extends MongoRepository<MemberBrandAttention, String>"}]` |  |  |  |  |  |  |  |
| Favorite product | entità |  | Member activity database | Member activity database | A product a member saved, with a copy of its name, picture and price. | mall-portal/src/main/java/com/macro/mall/portal/domain/MemberProductCollection.java, mall-portal/src/main/java/com/macro/mall/portal/repository/MemberProductCollectionRepository.java, store:mongodb/memberProductCollection | `[{"at": "mall-portal/src/main/java/com/macro/mall/portal/repository/MemberProductCollectionRepository.java:12", "has": "extends MongoRepository<MemberProductCollection, String>"}]` |  |  |  |  |  |  |  |
| Browsing history entry | entità |  | Member activity database | Member activity database | A product a member viewed, with the time and a copy of its name, picture and price. | mall-portal/src/main/java/com/macro/mall/portal/domain/MemberReadHistory.java, mall-portal/src/main/java/com/macro/mall/portal/repository/MemberReadHistoryRepository.java, store:mongodb/memberReadHistory | `[{"at": "mall-portal/src/main/java/com/macro/mall/portal/repository/MemberReadHistoryRepository.java:12", "has": "extends MongoRepository<MemberReadHistory, String>"}]` |  |  |  |  |  |  |  |
| Search product | entità |  | Product search index | Product search index | The copy of a product in the search index: names and keywords analysed for Chinese text, brand, category, price, sales and the nested attribute values. | mall-search/src/main/java/com/macro/mall/search/domain/EsProduct.java, mall-search/src/main/java/com/macro/mall/search/domain/EsProductAttributeValue.java, mall-search/src/main/java/com/macro/mall/search/repository/EsProductRepository.java, store:elasticsearch/pms | `[{"at": "mall-search/src/main/java/com/macro/mall/search/domain/EsProduct.java:21", "has": "@Document(indexName"}]` |  |  |  |  |  |  |  |
| Administrator cache entry | entità |  | Cache store | Cache store | The cached record of an administrator, key mall:ums:admin:<user name>, kept 24 hours. | mall-admin/src/main/java/com/macro/mall/service/impl/UmsAdminCacheServiceImpl.java::setAdmin, store:redis/mall:ums:admin | `[{"at": "mall-admin/src/main/java/com/macro/mall/service/impl/UmsAdminCacheServiceImpl.java:100", "has": "REDIS_KEY_ADMIN"}, {"at": "mall-admin/src/main/resources/application.yml:28", "has": "ums:admin"}]` |  |  |  |  |  |  |  |
| Resource list cache entry | entità |  | Cache store | Cache store | The cached list of the resources an administrator may call, key mall:ums:resourceList:<administrator id>, kept 24 hours. | mall-admin/src/main/java/com/macro/mall/service/impl/UmsAdminCacheServiceImpl.java::setResourceList, store:redis/mall:ums:resourceList | `[{"at": "mall-admin/src/main/java/com/macro/mall/service/impl/UmsAdminCacheServiceImpl.java:112", "has": "REDIS_KEY_RESOURCE_LIST"}, {"at": "mall-admin/src/main/resources/application.yml:29", "has": "ums:resourceList"}]` |  |  |  |  |  |  |  |
| Member cache entry | entità |  | Cache store | Cache store | The cached record of a member, key mall:ums:member:<user name>, kept 24 hours. | mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberCacheServiceImpl.java::setMember, store:redis/mall:ums:member | `[{"at": "mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberCacheServiceImpl.java:50", "has": "REDIS_KEY_MEMBER"}, {"at": "mall-portal/src/main/resources/application.yml:62", "has": "ums:member"}]` |  |  |  |  |  |  |  |
| Verification code | entità |  | Cache store | Cache store | The six-digit code issued for a telephone number, key mall:ums:authCode:<telephone>, kept 90 seconds. | mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberCacheServiceImpl.java::setAuthCode, store:redis/mall:ums:authCode | `[{"at": "mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberCacheServiceImpl.java:57", "has": "REDIS_KEY_AUTH_CODE"}, {"at": "mall-portal/src/main/resources/application.yml:60", "has": "ums:authCode"}]` |  |  |  |  |  |  |  |
| Order number counter | entità |  | Cache store | Cache store | The counter of the orders of a day, key mall:oms:orderId<date>, from which the order number is made. | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java::generateOrderSn, store:redis/mall:oms:orderId | `[{"at": "mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java:449", "has": "REDIS_KEY_ORDER_ID"}, {"at": "mall-portal/src/main/resources/application.yml:61", "has": "oms:orderId"}]` |  |  |  |  |  |  |  |

## 4. Flows

### Administrator sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Administrator, Admin web, Administrator routes, Administrator cache entry, Administrator account, Resource list cache entry, Member and staff data, JWT authentication filter, Administrator login record |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Administrator routes | POST /admin/login |

**Effects**

| node | what |
| --- | --- |
| Admin web | the administrator holds a bearer token |
| Administrator login record | the sign-in recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Admin web | user name and password | attiva | README.md:37 | mall-admin-web |
| 2 | Admin web | Administrator routes | user name and password | chiama | mall-admin/src/main/java/com/macro/mall/controller/UmsAdminController.java:58 | /login |
| 3 | Administrator cache entry | Administrator routes | administrator record by user name | legge | mall-admin/src/main/java/com/macro/mall/service/impl/UmsAdminServiceImpl.java:63 | getCacheService().getAdmin(username) |
| 4 | Administrator account | Administrator routes | administrator record, when the cache has none | legge | mall-admin/src/main/java/com/macro/mall/service/impl/UmsAdminServiceImpl.java:68 | adminMapper.selectByExample(example) |
| 5 | Administrator routes | Administrator cache entry | administrator record | scrive | mall-admin/src/main/java/com/macro/mall/service/impl/UmsAdminServiceImpl.java:72 | getCacheService().setAdmin(admin) |
| 6 | Resource list cache entry | Administrator routes | resources the administrator may call | legge | mall-admin/src/main/java/com/macro/mall/service/impl/UmsAdminServiceImpl.java:228 | getResourceList(adminId) |
| 7 | Member and staff data | Administrator routes | resources of the administrator's roles, when the cache has none | legge | mall-admin/src/main/java/com/macro/mall/service/impl/UmsAdminServiceImpl.java:233 | adminRoleRelationDao.getResourceList(adminId) |
| 8 | Administrator routes | Resource list cache entry | resource list | scrive | mall-admin/src/main/java/com/macro/mall/service/impl/UmsAdminServiceImpl.java:236 | setResourceList(adminId,resourceList) |
| 9 | Administrator routes | JWT authentication filter | user name for a signed token | chiama | mall-admin/src/main/java/com/macro/mall/service/impl/UmsAdminServiceImpl.java:112 | jwtTokenUtil.generateToken(userDetails) |
| 10 | Administrator routes | Administrator login record | administrator, time and address | scrive | mall-admin/src/main/java/com/macro/mall/service/impl/UmsAdminServiceImpl.java:134 | loginLogMapper.insert(loginLog) |
| 11 | Administrator routes | Admin web | token and its header prefix | trasferisce | mall-admin/src/main/java/com/macro/mall/controller/UmsAdminController.java:66 | tokenMap.put( |

### Authorization of a back-office request

| field | value |
| --- | --- |
| area | accesso e identità |
| types | tecnico |
| nodes | Admin web, Security filter chain, JWT authentication filter, Administrator routes, Dynamic permission check, Resource routes, Resource |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Security filter chain | any route of the Admin API outside the white list |

**Effects**

| node | what |
| --- | --- |
| Dynamic permission check | the request goes on or is refused |
| Admin web | a JSON answer when it is refused |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Admin web | Security filter chain | request with the bearer token | chiama | mall-security/src/main/java/com/macro/mall/security/config/SecurityConfig.java:51 | registry.anyRequest() |
| 2 | Security filter chain | JWT authentication filter | request | attiva | mall-security/src/main/java/com/macro/mall/security/config/SecurityConfig.java:62 | addFilterBefore(jwtAuthenticationTokenFilter |
| 3 | JWT authentication filter | Administrator routes | user name read from the token | chiama | mall-security/src/main/java/com/macro/mall/security/component/JwtAuthenticationTokenFilter.java:46 | userDetailsService.loadUserByUsername(username) |
| 4 | Security filter chain | Dynamic permission check | request path and the user's resources | chiama | mall-security/src/main/java/com/macro/mall/security/config/SecurityConfig.java:53 | dynamicAuthorizationManager |
| 5 | Dynamic permission check | Administrator routes | request for the rules, when none is loaded | chiama | mall-security/src/main/java/com/macro/mall/security/component/DynamicSecurityMetadataSource.java:26 | dynamicSecurityService.loadDataSource() |
| 6 | Administrator routes | Resource routes | request for all the resources | chiama | mall-admin/src/main/java/com/macro/mall/config/MallSecurityConfig.java:41 | resourceService.listAll() |
| 7 | Resource | Resource routes | URL patterns | legge | mall-admin/src/main/java/com/macro/mall/service/impl/UmsResourceServiceImpl.java:71 | resourceMapper.selectByExample |
| 8 | Security filter chain | Admin web | answer «not signed in» or «not allowed» | trasferisce | mall-security/src/main/java/com/macro/mall/security/component/RestfulAccessDeniedHandler.java:27 | CommonResult.forbidden |

### Authentication of a member's request

| field | value |
| --- | --- |
| area | accesso e identità |
| types | tecnico |
| nodes | Mobile mall app, Security filter chain, JWT authentication filter, Member account routes, Member cache entry, Member account |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Security filter chain | any route of the Portal API outside the white list |

**Effects**

| node | what |
| --- | --- |
| Member account routes | the current member is known to the route |
| Mobile mall app | a JSON answer when no valid token is there |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mobile mall app | Security filter chain | request with the bearer token | chiama | mall-security/src/main/java/com/macro/mall/security/config/SecurityConfig.java:51 | registry.anyRequest() |
| 2 | Security filter chain | JWT authentication filter | request | attiva | mall-security/src/main/java/com/macro/mall/security/config/SecurityConfig.java:62 | addFilterBefore(jwtAuthenticationTokenFilter |
| 3 | JWT authentication filter | Member account routes | user name read from the token | chiama | mall-security/src/main/java/com/macro/mall/security/component/JwtAuthenticationTokenFilter.java:46 | userDetailsService.loadUserByUsername(username) |
| 4 | Member cache entry | Member account routes | member record by user name | legge | mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberServiceImpl.java:59 | memberCacheService.getMember(username) |
| 5 | Member account | Member account routes | member record, when the cache has none | legge | mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberServiceImpl.java:63 | memberMapper.selectByExample(example) |
| 6 | Member account routes | Member cache entry | member record | scrive | mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberServiceImpl.java:66 | memberCacheService.setMember(member) |
| 7 | Security filter chain | Mobile mall app | answer «not signed in» | trasferisce | mall-security/src/main/java/com/macro/mall/security/component/RestAuthenticationEntryPoint.java:25 | CommonResult.unauthorized |

### Token renewal

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Admin web, Administrator routes, Mobile mall app, Member account routes, JWT authentication filter |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Administrator routes | GET /admin/refreshToken |
| rotta | Member account routes | GET /sso/refreshToken |

**Effects**

| node | what |
| --- | --- |
| Admin web | a token with a new expiry, or the same one when it was issued less than 30 minutes ago |
| Mobile mall app | a token with a new expiry, or the same one when it was issued less than 30 minutes ago |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Admin web | Administrator routes | token in the request header | chiama | mall-admin/src/main/java/com/macro/mall/controller/UmsAdminController.java:72 | /refreshToken |
| 2 | Administrator routes | JWT authentication filter | old token | chiama | mall-admin/src/main/java/com/macro/mall/service/impl/UmsAdminServiceImpl.java:150 | jwtTokenUtil.refreshHeadToken(oldToken) |
| 3 | Administrator routes | Admin web | new token | trasferisce | mall-admin/src/main/java/com/macro/mall/controller/UmsAdminController.java:81 | refreshToken |
| 4 | Mobile mall app | Member account routes | token in the request header | chiama | mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberController.java:93 | /refreshToken |
| 5 | Member account routes | JWT authentication filter | old token | chiama | mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberServiceImpl.java:185 | jwtTokenUtil.refreshHeadToken(token) |
| 6 | Member account routes | Mobile mall app | new token | trasferisce | mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberController.java:102 | refreshToken |

### Administrator sign-out

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Admin web, Administrator routes, Administrator cache entry, Resource list cache entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Administrator routes | POST /admin/logout |

**Effects**

| node | what |
| --- | --- |
| Administrator cache entry | the cached record is gone; the token stays valid until it expires |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Admin web | Administrator routes | signed-in user | chiama | mall-admin/src/main/java/com/macro/mall/controller/UmsAdminController.java:108 | /logout |
| 2 | Administrator routes | Administrator cache entry | removal of the cached record | scrive | mall-admin/src/main/java/com/macro/mall/service/impl/UmsAdminServiceImpl.java:284 | getCacheService().delAdmin(admin.getId()) |
| 3 | Administrator routes | Resource list cache entry | removal of the cached resource list | scrive | mall-admin/src/main/java/com/macro/mall/service/impl/UmsAdminServiceImpl.java:285 | delResourceList(admin.getId()) |

### Administrator registration

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Admin web, Administrator routes, Administrator account |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Administrator routes | POST /admin/register, open to everyone |

**Effects**

| node | what |
| --- | --- |
| Administrator account | a new staff account without roles |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Admin web | Administrator routes | user name, password and profile | chiama | mall-admin/src/main/java/com/macro/mall/controller/UmsAdminController.java:47 | /register |
| 2 | Administrator account | Administrator routes | accounts with the same user name | legge | mall-admin/src/main/java/com/macro/mall/service/impl/UmsAdminServiceImpl.java:87 | adminMapper.selectByExample(example) |
| 3 | Administrator routes | Administrator account | new account with the hashed password | scrive | mall-admin/src/main/java/com/macro/mall/service/impl/UmsAdminServiceImpl.java:94 | adminMapper.insert(umsAdmin) |

### Administrator password change

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Admin web, Administrator routes, Administrator account, Administrator cache entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Administrator routes | POST /admin/updatePassword |

**Effects**

| node | what |
| --- | --- |
| Administrator account | the new password is in force |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Admin web | Administrator routes | user name, old and new password | chiama | mall-admin/src/main/java/com/macro/mall/controller/UmsAdminController.java:145 | /updatePassword |
| 2 | Administrator account | Administrator routes | hashed old password | legge | mall-admin/src/main/java/com/macro/mall/service/impl/UmsAdminServiceImpl.java:250 | adminMapper.selectByExample(example) |
| 3 | Administrator routes | Administrator account | hashed new password | scrive | mall-admin/src/main/java/com/macro/mall/service/impl/UmsAdminServiceImpl.java:259 | adminMapper.updateByPrimaryKey(umsAdmin) |
| 4 | Administrator routes | Administrator cache entry | removal of the cached record | scrive | mall-admin/src/main/java/com/macro/mall/service/impl/UmsAdminServiceImpl.java:260 | delAdmin(umsAdmin.getId()) |

### Verification code issue

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Mobile mall app, Member account routes, Verification code |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Member account routes | GET /sso/getAuthCode |

**Effects**

| node | what |
| --- | --- |
| Verification code | a code valid for 90 seconds |
| Mobile mall app | the code shown to the caller |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mobile mall app | Member account routes | telephone number | chiama | mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberController.java:74 | /getAuthCode |
| 2 | Member account routes | Verification code | six random digits for the telephone number | scrive | mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberServiceImpl.java:117 | memberCacheService.setAuthCode(telephone |
| 3 | Member account routes | Mobile mall app | the code itself, in the answer | trasferisce | mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberController.java:78 | CommonResult.success(authCode |

### Member registration

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Member, Mobile mall app, Member account routes, Verification code, Member account, Member level |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Member account routes | POST /sso/register |

**Effects**

| node | what |
| --- | --- |
| Member account | a new member |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Member | Mobile mall app | user name, password, telephone and code | attiva | README.md:45 | mall-app-web |
| 2 | Mobile mall app | Member account routes | user name, password, telephone and code | chiama | mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberController.java:37 | /register |
| 3 | Verification code | Member account routes | code issued for the telephone | legge | mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberServiceImpl.java:193 | memberCacheService.getAuthCode(telephone) |
| 4 | Member account | Member account routes | members with the same name or telephone | legge | mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberServiceImpl.java:87 | memberMapper.selectByExample(example) |
| 5 | Member level | Member account routes | default level | legge | mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberServiceImpl.java:101 | memberLevelMapper.selectByExample(levelExample) |
| 6 | Member account routes | Member account | new member with the hashed password | scrive | mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberServiceImpl.java:105 | memberMapper.insert(umsMember) |

### Member sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Member, Mobile mall app, Member account routes, Member cache entry, Member account, JWT authentication filter |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Member account routes | POST /sso/login |

**Effects**

| node | what |
| --- | --- |
| Mobile mall app | the member holds a bearer token |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Member | Mobile mall app | user name and password | attiva | README.md:45 | mall-app-web |
| 2 | Mobile mall app | Member account routes | user name and password | chiama | mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberController.java:48 | /login |
| 3 | Member cache entry | Member account routes | member record by user name | legge | mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberServiceImpl.java:59 | memberCacheService.getMember(username) |
| 4 | Member account | Member account routes | member record, when the cache has none | legge | mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberServiceImpl.java:63 | memberMapper.selectByExample(example) |
| 5 | Member account routes | Member cache entry | member record | scrive | mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberServiceImpl.java:66 | memberCacheService.setMember(member) |
| 6 | Member account routes | JWT authentication filter | user name for a signed token | chiama | mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberServiceImpl.java:176 | jwtTokenUtil.generateToken(userDetails) |
| 7 | Member account routes | Mobile mall app | token and its header prefix | trasferisce | mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberController.java:57 | tokenMap.put( |

### Member password reset

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Mobile mall app, Member account routes, Member account, Verification code, Member cache entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Member account routes | POST /sso/updatePassword |

**Effects**

| node | what |
| --- | --- |
| Member account | the new password is in force |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mobile mall app | Member account routes | telephone, code and new password | chiama | mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberController.java:82 | /updatePassword |
| 2 | Member account | Member account routes | member with the telephone | legge | mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberServiceImpl.java:125 | memberMapper.selectByExample(example) |
| 3 | Verification code | Member account routes | code issued for the telephone | legge | mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberServiceImpl.java:193 | memberCacheService.getAuthCode(telephone) |
| 4 | Member account routes | Member account | hashed new password | scrive | mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberServiceImpl.java:135 | updateByPrimaryKeySelective(umsMember) |
| 5 | Member account routes | Member cache entry | removal of the cached record | scrive | mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberServiceImpl.java:136 | memberCacheService.delMember(umsMember.getId()) |

### Account copies in the cache

| field | value |
| --- | --- |
| area | accesso e identità |
| types | dati |
| nodes | Administrator account, Administrator cache entry, Resource, Resource list cache entry, Member account, Member cache entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Administrator account | an account is read for the first time |
| cambio di un dato | Member account | an account is read for the first time |

**Effects**

| node | what |
| --- | --- |
| Administrator cache entry | a copy kept 24 hours |
| Member cache entry | a copy kept 24 hours |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator account | Administrator cache entry | administrator record | stessa informazione | mall-admin/src/main/java/com/macro/mall/service/impl/UmsAdminServiceImpl.java:72 | getCacheService().setAdmin(admin) |
| 2 | Resource | Resource list cache entry | resources of an administrator | stessa informazione | mall-admin/src/main/java/com/macro/mall/service/impl/UmsAdminServiceImpl.java:236 | setResourceList(adminId,resourceList) |
| 3 | Member account | Member cache entry | member record | stessa informazione | mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberServiceImpl.java:66 | memberCacheService.setMember(member) |

### Staff role assignment

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Admin web, Administrator routes, Member and staff data, Resource list cache entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Administrator routes | POST /admin/role/update |

**Effects**

| node | what |
| --- | --- |
| Member and staff data | the administrator has the chosen roles |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Admin web | Administrator routes | administrator and roles | chiama | mall-admin/src/main/java/com/macro/mall/controller/UmsAdminController.java:187 | /role/update |
| 2 | Administrator routes | Member and staff data | removal of the old role relations | scrive | mall-admin/src/main/java/com/macro/mall/service/impl/UmsAdminServiceImpl.java:204 | adminRoleRelationMapper.deleteByExample |
| 3 | Administrator routes | Member and staff data | new role relations | scrive | mall-admin/src/main/java/com/macro/mall/service/impl/UmsAdminServiceImpl.java:214 | adminRoleRelationDao.insertList(list) |
| 4 | Administrator routes | Resource list cache entry | removal of the cached resource list | scrive | mall-admin/src/main/java/com/macro/mall/service/impl/UmsAdminServiceImpl.java:216 | delResourceList(adminId) |

### Role permission assignment

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Admin web, Role routes, Role, Administrator routes, Resource list cache entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Role routes | POST /role/allocResource |
| rotta | Role routes | POST /role/allocMenu |

**Effects**

| node | what |
| --- | --- |
| Role | the role grants the chosen menus and resources |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Admin web | Role routes | role and its resources | chiama | mall-admin/src/main/java/com/macro/mall/controller/UmsRoleController.java:115 | /allocResource |
| 2 | Admin web | Role routes | role and its menus | chiama | mall-admin/src/main/java/com/macro/mall/controller/UmsRoleController.java:107 | /allocMenu |
| 3 | Role routes | Role | menus of the role | scrive | mall-admin/src/main/java/com/macro/mall/service/impl/UmsRoleServiceImpl.java:98 | roleMenuRelationMapper.insert(relation) |
| 4 | Role routes | Role | resources of the role | scrive | mall-admin/src/main/java/com/macro/mall/service/impl/UmsRoleServiceImpl.java:114 | roleResourceRelationMapper.insert(relation) |
| 5 | Role routes | Administrator routes | role whose cached lists are out of date | chiama | mall-admin/src/main/java/com/macro/mall/service/impl/UmsRoleServiceImpl.java:116 | adminCacheService.delResourceListByRole(roleId) |
| 6 | Administrator routes | Resource list cache entry | removal of the lists of the role's administrators | scrive | mall-admin/src/main/java/com/macro/mall/service/impl/UmsAdminCacheServiceImpl.java:66 | redisService.del(keys) |

### Permission rule change

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Admin web, Resource routes, Resource, Administrator routes, Resource list cache entry, Dynamic permission check |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Resource routes | POST /resource/update/{id} |

**Effects**

| node | what |
| --- | --- |
| Dynamic permission check | the next check loads the new rules |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Admin web | Resource routes | URL pattern, name and category | chiama | mall-admin/src/main/java/com/macro/mall/controller/UmsResourceController.java:44 | /update/{id} |
| 2 | Resource routes | Resource | changed URL pattern | scrive | mall-admin/src/main/java/com/macro/mall/service/impl/UmsResourceServiceImpl.java:35 | resourceMapper.updateByPrimaryKeySelective |
| 3 | Resource routes | Administrator routes | resource whose cached lists are out of date | chiama | mall-admin/src/main/java/com/macro/mall/service/impl/UmsResourceServiceImpl.java:36 | adminCacheService.delResourceListByResource(id) |
| 4 | Administrator routes | Resource list cache entry | removal of the lists that hold the resource | scrive | mall-admin/src/main/java/com/macro/mall/service/impl/UmsAdminCacheServiceImpl.java:88 | redisService.del(keys) |
| 5 | Resource routes | Dynamic permission check | clearing of the loaded rules | chiama | mall-admin/src/main/java/com/macro/mall/controller/UmsResourceController.java:49 | dynamicSecurityMetadataSource.clearDataSource() |

### Back-office menu loading

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Admin web, Administrator routes, Role routes, Menu, Member and staff data |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Administrator routes | GET /admin/info |

**Effects**

| node | what |
| --- | --- |
| Admin web | the menus the administrator may open |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Admin web | Administrator routes | signed-in user | chiama | mall-admin/src/main/java/com/macro/mall/controller/UmsAdminController.java:87 | /info |
| 2 | Administrator routes | Role routes | administrator whose menus are asked | chiama | mall-admin/src/main/java/com/macro/mall/controller/UmsAdminController.java:97 | roleService.getMenuList(umsAdmin.getId()) |
| 3 | Menu | Role routes | menus of the administrator's roles | legge | mall-admin/src/main/java/com/macro/mall/service/impl/UmsRoleServiceImpl.java:74 | roleDao.getMenuList(adminId) |
| 4 | Member and staff data | Administrator routes | roles of the administrator | legge | mall-admin/src/main/java/com/macro/mall/service/impl/UmsAdminServiceImpl.java:222 | adminRoleRelationDao.getRoleList(adminId) |
| 5 | Administrator routes | Admin web | user name, picture, menus and role names | trasferisce | mall-admin/src/main/java/com/macro/mall/controller/UmsAdminController.java:104 | CommonResult.success(data) |

### Order shipment

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Admin web, Order management routes, Order, Order operation record |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Order management routes | POST /order/update/delivery |

**Effects**

| node | what |
| --- | --- |
| Order | the orders are shipped |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Admin web | Order management routes | orders, carrier and tracking number | chiama | mall-admin/src/main/java/com/macro/mall/controller/OmsOrderController.java:38 | /update/delivery |
| 2 | Order management routes | Order | shipment and status «shipped» | scrive | mall-admin/src/main/java/com/macro/mall/service/impl/OmsOrderServiceImpl.java:44 | orderDao.delivery(deliveryParamList) |
| 3 | Order management routes | Order operation record | shipment of each order | scrive | mall-admin/src/main/java/com/macro/mall/service/impl/OmsOrderServiceImpl.java:56 | orderOperateHistoryDao.insertList(operateHistoryList) |

### Order closing by the staff

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Admin web, Order management routes, Order, Order operation record |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Order management routes | POST /order/update/close |

**Effects**

| node | what |
| --- | --- |
| Order | the orders are closed; locked stock and coupons are not given back |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Admin web | Order management routes | orders and note | chiama | mall-admin/src/main/java/com/macro/mall/controller/OmsOrderController.java:49 | /update/close |
| 2 | Order management routes | Order | status «closed» | scrive | mall-admin/src/main/java/com/macro/mall/service/impl/OmsOrderServiceImpl.java:66 | orderMapper.updateByExampleSelective(record, example) |
| 3 | Order management routes | Order operation record | closing of each order with the note | scrive | mall-admin/src/main/java/com/macro/mall/service/impl/OmsOrderServiceImpl.java:76 | orderOperateHistoryDao.insertList(historyList) |

### Order correction

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Admin web, Order management routes, Order, Order operation record |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Order management routes | POST /order/update/receiverInfo, /order/update/moneyInfo and /order/update/note |

**Effects**

| node | what |
| --- | --- |
| Order | the corrected order |
| Order operation record | the change recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Admin web | Order management routes | receiver | chiama | mall-admin/src/main/java/com/macro/mall/controller/OmsOrderController.java:79 | /update/receiverInfo |
| 2 | Admin web | Order management routes | freight and discount | chiama | mall-admin/src/main/java/com/macro/mall/controller/OmsOrderController.java:90 | /update/moneyInfo |
| 3 | Admin web | Order management routes | note | chiama | mall-admin/src/main/java/com/macro/mall/controller/OmsOrderController.java:101 | /update/note |
| 4 | Order management routes | Order | changed receiver, amounts or note | scrive | mall-admin/src/main/java/com/macro/mall/service/impl/OmsOrderServiceImpl.java:106 | orderMapper.updateByPrimaryKeySelective(order) |
| 5 | Order management routes | Order operation record | the change | scrive | mall-admin/src/main/java/com/macro/mall/service/impl/OmsOrderServiceImpl.java:114 | orderOperateHistoryMapper.insert(history) |

### Return request decision

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Admin web, Return request management routes, Return request |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Return request management routes | POST /returnApply/update/status/{id} |

**Effects**

| node | what |
| --- | --- |
| Return request | the request is decided; no refund is made |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Admin web | Return request management routes | decision, amount, return address and note | chiama | mall-admin/src/main/java/com/macro/mall/controller/OmsOrderReturnApplyController.java:59 | /update/status/{id} |
| 2 | Return request management routes | Return request | status confirmed, received or refused | scrive | mall-admin/src/main/java/com/macro/mall/service/impl/OmsOrderReturnApplyServiceImpl.java:71 | returnApplyMapper.updateByPrimaryKeySelective(returnApply) |

### Order time limit change

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Admin web, Order setting routes, Order setting |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Order setting routes | POST /orderSetting/update/{id} |

**Effects**

| node | what |
| --- | --- |
| Order setting | the new payment timeout holds for the next orders |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Admin web | Order setting routes | time limits | chiama | mall-admin/src/main/java/com/macro/mall/controller/OmsOrderSettingController.java:32 | /update/{id} |
| 2 | Order setting routes | Order setting | time limits | scrive | mall-admin/src/main/java/com/macro/mall/service/impl/OmsOrderSettingServiceImpl.java:26 | orderSettingMapper.updateByPrimaryKey(orderSetting) |

### Product creation

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Admin web, Product management routes, Product, Stock unit, Product data, Content data |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Product management routes | POST /product/create |

**Effects**

| node | what |
| --- | --- |
| Product | a new product of the catalogue |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Admin web | Product management routes | product with prices, stock units, attribute values and relations | chiama | mall-admin/src/main/java/com/macro/mall/controller/PmsProductController.java:30 | /create |
| 2 | Product management routes | Product | product | scrive | mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductServiceImpl.java:74 | productMapper.insertSelective(product) |
| 3 | Product management routes | Product data | member, tiered and full-reduction prices and attribute values | scrive | mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductServiceImpl.java:80 | relateAndInsertList(productLadderDao |
| 4 | Product management routes | Stock unit | stock units | scrive | mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductServiceImpl.java:86 | relateAndInsertList(skuStockDao |
| 5 | Product management routes | Content data | relations to subjects and preference areas | scrive | mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductServiceImpl.java:90 | relateAndInsertList(subjectProductRelationDao |

### Product review

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Admin web, Product management routes, Product, Product data |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Product management routes | POST /product/update/verifyStatus |

**Effects**

| node | what |
| --- | --- |
| Product | the products are reviewed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Admin web | Product management routes | products, review status and note | chiama | mall-admin/src/main/java/com/macro/mall/controller/PmsProductController.java:80 | /update/verifyStatus |
| 2 | Product management routes | Product | review status | scrive | mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductServiceImpl.java:240 | productMapper.updateByExampleSelective(product, example) |
| 3 | Product management routes | Product data | review record | scrive | mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductServiceImpl.java:251 | productVertifyRecordDao.insertList(list) |

### Product publication

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Admin web, Product management routes, Product |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Product management routes | POST /product/update/publishStatus |

**Effects**

| node | what |
| --- | --- |
| Product | the products appear in, or leave, the Portal API's lists; the search index does not change |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Admin web | Product management routes | products and publish status | chiama | mall-admin/src/main/java/com/macro/mall/controller/PmsProductController.java:94 | /update/publishStatus |
| 2 | Product management routes | Product | publish status | scrive | mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductServiceImpl.java:261 | productMapper.updateByExampleSelective(record, example) |

### Stock correction

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Admin web, Stock unit management routes, Stock unit |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Stock unit management routes | POST /sku/update/{pid} |

**Effects**

| node | what |
| --- | --- |
| Stock unit | the new prices and quantities |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Admin web | Stock unit management routes | stock units of a product | chiama | mall-admin/src/main/java/com/macro/mall/controller/PmsSkuStockController.java:33 | /update/{pid} |
| 2 | Stock unit management routes | Stock unit | replaced stock units | scrive | mall-admin/src/main/java/com/macro/mall/service/impl/PmsSkuStockServiceImpl.java:41 | skuStockDao.replaceList(filterSkuList) |

### Brand change

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Admin web, Brand management routes, Product, Brand |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Brand management routes | POST /brand/update/{id} |

**Effects**

| node | what |
| --- | --- |
| Brand | the changed brand |
| Product | the same brand name on its products |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Admin web | Brand management routes | brand | chiama | mall-admin/src/main/java/com/macro/mall/controller/PmsBrandController.java:50 | /update/{id} |
| 2 | Brand management routes | Product | brand name copied on the brand's products | scrive | mall-admin/src/main/java/com/macro/mall/service/impl/PmsBrandServiceImpl.java:60 | productMapper.updateByExampleSelective(product,example) |
| 3 | Brand management routes | Brand | brand | scrive | mall-admin/src/main/java/com/macro/mall/service/impl/PmsBrandServiceImpl.java:61 | brandMapper.updateByPrimaryKeySelective(pmsBrand) |

### Product category change

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Admin web, Product category management routes, Product, Product category, Product data |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Product category management routes | POST /productCategory/update/{id} |

**Effects**

| node | what |
| --- | --- |
| Product category | the changed category |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Admin web | Product category management routes | category and the attributes it filters by | chiama | mall-admin/src/main/java/com/macro/mall/controller/PmsProductCategoryController.java:42 | /update/{id} |
| 2 | Product category management routes | Product | category name copied on the category's products | scrive | mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductCategoryServiceImpl.java:80 | productMapper.updateByExampleSelective(product,example) |
| 3 | Product category management routes | Product data | relations to the attributes | scrive | mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductCategoryServiceImpl.java:85 | productCategoryAttributeRelationMapper.deleteByExample |
| 4 | Product category management routes | Product category | category | scrive | mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductCategoryServiceImpl.java:92 | productCategoryMapper.updateByPrimaryKeySelective(productCategory) |

### Coupon creation

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Admin web, Coupon management routes, Coupon, Promotion data |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Coupon management routes | POST /coupon/create |

**Effects**

| node | what |
| --- | --- |
| Coupon | a coupon members can claim |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Admin web | Coupon management routes | coupon with its products or categories | chiama | mall-admin/src/main/java/com/macro/mall/controller/SmsCouponController.java:27 | /create |
| 2 | Coupon management routes | Coupon | coupon | scrive | mall-admin/src/main/java/com/macro/mall/service/impl/SmsCouponServiceImpl.java:43 | couponMapper.insert(couponParam) |
| 3 | Coupon management routes | Promotion data | products or categories the coupon applies to | scrive | mall-admin/src/main/java/com/macro/mall/service/impl/SmsCouponServiceImpl.java:49 | productRelationDao.insertList |

### Flash promotion setup

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Admin web, Flash promotion routes, Flash promotion session routes, Flash promotion product routes, Flash promotion, Promotion data |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Flash promotion routes | POST /flash/create |
| rotta | Flash promotion session routes | POST /flashSession/create |
| rotta | Flash promotion product routes | POST /flashProductRelation/create |

**Effects**

| node | what |
| --- | --- |
| Flash promotion | a flash promotion the home page can show |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Admin web | Flash promotion routes | title, dates and status | chiama | mall-admin/src/main/java/com/macro/mall/controller/SmsFlashPromotionController.java:27 | /create |
| 2 | Flash promotion routes | Flash promotion | flash promotion | scrive | mall-admin/src/main/java/com/macro/mall/service/impl/SmsFlashPromotionServiceImpl.java:27 | flashPromotionMapper.insert(flashPromotion) |
| 3 | Admin web | Flash promotion session routes | daily time slot | chiama | mall-admin/src/main/java/com/macro/mall/controller/SmsFlashPromotionSessionController.java:27 | /create |
| 4 | Flash promotion session routes | Promotion data | time slot | scrive | mall-admin/src/main/java/com/macro/mall/service/impl/SmsFlashPromotionSessionServiceImpl.java:31 | promotionSessionMapper.insert(promotionSession) |
| 5 | Admin web | Flash promotion product routes | products with flash price and quantity | chiama | mall-admin/src/main/java/com/macro/mall/controller/SmsFlashPromotionProductRelationController.java:28 | /create |
| 6 | Flash promotion product routes | Promotion data | products of a time slot | scrive | mall-admin/src/main/java/com/macro/mall/service/impl/SmsFlashPromotionProductRelationServiceImpl.java:28 | relationMapper.insert(relation) |

### Home page composition

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Admin web, Home advertisement routes, Home advertisement, Home brand recommendation routes, Home new product routes, Home popular product routes, Home subject recommendation routes, Promotion data |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Home advertisement routes | POST /home/advertise/create |
| rotta | Home brand recommendation routes | POST /home/brand/create |
| rotta | Home new product routes | POST /home/newProduct/create |
| rotta | Home popular product routes | POST /home/recommendProduct/create |
| rotta | Home subject recommendation routes | POST /home/recommendSubject/create |

**Effects**

| node | what |
| --- | --- |
| Promotion data | what the shop's home page recommends |
| Home advertisement | the carousel of the home page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Admin web | Home advertisement routes | advertisement | chiama | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeAdvertiseController.java:27 | /create |
| 2 | Home advertisement routes | Home advertisement | advertisement | scrive | mall-admin/src/main/java/com/macro/mall/service/impl/SmsHomeAdvertiseServiceImpl.java:30 | advertiseMapper.insert(advertise) |
| 3 | Admin web | Home brand recommendation routes | recommended brands | chiama | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeBrandController.java:27 | /create |
| 4 | Home brand recommendation routes | Promotion data | recommended brands | scrive | mall-admin/src/main/java/com/macro/mall/service/impl/SmsHomeBrandServiceImpl.java:27 | homeBrandMapper.insert(smsHomeBrand) |
| 5 | Admin web | Home new product routes | new products | chiama | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeNewProductController.java:27 | /create |
| 6 | Home new product routes | Promotion data | new products | scrive | mall-admin/src/main/java/com/macro/mall/service/impl/SmsHomeNewProductServiceImpl.java:27 | homeNewProductMapper.insert |
| 7 | Admin web | Home popular product routes | popular products | chiama | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeRecommendProductController.java:27 | /create |
| 8 | Home popular product routes | Promotion data | popular products | scrive | mall-admin/src/main/java/com/macro/mall/service/impl/SmsHomeRecommendProductServiceImpl.java:27 | recommendProductMapper.insert(recommendProduct) |
| 9 | Admin web | Home subject recommendation routes | recommended subjects | chiama | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeRecommendSubjectController.java:27 | /create |
| 10 | Home subject recommendation routes | Promotion data | recommended subjects | scrive | mall-admin/src/main/java/com/macro/mall/service/impl/SmsHomeRecommendSubjectServiceImpl.java:27 | smsHomeRecommendSubjectMapper.insert(recommendSubject) |

### Home page loading

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Mobile mall app, Home content routes, Home advertisement, Promotion data, Brand, Flash promotion, Product, Subject |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Home content routes | GET /home/content |

**Effects**

| node | what |
| --- | --- |
| Mobile mall app | the home page is shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mobile mall app | Home content routes | request for the home page | chiama | mall-portal/src/main/java/com/macro/mall/portal/controller/HomeController.java:29 | /content |
| 2 | Home advertisement | Home content routes | current advertisements | legge | mall-portal/src/main/java/com/macro/mall/portal/service/impl/HomeServiceImpl.java:145 | advertiseMapper.selectByExample(example) |
| 3 | Brand | Home content routes | recommended brands | legge | mall-portal/src/main/java/com/macro/mall/portal/service/impl/HomeServiceImpl.java:46 | homeDao.getRecommendBrandList(0,6) |
| 4 | Flash promotion | Home content routes | flash promotion of the day | legge | mall-portal/src/main/java/com/macro/mall/portal/service/impl/HomeServiceImpl.java:156 | flashPromotionMapper.selectByExample(example) |
| 5 | Promotion data | Home content routes | current time slot of the flash promotion | legge | mall-portal/src/main/java/com/macro/mall/portal/service/impl/HomeServiceImpl.java:170 | promotionSessionMapper.selectByExample(sessionExample) |
| 6 | Product | Home content routes | new and popular products | legge | mall-portal/src/main/java/com/macro/mall/portal/service/impl/HomeServiceImpl.java:50 | homeDao.getNewProductList(0,4) |
| 7 | Subject | Home content routes | recommended subjects | legge | mall-portal/src/main/java/com/macro/mall/portal/service/impl/HomeServiceImpl.java:54 | homeDao.getRecommendSubjectList(0,4) |
| 8 | Home content routes | Mobile mall app | content of the home page | trasferisce | mall-portal/src/main/java/com/macro/mall/portal/controller/HomeController.java:33 | CommonResult.success(contentResult) |

### Catalogue search

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Mobile mall app, Product browsing routes, Product |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Product browsing routes | GET /product/search |

**Effects**

| node | what |
| --- | --- |
| Mobile mall app | the products found in MySQL |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mobile mall app | Product browsing routes | keyword, brand, category and sort | chiama | mall-portal/src/main/java/com/macro/mall/portal/controller/PmsPortalProductController.java:35 | /search |
| 2 | Product | Product browsing routes | published products that match | legge | mall-portal/src/main/java/com/macro/mall/portal/service/impl/PmsPortalProductServiceImpl.java:70 | productMapper.selectByExample(example) |
| 3 | Product browsing routes | Mobile mall app | page of products | trasferisce | mall-portal/src/main/java/com/macro/mall/portal/controller/PmsPortalProductController.java:44 | CommonPage.restPage(productList) |

### Product detail view

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Mobile mall app, Product browsing routes, Product, Brand, Product attribute, Stock unit, Product data, Coupon |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Product browsing routes | GET /product/detail/{id} |

**Effects**

| node | what |
| --- | --- |
| Mobile mall app | the product page is shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mobile mall app | Product browsing routes | product id | chiama | mall-portal/src/main/java/com/macro/mall/portal/controller/PmsPortalProductController.java:56 | /detail/{id} |
| 2 | Product | Product browsing routes | product | legge | mall-portal/src/main/java/com/macro/mall/portal/service/impl/PmsPortalProductServiceImpl.java:88 | productMapper.selectByPrimaryKey(id) |
| 3 | Brand | Product browsing routes | brand of the product | legge | mall-portal/src/main/java/com/macro/mall/portal/service/impl/PmsPortalProductServiceImpl.java:91 | brandMapper.selectByPrimaryKey(product.getBrandId()) |
| 4 | Product attribute | Product browsing routes | attributes of the product | legge | mall-portal/src/main/java/com/macro/mall/portal/service/impl/PmsPortalProductServiceImpl.java:96 | productAttributeMapper.selectByExample |
| 5 | Stock unit | Product browsing routes | stock units of the product | legge | mall-portal/src/main/java/com/macro/mall/portal/service/impl/PmsPortalProductServiceImpl.java:110 | skuStockMapper.selectByExample(skuExample) |
| 6 | Product data | Product browsing routes | tiered prices and full reductions | legge | mall-portal/src/main/java/com/macro/mall/portal/service/impl/PmsPortalProductServiceImpl.java:116 | productLadderMapper.selectByExample |
| 7 | Coupon | Product browsing routes | coupons usable for the product | legge | mall-portal/src/main/java/com/macro/mall/portal/service/impl/PmsPortalProductServiceImpl.java:127 | portalProductDao.getAvailableCouponList |
| 8 | Product browsing routes | Mobile mall app | product detail | trasferisce | mall-portal/src/main/java/com/macro/mall/portal/controller/PmsPortalProductController.java:60 | CommonResult.success(productDetail) |

### Brand page view

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Mobile mall app, Brand browsing routes, Brand, Product |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Brand browsing routes | GET /brand/detail/{brandId} |
| rotta | Brand browsing routes | GET /brand/productList |

**Effects**

| node | what |
| --- | --- |
| Mobile mall app | the brand and its products |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mobile mall app | Brand browsing routes | brand id | chiama | mall-portal/src/main/java/com/macro/mall/portal/controller/PmsPortalBrandController.java:38 | /detail/{brandId} |
| 2 | Brand | Brand browsing routes | brand | legge | mall-portal/src/main/java/com/macro/mall/portal/service/impl/PmsPortalBrandServiceImpl.java:38 | brandMapper.selectByPrimaryKey(brandId) |
| 3 | Mobile mall app | Brand browsing routes | brand id and page | chiama | mall-portal/src/main/java/com/macro/mall/portal/controller/PmsPortalBrandController.java:46 | /productList |
| 4 | Product | Brand browsing routes | products of the brand | legge | mall-portal/src/main/java/com/macro/mall/portal/service/impl/PmsPortalBrandServiceImpl.java:48 | productMapper.selectByExample(example) |

### Full-text product search

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Product search routes, Search product |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Product search routes | GET /esProduct/search |
| rotta | Product search routes | GET /esProduct/search/simple |
| rotta | Product search routes | GET /esProduct/search/relate |

**Effects**

| node | what |
| --- | --- |
| Product search routes | a page of products, or the brands, categories and attributes of a result |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Search product | Product search routes | documents that match keyword, brand and category, by weight and sort | legge | mall-search/src/main/java/com/macro/mall/search/service/impl/EsProductServiceImpl.java:152 | elasticsearchTemplate.search(nativeQuery, EsProduct.class) |
| 2 | Search product | Product search routes | documents whose name, subtitle or keywords match | legge | mall-search/src/main/java/com/macro/mall/search/service/impl/EsProductServiceImpl.java:89 | findByNameOrSubTitleOrKeywords |
| 3 | Search product | Product search routes | brands, categories and attributes of the matching documents | legge | mall-search/src/main/java/com/macro/mall/search/service/impl/EsProductServiceImpl.java:238 | elasticsearchTemplate.search(nativeQuery, EsProduct.class) |

### Related product recommendation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Product search routes, Product, Search product |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Product search routes | GET /esProduct/recommend/{id} |

**Effects**

| node | what |
| --- | --- |
| Product search routes | a page of similar products |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Product | Product search routes | name, brand and category of the product | legge | mall-search/src/main/java/com/macro/mall/search/service/impl/EsProductServiceImpl.java:163 | productDao.getAllEsProductList(id) |
| 2 | Search product | Product search routes | similar documents, without the product itself | legge | mall-search/src/main/java/com/macro/mall/search/service/impl/EsProductServiceImpl.java:204 | elasticsearchTemplate.search(nativeQuery, EsProduct.class) |

### Cart addition

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Mobile mall app, Cart routes, Cart item |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Cart routes | POST /cart/add |

**Effects**

| node | what |
| --- | --- |
| Cart item | the product is in the member's cart |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mobile mall app | Cart routes | product, stock unit and quantity | chiama | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsCartItemController.java:31 | /add |
| 2 | Cart item | Cart routes | same product already in the cart | legge | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsCartItemServiceImpl.java:67 | cartItemMapper.selectByExample(example) |
| 3 | Cart routes | Cart item | new item, or the added quantity | scrive | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsCartItemServiceImpl.java:48 | cartItemMapper.insert(cartItem) |

### Cart view with promotions

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Mobile mall app, Cart routes, Cart item, Product data |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Cart routes | GET /cart/list/promotion |

**Effects**

| node | what |
| --- | --- |
| Mobile mall app | each item with the promotion that applies and the amount it takes off |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mobile mall app | Cart routes | chosen cart items | chiama | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsCartItemController.java:50 | /list/promotion |
| 2 | Cart item | Cart routes | items of the member | legge | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsCartItemServiceImpl.java:78 | cartItemMapper.selectByExample(example) |
| 3 | Product data | Cart routes | stock units, tiered prices and full reductions of the products | legge | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPromotionServiceImpl.java:120 | portalProductDao.getPromotionProductList(productIdList) |

### Checkout preparation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Mobile mall app, Member order routes, Cart routes, Cart item, Shipping address routes, Shipping address, Member coupon routes, Coupon claim, Points rule |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Member order routes | POST /order/generateConfirmOrder |

**Effects**

| node | what |
| --- | --- |
| Mobile mall app | the checkout page is shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mobile mall app | Member order routes | chosen cart items | chiama | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsPortalOrderController.java:33 | /generateConfirmOrder |
| 2 | Member order routes | Cart routes | member and cart items | chiama | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java:74 | cartItemService.listPromotion |
| 3 | Cart item | Cart routes | items of the member | legge | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsCartItemServiceImpl.java:78 | cartItemMapper.selectByExample(example) |
| 4 | Member order routes | Shipping address routes | request for the member's addresses | chiama | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java:77 | memberReceiveAddressService.list() |
| 5 | Shipping address | Shipping address routes | addresses of the member | legge | mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberReceiveAddressServiceImpl.java:67 | addressMapper.selectByExample(example) |
| 6 | Member order routes | Member coupon routes | cart items whose usable coupons are asked | chiama | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java:80 | memberCouponService.listCart |
| 7 | Coupon claim | Member coupon routes | coupons of the member | legge | mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberCouponServiceImpl.java:119 | couponHistoryDao.getDetailList |
| 8 | Points rule | Member order routes | rule for the use of points | legge | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java:85 | integrationConsumeSettingMapper.selectByPrimaryKey(1L) |
| 9 | Member order routes | Mobile mall app | items, addresses, coupons, points and amounts | trasferisce | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsPortalOrderController.java:36 | confirmOrderResult |

### Order placement

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Mobile mall app, Member order routes, Cart routes, Cart item, Stock unit, Member coupon routes, Coupon claim, Points rule, Shipping address routes, Order number counter, Order setting, Order, Order item, Member account routes, Member account, Order cancellation queue, RabbitMQ |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Member order routes | POST /order/generateOrder |

**Effects**

| node | what |
| --- | --- |
| Order | an order waiting for payment with its stock locked |
| RabbitMQ | a delayed cancellation message |
| Mobile mall app | the placed order |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mobile mall app | Member order routes | cart items, address, coupon, points and payment method | chiama | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsPortalOrderController.java:41 | /generateOrder |
| 2 | Member order routes | Cart routes | member and cart items | chiama | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java:102 | cartItemService.listPromotion |
| 3 | Member order routes | Member coupon routes | cart items whose usable coupons are asked, when a coupon is used | chiama | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java:711 | memberCouponService.listCart(cartPromotionI |
| 4 | Points rule | Member order routes | rule for the use of points, when points are used | legge | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java:613 | integrationConsumeSettingMapper.selectByP |
| 5 | Member order routes | Stock unit | locked quantity | scrive | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java:738 | skuStockMapper.updateByPrimaryKeySelective(skuStock) |
| 6 | Member order routes | Shipping address routes | chosen address | chiama | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java:200 | memberReceiveAddressService.getItem |
| 7 | Member order routes | Order number counter | next number of the day | scrive | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java:450 | redisService.incr(key, 1) |
| 8 | Order setting | Member order routes | days before automatic receipt | legge | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java:218 | orderSettingMapper.selectByExample |
| 9 | Member order routes | Order | order waiting for payment | scrive | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java:224 | orderMapper.insert(order) |
| 10 | Member order routes | Order item | lines of the order | scrive | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java:229 | orderItemDao.insertList(orderItemList) |
| 11 | Member order routes | Coupon claim | status «used», when a coupon is used | scrive | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java:514 | couponHistoryMapper.updateByPrimaryKeySelective(couponHistory) |
| 12 | Member order routes | Member account routes | points left, when points are used | chiama | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java:240 | memberService.updateIntegration |
| 13 | Member account routes | Member account | points left | scrive | mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberServiceImpl.java:152 | memberMapper.updateByPrimaryKeySelective(record) |
| 14 | Member order routes | Cart routes | ordered cart items to remove | chiama | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java:471 | cartItemService.delete(currentMember.getId(), ids) |
| 15 | Cart routes | Cart item | items marked as deleted | scrive | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsCartItemServiceImpl.java:110 | cartItemMapper.updateByExampleSelective(record, example) |
| 16 | Member order routes | Order cancellation queue | order id and payment timeout | chiama | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java:333 | cancelOrderSender.sendMessage(orderId, delayTimes) |
| 17 | Order cancellation queue | RabbitMQ | order id in a message that expires at the payment timeout | scrive | mall-portal/src/main/java/com/macro/mall/portal/component/CancelOrderSender.java:25 | amqpTemplate.convertAndSend |
| 18 | Member order routes | Mobile mall app | order and its lines | trasferisce | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsPortalOrderController.java:44 | portalOrderService.generateOrder(orderParam) |

### Delayed cancellation request

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Member order routes, Order setting, Order cancellation queue, RabbitMQ |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Member order routes | POST /order/cancelOrder |

**Effects**

| node | what |
| --- | --- |
| RabbitMQ | a delayed cancellation message; the order is not cancelled yet |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Order setting | Member order routes | payment timeout | legge | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java:330 | orderSettingMapper.selectByPrimaryKey(1L) |
| 2 | Member order routes | Order cancellation queue | order id and payment timeout | chiama | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java:333 | cancelOrderSender.sendMessage(orderId, delayTimes) |
| 3 | Order cancellation queue | RabbitMQ | order id in a message that expires at the payment timeout | scrive | mall-portal/src/main/java/com/macro/mall/portal/component/CancelOrderSender.java:25 | amqpTemplate.convertAndSend |

### Automatic cancellation of an unpaid order

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo |
| nodes | RabbitMQ, Order cancellation queue, Member order routes, Order, Order item, Stock unit, Coupon claim |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Order cancellation queue | a message in the queue mall.order.cancel |

**Effects**

| node | what |
| --- | --- |
| Order | the unpaid order is closed |
| Stock unit | the locked stock is free again |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | RabbitMQ | Order cancellation queue | order id, dead-lettered when the message expires | attiva | mall-portal/src/main/java/com/macro/mall/portal/component/CancelOrderReceiver.java:16 | @RabbitListener(queues |
| 2 | Order cancellation queue | Member order routes | order id | chiama | mall-portal/src/main/java/com/macro/mall/portal/component/CancelOrderReceiver.java:23 | portalOrderService.cancelOrder(orderId) |
| 3 | Order | Member order routes | order, only when it still waits for payment | legge | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java:301 | orderMapper.selectByExample(example) |
| 4 | Member order routes | Order | status «closed» | scrive | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java:309 | orderMapper.updateByPrimaryKeySelective(cancelOrder) |
| 5 | Order item | Member order routes | lines of the order | legge | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java:312 | orderItemMapper.selectByExample(orderItemExample) |
| 6 | Member order routes | Stock unit | released quantity | scrive | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java:315 | portalOrderDao.releaseSkuStockLock(orderItemList) |
| 7 | Member order routes | Coupon claim | status «unused», when a coupon was used | scrive | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java:514 | couponHistoryMapper.updateByPrimaryKeySelective(couponHistory) |

### Order cancellation by the member

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Mobile mall app, Member order routes, Order, Order item, Stock unit, Coupon claim |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Member order routes | POST /order/cancelUserOrder |

**Effects**

| node | what |
| --- | --- |
| Order | the order is closed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mobile mall app | Member order routes | order id | chiama | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsPortalOrderController.java:93 | /cancelUserOrder |
| 2 | Member order routes | Order | status «closed», only when it still waits for payment | scrive | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java:309 | orderMapper.updateByPrimaryKeySelective(cancelOrder) |
| 3 | Order item | Member order routes | lines of the order | legge | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java:312 | orderItemMapper.selectByExample(orderItemExample) |
| 4 | Member order routes | Stock unit | released quantity | scrive | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java:315 | portalOrderDao.releaseSkuStockLock(orderItemList) |
| 5 | Member order routes | Coupon claim | status «unused», when a coupon was used | scrive | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java:514 | couponHistoryMapper.updateByPrimaryKeySelective(couponHistory) |

### Cancellation of all the expired orders

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Member order routes, Order setting, Order, Stock unit, Coupon claim |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Member order routes | POST /order/cancelTimeOutOrder |

**Effects**

| node | what |
| --- | --- |
| Order | every expired unpaid order is closed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Order setting | Member order routes | payment timeout | legge | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java:270 | orderSettingMapper.selectByPrimaryKey(1L) |
| 2 | Order | Member order routes | expired unpaid orders with their lines | legge | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java:272 | portalOrderDao.getTimeOutOrders |
| 3 | Member order routes | Order | status «closed» | scrive | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java:281 | portalOrderDao.updateOrderStatus(ids, 4) |
| 4 | Member order routes | Stock unit | released quantities | scrive | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java:284 | portalOrderDao.releaseSkuStockLock |
| 5 | Member order routes | Coupon claim | status «unused» of the coupons used | scrive | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java:286 | updateCouponStatus(timeOutOrder.getCouponId() |

### Receipt confirmation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Mobile mall app, Member order routes, Order |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Member order routes | POST /order/confirmReceiveOrder |

**Effects**

| node | what |
| --- | --- |
| Order | the shipped order is completed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mobile mall app | Member order routes | order id | chiama | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsPortalOrderController.java:101 | /confirmReceiveOrder |
| 2 | Order | Member order routes | owner and status of the order | legge | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java:339 | orderMapper.selectByPrimaryKey(orderId) |
| 3 | Member order routes | Order | status «completed» and time of receipt | scrive | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java:349 | orderMapper.updateByPrimaryKey(order) |

### Member order view

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Mobile mall app, Member order routes, Order, Order item |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Member order routes | GET /order/list |
| rotta | Member order routes | GET /order/detail/{orderId} |

**Effects**

| node | what |
| --- | --- |
| Mobile mall app | the orders with their lines |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mobile mall app | Member order routes | status and page | chiama | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsPortalOrderController.java:75 | /list |
| 2 | Mobile mall app | Member order routes | order id | chiama | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsPortalOrderController.java:85 | /detail/{orderId} |
| 3 | Order | Member order routes | orders of the member | legge | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java:367 | orderMapper.selectByExample(orderExample) |
| 4 | Order item | Member order routes | lines of the orders | legge | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java:382 | orderItemMapper.selectByExample(orderItemExample) |

### Order deletion by the member

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Mobile mall app, Member order routes, Order |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Member order routes | POST /order/deleteOrder |

**Effects**

| node | what |
| --- | --- |
| Order | the order leaves the member's list |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mobile mall app | Member order routes | order id | chiama | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsPortalOrderController.java:109 | /deleteOrder |
| 2 | Member order routes | Order | mark of deletion of a completed or closed order | scrive | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java:416 | orderMapper.updateByPrimaryKey(order) |

### Return request submission

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Mobile mall app, Return request submission route, Return request |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Return request submission route | POST /returnApply/create |

**Effects**

| node | what |
| --- | --- |
| Return request | a request the staff can decide |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mobile mall app | Return request submission route | order line, reason, description and pictures | chiama | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsPortalOrderReturnApplyController.java:27 | /create |
| 2 | Return request submission route | Return request | request waiting for a decision | scrive | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderReturnApplyServiceImpl.java:27 | returnApplyMapper.insert(realApply) |

### Coupon claim

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Mobile mall app, Member coupon routes, Coupon, Coupon claim |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Member coupon routes | POST /member/coupon/add/{couponId} |

**Effects**

| node | what |
| --- | --- |
| Coupon claim | the member holds the coupon |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mobile mall app | Member coupon routes | coupon id | chiama | mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberCouponController.java:38 | /add/{couponId} |
| 2 | Coupon | Member coupon routes | coupons left, start time and limit per member | legge | mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberCouponServiceImpl.java:46 | couponMapper.selectByPrimaryKey(couponId) |
| 3 | Coupon claim | Member coupon routes | claims of the member | legge | mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberCouponServiceImpl.java:60 | couponHistoryMapper.countByExample |
| 4 | Member coupon routes | Coupon claim | new claim with its code | scrive | mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberCouponServiceImpl.java:75 | couponHistoryMapper.insert(couponHistory) |
| 5 | Member coupon routes | Coupon | coupons left and claimed | scrive | mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberCouponServiceImpl.java:79 | couponMapper.updateByPrimaryKey(coupon) |

### Brand follow

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Mobile mall app, Brand follow routes, Brand, Followed brand |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Brand follow routes | POST /member/attention/add |

**Effects**

| node | what |
| --- | --- |
| Followed brand | the brand is among those the member follows |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mobile mall app | Brand follow routes | brand id | chiama | mall-portal/src/main/java/com/macro/mall/portal/controller/MemberAttentionController.java:25 | /add |
| 2 | Followed brand | Brand follow routes | brand already followed | legge | mall-portal/src/main/java/com/macro/mall/portal/service/impl/MemberAttentionServiceImpl.java:45 | findByMemberIdAndBrandId |
| 3 | Brand | Brand follow routes | name, logo and city of the brand | legge | mall-portal/src/main/java/com/macro/mall/portal/service/impl/MemberAttentionServiceImpl.java:48 | brandMapper.selectByPrimaryKey |
| 4 | Brand follow routes | Followed brand | followed brand | scrive | mall-portal/src/main/java/com/macro/mall/portal/service/impl/MemberAttentionServiceImpl.java:57 | memberBrandAttentionRepository.save(memberBrandAttention) |

### Favorite product saving

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Mobile mall app, Product favorite routes, Product, Favorite product |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Product favorite routes | POST /member/productCollection/add |

**Effects**

| node | what |
| --- | --- |
| Favorite product | the product is among the member's favorites |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mobile mall app | Product favorite routes | product id | chiama | mall-portal/src/main/java/com/macro/mall/portal/controller/MemberProductCollectionController.java:26 | /add |
| 2 | Favorite product | Product favorite routes | product already saved | legge | mall-portal/src/main/java/com/macro/mall/portal/service/impl/MemberCollectionServiceImpl.java:42 | findByMemberIdAndProductId |
| 3 | Product | Product favorite routes | name, subtitle, price and picture of the product | legge | mall-portal/src/main/java/com/macro/mall/portal/service/impl/MemberCollectionServiceImpl.java:45 | productMapper.selectByPrimaryKey |
| 4 | Product favorite routes | Favorite product | favorite product | scrive | mall-portal/src/main/java/com/macro/mall/portal/service/impl/MemberCollectionServiceImpl.java:54 | productCollectionRepository.save(productCollection) |

### Browsing history recording

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Mobile mall app, Browsing history routes, Product, Browsing history entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Browsing history routes | POST /member/readHistory/create |

**Effects**

| node | what |
| --- | --- |
| Browsing history entry | the product is in the member's history |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mobile mall app | Browsing history routes | product id | chiama | mall-portal/src/main/java/com/macro/mall/portal/controller/MemberReadHistoryController.java:28 | /create |
| 2 | Product | Browsing history routes | name, subtitle, price and picture of the product | legge | mall-portal/src/main/java/com/macro/mall/portal/service/impl/MemberReadHistoryServiceImpl.java:48 | productMapper.selectByPrimaryKey |
| 3 | Browsing history routes | Browsing history entry | viewed product and time | scrive | mall-portal/src/main/java/com/macro/mall/portal/service/impl/MemberReadHistoryServiceImpl.java:57 | memberReadHistoryRepository.save(memberReadHistory) |

### Browsing history clearing

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Mobile mall app, Browsing history routes, Browsing history entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Browsing history routes | POST /member/readHistory/clear |

**Effects**

| node | what |
| --- | --- |
| Browsing history entry | the member's history is empty |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mobile mall app | Browsing history routes | request to clear the history | chiama | mall-portal/src/main/java/com/macro/mall/portal/controller/MemberReadHistoryController.java:52 | /clear |
| 2 | Browsing history routes | Browsing history entry | removal of the member's entries | scrive | mall-portal/src/main/java/com/macro/mall/portal/service/impl/MemberReadHistoryServiceImpl.java:83 | deleteAllByMemberId(member.getId()) |

### Shipping address saving

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Mobile mall app, Shipping address routes, Shipping address |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Shipping address routes | POST /member/address/add |
| rotta | Shipping address routes | POST /member/address/update/{id} |

**Effects**

| node | what |
| --- | --- |
| Shipping address | the address can be chosen at checkout |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mobile mall app | Shipping address routes | new address | chiama | mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberReceiveAddressController.java:26 | /add |
| 2 | Shipping address routes | Shipping address | new address | scrive | mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberReceiveAddressServiceImpl.java:29 | addressMapper.insert(address) |
| 3 | Mobile mall app | Shipping address routes | changed address | chiama | mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberReceiveAddressController.java:48 | /update/{id} |
| 4 | Shipping address routes | Shipping address | changed address | scrive | mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberReceiveAddressServiceImpl.java:59 | addressMapper.updateByExampleSelective(address,example) |

### Product copies

| field | value |
| --- | --- |
| area | funzioni principali |
| types | dati |
| nodes | Product, Search product, Favorite product, Browsing history entry, Cart item, Order item, Brand, Followed brand |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Product | a product is created or changed |
| cambio di un dato | Brand | a brand is changed |

**Effects**

| node | what |
| --- | --- |
| Search product | a copy that changes only at the next import |
| Order item | a copy that keeps the product as it was bought |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Product | Search product | name, price, brand, category, stock and sales | stessa informazione | mall-search/src/main/resources/dao/EsProductDao.xml:38 | from pms_product p |
| 2 | Product | Favorite product | name, subtitle, price and picture | stessa informazione | mall-portal/src/main/java/com/macro/mall/portal/service/impl/MemberCollectionServiceImpl.java:49 | setProductName(product.getName()) |
| 3 | Product | Browsing history entry | name, subtitle, price and picture | stessa informazione | mall-portal/src/main/java/com/macro/mall/portal/service/impl/MemberReadHistoryServiceImpl.java:52 | setProductName(product.getName()) |
| 4 | Cart item | Order item | product name, picture, attributes and brand | stessa informazione | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java:107 | orderItem.setProductName(cartPromotionItem.getProductName()) |
| 5 | Brand | Product | brand name | stessa informazione | mall-admin/src/main/java/com/macro/mall/service/impl/PmsBrandServiceImpl.java:57 | product.setBrandName(pmsBrand.getName()) |
| 6 | Brand | Followed brand | name, logo and city | stessa informazione | mall-portal/src/main/java/com/macro/mall/portal/service/impl/MemberAttentionServiceImpl.java:53 | setBrandName(brand.getName()) |

### Order payment on Alipay

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | funzionale |
| nodes | Mobile mall app, Alipay payment routes, Member order routes, Order, Alipay |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Alipay payment routes | GET /alipay/webPay |
| rotta | Alipay payment routes | GET /alipay/pay |

**Effects**

| node | what |
| --- | --- |
| Alipay | the member pays on the gateway's page |
| Mobile mall app | the payment success page opens |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mobile mall app | Alipay payment routes | order number and title, for the desktop or the mobile page | chiama | mall-portal/src/main/java/com/macro/mall/portal/controller/AlipayController.java:47 | /webPay |
| 2 | Alipay payment routes | Member order routes | order number | chiama | mall-portal/src/main/java/com/macro/mall/portal/service/impl/AlipayServiceImpl.java:157 | portalOrderService.getOrderByOrderSn |
| 3 | Order | Member order routes | amount to pay of the unpaid order | legge | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java:437 | orderMapper.selectByExample(example) |
| 4 | Alipay payment routes | Mobile mall app | signed payment form | trasferisce | mall-portal/src/main/java/com/macro/mall/portal/controller/AlipayController.java:50 | alipayService.webPay(aliPayParam) |
| 5 | Mobile mall app | Alipay | signed payment form, submitted to the gateway | chiama | mall-portal/src/main/java/com/macro/mall/portal/service/impl/AlipayServiceImpl.java:171 | alipayClient.pageExecute(request).getBody() |
| 6 | Alipay | Mobile mall app | return to the payment success page | attiva | mall-portal/src/main/java/com/macro/mall/portal/service/impl/AlipayServiceImpl.java:150 | request.setReturnUrl(alipayConfig.getReturnUrl()) |

### Payment notification from Alipay

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | operativo |
| nodes | Alipay, Alipay payment routes, Member order routes, Order, Stock unit |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Alipay payment routes | POST /alipay/notify, called by Alipay when notifyUrl is set |

**Effects**

| node | what |
| --- | --- |
| Order | the order is paid |
| Stock unit | the stock is taken |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Alipay | Alipay payment routes | signed trade status and order number | attiva | mall-portal/src/main/java/com/macro/mall/portal/controller/AlipayController.java:56 | /notify |
| 2 | Alipay payment routes | Member order routes | number of the paid order, when the signature holds and the trade succeeded | chiama | mall-portal/src/main/java/com/macro/mall/portal/service/impl/AlipayServiceImpl.java:97 | portalOrderService.paySuccessByOrderSn(outTradeNo,1) |
| 3 | Member order routes | Order | status «waiting for shipment», time and method of payment | scrive | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java:260 | orderMapper.updateByPrimaryKeySelective(order) |
| 4 | Member order routes | Stock unit | locked quantity turned into sold quantity | scrive | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java:263 | portalOrderDao.updateSkuStock |

### Payment check on Alipay

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | funzionale |
| nodes | Mobile mall app, Alipay payment routes, Alipay, Member order routes, Order, Stock unit |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Alipay payment routes | GET /alipay/query |

**Effects**

| node | what |
| --- | --- |
| Mobile mall app | the status of the payment |
| Order | the order is paid when the trade succeeded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mobile mall app | Alipay payment routes | order number or trade number | chiama | mall-portal/src/main/java/com/macro/mall/portal/controller/AlipayController.java:67 | /query |
| 2 | Alipay payment routes | Alipay | trade query | chiama | mall-portal/src/main/java/com/macro/mall/portal/service/impl/AlipayServiceImpl.java:125 | alipayClient.execute(request) |
| 3 | Alipay payment routes | Member order routes | number of the paid order, when the trade succeeded | chiama | mall-portal/src/main/java/com/macro/mall/portal/service/impl/AlipayServiceImpl.java:132 | portalOrderService.paySuccessByOrderSn(outTradeNo,1) |
| 4 | Member order routes | Order | status «waiting for shipment», time and method of payment | scrive | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java:260 | orderMapper.updateByPrimaryKeySelective(order) |
| 5 | Member order routes | Stock unit | locked quantity turned into sold quantity | scrive | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java:263 | portalOrderDao.updateSkuStock |
| 6 | Alipay payment routes | Mobile mall app | status of the trade | trasferisce | mall-portal/src/main/java/com/macro/mall/portal/controller/AlipayController.java:70 | alipayService.query(outTradeNo,tradeNo) |

### Payment confirmation by the client

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | funzionale |
| nodes | Mobile mall app, Member order routes, Order, Stock unit |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Member order routes | POST /order/paySuccess |

**Effects**

| node | what |
| --- | --- |
| Order | the order is marked as paid on the word of the caller |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mobile mall app | Member order routes | order id and payment method | chiama | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsPortalOrderController.java:49 | /paySuccess |
| 2 | Member order routes | Order | status «waiting for shipment», time and method of payment | scrive | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java:260 | orderMapper.updateByPrimaryKeySelective(order) |
| 3 | Member order routes | Stock unit | locked quantity turned into sold quantity | scrive | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java:263 | portalOrderDao.updateSkuStock |

### File upload to MinIO

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Admin web, MinIO upload routes, MinIO |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | MinIO upload routes | POST /minio/upload, open to everyone |

**Effects**

| node | what |
| --- | --- |
| MinIO | the stored file |
| Admin web | the address of the file |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Admin web | MinIO upload routes | file | chiama | mall-admin/src/main/java/com/macro/mall/controller/MinioController.java:42 | /upload |
| 2 | MinIO upload routes | MinIO | bucket with a public read policy, when it is missing | scrive | mall-admin/src/main/java/com/macro/mall/controller/MinioController.java:56 | minioClient.makeBucket |
| 3 | MinIO upload routes | MinIO | file under the date of the day | scrive | mall-admin/src/main/java/com/macro/mall/controller/MinioController.java:74 | minioClient.putObject(putObjectArgs) |
| 4 | MinIO upload routes | Admin web | name and address of the file | trasferisce | mall-admin/src/main/java/com/macro/mall/controller/MinioController.java:79 | CommonResult.success(minioUploadDto) |

### File deletion from MinIO

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Admin web, MinIO upload routes, MinIO |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | MinIO upload routes | POST /minio/delete |

**Effects**

| node | what |
| --- | --- |
| MinIO | the file is gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Admin web | MinIO upload routes | object name | chiama | mall-admin/src/main/java/com/macro/mall/controller/MinioController.java:103 | /delete |
| 2 | MinIO upload routes | MinIO | removal of the object | scrive | mall-admin/src/main/java/com/macro/mall/controller/MinioController.java:111 | minioClient.removeObject |

### File upload to Aliyun OSS

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Admin web, Aliyun OSS upload routes, Aliyun OSS |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Aliyun OSS upload routes | GET /aliyun/oss/policy |
| rotta | Aliyun OSS upload routes | POST /aliyun/oss/callback, called by the service |

**Effects**

| node | what |
| --- | --- |
| Aliyun OSS | the stored file |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Admin web | Aliyun OSS upload routes | request for an upload policy | chiama | mall-admin/src/main/java/com/macro/mall/controller/OssController.java:30 | /policy |
| 2 | Aliyun OSS upload routes | Admin web | signed policy, folder, callback and address of the bucket | trasferisce | mall-admin/src/main/java/com/macro/mall/controller/OssController.java:34 | CommonResult.success(result) |
| 3 | Admin web | Aliyun OSS | file with the signed policy | scrive | mall-admin/src/main/java/com/macro/mall/service/impl/OssServiceImpl.java:82 | result.setHost(action) |
| 4 | Aliyun OSS | Aliyun OSS upload routes | name, size, type and dimensions of the uploaded file | attiva | mall-admin/src/main/java/com/macro/mall/service/impl/OssServiceImpl.java:62 | callback.setCallbackUrl(ALIYUN_OSS_CALLBACK) |

### Product import into the search index

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Product search routes, Product, Search product |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Product search routes | POST /esProduct/importAll |
| rotta | Product search routes | POST /esProduct/create/{id} |

**Effects**

| node | what |
| --- | --- |
| Search product | the index holds the published products |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Product | Product search routes | published products with their attribute values, all or one | legge | mall-search/src/main/java/com/macro/mall/search/service/impl/EsProductServiceImpl.java:46 | productDao.getAllEsProductList(null) |
| 2 | Product search routes | Search product | one document per product | scrive | mall-search/src/main/java/com/macro/mall/search/service/impl/EsProductServiceImpl.java:47 | productRepository.saveAll(esProductList) |

### Product removal from the search index

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Product search routes, Search product |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Product search routes | GET /esProduct/delete/{id} |
| rotta | Product search routes | POST /esProduct/delete/batch |

**Effects**

| node | what |
| --- | --- |
| Search product | the products are out of the index |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Product search routes | Search product | removal of one document | scrive | mall-search/src/main/java/com/macro/mall/search/service/impl/EsProductServiceImpl.java:59 | productRepository.deleteById(id) |
| 2 | Product search routes | Search product | removal of several documents | scrive | mall-search/src/main/java/com/macro/mall/search/service/impl/EsProductServiceImpl.java:82 | productRepository.deleteAll(esProductList) |

### Request logging

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Request log aspect, Log configuration, Log files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Request log aspect | any route of the Admin, Portal and Search APIs |

**Effects**

| node | what |
| --- | --- |
| Log files | the request is in the log of the server |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Request log aspect | Log configuration | one record per request | chiama | mall-common/src/main/java/com/macro/mall/common/log/WebLogAspect.java:89 | LOGGER.info(Markers.appendEntries(logMap) |
| 2 | Log configuration | Log files | log lines | scrive | mall-common/src/main/resources/logback-spring.xml:33 | ${LOG_FILE_PATH}/debug/${APP_NAME} |

### Log shipping

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Log configuration, Logstash, Elasticsearch, Kibana |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Log configuration | a log event of a server |

**Effects**

| node | what |
| --- | --- |
| Elasticsearch | the searchable log |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Log configuration | Logstash | log events as JSON, when logstash.enableInnerLog is true | trasferisce | mall-common/src/main/resources/logback-spring.xml:167 | ${LOG_STASH_HOST}:4563 |
| 2 | Logstash | Elasticsearch | one document per event in a daily index | scrive | document/elk/logstash.conf:47 | mall-%{type}-%{+YYYY.MM.dd} |
| 3 | Elasticsearch | Kibana | indexed log events | legge | document/docker/docker-compose-env.yml:78 | elasticsearch.hosts=http://es:9200 |

### API documentation view

| field | value |
| --- | --- |
| area | esercizio |
| types | funzionale |
| nodes | Developer, Admin API documentation, Portal API documentation, Search API documentation, Demo API documentation |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Admin API documentation | GET /swagger-ui.html |

**Effects**

| node | what |
| --- | --- |
| Admin API documentation | the routes of the server, which can be tried from the page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Admin API documentation | request for the page | attiva | document/reference/deploy-windows.md:93 | http://localhost:8080/swagger-ui.html |
| 2 | Developer | Search API documentation | request for the page | attiva | document/reference/deploy-windows.md:98 | http://localhost:8081/swagger-ui.html |
| 3 | Developer | Portal API documentation | request for the page | attiva | document/reference/deploy-windows.md:105 | http://localhost:8085/swagger-ui.html |
| 4 | Developer | Demo API documentation | request for the page | attiva | mall-demo/src/main/resources/application.yml:38 | path: /swagger-ui.html |

### Data access code generation

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, MyBatis generator, MySQL, Relational database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | MyBatis generator | the main method of Generator |

**Effects**

| node | what |
| --- | --- |
| Relational database | model classes and mappers that match the tables |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | MyBatis generator | run of the main class | attiva | mall-mbg/src/main/java/com/macro/mall/Generator.java:17 | public static void main |
| 2 | MySQL | MyBatis generator | structure of every table | legge | mall-mbg/src/main/resources/generatorConfig.xml:45 | tableName="%" |
| 3 | MyBatis generator | Relational database | model classes and mappers | scrive | mall-mbg/src/main/java/com/macro/mall/Generator.java:32 | myBatisGenerator.generate(null) |

### Server image build

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Maven build, Container scripts, Docker |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Maven build | the package phase of a server module |
| comando | Container scripts | run.sh |

**Effects**

| node | what |
| --- | --- |
| Docker | the image mall/<module>:1.0-SNAPSHOT |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Maven build | packaging of the modules | attiva | pom.xml:226 | <phase>package</phase> |
| 2 | Maven build | Docker | image of a server with its jar | trasferisce | pom.xml:234 | <dockerHost>${docker.host}</dockerHost> |
| 3 | Developer | Container scripts | run of the script beside the jar | attiva | document/sh/run.sh:1 | #!/usr/bin/env bash |
| 4 | Container scripts | Docker | image of the Admin API from the Dockerfile | chiama | document/sh/run.sh:18 | docker build -t |

### Infrastructure start

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Infrastructure stack definition, MySQL, Redis, Nginx, RabbitMQ, Elasticsearch, Logstash, Kibana, MongoDB, MinIO |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Infrastructure stack definition | the start of the compose file |

**Effects**

| node | what |
| --- | --- |
| MySQL | the services the servers connect to are running; the schema is not imported |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Infrastructure stack definition | MySQL | container on port 3306 | attiva | document/docker/docker-compose-env.yml:4 | image: mysql:5.7 |
| 2 | Infrastructure stack definition | Redis | container on port 6379 | attiva | document/docker/docker-compose-env.yml:17 | image: redis:7 |
| 3 | Infrastructure stack definition | Nginx | container on port 80 | attiva | document/docker/docker-compose-env.yml:25 | image: nginx:1.22 |
| 4 | Infrastructure stack definition | RabbitMQ | container on ports 5672 and 15672 | attiva | document/docker/docker-compose-env.yml:34 | image: rabbitmq:3.9.11-management |
| 5 | Infrastructure stack definition | Elasticsearch | container on ports 9200 and 9300 | attiva | document/docker/docker-compose-env.yml:42 | image: elasticsearch:7.17.3 |
| 6 | Infrastructure stack definition | Logstash | container on ports 4560 to 4563 | attiva | document/docker/docker-compose-env.yml:55 | image: logstash:7.17.3 |
| 7 | Infrastructure stack definition | Kibana | container on port 5601 | attiva | document/docker/docker-compose-env.yml:71 | image: kibana:7.17.3 |
| 8 | Infrastructure stack definition | MongoDB | container on port 27017 | attiva | document/docker/docker-compose-env.yml:82 | image: mongo:4 |
| 9 | Infrastructure stack definition | MinIO | container on ports 9090 and 9001 | attiva | document/docker/docker-compose-env.yml:89 | image: minio/minio |

### Server start in containers

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Application stack definition, Container scripts, Admin API, Portal API, Search API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Application stack definition | the start of the compose file |
| comando | Container scripts | mall-admin.sh, mall-search.sh and mall-portal.sh |

**Effects**

| node | what |
| --- | --- |
| Admin API | the server answers on port 8080 |
| Portal API | the server answers on port 8085 |
| Search API | the server answers on port 8081 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Application stack definition | Admin API | container on port 8080 | attiva | document/docker/docker-compose-app.yml:4 | image: mall/mall-admin:1.0-SNAPSHOT |
| 2 | Application stack definition | Search API | container on port 8081 | attiva | document/docker/docker-compose-app.yml:16 | image: mall/mall-search:1.0-SNAPSHOT |
| 3 | Application stack definition | Portal API | container on port 8085 | attiva | document/docker/docker-compose-app.yml:29 | image: mall/mall-portal:1.0-SNAPSHOT |
| 4 | Container scripts | Admin API | container on port 8080 | attiva | document/sh/mall-admin.sh:9 | docker run -p 8080:8080 |
| 5 | Container scripts | Search API | container on port 8081 | attiva | document/sh/mall-search.sh:9 | docker run -p 8081:8081 |
| 6 | Container scripts | Portal API | container on port 8085 | attiva | document/sh/mall-portal.sh:9 | docker run -p 8085:8085 |

### Demo call to the Admin API

| field | value |
| --- | --- |
| area | esercizio |
| types | funzionale |
| nodes | RestTemplate demo routes, Brand management routes, Product attribute category management routes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | RestTemplate demo routes | the seven routes under /template |

**Effects**

| node | what |
| --- | --- |
| RestTemplate demo routes | the answer of the Admin API is returned as it is |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | RestTemplate demo routes | Brand management routes | brand id | chiama | mall-demo/src/main/java/com/macro/mall/demo/controller/RestTemplateDemoController.java:41 | HOST_MALL_ADMIN + "/brand/{id}" |
| 2 | RestTemplate demo routes | Brand management routes | new brand | chiama | mall-demo/src/main/java/com/macro/mall/demo/controller/RestTemplateDemoController.java:80 | HOST_MALL_ADMIN + "/brand/create" |
| 3 | RestTemplate demo routes | Product attribute category management routes | name of a new attribute category | chiama | mall-demo/src/main/java/com/macro/mall/demo/controller/RestTemplateDemoController.java:98 | /productAttribute/category/create |

### Demo brand saving

| field | value |
| --- | --- |
| area | esercizio |
| types | funzionale |
| nodes | Demo brand routes, Brand |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Demo brand routes | POST /brand/create |
| rotta | Demo brand routes | POST /brand/update/{id} |

**Effects**

| node | what |
| --- | --- |
| Brand | the saved brand |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Demo brand routes | Brand | new brand | scrive | mall-demo/src/main/java/com/macro/mall/demo/service/impl/DemoServiceImpl.java:33 | brandMapper.insertSelective(pmsBrand) |
| 2 | Demo brand routes | Brand | changed brand | scrive | mall-demo/src/main/java/com/macro/mall/demo/service/impl/DemoServiceImpl.java:41 | brandMapper.updateByPrimaryKeySelective(pmsBrand) |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | yes |
| dati dell'utente | yes |
| integrazioni esterne | yes |
| comunicazioni | no |
| amministrazione | yes |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| maven-module | . | pom.xml |
| maven-module | mall-common | mall-common/pom.xml |
| maven-module | mall-mbg | mall-mbg/pom.xml |
| maven-module | mall-security | mall-security/pom.xml |
| maven-module | mall-demo | mall-demo/pom.xml |
| maven-module | mall-admin | mall-admin/pom.xml |
| maven-module | mall-search | mall-search/pom.xml |
| maven-module | mall-portal | mall-portal/pom.xml |

## 6. Modules

| name | type | root | tool | manifest | lockfile | packaging | parent | aggregates | languages | toolchains | technologies | start | test | runnable | description | aggregator |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| com.macro.mall:mall |  | . | maven | pom.xml |  | pom | org.springframework.boot:spring-boot-starter-parent:3.5.14 | com.macro.mall:mall-common, com.macro.mall:mall-mbg, com.macro.mall:mall-security, com.macro.mall:mall-demo, com.macro.mall:mall-admin, com.macro.mall:mall-search, com.macro.mall:mall-portal |  | `[{"tool": "java", "version": "17", "declared_in": "pom.xml"}]` | maven, spring-boot, lombok, junit-jupiter, mockito, docker |  |  | no | Maven parent and aggregator of the mall e-commerce system: lists the seven modules and manages versions and the Docker image build. |  |
| com.macro.mall:mall-common | library | mall-common | maven | mall-common/pom.xml |  | jar | com.macro.mall:mall:1.0-SNAPSHOT |  | java, xml | `[{"tool": "java", "version": "17", "declared_in": "pom.xml"}]` | spring-mvc, spring-data-redis, logback, springdoc, pagehelper |  |  | no | Common code of the mall servers: API result types, exceptions, Redis service, request logging and base configuration. | pom.xml |
| com.macro.mall:mall-mbg | library | mall-mbg | maven | mall-mbg/pom.xml |  | jar | com.macro.mall:mall:1.0-SNAPSHOT |  | java, xml | `[{"tool": "java", "version": "17", "declared_in": "pom.xml"}]` | mybatis, mybatis-generator, pagehelper, druid, mysql |  |  | no | Model classes and MyBatis mappers generated from the database, with the MyBatis Generator that writes them. | pom.xml |
| com.macro.mall:mall-security | library | mall-security | maven | mall-security/pom.xml |  | jar | com.macro.mall:mall:1.0-SNAPSHOT |  | java | `[{"tool": "java", "version": "17", "declared_in": "pom.xml"}]` | spring-mvc, spring-security, spring-data-redis |  |  | no | Shared Spring Security and JWT configuration of the mall servers: token filter, dynamic permissions and handlers. | pom.xml |
| com.macro.mall:mall-demo | service | mall-demo | maven | mall-demo/pom.xml |  | jar | com.macro.mall:mall:1.0-SNAPSHOT |  | java | `[{"tool": "java", "version": "17", "declared_in": "pom.xml"}]` | spring-boot, thymeleaf, spring-security | `{"command": "mvn spring-boot:run", "declared_in": "mall-demo/pom.xml", "port": 8082}` |  | yes | Spring Boot demo application for mall, with sample REST endpoints on port 8082. | pom.xml |
| com.macro.mall:mall-admin | service | mall-admin | maven | mall-admin/pom.xml |  | jar | com.macro.mall:mall:1.0-SNAPSHOT |  | java, xml | `[{"tool": "java", "version": "17", "declared_in": "pom.xml"}, {"tool": "java", "version": "openjdk:17", "declared_in": "document/sh/Dockerfile"}]` | spring-boot, minio, aliyun-oss, docker | `{"command": "java -jar /mall-admin-1.0-SNAPSHOT.jar", "declared_in": "document/sh/Dockerfile", "port": 8080}` |  | yes | Spring Boot REST API of the mall back office (products, orders, promotions, members, permissions), on port 8080. | pom.xml |
| com.macro.mall:mall-search | service | mall-search | maven | mall-search/pom.xml |  | jar | com.macro.mall:mall:1.0-SNAPSHOT |  | java, xml | `[{"tool": "java", "version": "17", "declared_in": "pom.xml"}]` | spring-boot, spring-data-elasticsearch, docker | `{"command": "java -jar -Dspring.profiles.active=prod /${project.build.finalName}.jar", "declared_in": "pom.xml", "port": 8081}` |  | yes | Spring Boot product search API of mall on Elasticsearch, on port 8081. | pom.xml |
| com.macro.mall:mall-portal | service | mall-portal | maven | mall-portal/pom.xml |  | jar | com.macro.mall:mall:1.0-SNAPSHOT |  | java, xml | `[{"tool": "java", "version": "17", "declared_in": "pom.xml"}]` | spring-boot, spring-data-mongodb, spring-data-redis, spring-amqp, alipay, docker | `{"command": "java -jar -Dspring.profiles.active=prod /${project.build.finalName}.jar", "declared_in": "pom.xml", "port": 8085}` |  | yes | Spring Boot REST API of the mall storefront (members, cart, orders, payment), on port 8085. | pom.xml |

## 7. Edges between modules

| kind | from | to | declared_in | at | via |
| --- | --- | --- | --- | --- | --- |
| aggregates | com.macro.mall:mall | com.macro.mall:mall-common |  | pom.xml:13 |  |
| aggregates | com.macro.mall:mall | com.macro.mall:mall-mbg |  | pom.xml:14 |  |
| aggregates | com.macro.mall:mall | com.macro.mall:mall-security |  | pom.xml:15 |  |
| aggregates | com.macro.mall:mall | com.macro.mall:mall-demo |  | pom.xml:16 |  |
| aggregates | com.macro.mall:mall | com.macro.mall:mall-admin |  | pom.xml:17 |  |
| aggregates | com.macro.mall:mall | com.macro.mall:mall-search |  | pom.xml:18 |  |
| aggregates | com.macro.mall:mall | com.macro.mall:mall-portal |  | pom.xml:19 |  |
| dependency | com.macro.mall:mall-mbg | com.macro.mall:mall-common |  | mall-mbg/pom.xml:24 |  |
| dependency | com.macro.mall:mall-security | com.macro.mall:mall-common |  | mall-security/pom.xml:22 |  |
| dependency | com.macro.mall:mall-admin | com.macro.mall:mall-mbg |  | mall-admin/pom.xml:22 |  |
| dependency | com.macro.mall:mall-admin | com.macro.mall:mall-security |  | mall-admin/pom.xml:26 |  |
| dependency | com.macro.mall:mall-portal | com.macro.mall:mall-mbg |  | mall-portal/pom.xml:23 |  |
| dependency | com.macro.mall:mall-portal | com.macro.mall:mall-security |  | mall-portal/pom.xml:27 |  |
| dependency | com.macro.mall:mall-search | com.macro.mall:mall-mbg |  | mall-search/pom.xml:23 |  |
| dependency | com.macro.mall:mall-demo | com.macro.mall:mall-mbg |  | mall-demo/pom.xml:22 |  |
| http | com.macro.mall:mall-demo | com.macro.mall:mall-admin | mall-demo/src/main/resources/application.yml:33 | mall-demo/src/main/java/com/macro/mall/demo/controller/RestTemplateDemoController.java:34 | host.mall.admin=http://localhost:8080 |

## 8. External services and projects

| type | declared_in | registry | used_by |
| --- | --- | --- | --- |
| database | document/docker/docker-compose-env.yml, mall-mbg/pom.xml, mall-mbg/src/main/resources/generator.properties, mall-admin/src/main/resources/application-dev.yml, mall-portal/src/main/resources/application-dev.yml, mall-search/src/main/resources/application-dev.yml, mall-demo/src/main/resources/application.yml | mysql | mall-admin/src/main/java/com/macro/mall/config/MyBatisConfig.java::MyBatisConfig, mall-portal/src/main/java/com/macro/mall/portal/config/MyBatisConfig.java::MyBatisConfig, mall-search/src/main/java/com/macro/mall/search/config/MyBatisConfig.java::MyBatisConfig, mall-demo/src/main/java/com/macro/mall/demo/config/MyBatisConfig.java::MyBatisConfig, mall-mbg/src/main/java/com/macro/mall/Generator.java::main |
| database | document/docker/docker-compose-env.yml, mall-common/pom.xml, mall-security/pom.xml, mall-portal/pom.xml, mall-admin/src/main/resources/application-dev.yml, mall-portal/src/main/resources/application-dev.yml | redis | mall-common/src/main/java/com/macro/mall/common/service/impl/RedisServiceImpl.java::RedisServiceImpl, mall-security/src/main/java/com/macro/mall/security/config/RedisConfig.java::RedisConfig |
| database | document/docker/docker-compose-env.yml, mall-portal/pom.xml, mall-portal/src/main/resources/application-dev.yml | mongodb | mall-portal/src/main/java/com/macro/mall/portal/repository/MemberBrandAttentionRepository.java::MemberBrandAttentionRepository, mall-portal/src/main/java/com/macro/mall/portal/repository/MemberProductCollectionRepository.java::MemberProductCollectionRepository, mall-portal/src/main/java/com/macro/mall/portal/repository/MemberReadHistoryRepository.java::MemberReadHistoryRepository |
| coda | document/docker/docker-compose-env.yml, mall-portal/pom.xml, mall-portal/src/main/resources/application-dev.yml | rabbitmq | mall-portal/src/main/java/com/macro/mall/portal/component/CancelOrderSender.java::CancelOrderSender.sendMessage, mall-portal/src/main/java/com/macro/mall/portal/component/CancelOrderReceiver.java::CancelOrderReceiver.handle, mall-portal/src/main/java/com/macro/mall/portal/config/RabbitMqConfig.java::RabbitMqConfig |
| database | document/docker/docker-compose-env.yml, mall-search/pom.xml, mall-search/src/main/resources/application-dev.yml, document/elk/logstash.conf | elasticsearch | mall-search/src/main/java/com/macro/mall/search/repository/EsProductRepository.java::EsProductRepository, mall-search/src/main/java/com/macro/mall/search/service/impl/EsProductServiceImpl.java::EsProductServiceImpl |
| servizio o API | document/docker/docker-compose-env.yml, document/elk/logstash.conf, mall-common/pom.xml, mall-demo/pom.xml | logstash | mall-common/src/main/resources/logback-spring.xml:78, mall-common/src/main/java/com/macro/mall/common/log/WebLogAspect.java::WebLogAspect |
| servizio o API | document/docker/docker-compose-env.yml | kibana |  |
| servizio o API | document/docker/docker-compose-env.yml, document/docker/nginx.conf | nginx |  |
| servizio o API | document/docker/docker-compose-env.yml, mall-admin/pom.xml, mall-admin/src/main/resources/application-dev.yml | minio | mall-admin/src/main/java/com/macro/mall/controller/MinioController.java::MinioController.upload, mall-admin/src/main/java/com/macro/mall/controller/MinioController.java::MinioController.delete |
| servizio o API | mall-admin/pom.xml, mall-admin/src/main/resources/application.yml | aliyun-oss | mall-admin/src/main/java/com/macro/mall/config/OssConfig.java::OssConfig.ossClient, mall-admin/src/main/java/com/macro/mall/service/impl/OssServiceImpl.java::OssServiceImpl.policy |
| servizio o API | mall-portal/pom.xml, mall-portal/src/main/resources/application-dev.yml, mall-portal/src/main/resources/application-prod.yml | alipay | mall-portal/src/main/java/com/macro/mall/portal/config/AlipayClientConfig.java::AlipayClientConfig.alipayClient, mall-portal/src/main/java/com/macro/mall/portal/service/impl/AlipayServiceImpl.java::AlipayServiceImpl |
| servizio o API | pom.xml, document/sh/Dockerfile, document/sh/run.sh, document/docker/docker-compose-app.yml, document/docker/docker-compose-env.yml | docker |  |

## 9. Entry points

### route

| module | method | path | handler | at | literal | redirects_to |
| --- | --- | --- | --- | --- | --- | --- |
| com.macro.mall:mall-admin | GET | /prefrenceArea/listAll | mall-admin/src/main/java/com/macro/mall/controller/CmsPrefrenceAreaController.java::CmsPrefrenceAreaController.listAll | mall-admin/src/main/java/com/macro/mall/controller/CmsPrefrenceAreaController.java:28 | /listAll |  |
| com.macro.mall:mall-admin | GET | /subject/listAll | mall-admin/src/main/java/com/macro/mall/controller/CmsSubjectController.java::CmsSubjectController.listAll | mall-admin/src/main/java/com/macro/mall/controller/CmsSubjectController.java:30 | /listAll |  |
| com.macro.mall:mall-admin | GET | /subject/list | mall-admin/src/main/java/com/macro/mall/controller/CmsSubjectController.java::CmsSubjectController.getList | mall-admin/src/main/java/com/macro/mall/controller/CmsSubjectController.java:38 | /list |  |
| com.macro.mall:mall-admin | POST | /minio/upload | mall-admin/src/main/java/com/macro/mall/controller/MinioController.java::MinioController.upload | mall-admin/src/main/java/com/macro/mall/controller/MinioController.java:42 | /upload |  |
| com.macro.mall:mall-admin | POST | /minio/delete | mall-admin/src/main/java/com/macro/mall/controller/MinioController.java::MinioController.delete | mall-admin/src/main/java/com/macro/mall/controller/MinioController.java:103 | /delete |  |
| com.macro.mall:mall-admin | GET | /companyAddress/list | mall-admin/src/main/java/com/macro/mall/controller/OmsCompanyAddressController.java::OmsCompanyAddressController.list | mall-admin/src/main/java/com/macro/mall/controller/OmsCompanyAddressController.java:28 | /list |  |
| com.macro.mall:mall-admin | GET | /order/list | mall-admin/src/main/java/com/macro/mall/controller/OmsOrderController.java::OmsOrderController.list | mall-admin/src/main/java/com/macro/mall/controller/OmsOrderController.java:28 | /list |  |
| com.macro.mall:mall-admin | POST | /order/update/delivery | mall-admin/src/main/java/com/macro/mall/controller/OmsOrderController.java::OmsOrderController.delivery | mall-admin/src/main/java/com/macro/mall/controller/OmsOrderController.java:38 | /update/delivery |  |
| com.macro.mall:mall-admin | POST | /order/update/close | mall-admin/src/main/java/com/macro/mall/controller/OmsOrderController.java::OmsOrderController.close | mall-admin/src/main/java/com/macro/mall/controller/OmsOrderController.java:49 | /update/close |  |
| com.macro.mall:mall-admin | POST | /order/delete | mall-admin/src/main/java/com/macro/mall/controller/OmsOrderController.java::OmsOrderController.delete | mall-admin/src/main/java/com/macro/mall/controller/OmsOrderController.java:60 | /delete |  |
| com.macro.mall:mall-admin | GET | /order/{id} | mall-admin/src/main/java/com/macro/mall/controller/OmsOrderController.java::OmsOrderController.detail | mall-admin/src/main/java/com/macro/mall/controller/OmsOrderController.java:71 | /{id} |  |
| com.macro.mall:mall-admin | POST | /order/update/receiverInfo | mall-admin/src/main/java/com/macro/mall/controller/OmsOrderController.java::OmsOrderController.updateReceiverInfo | mall-admin/src/main/java/com/macro/mall/controller/OmsOrderController.java:79 | /update/receiverInfo |  |
| com.macro.mall:mall-admin | POST | /order/update/moneyInfo | mall-admin/src/main/java/com/macro/mall/controller/OmsOrderController.java::OmsOrderController.updateReceiverInfo | mall-admin/src/main/java/com/macro/mall/controller/OmsOrderController.java:90 | /update/moneyInfo |  |
| com.macro.mall:mall-admin | POST | /order/update/note | mall-admin/src/main/java/com/macro/mall/controller/OmsOrderController.java::OmsOrderController.updateNote | mall-admin/src/main/java/com/macro/mall/controller/OmsOrderController.java:101 | /update/note |  |
| com.macro.mall:mall-admin | GET | /returnApply/list | mall-admin/src/main/java/com/macro/mall/controller/OmsOrderReturnApplyController.java::OmsOrderReturnApplyController.list | mall-admin/src/main/java/com/macro/mall/controller/OmsOrderReturnApplyController.java:30 | /list |  |
| com.macro.mall:mall-admin | POST | /returnApply/delete | mall-admin/src/main/java/com/macro/mall/controller/OmsOrderReturnApplyController.java::OmsOrderReturnApplyController.delete | mall-admin/src/main/java/com/macro/mall/controller/OmsOrderReturnApplyController.java:40 | /delete |  |
| com.macro.mall:mall-admin | GET | /returnApply/{id} | mall-admin/src/main/java/com/macro/mall/controller/OmsOrderReturnApplyController.java::OmsOrderReturnApplyController.getItem | mall-admin/src/main/java/com/macro/mall/controller/OmsOrderReturnApplyController.java:51 | /{id} |  |
| com.macro.mall:mall-admin | POST | /returnApply/update/status/{id} | mall-admin/src/main/java/com/macro/mall/controller/OmsOrderReturnApplyController.java::OmsOrderReturnApplyController.updateStatus | mall-admin/src/main/java/com/macro/mall/controller/OmsOrderReturnApplyController.java:59 | /update/status/{id} |  |
| com.macro.mall:mall-admin | POST | /returnReason/create | mall-admin/src/main/java/com/macro/mall/controller/OmsOrderReturnReasonController.java::OmsOrderReturnReasonController.create | mall-admin/src/main/java/com/macro/mall/controller/OmsOrderReturnReasonController.java:27 | /create |  |
| com.macro.mall:mall-admin | POST | /returnReason/update/{id} | mall-admin/src/main/java/com/macro/mall/controller/OmsOrderReturnReasonController.java::OmsOrderReturnReasonController.update | mall-admin/src/main/java/com/macro/mall/controller/OmsOrderReturnReasonController.java:38 | /update/{id} |  |
| com.macro.mall:mall-admin | POST | /returnReason/delete | mall-admin/src/main/java/com/macro/mall/controller/OmsOrderReturnReasonController.java::OmsOrderReturnReasonController.delete | mall-admin/src/main/java/com/macro/mall/controller/OmsOrderReturnReasonController.java:49 | /delete |  |
| com.macro.mall:mall-admin | GET | /returnReason/list | mall-admin/src/main/java/com/macro/mall/controller/OmsOrderReturnReasonController.java::OmsOrderReturnReasonController.list | mall-admin/src/main/java/com/macro/mall/controller/OmsOrderReturnReasonController.java:60 | /list |  |
| com.macro.mall:mall-admin | GET | /returnReason/{id} | mall-admin/src/main/java/com/macro/mall/controller/OmsOrderReturnReasonController.java::OmsOrderReturnReasonController.getItem | mall-admin/src/main/java/com/macro/mall/controller/OmsOrderReturnReasonController.java:69 | /{id} |  |
| com.macro.mall:mall-admin | POST | /returnReason/update/status | mall-admin/src/main/java/com/macro/mall/controller/OmsOrderReturnReasonController.java::OmsOrderReturnReasonController.updateStatus | mall-admin/src/main/java/com/macro/mall/controller/OmsOrderReturnReasonController.java:77 | /update/status |  |
| com.macro.mall:mall-admin | GET | /orderSetting/{id} | mall-admin/src/main/java/com/macro/mall/controller/OmsOrderSettingController.java::OmsOrderSettingController.getItem | mall-admin/src/main/java/com/macro/mall/controller/OmsOrderSettingController.java:24 | /{id} |  |
| com.macro.mall:mall-admin | POST | /orderSetting/update/{id} | mall-admin/src/main/java/com/macro/mall/controller/OmsOrderSettingController.java::OmsOrderSettingController.update | mall-admin/src/main/java/com/macro/mall/controller/OmsOrderSettingController.java:32 | /update/{id} |  |
| com.macro.mall:mall-admin | GET | /aliyun/oss/policy | mall-admin/src/main/java/com/macro/mall/controller/OssController.java::OssController.policy | mall-admin/src/main/java/com/macro/mall/controller/OssController.java:30 | /policy |  |
| com.macro.mall:mall-admin | POST | /aliyun/oss/callback | mall-admin/src/main/java/com/macro/mall/controller/OssController.java::OssController.callback | mall-admin/src/main/java/com/macro/mall/controller/OssController.java:38 | callback |  |
| com.macro.mall:mall-admin | GET | /brand/listAll | mall-admin/src/main/java/com/macro/mall/controller/PmsBrandController.java::PmsBrandController.getList | mall-admin/src/main/java/com/macro/mall/controller/PmsBrandController.java:29 | /listAll |  |
| com.macro.mall:mall-admin | POST | /brand/create | mall-admin/src/main/java/com/macro/mall/controller/PmsBrandController.java::PmsBrandController.create | mall-admin/src/main/java/com/macro/mall/controller/PmsBrandController.java:36 | /create |  |
| com.macro.mall:mall-admin | POST | /brand/update/{id} | mall-admin/src/main/java/com/macro/mall/controller/PmsBrandController.java::PmsBrandController.update | mall-admin/src/main/java/com/macro/mall/controller/PmsBrandController.java:50 | /update/{id} |  |
| com.macro.mall:mall-admin | GET | /brand/delete/{id} | mall-admin/src/main/java/com/macro/mall/controller/PmsBrandController.java::PmsBrandController.delete | mall-admin/src/main/java/com/macro/mall/controller/PmsBrandController.java:65 | /delete/{id} |  |
| com.macro.mall:mall-admin | GET | /brand/list | mall-admin/src/main/java/com/macro/mall/controller/PmsBrandController.java::PmsBrandController.getList | mall-admin/src/main/java/com/macro/mall/controller/PmsBrandController.java:77 | /list |  |
| com.macro.mall:mall-admin | GET | /brand/{id} | mall-admin/src/main/java/com/macro/mall/controller/PmsBrandController.java::PmsBrandController.getItem | mall-admin/src/main/java/com/macro/mall/controller/PmsBrandController.java:88 | /{id} |  |
| com.macro.mall:mall-admin | POST | /brand/delete/batch | mall-admin/src/main/java/com/macro/mall/controller/PmsBrandController.java::PmsBrandController.deleteBatch | mall-admin/src/main/java/com/macro/mall/controller/PmsBrandController.java:95 | /delete/batch |  |
| com.macro.mall:mall-admin | POST | /brand/update/showStatus | mall-admin/src/main/java/com/macro/mall/controller/PmsBrandController.java::PmsBrandController.updateShowStatus | mall-admin/src/main/java/com/macro/mall/controller/PmsBrandController.java:107 | /update/showStatus |  |
| com.macro.mall:mall-admin | POST | /brand/update/factoryStatus | mall-admin/src/main/java/com/macro/mall/controller/PmsBrandController.java::PmsBrandController.updateFactoryStatus | mall-admin/src/main/java/com/macro/mall/controller/PmsBrandController.java:120 | /update/factoryStatus |  |
| com.macro.mall:mall-admin | POST | /productAttribute/category/create | mall-admin/src/main/java/com/macro/mall/controller/PmsProductAttributeCategoryController.java::PmsProductAttributeCategoryController.create | mall-admin/src/main/java/com/macro/mall/controller/PmsProductAttributeCategoryController.java:28 | /create |  |
| com.macro.mall:mall-admin | POST | /productAttribute/category/update/{id} | mall-admin/src/main/java/com/macro/mall/controller/PmsProductAttributeCategoryController.java::PmsProductAttributeCategoryController.update | mall-admin/src/main/java/com/macro/mall/controller/PmsProductAttributeCategoryController.java:40 | /update/{id} |  |
| com.macro.mall:mall-admin | GET | /productAttribute/category/delete/{id} | mall-admin/src/main/java/com/macro/mall/controller/PmsProductAttributeCategoryController.java::PmsProductAttributeCategoryController.delete | mall-admin/src/main/java/com/macro/mall/controller/PmsProductAttributeCategoryController.java:52 | /delete/{id} |  |
| com.macro.mall:mall-admin | GET | /productAttribute/category/{id} | mall-admin/src/main/java/com/macro/mall/controller/PmsProductAttributeCategoryController.java::PmsProductAttributeCategoryController.getItem | mall-admin/src/main/java/com/macro/mall/controller/PmsProductAttributeCategoryController.java:64 | /{id} |  |
| com.macro.mall:mall-admin | GET | /productAttribute/category/list | mall-admin/src/main/java/com/macro/mall/controller/PmsProductAttributeCategoryController.java::PmsProductAttributeCategoryController.getList | mall-admin/src/main/java/com/macro/mall/controller/PmsProductAttributeCategoryController.java:72 | /list |  |
| com.macro.mall:mall-admin | GET | /productAttribute/category/list/withAttr | mall-admin/src/main/java/com/macro/mall/controller/PmsProductAttributeCategoryController.java::PmsProductAttributeCategoryController.getListWithAttr | mall-admin/src/main/java/com/macro/mall/controller/PmsProductAttributeCategoryController.java:80 | /list/withAttr |  |
| com.macro.mall:mall-admin | GET | /productAttribute/list/{cid} | mall-admin/src/main/java/com/macro/mall/controller/PmsProductAttributeController.java::PmsProductAttributeController.getList | mall-admin/src/main/java/com/macro/mall/controller/PmsProductAttributeController.java:34 | /list/{cid} |  |
| com.macro.mall:mall-admin | POST | /productAttribute/create | mall-admin/src/main/java/com/macro/mall/controller/PmsProductAttributeController.java::PmsProductAttributeController.create | mall-admin/src/main/java/com/macro/mall/controller/PmsProductAttributeController.java:45 | /create |  |
| com.macro.mall:mall-admin | POST | /productAttribute/update/{id} | mall-admin/src/main/java/com/macro/mall/controller/PmsProductAttributeController.java::PmsProductAttributeController.update | mall-admin/src/main/java/com/macro/mall/controller/PmsProductAttributeController.java:57 | /update/{id} |  |
| com.macro.mall:mall-admin | GET | /productAttribute/{id} | mall-admin/src/main/java/com/macro/mall/controller/PmsProductAttributeController.java::PmsProductAttributeController.getItem | mall-admin/src/main/java/com/macro/mall/controller/PmsProductAttributeController.java:69 | /{id} |  |
| com.macro.mall:mall-admin | POST | /productAttribute/delete | mall-admin/src/main/java/com/macro/mall/controller/PmsProductAttributeController.java::PmsProductAttributeController.delete | mall-admin/src/main/java/com/macro/mall/controller/PmsProductAttributeController.java:77 | /delete |  |
| com.macro.mall:mall-admin | GET | /productAttribute/attrInfo/{productCategoryId} | mall-admin/src/main/java/com/macro/mall/controller/PmsProductAttributeController.java::PmsProductAttributeController.getAttrInfo | mall-admin/src/main/java/com/macro/mall/controller/PmsProductAttributeController.java:89 | /attrInfo/{productCategoryId} |  |
| com.macro.mall:mall-admin | POST | /productCategory/create | mall-admin/src/main/java/com/macro/mall/controller/PmsProductCategoryController.java::PmsProductCategoryController.create | mall-admin/src/main/java/com/macro/mall/controller/PmsProductCategoryController.java:30 | /create |  |
| com.macro.mall:mall-admin | POST | /productCategory/update/{id} | mall-admin/src/main/java/com/macro/mall/controller/PmsProductCategoryController.java::PmsProductCategoryController.update | mall-admin/src/main/java/com/macro/mall/controller/PmsProductCategoryController.java:42 | /update/{id} |  |
| com.macro.mall:mall-admin | GET | /productCategory/list/{parentId} | mall-admin/src/main/java/com/macro/mall/controller/PmsProductCategoryController.java::PmsProductCategoryController.getList | mall-admin/src/main/java/com/macro/mall/controller/PmsProductCategoryController.java:56 | /list/{parentId} |  |
| com.macro.mall:mall-admin | GET | /productCategory/{id} | mall-admin/src/main/java/com/macro/mall/controller/PmsProductCategoryController.java::PmsProductCategoryController.getItem | mall-admin/src/main/java/com/macro/mall/controller/PmsProductCategoryController.java:66 | /{id} |  |
| com.macro.mall:mall-admin | POST | /productCategory/delete/{id} | mall-admin/src/main/java/com/macro/mall/controller/PmsProductCategoryController.java::PmsProductCategoryController.delete | mall-admin/src/main/java/com/macro/mall/controller/PmsProductCategoryController.java:74 | /delete/{id} |  |
| com.macro.mall:mall-admin | POST | /productCategory/update/navStatus | mall-admin/src/main/java/com/macro/mall/controller/PmsProductCategoryController.java::PmsProductCategoryController.updateNavStatus | mall-admin/src/main/java/com/macro/mall/controller/PmsProductCategoryController.java:86 | /update/navStatus |  |
| com.macro.mall:mall-admin | POST | /productCategory/update/showStatus | mall-admin/src/main/java/com/macro/mall/controller/PmsProductCategoryController.java::PmsProductCategoryController.updateShowStatus | mall-admin/src/main/java/com/macro/mall/controller/PmsProductCategoryController.java:98 | /update/showStatus |  |
| com.macro.mall:mall-admin | GET | /productCategory/list/withChildren | mall-admin/src/main/java/com/macro/mall/controller/PmsProductCategoryController.java::PmsProductCategoryController.listWithChildren | mall-admin/src/main/java/com/macro/mall/controller/PmsProductCategoryController.java:110 | /list/withChildren |  |
| com.macro.mall:mall-admin | POST | /product/create | mall-admin/src/main/java/com/macro/mall/controller/PmsProductController.java::PmsProductController.create | mall-admin/src/main/java/com/macro/mall/controller/PmsProductController.java:30 | /create |  |
| com.macro.mall:mall-admin | GET | /product/updateInfo/{id} | mall-admin/src/main/java/com/macro/mall/controller/PmsProductController.java::PmsProductController.getUpdateInfo | mall-admin/src/main/java/com/macro/mall/controller/PmsProductController.java:42 | /updateInfo/{id} |  |
| com.macro.mall:mall-admin | POST | /product/update/{id} | mall-admin/src/main/java/com/macro/mall/controller/PmsProductController.java::PmsProductController.update | mall-admin/src/main/java/com/macro/mall/controller/PmsProductController.java:50 | /update/{id} |  |
| com.macro.mall:mall-admin | GET | /product/list | mall-admin/src/main/java/com/macro/mall/controller/PmsProductController.java::PmsProductController.getList | mall-admin/src/main/java/com/macro/mall/controller/PmsProductController.java:62 | /list |  |
| com.macro.mall:mall-admin | GET | /product/simpleList | mall-admin/src/main/java/com/macro/mall/controller/PmsProductController.java::PmsProductController.getList | mall-admin/src/main/java/com/macro/mall/controller/PmsProductController.java:72 | /simpleList |  |
| com.macro.mall:mall-admin | POST | /product/update/verifyStatus | mall-admin/src/main/java/com/macro/mall/controller/PmsProductController.java::PmsProductController.updateVerifyStatus | mall-admin/src/main/java/com/macro/mall/controller/PmsProductController.java:80 | /update/verifyStatus |  |
| com.macro.mall:mall-admin | POST | /product/update/publishStatus | mall-admin/src/main/java/com/macro/mall/controller/PmsProductController.java::PmsProductController.updatePublishStatus | mall-admin/src/main/java/com/macro/mall/controller/PmsProductController.java:94 | /update/publishStatus |  |
| com.macro.mall:mall-admin | POST | /product/update/recommendStatus | mall-admin/src/main/java/com/macro/mall/controller/PmsProductController.java::PmsProductController.updateRecommendStatus | mall-admin/src/main/java/com/macro/mall/controller/PmsProductController.java:107 | /update/recommendStatus |  |
| com.macro.mall:mall-admin | POST | /product/update/newStatus | mall-admin/src/main/java/com/macro/mall/controller/PmsProductController.java::PmsProductController.updateNewStatus | mall-admin/src/main/java/com/macro/mall/controller/PmsProductController.java:120 | /update/newStatus |  |
| com.macro.mall:mall-admin | POST | /product/update/deleteStatus | mall-admin/src/main/java/com/macro/mall/controller/PmsProductController.java::PmsProductController.updateDeleteStatus | mall-admin/src/main/java/com/macro/mall/controller/PmsProductController.java:133 | /update/deleteStatus |  |
| com.macro.mall:mall-admin | GET | /sku/{pid} | mall-admin/src/main/java/com/macro/mall/controller/PmsSkuStockController.java::PmsSkuStockController.getList | mall-admin/src/main/java/com/macro/mall/controller/PmsSkuStockController.java:26 | /{pid} |  |
| com.macro.mall:mall-admin | POST | /sku/update/{pid} | mall-admin/src/main/java/com/macro/mall/controller/PmsSkuStockController.java::PmsSkuStockController.update | mall-admin/src/main/java/com/macro/mall/controller/PmsSkuStockController.java:33 | /update/{pid} |  |
| com.macro.mall:mall-admin | POST | /coupon/create | mall-admin/src/main/java/com/macro/mall/controller/SmsCouponController.java::SmsCouponController.add | mall-admin/src/main/java/com/macro/mall/controller/SmsCouponController.java:27 | /create |  |
| com.macro.mall:mall-admin | POST | /coupon/delete/{id} | mall-admin/src/main/java/com/macro/mall/controller/SmsCouponController.java::SmsCouponController.delete | mall-admin/src/main/java/com/macro/mall/controller/SmsCouponController.java:38 | /delete/{id} |  |
| com.macro.mall:mall-admin | POST | /coupon/update/{id} | mall-admin/src/main/java/com/macro/mall/controller/SmsCouponController.java::SmsCouponController.update | mall-admin/src/main/java/com/macro/mall/controller/SmsCouponController.java:49 | /update/{id} |  |
| com.macro.mall:mall-admin | GET | /coupon/list | mall-admin/src/main/java/com/macro/mall/controller/SmsCouponController.java::SmsCouponController.list | mall-admin/src/main/java/com/macro/mall/controller/SmsCouponController.java:60 | /list |  |
| com.macro.mall:mall-admin | GET | /coupon/{id} | mall-admin/src/main/java/com/macro/mall/controller/SmsCouponController.java::SmsCouponController.getItem | mall-admin/src/main/java/com/macro/mall/controller/SmsCouponController.java:72 | /{id} |  |
| com.macro.mall:mall-admin | GET | /couponHistory/list | mall-admin/src/main/java/com/macro/mall/controller/SmsCouponHistoryController.java::SmsCouponHistoryController.list | mall-admin/src/main/java/com/macro/mall/controller/SmsCouponHistoryController.java:30 | /list |  |
| com.macro.mall:mall-admin | POST | /flash/create | mall-admin/src/main/java/com/macro/mall/controller/SmsFlashPromotionController.java::SmsFlashPromotionController.create | mall-admin/src/main/java/com/macro/mall/controller/SmsFlashPromotionController.java:27 | /create |  |
| com.macro.mall:mall-admin | POST | /flash/update/{id} | mall-admin/src/main/java/com/macro/mall/controller/SmsFlashPromotionController.java::SmsFlashPromotionController.update | mall-admin/src/main/java/com/macro/mall/controller/SmsFlashPromotionController.java:38 | /update/{id} |  |
| com.macro.mall:mall-admin | POST | /flash/delete/{id} | mall-admin/src/main/java/com/macro/mall/controller/SmsFlashPromotionController.java::SmsFlashPromotionController.delete | mall-admin/src/main/java/com/macro/mall/controller/SmsFlashPromotionController.java:49 | /delete/{id} |  |
| com.macro.mall:mall-admin | POST | /flash/update/status/{id} | mall-admin/src/main/java/com/macro/mall/controller/SmsFlashPromotionController.java::SmsFlashPromotionController.update | mall-admin/src/main/java/com/macro/mall/controller/SmsFlashPromotionController.java:60 | /update/status/{id} |  |
| com.macro.mall:mall-admin | GET | /flash/{id} | mall-admin/src/main/java/com/macro/mall/controller/SmsFlashPromotionController.java::SmsFlashPromotionController.getItem | mall-admin/src/main/java/com/macro/mall/controller/SmsFlashPromotionController.java:71 | /{id} |  |
| com.macro.mall:mall-admin | GET | /flash/list | mall-admin/src/main/java/com/macro/mall/controller/SmsFlashPromotionController.java::SmsFlashPromotionController.getItem | mall-admin/src/main/java/com/macro/mall/controller/SmsFlashPromotionController.java:79 | /list |  |
| com.macro.mall:mall-admin | POST | /flashProductRelation/create | mall-admin/src/main/java/com/macro/mall/controller/SmsFlashPromotionProductRelationController.java::SmsFlashPromotionProductRelationController.create | mall-admin/src/main/java/com/macro/mall/controller/SmsFlashPromotionProductRelationController.java:28 | /create |  |
| com.macro.mall:mall-admin | POST | /flashProductRelation/update/{id} | mall-admin/src/main/java/com/macro/mall/controller/SmsFlashPromotionProductRelationController.java::SmsFlashPromotionProductRelationController.update | mall-admin/src/main/java/com/macro/mall/controller/SmsFlashPromotionProductRelationController.java:39 | /update/{id} |  |
| com.macro.mall:mall-admin | POST | /flashProductRelation/delete/{id} | mall-admin/src/main/java/com/macro/mall/controller/SmsFlashPromotionProductRelationController.java::SmsFlashPromotionProductRelationController.delete | mall-admin/src/main/java/com/macro/mall/controller/SmsFlashPromotionProductRelationController.java:50 | /delete/{id} |  |
| com.macro.mall:mall-admin | GET | /flashProductRelation/{id} | mall-admin/src/main/java/com/macro/mall/controller/SmsFlashPromotionProductRelationController.java::SmsFlashPromotionProductRelationController.getItem | mall-admin/src/main/java/com/macro/mall/controller/SmsFlashPromotionProductRelationController.java:61 | /{id} |  |
| com.macro.mall:mall-admin | GET | /flashProductRelation/list | mall-admin/src/main/java/com/macro/mall/controller/SmsFlashPromotionProductRelationController.java::SmsFlashPromotionProductRelationController.list | mall-admin/src/main/java/com/macro/mall/controller/SmsFlashPromotionProductRelationController.java:69 | /list |  |
| com.macro.mall:mall-admin | POST | /flashSession/create | mall-admin/src/main/java/com/macro/mall/controller/SmsFlashPromotionSessionController.java::SmsFlashPromotionSessionController.create | mall-admin/src/main/java/com/macro/mall/controller/SmsFlashPromotionSessionController.java:27 | /create |  |
| com.macro.mall:mall-admin | POST | /flashSession/update/{id} | mall-admin/src/main/java/com/macro/mall/controller/SmsFlashPromotionSessionController.java::SmsFlashPromotionSessionController.update | mall-admin/src/main/java/com/macro/mall/controller/SmsFlashPromotionSessionController.java:38 | /update/{id} |  |
| com.macro.mall:mall-admin | POST | /flashSession/update/status/{id} | mall-admin/src/main/java/com/macro/mall/controller/SmsFlashPromotionSessionController.java::SmsFlashPromotionSessionController.updateStatus | mall-admin/src/main/java/com/macro/mall/controller/SmsFlashPromotionSessionController.java:49 | /update/status/{id} |  |
| com.macro.mall:mall-admin | POST | /flashSession/delete/{id} | mall-admin/src/main/java/com/macro/mall/controller/SmsFlashPromotionSessionController.java::SmsFlashPromotionSessionController.delete | mall-admin/src/main/java/com/macro/mall/controller/SmsFlashPromotionSessionController.java:60 | /delete/{id} |  |
| com.macro.mall:mall-admin | GET | /flashSession/{id} | mall-admin/src/main/java/com/macro/mall/controller/SmsFlashPromotionSessionController.java::SmsFlashPromotionSessionController.getItem | mall-admin/src/main/java/com/macro/mall/controller/SmsFlashPromotionSessionController.java:71 | /{id} |  |
| com.macro.mall:mall-admin | GET | /flashSession/list | mall-admin/src/main/java/com/macro/mall/controller/SmsFlashPromotionSessionController.java::SmsFlashPromotionSessionController.list | mall-admin/src/main/java/com/macro/mall/controller/SmsFlashPromotionSessionController.java:79 | /list |  |
| com.macro.mall:mall-admin | GET | /flashSession/selectList | mall-admin/src/main/java/com/macro/mall/controller/SmsFlashPromotionSessionController.java::SmsFlashPromotionSessionController.selectList | mall-admin/src/main/java/com/macro/mall/controller/SmsFlashPromotionSessionController.java:87 | /selectList |  |
| com.macro.mall:mall-admin | POST | /home/advertise/create | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeAdvertiseController.java::SmsHomeAdvertiseController.create | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeAdvertiseController.java:27 | /create |  |
| com.macro.mall:mall-admin | POST | /home/advertise/delete | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeAdvertiseController.java::SmsHomeAdvertiseController.delete | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeAdvertiseController.java:37 | /delete |  |
| com.macro.mall:mall-admin | POST | /home/advertise/update/status/{id} | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeAdvertiseController.java::SmsHomeAdvertiseController.updateStatus | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeAdvertiseController.java:47 | /update/status/{id} |  |
| com.macro.mall:mall-admin | GET | /home/advertise/{id} | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeAdvertiseController.java::SmsHomeAdvertiseController.getItem | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeAdvertiseController.java:57 | /{id} |  |
| com.macro.mall:mall-admin | POST | /home/advertise/update/{id} | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeAdvertiseController.java::SmsHomeAdvertiseController.update | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeAdvertiseController.java:65 | /update/{id} |  |
| com.macro.mall:mall-admin | GET | /home/advertise/list | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeAdvertiseController.java::SmsHomeAdvertiseController.list | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeAdvertiseController.java:75 | /list |  |
| com.macro.mall:mall-admin | POST | /home/brand/create | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeBrandController.java::SmsHomeBrandController.create | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeBrandController.java:27 | /create |  |
| com.macro.mall:mall-admin | POST | /home/brand/update/sort/{id} | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeBrandController.java::SmsHomeBrandController.updateSort | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeBrandController.java:38 | /update/sort/{id} |  |
| com.macro.mall:mall-admin | POST | /home/brand/delete | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeBrandController.java::SmsHomeBrandController.delete | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeBrandController.java:49 | /delete |  |
| com.macro.mall:mall-admin | POST | /home/brand/update/recommendStatus | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeBrandController.java::SmsHomeBrandController.updateRecommendStatus | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeBrandController.java:60 | /update/recommendStatus |  |
| com.macro.mall:mall-admin | GET | /home/brand/list | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeBrandController.java::SmsHomeBrandController.list | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeBrandController.java:71 | /list |  |
| com.macro.mall:mall-admin | POST | /home/newProduct/create | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeNewProductController.java::SmsHomeNewProductController.create | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeNewProductController.java:27 | /create |  |
| com.macro.mall:mall-admin | POST | /home/newProduct/update/sort/{id} | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeNewProductController.java::SmsHomeNewProductController.updateSort | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeNewProductController.java:38 | /update/sort/{id} |  |
| com.macro.mall:mall-admin | POST | /home/newProduct/delete | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeNewProductController.java::SmsHomeNewProductController.delete | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeNewProductController.java:49 | /delete |  |
| com.macro.mall:mall-admin | POST | /home/newProduct/update/recommendStatus | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeNewProductController.java::SmsHomeNewProductController.updateRecommendStatus | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeNewProductController.java:60 | /update/recommendStatus |  |
| com.macro.mall:mall-admin | GET | /home/newProduct/list | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeNewProductController.java::SmsHomeNewProductController.list | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeNewProductController.java:71 | /list |  |
| com.macro.mall:mall-admin | POST | /home/recommendProduct/create | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeRecommendProductController.java::SmsHomeRecommendProductController.create | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeRecommendProductController.java:27 | /create |  |
| com.macro.mall:mall-admin | POST | /home/recommendProduct/update/sort/{id} | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeRecommendProductController.java::SmsHomeRecommendProductController.updateSort | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeRecommendProductController.java:38 | /update/sort/{id} |  |
| com.macro.mall:mall-admin | POST | /home/recommendProduct/delete | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeRecommendProductController.java::SmsHomeRecommendProductController.delete | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeRecommendProductController.java:49 | /delete |  |
| com.macro.mall:mall-admin | POST | /home/recommendProduct/update/recommendStatus | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeRecommendProductController.java::SmsHomeRecommendProductController.updateRecommendStatus | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeRecommendProductController.java:60 | /update/recommendStatus |  |
| com.macro.mall:mall-admin | GET | /home/recommendProduct/list | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeRecommendProductController.java::SmsHomeRecommendProductController.list | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeRecommendProductController.java:71 | /list |  |
| com.macro.mall:mall-admin | POST | /home/recommendSubject/create | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeRecommendSubjectController.java::SmsHomeRecommendSubjectController.create | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeRecommendSubjectController.java:27 | /create |  |
| com.macro.mall:mall-admin | POST | /home/recommendSubject/update/sort/{id} | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeRecommendSubjectController.java::SmsHomeRecommendSubjectController.updateSort | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeRecommendSubjectController.java:38 | /update/sort/{id} |  |
| com.macro.mall:mall-admin | POST | /home/recommendSubject/delete | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeRecommendSubjectController.java::SmsHomeRecommendSubjectController.delete | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeRecommendSubjectController.java:49 | /delete |  |
| com.macro.mall:mall-admin | POST | /home/recommendSubject/update/recommendStatus | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeRecommendSubjectController.java::SmsHomeRecommendSubjectController.updateRecommendStatus | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeRecommendSubjectController.java:60 | /update/recommendStatus |  |
| com.macro.mall:mall-admin | GET | /home/recommendSubject/list | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeRecommendSubjectController.java::SmsHomeRecommendSubjectController.list | mall-admin/src/main/java/com/macro/mall/controller/SmsHomeRecommendSubjectController.java:71 | /list |  |
| com.macro.mall:mall-admin | POST | /admin/register | mall-admin/src/main/java/com/macro/mall/controller/UmsAdminController.java::UmsAdminController.register | mall-admin/src/main/java/com/macro/mall/controller/UmsAdminController.java:47 | /register |  |
| com.macro.mall:mall-admin | POST | /admin/login | mall-admin/src/main/java/com/macro/mall/controller/UmsAdminController.java::UmsAdminController.login | mall-admin/src/main/java/com/macro/mall/controller/UmsAdminController.java:58 | /login |  |
| com.macro.mall:mall-admin | GET | /admin/refreshToken | mall-admin/src/main/java/com/macro/mall/controller/UmsAdminController.java::UmsAdminController.refreshToken | mall-admin/src/main/java/com/macro/mall/controller/UmsAdminController.java:72 | /refreshToken |  |
| com.macro.mall:mall-admin | GET | /admin/info | mall-admin/src/main/java/com/macro/mall/controller/UmsAdminController.java::UmsAdminController.getAdminInfo | mall-admin/src/main/java/com/macro/mall/controller/UmsAdminController.java:87 | /info |  |
| com.macro.mall:mall-admin | POST | /admin/logout | mall-admin/src/main/java/com/macro/mall/controller/UmsAdminController.java::UmsAdminController.logout | mall-admin/src/main/java/com/macro/mall/controller/UmsAdminController.java:108 | /logout |  |
| com.macro.mall:mall-admin | GET | /admin/list | mall-admin/src/main/java/com/macro/mall/controller/UmsAdminController.java::UmsAdminController.list | mall-admin/src/main/java/com/macro/mall/controller/UmsAdminController.java:116 | /list |  |
| com.macro.mall:mall-admin | GET | /admin/{id} | mall-admin/src/main/java/com/macro/mall/controller/UmsAdminController.java::UmsAdminController.getItem | mall-admin/src/main/java/com/macro/mall/controller/UmsAdminController.java:126 | /{id} |  |
| com.macro.mall:mall-admin | POST | /admin/update/{id} | mall-admin/src/main/java/com/macro/mall/controller/UmsAdminController.java::UmsAdminController.update | mall-admin/src/main/java/com/macro/mall/controller/UmsAdminController.java:134 | /update/{id} |  |
| com.macro.mall:mall-admin | POST | /admin/updatePassword | mall-admin/src/main/java/com/macro/mall/controller/UmsAdminController.java::UmsAdminController.updatePassword | mall-admin/src/main/java/com/macro/mall/controller/UmsAdminController.java:145 | /updatePassword |  |
| com.macro.mall:mall-admin | POST | /admin/delete/{id} | mall-admin/src/main/java/com/macro/mall/controller/UmsAdminController.java::UmsAdminController.delete | mall-admin/src/main/java/com/macro/mall/controller/UmsAdminController.java:163 | /delete/{id} |  |
| com.macro.mall:mall-admin | POST | /admin/updateStatus/{id} | mall-admin/src/main/java/com/macro/mall/controller/UmsAdminController.java::UmsAdminController.updateStatus | mall-admin/src/main/java/com/macro/mall/controller/UmsAdminController.java:174 | /updateStatus/{id} |  |
| com.macro.mall:mall-admin | POST | /admin/role/update | mall-admin/src/main/java/com/macro/mall/controller/UmsAdminController.java::UmsAdminController.updateRole | mall-admin/src/main/java/com/macro/mall/controller/UmsAdminController.java:187 | /role/update |  |
| com.macro.mall:mall-admin | GET | /admin/role/{adminId} | mall-admin/src/main/java/com/macro/mall/controller/UmsAdminController.java::UmsAdminController.getRoleList | mall-admin/src/main/java/com/macro/mall/controller/UmsAdminController.java:199 | /role/{adminId} |  |
| com.macro.mall:mall-admin | GET | /memberLevel/list | mall-admin/src/main/java/com/macro/mall/controller/UmsMemberLevelController.java::UmsMemberLevelController.list | mall-admin/src/main/java/com/macro/mall/controller/UmsMemberLevelController.java:29 | /list |  |
| com.macro.mall:mall-admin | POST | /menu/create | mall-admin/src/main/java/com/macro/mall/controller/UmsMenuController.java::UmsMenuController.create | mall-admin/src/main/java/com/macro/mall/controller/UmsMenuController.java:29 | /create |  |
| com.macro.mall:mall-admin | POST | /menu/update/{id} | mall-admin/src/main/java/com/macro/mall/controller/UmsMenuController.java::UmsMenuController.update | mall-admin/src/main/java/com/macro/mall/controller/UmsMenuController.java:41 | /update/{id} |  |
| com.macro.mall:mall-admin | GET | /menu/{id} | mall-admin/src/main/java/com/macro/mall/controller/UmsMenuController.java::UmsMenuController.getItem | mall-admin/src/main/java/com/macro/mall/controller/UmsMenuController.java:54 | /{id} |  |
| com.macro.mall:mall-admin | POST | /menu/delete/{id} | mall-admin/src/main/java/com/macro/mall/controller/UmsMenuController.java::UmsMenuController.delete | mall-admin/src/main/java/com/macro/mall/controller/UmsMenuController.java:62 | /delete/{id} |  |
| com.macro.mall:mall-admin | GET | /menu/list/{parentId} | mall-admin/src/main/java/com/macro/mall/controller/UmsMenuController.java::UmsMenuController.list | mall-admin/src/main/java/com/macro/mall/controller/UmsMenuController.java:74 | /list/{parentId} |  |
| com.macro.mall:mall-admin | GET | /menu/treeList | mall-admin/src/main/java/com/macro/mall/controller/UmsMenuController.java::UmsMenuController.treeList | mall-admin/src/main/java/com/macro/mall/controller/UmsMenuController.java:84 | /treeList |  |
| com.macro.mall:mall-admin | POST | /menu/updateHidden/{id} | mall-admin/src/main/java/com/macro/mall/controller/UmsMenuController.java::UmsMenuController.updateHidden | mall-admin/src/main/java/com/macro/mall/controller/UmsMenuController.java:92 | /updateHidden/{id} |  |
| com.macro.mall:mall-admin | GET | /resourceCategory/listAll | mall-admin/src/main/java/com/macro/mall/controller/UmsResourceCategoryController.java::UmsResourceCategoryController.listAll | mall-admin/src/main/java/com/macro/mall/controller/UmsResourceCategoryController.java:26 | /listAll |  |
| com.macro.mall:mall-admin | POST | /resourceCategory/create | mall-admin/src/main/java/com/macro/mall/controller/UmsResourceCategoryController.java::UmsResourceCategoryController.create | mall-admin/src/main/java/com/macro/mall/controller/UmsResourceCategoryController.java:34 | /create |  |
| com.macro.mall:mall-admin | POST | /resourceCategory/update/{id} | mall-admin/src/main/java/com/macro/mall/controller/UmsResourceCategoryController.java::UmsResourceCategoryController.update | mall-admin/src/main/java/com/macro/mall/controller/UmsResourceCategoryController.java:46 | /update/{id} |  |
| com.macro.mall:mall-admin | POST | /resourceCategory/delete/{id} | mall-admin/src/main/java/com/macro/mall/controller/UmsResourceCategoryController.java::UmsResourceCategoryController.delete | mall-admin/src/main/java/com/macro/mall/controller/UmsResourceCategoryController.java:59 | /delete/{id} |  |
| com.macro.mall:mall-admin | POST | /resource/create | mall-admin/src/main/java/com/macro/mall/controller/UmsResourceController.java::UmsResourceController.create | mall-admin/src/main/java/com/macro/mall/controller/UmsResourceController.java:31 | /create |  |
| com.macro.mall:mall-admin | POST | /resource/update/{id} | mall-admin/src/main/java/com/macro/mall/controller/UmsResourceController.java::UmsResourceController.update | mall-admin/src/main/java/com/macro/mall/controller/UmsResourceController.java:44 | /update/{id} |  |
| com.macro.mall:mall-admin | GET | /resource/{id} | mall-admin/src/main/java/com/macro/mall/controller/UmsResourceController.java::UmsResourceController.getItem | mall-admin/src/main/java/com/macro/mall/controller/UmsResourceController.java:58 | /{id} |  |
| com.macro.mall:mall-admin | POST | /resource/delete/{id} | mall-admin/src/main/java/com/macro/mall/controller/UmsResourceController.java::UmsResourceController.delete | mall-admin/src/main/java/com/macro/mall/controller/UmsResourceController.java:66 | /delete/{id} |  |
| com.macro.mall:mall-admin | GET | /resource/list | mall-admin/src/main/java/com/macro/mall/controller/UmsResourceController.java::UmsResourceController.list | mall-admin/src/main/java/com/macro/mall/controller/UmsResourceController.java:79 | /list |  |
| com.macro.mall:mall-admin | GET | /resource/listAll | mall-admin/src/main/java/com/macro/mall/controller/UmsResourceController.java::UmsResourceController.listAll | mall-admin/src/main/java/com/macro/mall/controller/UmsResourceController.java:91 | /listAll |  |
| com.macro.mall:mall-admin | POST | /role/create | mall-admin/src/main/java/com/macro/mall/controller/UmsRoleController.java::UmsRoleController.create | mall-admin/src/main/java/com/macro/mall/controller/UmsRoleController.java:27 | /create |  |
| com.macro.mall:mall-admin | POST | /role/update/{id} | mall-admin/src/main/java/com/macro/mall/controller/UmsRoleController.java::UmsRoleController.update | mall-admin/src/main/java/com/macro/mall/controller/UmsRoleController.java:38 | /update/{id} |  |
| com.macro.mall:mall-admin | POST | /role/delete | mall-admin/src/main/java/com/macro/mall/controller/UmsRoleController.java::UmsRoleController.delete | mall-admin/src/main/java/com/macro/mall/controller/UmsRoleController.java:49 | /delete |  |
| com.macro.mall:mall-admin | GET | /role/listAll | mall-admin/src/main/java/com/macro/mall/controller/UmsRoleController.java::UmsRoleController.listAll | mall-admin/src/main/java/com/macro/mall/controller/UmsRoleController.java:60 | /listAll |  |
| com.macro.mall:mall-admin | GET | /role/list | mall-admin/src/main/java/com/macro/mall/controller/UmsRoleController.java::UmsRoleController.list | mall-admin/src/main/java/com/macro/mall/controller/UmsRoleController.java:68 | /list |  |
| com.macro.mall:mall-admin | POST | /role/updateStatus/{id} | mall-admin/src/main/java/com/macro/mall/controller/UmsRoleController.java::UmsRoleController.updateStatus | mall-admin/src/main/java/com/macro/mall/controller/UmsRoleController.java:78 | /updateStatus/{id} |  |
| com.macro.mall:mall-admin | GET | /role/listMenu/{roleId} | mall-admin/src/main/java/com/macro/mall/controller/UmsRoleController.java::UmsRoleController.listMenu | mall-admin/src/main/java/com/macro/mall/controller/UmsRoleController.java:91 | /listMenu/{roleId} |  |
| com.macro.mall:mall-admin | GET | /role/listResource/{roleId} | mall-admin/src/main/java/com/macro/mall/controller/UmsRoleController.java::UmsRoleController.listResource | mall-admin/src/main/java/com/macro/mall/controller/UmsRoleController.java:99 | /listResource/{roleId} |  |
| com.macro.mall:mall-admin | POST | /role/allocMenu | mall-admin/src/main/java/com/macro/mall/controller/UmsRoleController.java::UmsRoleController.allocMenu | mall-admin/src/main/java/com/macro/mall/controller/UmsRoleController.java:107 | /allocMenu |  |
| com.macro.mall:mall-admin | POST | /role/allocResource | mall-admin/src/main/java/com/macro/mall/controller/UmsRoleController.java::UmsRoleController.allocResource | mall-admin/src/main/java/com/macro/mall/controller/UmsRoleController.java:115 | /allocResource |  |
| com.macro.mall:mall-portal | GET | /alipay/pay | mall-portal/src/main/java/com/macro/mall/portal/controller/AlipayController.java::AlipayController.pay | mall-portal/src/main/java/com/macro/mall/portal/controller/AlipayController.java:38 | /pay |  |
| com.macro.mall:mall-portal | GET | /alipay/webPay | mall-portal/src/main/java/com/macro/mall/portal/controller/AlipayController.java::AlipayController.webPay | mall-portal/src/main/java/com/macro/mall/portal/controller/AlipayController.java:47 | /webPay |  |
| com.macro.mall:mall-portal | POST | /alipay/notify | mall-portal/src/main/java/com/macro/mall/portal/controller/AlipayController.java::AlipayController.notify | mall-portal/src/main/java/com/macro/mall/portal/controller/AlipayController.java:56 | /notify |  |
| com.macro.mall:mall-portal | GET | /alipay/query | mall-portal/src/main/java/com/macro/mall/portal/controller/AlipayController.java::AlipayController.query | mall-portal/src/main/java/com/macro/mall/portal/controller/AlipayController.java:67 | /query |  |
| com.macro.mall:mall-portal | GET | /home/content | mall-portal/src/main/java/com/macro/mall/portal/controller/HomeController.java::HomeController.content | mall-portal/src/main/java/com/macro/mall/portal/controller/HomeController.java:29 | /content |  |
| com.macro.mall:mall-portal | GET | /home/recommendProductList | mall-portal/src/main/java/com/macro/mall/portal/controller/HomeController.java::HomeController.recommendProductList | mall-portal/src/main/java/com/macro/mall/portal/controller/HomeController.java:37 | /recommendProductList |  |
| com.macro.mall:mall-portal | GET | /home/productCateList/{parentId} | mall-portal/src/main/java/com/macro/mall/portal/controller/HomeController.java::HomeController.getProductCateList | mall-portal/src/main/java/com/macro/mall/portal/controller/HomeController.java:46 | /productCateList/{parentId} |  |
| com.macro.mall:mall-portal | GET | /home/subjectList | mall-portal/src/main/java/com/macro/mall/portal/controller/HomeController.java::HomeController.getSubjectList | mall-portal/src/main/java/com/macro/mall/portal/controller/HomeController.java:54 | /subjectList |  |
| com.macro.mall:mall-portal | GET | /home/hotProductList | mall-portal/src/main/java/com/macro/mall/portal/controller/HomeController.java::HomeController.hotProductList | mall-portal/src/main/java/com/macro/mall/portal/controller/HomeController.java:64 | /hotProductList |  |
| com.macro.mall:mall-portal | GET | /home/newProductList | mall-portal/src/main/java/com/macro/mall/portal/controller/HomeController.java::HomeController.newProductList | mall-portal/src/main/java/com/macro/mall/portal/controller/HomeController.java:73 | /newProductList |  |
| com.macro.mall:mall-portal | POST | /member/attention/add | mall-portal/src/main/java/com/macro/mall/portal/controller/MemberAttentionController.java::MemberAttentionController.add | mall-portal/src/main/java/com/macro/mall/portal/controller/MemberAttentionController.java:25 | /add |  |
| com.macro.mall:mall-portal | POST | /member/attention/delete | mall-portal/src/main/java/com/macro/mall/portal/controller/MemberAttentionController.java::MemberAttentionController.delete | mall-portal/src/main/java/com/macro/mall/portal/controller/MemberAttentionController.java:37 | /delete |  |
| com.macro.mall:mall-portal | GET | /member/attention/list | mall-portal/src/main/java/com/macro/mall/portal/controller/MemberAttentionController.java::MemberAttentionController.list | mall-portal/src/main/java/com/macro/mall/portal/controller/MemberAttentionController.java:49 | /list |  |
| com.macro.mall:mall-portal | GET | /member/attention/detail | mall-portal/src/main/java/com/macro/mall/portal/controller/MemberAttentionController.java::MemberAttentionController.detail | mall-portal/src/main/java/com/macro/mall/portal/controller/MemberAttentionController.java:58 | /detail |  |
| com.macro.mall:mall-portal | POST | /member/attention/clear | mall-portal/src/main/java/com/macro/mall/portal/controller/MemberAttentionController.java::MemberAttentionController.clear | mall-portal/src/main/java/com/macro/mall/portal/controller/MemberAttentionController.java:66 | /clear |  |
| com.macro.mall:mall-portal | POST | /member/productCollection/add | mall-portal/src/main/java/com/macro/mall/portal/controller/MemberProductCollectionController.java::MemberProductCollectionController.add | mall-portal/src/main/java/com/macro/mall/portal/controller/MemberProductCollectionController.java:26 | /add |  |
| com.macro.mall:mall-portal | POST | /member/productCollection/delete | mall-portal/src/main/java/com/macro/mall/portal/controller/MemberProductCollectionController.java::MemberProductCollectionController.delete | mall-portal/src/main/java/com/macro/mall/portal/controller/MemberProductCollectionController.java:38 | /delete |  |
| com.macro.mall:mall-portal | GET | /member/productCollection/list | mall-portal/src/main/java/com/macro/mall/portal/controller/MemberProductCollectionController.java::MemberProductCollectionController.list | mall-portal/src/main/java/com/macro/mall/portal/controller/MemberProductCollectionController.java:50 | /list |  |
| com.macro.mall:mall-portal | GET | /member/productCollection/detail | mall-portal/src/main/java/com/macro/mall/portal/controller/MemberProductCollectionController.java::MemberProductCollectionController.detail | mall-portal/src/main/java/com/macro/mall/portal/controller/MemberProductCollectionController.java:59 | /detail |  |
| com.macro.mall:mall-portal | POST | /member/productCollection/clear | mall-portal/src/main/java/com/macro/mall/portal/controller/MemberProductCollectionController.java::MemberProductCollectionController.clear | mall-portal/src/main/java/com/macro/mall/portal/controller/MemberProductCollectionController.java:67 | /clear |  |
| com.macro.mall:mall-portal | POST | /member/readHistory/create | mall-portal/src/main/java/com/macro/mall/portal/controller/MemberReadHistoryController.java::MemberReadHistoryController.create | mall-portal/src/main/java/com/macro/mall/portal/controller/MemberReadHistoryController.java:28 | /create |  |
| com.macro.mall:mall-portal | POST | /member/readHistory/delete | mall-portal/src/main/java/com/macro/mall/portal/controller/MemberReadHistoryController.java::MemberReadHistoryController.delete | mall-portal/src/main/java/com/macro/mall/portal/controller/MemberReadHistoryController.java:40 | /delete |  |
| com.macro.mall:mall-portal | POST | /member/readHistory/clear | mall-portal/src/main/java/com/macro/mall/portal/controller/MemberReadHistoryController.java::MemberReadHistoryController.clear | mall-portal/src/main/java/com/macro/mall/portal/controller/MemberReadHistoryController.java:52 | /clear |  |
| com.macro.mall:mall-portal | GET | /member/readHistory/list | mall-portal/src/main/java/com/macro/mall/portal/controller/MemberReadHistoryController.java::MemberReadHistoryController.list | mall-portal/src/main/java/com/macro/mall/portal/controller/MemberReadHistoryController.java:60 | /list |  |
| com.macro.mall:mall-portal | POST | /cart/add | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsCartItemController.java::OmsCartItemController.add | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsCartItemController.java:31 | /add |  |
| com.macro.mall:mall-portal | GET | /cart/list | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsCartItemController.java::OmsCartItemController.list | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsCartItemController.java:42 | /list |  |
| com.macro.mall:mall-portal | GET | /cart/list/promotion | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsCartItemController.java::OmsCartItemController.listPromotion | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsCartItemController.java:50 | /list/promotion |  |
| com.macro.mall:mall-portal | GET | /cart/update/quantity | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsCartItemController.java::OmsCartItemController.updateQuantity | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsCartItemController.java:58 | /update/quantity |  |
| com.macro.mall:mall-portal | GET | /cart/getProduct/{productId} | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsCartItemController.java::OmsCartItemController.getCartProduct | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsCartItemController.java:70 | /getProduct/{productId} |  |
| com.macro.mall:mall-portal | POST | /cart/update/attr | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsCartItemController.java::OmsCartItemController.updateAttr | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsCartItemController.java:78 | /update/attr |  |
| com.macro.mall:mall-portal | POST | /cart/delete | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsCartItemController.java::OmsCartItemController.delete | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsCartItemController.java:89 | /delete |  |
| com.macro.mall:mall-portal | POST | /cart/clear | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsCartItemController.java::OmsCartItemController.clear | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsCartItemController.java:100 | /clear |  |
| com.macro.mall:mall-portal | POST | /order/generateConfirmOrder | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsPortalOrderController.java::OmsPortalOrderController.generateConfirmOrder | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsPortalOrderController.java:33 | /generateConfirmOrder |  |
| com.macro.mall:mall-portal | POST | /order/generateOrder | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsPortalOrderController.java::OmsPortalOrderController.generateOrder | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsPortalOrderController.java:41 | /generateOrder |  |
| com.macro.mall:mall-portal | POST | /order/paySuccess | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsPortalOrderController.java::OmsPortalOrderController.paySuccess | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsPortalOrderController.java:49 | /paySuccess |  |
| com.macro.mall:mall-portal | POST | /order/cancelTimeOutOrder | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsPortalOrderController.java::OmsPortalOrderController.cancelTimeOutOrder | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsPortalOrderController.java:57 | /cancelTimeOutOrder |  |
| com.macro.mall:mall-portal | POST | /order/cancelOrder | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsPortalOrderController.java::OmsPortalOrderController.cancelOrder | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsPortalOrderController.java:65 | /cancelOrder |  |
| com.macro.mall:mall-portal | GET | /order/list | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsPortalOrderController.java::OmsPortalOrderController.list | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsPortalOrderController.java:75 | /list |  |
| com.macro.mall:mall-portal | GET | /order/detail/{orderId} | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsPortalOrderController.java::OmsPortalOrderController.detail | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsPortalOrderController.java:85 | /detail/{orderId} |  |
| com.macro.mall:mall-portal | POST | /order/cancelUserOrder | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsPortalOrderController.java::OmsPortalOrderController.cancelUserOrder | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsPortalOrderController.java:93 | /cancelUserOrder |  |
| com.macro.mall:mall-portal | POST | /order/confirmReceiveOrder | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsPortalOrderController.java::OmsPortalOrderController.confirmReceiveOrder | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsPortalOrderController.java:101 | /confirmReceiveOrder |  |
| com.macro.mall:mall-portal | POST | /order/deleteOrder | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsPortalOrderController.java::OmsPortalOrderController.deleteOrder | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsPortalOrderController.java:109 | /deleteOrder |  |
| com.macro.mall:mall-portal | POST | /returnApply/create | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsPortalOrderReturnApplyController.java::OmsPortalOrderReturnApplyController.create | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsPortalOrderReturnApplyController.java:27 | /create |  |
| com.macro.mall:mall-portal | GET | /brand/recommendList | mall-portal/src/main/java/com/macro/mall/portal/controller/PmsPortalBrandController.java::PmsPortalBrandController.recommendList | mall-portal/src/main/java/com/macro/mall/portal/controller/PmsPortalBrandController.java:29 | /recommendList |  |
| com.macro.mall:mall-portal | GET | /brand/detail/{brandId} | mall-portal/src/main/java/com/macro/mall/portal/controller/PmsPortalBrandController.java::PmsPortalBrandController.detail | mall-portal/src/main/java/com/macro/mall/portal/controller/PmsPortalBrandController.java:38 | /detail/{brandId} |  |
| com.macro.mall:mall-portal | GET | /brand/productList | mall-portal/src/main/java/com/macro/mall/portal/controller/PmsPortalBrandController.java::PmsPortalBrandController.productList | mall-portal/src/main/java/com/macro/mall/portal/controller/PmsPortalBrandController.java:46 | /productList |  |
| com.macro.mall:mall-portal | GET | /product/search | mall-portal/src/main/java/com/macro/mall/portal/controller/PmsPortalProductController.java::PmsPortalProductController.search | mall-portal/src/main/java/com/macro/mall/portal/controller/PmsPortalProductController.java:35 | /search |  |
| com.macro.mall:mall-portal | GET | /product/categoryTreeList | mall-portal/src/main/java/com/macro/mall/portal/controller/PmsPortalProductController.java::PmsPortalProductController.categoryTreeList | mall-portal/src/main/java/com/macro/mall/portal/controller/PmsPortalProductController.java:48 | /categoryTreeList |  |
| com.macro.mall:mall-portal | GET | /product/detail/{id} | mall-portal/src/main/java/com/macro/mall/portal/controller/PmsPortalProductController.java::PmsPortalProductController.detail | mall-portal/src/main/java/com/macro/mall/portal/controller/PmsPortalProductController.java:56 | /detail/{id} |  |
| com.macro.mall:mall-portal | POST | /sso/register | mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberController.java::UmsMemberController.register | mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberController.java:37 | /register |  |
| com.macro.mall:mall-portal | POST | /sso/login | mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberController.java::UmsMemberController.login | mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberController.java:48 | /login |  |
| com.macro.mall:mall-portal | GET | /sso/info | mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberController.java::UmsMemberController.info | mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberController.java:63 | /info |  |
| com.macro.mall:mall-portal | GET | /sso/getAuthCode | mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberController.java::UmsMemberController.getAuthCode | mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberController.java:74 | /getAuthCode |  |
| com.macro.mall:mall-portal | POST | /sso/updatePassword | mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberController.java::UmsMemberController.updatePassword | mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberController.java:82 | /updatePassword |  |
| com.macro.mall:mall-portal | GET | /sso/refreshToken | mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberController.java::UmsMemberController.refreshToken | mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberController.java:93 | /refreshToken |  |
| com.macro.mall:mall-portal | POST | /member/coupon/add/{couponId} | mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberCouponController.java::UmsMemberCouponController.add | mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberCouponController.java:38 | /add/{couponId} |  |
| com.macro.mall:mall-portal | GET | /member/coupon/listHistory | mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberCouponController.java::UmsMemberCouponController.listHistory | mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberCouponController.java:48 | /listHistory |  |
| com.macro.mall:mall-portal | GET | /member/coupon/list | mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberCouponController.java::UmsMemberCouponController.list | mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberCouponController.java:58 | /list |  |
| com.macro.mall:mall-portal | GET | /member/coupon/list/cart/{type} | mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberCouponController.java::UmsMemberCouponController.listCart | mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberCouponController.java:68 | /list/cart/{type} |  |
| com.macro.mall:mall-portal | GET | /member/coupon/listByProduct/{productId} | mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberCouponController.java::UmsMemberCouponController.listByProduct | mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberCouponController.java:77 | /listByProduct/{productId} |  |
| com.macro.mall:mall-portal | POST | /member/address/add | mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberReceiveAddressController.java::UmsMemberReceiveAddressController.add | mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberReceiveAddressController.java:26 | /add |  |
| com.macro.mall:mall-portal | POST | /member/address/delete/{id} | mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberReceiveAddressController.java::UmsMemberReceiveAddressController.delete | mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberReceiveAddressController.java:37 | /delete/{id} |  |
| com.macro.mall:mall-portal | POST | /member/address/update/{id} | mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberReceiveAddressController.java::UmsMemberReceiveAddressController.update | mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberReceiveAddressController.java:48 | /update/{id} |  |
| com.macro.mall:mall-portal | GET | /member/address/list | mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberReceiveAddressController.java::UmsMemberReceiveAddressController.list | mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberReceiveAddressController.java:59 | /list |  |
| com.macro.mall:mall-portal | GET | /member/address/{id} | mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberReceiveAddressController.java::UmsMemberReceiveAddressController.getItem | mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberReceiveAddressController.java:67 | /{id} |  |
| com.macro.mall:mall-search | POST | /esProduct/importAll | mall-search/src/main/java/com/macro/mall/search/controller/EsProductController.java::EsProductController.importAllList | mall-search/src/main/java/com/macro/mall/search/controller/EsProductController.java:32 | /importAll |  |
| com.macro.mall:mall-search | GET | /esProduct/delete/{id} | mall-search/src/main/java/com/macro/mall/search/controller/EsProductController.java::EsProductController.delete | mall-search/src/main/java/com/macro/mall/search/controller/EsProductController.java:40 | /delete/{id} |  |
| com.macro.mall:mall-search | POST | /esProduct/delete/batch | mall-search/src/main/java/com/macro/mall/search/controller/EsProductController.java::EsProductController.delete | mall-search/src/main/java/com/macro/mall/search/controller/EsProductController.java:48 | /delete/batch |  |
| com.macro.mall:mall-search | POST | /esProduct/create/{id} | mall-search/src/main/java/com/macro/mall/search/controller/EsProductController.java::EsProductController.create | mall-search/src/main/java/com/macro/mall/search/controller/EsProductController.java:56 | /create/{id} |  |
| com.macro.mall:mall-search | GET | /esProduct/search/simple | mall-search/src/main/java/com/macro/mall/search/controller/EsProductController.java::EsProductController.search | mall-search/src/main/java/com/macro/mall/search/controller/EsProductController.java:68 | /search/simple |  |
| com.macro.mall:mall-search | GET | /esProduct/search | mall-search/src/main/java/com/macro/mall/search/controller/EsProductController.java::EsProductController.search | mall-search/src/main/java/com/macro/mall/search/controller/EsProductController.java:79 | /search |  |
| com.macro.mall:mall-search | GET | /esProduct/recommend/{id} | mall-search/src/main/java/com/macro/mall/search/controller/EsProductController.java::EsProductController.recommend | mall-search/src/main/java/com/macro/mall/search/controller/EsProductController.java:92 | /recommend/{id} |  |
| com.macro.mall:mall-search | GET | /esProduct/search/relate | mall-search/src/main/java/com/macro/mall/search/controller/EsProductController.java::EsProductController.searchRelatedInfo | mall-search/src/main/java/com/macro/mall/search/controller/EsProductController.java:102 | /search/relate |  |
| com.macro.mall:mall-demo | GET | /brand/listAll | mall-demo/src/main/java/com/macro/mall/demo/controller/DemoController.java::DemoController.getBrandList | mall-demo/src/main/java/com/macro/mall/demo/controller/DemoController.java:32 |  |  |
| com.macro.mall:mall-demo | POST | /brand/create | mall-demo/src/main/java/com/macro/mall/demo/controller/DemoController.java::DemoController.createBrand | mall-demo/src/main/java/com/macro/mall/demo/controller/DemoController.java:39 |  |  |
| com.macro.mall:mall-demo | POST | /brand/update/{id} | mall-demo/src/main/java/com/macro/mall/demo/controller/DemoController.java::DemoController.updateBrand | mall-demo/src/main/java/com/macro/mall/demo/controller/DemoController.java:55 |  |  |
| com.macro.mall:mall-demo | GET | /brand/delete/{id} | mall-demo/src/main/java/com/macro/mall/demo/controller/DemoController.java::DemoController.deleteBrand | mall-demo/src/main/java/com/macro/mall/demo/controller/DemoController.java:71 |  |  |
| com.macro.mall:mall-demo | GET | /brand/list | mall-demo/src/main/java/com/macro/mall/demo/controller/DemoController.java::DemoController.listBrand | mall-demo/src/main/java/com/macro/mall/demo/controller/DemoController.java:85 |  |  |
| com.macro.mall:mall-demo | GET | /brand/{id} | mall-demo/src/main/java/com/macro/mall/demo/controller/DemoController.java::DemoController.brand | mall-demo/src/main/java/com/macro/mall/demo/controller/DemoController.java:94 |  |  |
| com.macro.mall:mall-demo | GET | /template/get/{id} | mall-demo/src/main/java/com/macro/mall/demo/controller/RestTemplateDemoController.java::RestTemplateDemoController.getForEntity | mall-demo/src/main/java/com/macro/mall/demo/controller/RestTemplateDemoController.java:38 | /get/{id} |  |
| com.macro.mall:mall-demo | GET | /template/get2/{id} | mall-demo/src/main/java/com/macro/mall/demo/controller/RestTemplateDemoController.java::RestTemplateDemoController.getForEntity2 | mall-demo/src/main/java/com/macro/mall/demo/controller/RestTemplateDemoController.java:47 | /get2/{id} |  |
| com.macro.mall:mall-demo | GET | /template/get3/{id} | mall-demo/src/main/java/com/macro/mall/demo/controller/RestTemplateDemoController.java::RestTemplateDemoController.getForEntity3 | mall-demo/src/main/java/com/macro/mall/demo/controller/RestTemplateDemoController.java:58 | /get3/{id} |  |
| com.macro.mall:mall-demo | GET | /template/get4/{id} | mall-demo/src/main/java/com/macro/mall/demo/controller/RestTemplateDemoController.java::RestTemplateDemoController.getForObject | mall-demo/src/main/java/com/macro/mall/demo/controller/RestTemplateDemoController.java:68 | /get4/{id} |  |
| com.macro.mall:mall-demo | POST | /template/post | mall-demo/src/main/java/com/macro/mall/demo/controller/RestTemplateDemoController.java::RestTemplateDemoController.postForEntity | mall-demo/src/main/java/com/macro/mall/demo/controller/RestTemplateDemoController.java:77 | /post |  |
| com.macro.mall:mall-demo | POST | /template/post2 | mall-demo/src/main/java/com/macro/mall/demo/controller/RestTemplateDemoController.java::RestTemplateDemoController.postForObject | mall-demo/src/main/java/com/macro/mall/demo/controller/RestTemplateDemoController.java:86 | /post2 |  |
| com.macro.mall:mall-demo | POST | /template/post3 | mall-demo/src/main/java/com/macro/mall/demo/controller/RestTemplateDemoController.java::RestTemplateDemoController.postForEntity3 | mall-demo/src/main/java/com/macro/mall/demo/controller/RestTemplateDemoController.java:95 | /post3 |  |
| com.macro.mall:mall-admin | GET | /swagger-ui/ | mall-admin/src/main/java/com/macro/mall/config/SpringDocConfig.java::SpringDocConfig.addViewControllers | mall-admin/src/main/java/com/macro/mall/config/SpringDocConfig.java:49 |  | /swagger-ui/index.html |
| com.macro.mall:mall-portal | GET | /swagger-ui/ | mall-portal/src/main/java/com/macro/mall/portal/config/SpringDocConfig.java::SpringDocConfig.addViewControllers | mall-portal/src/main/java/com/macro/mall/portal/config/SpringDocConfig.java:48 |  | /swagger-ui/index.html |
| com.macro.mall:mall-search | GET | /swagger-ui/ | mall-search/src/main/java/com/macro/mall/search/config/SpringDocConfig.java::SpringDocConfig.addViewControllers | mall-search/src/main/java/com/macro/mall/search/config/SpringDocConfig.java:35 |  | /swagger-ui/index.html |
| com.macro.mall:mall-demo | GET | /swagger-ui/ | mall-demo/src/main/java/com/macro/mall/demo/config/SpringDocConfig.java::SpringDocConfig.addViewControllers | mall-demo/src/main/java/com/macro/mall/demo/config/SpringDocConfig.java:48 |  | /swagger-ui/index.html |

### page

| module | from | title | original_title | route | rendered_by | at |
| --- | --- | --- | --- | --- | --- | --- |
| com.macro.mall:mall-admin | springdoc, not a template of the project | mall back-office system | mall后台系统 | /swagger-ui.html | mall-admin/src/main/java/com/macro/mall/config/SpringDocConfig.java::SpringDocConfig | mall-admin/src/main/resources/application.yml:55 |
| com.macro.mall:mall-portal | springdoc, not a template of the project | mall front system | mall前台系统 | /swagger-ui.html | mall-portal/src/main/java/com/macro/mall/portal/config/SpringDocConfig.java::SpringDocConfig | mall-portal/src/main/resources/application.yml:42 |
| com.macro.mall:mall-search | springdoc, not a template of the project | mall search system | mall搜索系统 | /swagger-ui.html | mall-search/src/main/java/com/macro/mall/search/config/SpringDocConfig.java::SpringDocConfig | mall-search/src/main/resources/application.yml:21 |
| com.macro.mall:mall-demo | springdoc, not a template of the project | mall-demo system | mall-demo系统 | /swagger-ui.html | mall-demo/src/main/java/com/macro/mall/demo/config/SpringDocConfig.java::SpringDocConfig | mall-demo/src/main/resources/application.yml:38 |

### action

None.

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| com.macro.mall:mall-admin | mall-admin/src/main/java/com/macro/mall/MallAdminApplication.java::MallAdminApplication.main | mall-admin/src/main/java/com/macro/mall/MallAdminApplication.java:12 | Spring Boot application, port 8080 by default |
| com.macro.mall:mall-portal | mall-portal/src/main/java/com/macro/mall/portal/MallPortalApplication.java::MallPortalApplication.main | mall-portal/src/main/java/com/macro/mall/portal/MallPortalApplication.java:9 | Spring Boot application, port 8085 |
| com.macro.mall:mall-search | mall-search/src/main/java/com/macro/mall/search/MallSearchApplication.java::MallSearchApplication.main | mall-search/src/main/java/com/macro/mall/search/MallSearchApplication.java:9 | Spring Boot application, port 8081 |
| com.macro.mall:mall-demo | mall-demo/src/main/java/com/macro/mall/demo/MallDemoApplication.java::MallDemoApplication.main | mall-demo/src/main/java/com/macro/mall/demo/MallDemoApplication.java:8 | Spring Boot application, port 8082 |
| com.macro.mall:mall-mbg | mall-mbg/src/main/java/com/macro/mall/Generator.java::Generator.main | mall-mbg/src/main/java/com/macro/mall/Generator.java:17 | development tool: MyBatis Generator run from Java |

### scheduled

None.

### event

| module | what | symbol | at | runs_in |
| --- | --- | --- | --- | --- |
| com.macro.mall:mall-portal | message of the queue mall.order.cancel: cancels the unpaid order | mall-portal/src/main/java/com/macro/mall/portal/component/CancelOrderReceiver.java::CancelOrderReceiver.handle | mall-portal/src/main/java/com/macro/mall/portal/component/CancelOrderReceiver.java:16 | RabbitMQ listener container |

### middleware

| module | what | symbol | at |
| --- | --- | --- | --- |
| com.macro.mall:mall-security | JWT authentication filter, in front of UsernamePasswordAuthenticationFilter in the Admin and Portal APIs | mall-security/src/main/java/com/macro/mall/security/component/JwtAuthenticationTokenFilter.java::JwtAuthenticationTokenFilter.doFilterInternal | mall-security/src/main/java/com/macro/mall/security/config/SecurityConfig.java:62 |
| com.macro.mall:mall-security | dynamic permission check of the Admin API | mall-security/src/main/java/com/macro/mall/security/component/DynamicAuthorizationManager.java::DynamicAuthorizationManager.check | mall-security/src/main/java/com/macro/mall/security/config/SecurityConfig.java:53 |
| com.macro.mall:mall-common | request log aspect around the controllers of the Admin, Portal and Search APIs | mall-common/src/main/java/com/macro/mall/common/log/WebLogAspect.java::WebLogAspect.doAround | mall-common/src/main/java/com/macro/mall/common/log/WebLogAspect.java:54 |
| com.macro.mall:mall-security | aspect around the cache services, which logs a Redis failure and goes on | mall-security/src/main/java/com/macro/mall/security/aspect/RedisCacheAspect.java::RedisCacheAspect.doAround | mall-security/src/main/java/com/macro/mall/security/aspect/RedisCacheAspect.java:31 |
| com.macro.mall:mall-admin | CORS filter for every path | mall-admin/src/main/java/com/macro/mall/config/GlobalCorsConfig.java::GlobalCorsConfig | mall-admin/src/main/java/com/macro/mall/config/GlobalCorsConfig.java:31 |
| com.macro.mall:mall-portal | CORS filter for every path | mall-portal/src/main/java/com/macro/mall/portal/config/GlobalCorsConfig.java::GlobalCorsConfig | mall-portal/src/main/java/com/macro/mall/portal/config/GlobalCorsConfig.java:31 |

### test

| module | what | at | runner |
| --- | --- | --- | --- |
| com.macro.mall:mall-admin | outside src/test/java: Maven does not compile it | mall-admin/src/test/com/macro/mall/PmsDaoTests.java:30 | junit-jupiter |
| com.macro.mall:mall-admin | outside src/test/java: Maven does not compile it | mall-admin/src/test/com/macro/mall/PmsDaoTests.java:46 | junit-jupiter |
| com.macro.mall:mall-portal |  | mall-portal/src/test/java/com/macro/mall/portal/MallPortalApplicationTests.java:9 | junit-jupiter |
| com.macro.mall:mall-portal |  | mall-portal/src/test/java/com/macro/mall/portal/PortalProductDaoTests.java:22 | junit-jupiter |
| com.macro.mall:mall-search |  | mall-search/src/test/java/com/macro/mall/search/MallSearchApplicationTests.java:21 | junit-jupiter |
| com.macro.mall:mall-search |  | mall-search/src/test/java/com/macro/mall/search/MallSearchApplicationTests.java:24 | junit-jupiter |
| com.macro.mall:mall-search |  | mall-search/src/test/java/com/macro/mall/search/MallSearchApplicationTests.java:29 | junit-jupiter |
| com.macro.mall:mall-demo |  | mall-demo/src/test/java/com/macro/mall/demo/MallDemoApplicationTests.java:13 | junit-jupiter |
| com.macro.mall:mall-demo |  | mall-demo/src/test/java/com/macro/mall/demo/MallDemoApplicationTests.java:17 | junit-jupiter |

## 10. Routes and their callers

| module | method | path | from | caller | handler | address | resolves_to |
| --- | --- | --- | --- | --- | --- | --- | --- |
| com.macro.mall:mall-admin | GET | /brand/{id} | com.macro.mall:mall-demo | mall-demo/src/main/java/com/macro/mall/demo/controller/RestTemplateDemoController.java:42 | mall-admin/src/main/java/com/macro/mall/controller/PmsBrandController.java::PmsBrandController.getItem | ${host.mall.admin}/brand/{id} | localhost:8080 |
| com.macro.mall:mall-admin | GET | /brand/{id} | com.macro.mall:mall-demo | mall-demo/src/main/java/com/macro/mall/demo/controller/RestTemplateDemoController.java:53 | mall-admin/src/main/java/com/macro/mall/controller/PmsBrandController.java::PmsBrandController.getItem | ${host.mall.admin}/brand/{id} | localhost:8080 |
| com.macro.mall:mall-admin | GET | /brand/{id} | com.macro.mall:mall-demo | mall-demo/src/main/java/com/macro/mall/demo/controller/RestTemplateDemoController.java:63 | mall-admin/src/main/java/com/macro/mall/controller/PmsBrandController.java::PmsBrandController.getItem | ${host.mall.admin}/brand/{id} | localhost:8080 |
| com.macro.mall:mall-admin | GET | /brand/{id} | com.macro.mall:mall-demo | mall-demo/src/main/java/com/macro/mall/demo/controller/RestTemplateDemoController.java:72 | mall-admin/src/main/java/com/macro/mall/controller/PmsBrandController.java::PmsBrandController.getItem | ${host.mall.admin}/brand/{id} | localhost:8080 |
| com.macro.mall:mall-admin | POST | /brand/create | com.macro.mall:mall-demo | mall-demo/src/main/java/com/macro/mall/demo/controller/RestTemplateDemoController.java:81 | mall-admin/src/main/java/com/macro/mall/controller/PmsBrandController.java::PmsBrandController.create | ${host.mall.admin}/brand/create | localhost:8080 |
| com.macro.mall:mall-admin | POST | /brand/create | com.macro.mall:mall-demo | mall-demo/src/main/java/com/macro/mall/demo/controller/RestTemplateDemoController.java:90 | mall-admin/src/main/java/com/macro/mall/controller/PmsBrandController.java::PmsBrandController.create | ${host.mall.admin}/brand/create | localhost:8080 |
| com.macro.mall:mall-admin | POST | /productAttribute/category/create | com.macro.mall:mall-demo | mall-demo/src/main/java/com/macro/mall/demo/controller/RestTemplateDemoController.java:106 | mall-admin/src/main/java/com/macro/mall/controller/PmsProductAttributeCategoryController.java::PmsProductAttributeCategoryController.create | ${host.mall.admin}/productAttribute/category/create | localhost:8080 |
| com.macro.mall:mall-admin | POST | /aliyun/oss/callback | Aliyun OSS | mall-admin/src/main/resources/application.yml:79 | mall-admin/src/main/java/com/macro/mall/controller/OssController.java::OssController.callback | ${aliyun.oss.callback} | localhost:8080 |
| com.macro.mall:mall-admin | POST | /coupon/delete/{id} | Postman collection | document/postman/mall-admin.postman_collection.json:33 | mall-admin/src/main/java/com/macro/mall/controller/SmsCouponController.java::SmsCouponController.delete | {{admin.mall}}/coupon/delete/6 |  |
| com.macro.mall:mall-admin | POST | /coupon/update/{id} | Postman collection | document/postman/mall-admin.postman_collection.json:44 | mall-admin/src/main/java/com/macro/mall/controller/SmsCouponController.java::SmsCouponController.update | {{admin.mall}}/coupon/update/6 |  |
| com.macro.mall:mall-admin | POST | /admin/login | Postman collection | document/postman/mall-admin.postman_collection.json:64 | mall-admin/src/main/java/com/macro/mall/controller/UmsAdminController.java::UmsAdminController.login | {{admin.mall}}/admin/login |  |
| com.macro.mall:mall-admin | GET | /product/list | Postman collection | document/postman/mall-admin.postman_collection.json:84 | mall-admin/src/main/java/com/macro/mall/controller/PmsProductController.java::PmsProductController.getList | {{admin.mall}}/product/list |  |
| com.macro.mall:mall-admin | POST | /product/update/deleteStatus | Postman collection | document/postman/mall-admin.postman_collection.json:101 | mall-admin/src/main/java/com/macro/mall/controller/PmsProductController.java::PmsProductController.updateDeleteStatus | {{admin.mall}}/product/update/deleteStatus |  |
| com.macro.mall:mall-admin | GET | /productCategory/list/withChildren | Postman collection | document/postman/mall-admin.postman_collection.json:139 | mall-admin/src/main/java/com/macro/mall/controller/PmsProductCategoryController.java::PmsProductCategoryController.listWithChildren | {{admin.mall}}/productCategory/list/withChildren |  |
| com.macro.mall:mall-admin | GET | /brand/listAll | Postman collection | document/postman/mall-admin.postman_collection.json:156 | mall-admin/src/main/java/com/macro/mall/controller/PmsBrandController.java::PmsBrandController.getList | {{admin.mall}}/brand/listAll |  |
| com.macro.mall:mall-portal | POST | /sso/login | Postman collection | document/postman/mall-portal.postman_collection.json:13 | mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberController.java::UmsMemberController.login | {{portal.mall}}/sso/login |  |
| com.macro.mall:mall-portal | GET | /cart/list | Postman collection | document/postman/mall-portal.postman_collection.json:46 | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsCartItemController.java::OmsCartItemController.list | {{portal.mall}}/cart/list |  |
| com.macro.mall:mall-portal | POST | /cart/clear | Postman collection | document/postman/mall-portal.postman_collection.json:57 | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsCartItemController.java::OmsCartItemController.clear | {{portal.mall}}/cart/clear |  |
| com.macro.mall:mall-portal | POST | /cart/add | Postman collection | document/postman/mall-portal.postman_collection.json:68 | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsCartItemController.java::OmsCartItemController.add | {{portal.mall}}/cart/add |  |
| com.macro.mall:mall-portal | GET | /cart/list/promotion | Postman collection | document/postman/mall-portal.postman_collection.json:88 | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsCartItemController.java::OmsCartItemController.listPromotion | {{portal.mall}}/cart/list/promotion |  |
| com.macro.mall:mall-portal | GET | /cart/update/quantity | Postman collection | document/postman/mall-portal.postman_collection.json:100 | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsCartItemController.java::OmsCartItemController.updateQuantity | {{portal.mall}}/cart/update/quantity |  |
| com.macro.mall:mall-portal | POST | /member/address/add | Postman collection | document/postman/mall-portal.postman_collection.json:135 | mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberReceiveAddressController.java::UmsMemberReceiveAddressController.add | {{portal.mall}}/member/address/add |  |
| com.macro.mall:mall-portal | POST | /member/address/delete/{id} | Postman collection | document/postman/mall-portal.postman_collection.json:155 | mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberReceiveAddressController.java::UmsMemberReceiveAddressController.delete | {{portal.mall}}/member/address/delete/2 |  |
| com.macro.mall:mall-portal | GET | /member/address/{id} | Postman collection | document/postman/mall-portal.postman_collection.json:166 | mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberReceiveAddressController.java::UmsMemberReceiveAddressController.getItem | {{portal.mall}}/member/address/3 |  |
| com.macro.mall:mall-portal | POST | /member/address/update/{id} | Postman collection | document/postman/mall-portal.postman_collection.json:177 | mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberReceiveAddressController.java::UmsMemberReceiveAddressController.update | {{portal.mall}}/member/address/update/3 |  |
| com.macro.mall:mall-portal | POST | /member/coupon/add/{couponId} | Postman collection | document/postman/mall-portal.postman_collection.json:197 | mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberCouponController.java::UmsMemberCouponController.add | {{portal.mall}}/member/coupon/add/7 |  |
| com.macro.mall:mall-portal | GET | /member/coupon/list | Postman collection | document/postman/mall-portal.postman_collection.json:208 | mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberCouponController.java::UmsMemberCouponController.list | {{portal.mall}}/member/coupon/list |  |
| com.macro.mall:mall-portal | GET | /member/coupon/list/cart/{type} | Postman collection | document/postman/mall-portal.postman_collection.json:219 | mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberCouponController.java::UmsMemberCouponController.listCart | {{portal.mall}}/member/coupon/list/cart/1 |  |
| com.macro.mall:mall-portal | POST | /order/generateOrder | Postman collection | document/postman/mall-portal.postman_collection.json:241 | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsPortalOrderController.java::OmsPortalOrderController.generateOrder | {{portal.mall}}/order/generateOrder |  |
| com.macro.mall:mall-portal | POST | /order/paySuccess | Postman collection | document/postman/mall-portal.postman_collection.json:262 | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsPortalOrderController.java::OmsPortalOrderController.paySuccess | {{portal.mall}}/order/paySuccess |  |
| com.macro.mall:mall-portal | POST | /order/cancelTimeOutOrder | Postman collection | document/postman/mall-portal.postman_collection.json:290 | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsPortalOrderController.java::OmsPortalOrderController.cancelTimeOutOrder | {{portal.mall}}/order/cancelTimeOutOrder |  |
| com.macro.mall:mall-portal | POST | /order/cancelOrder | Postman collection | document/postman/mall-portal.postman_collection.json:302 | mall-portal/src/main/java/com/macro/mall/portal/controller/OmsPortalOrderController.java::OmsPortalOrderController.cancelOrder | {{portal.mall}}/order/cancelOrder |  |

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| minio | bucketExists of the configured bucket | mall-admin/src/main/java/com/macro/mall/controller/MinioController.java:51 |
| minio | makeBucket when it is missing | mall-admin/src/main/java/com/macro/mall/controller/MinioController.java:56 |
| minio | setBucketPolicy, public read | mall-admin/src/main/java/com/macro/mall/controller/MinioController.java:62 |
| minio | putObject of the uploaded file | mall-admin/src/main/java/com/macro/mall/controller/MinioController.java:74 |
| minio | removeObject by name | mall-admin/src/main/java/com/macro/mall/controller/MinioController.java:111 |
| aliyun-oss | generatePostPolicy: the SDK builds the policy locally, no request is sent | mall-admin/src/main/java/com/macro/mall/service/impl/OssServiceImpl.java:71 |
| aliyun-oss | calculatePostSignature: the SDK signs locally, no request is sent | mall-admin/src/main/java/com/macro/mall/service/impl/OssServiceImpl.java:74 |
| alipay | pageExecute of AlipayTradePagePayRequest: the signed form the browser submits to the gateway | mall-portal/src/main/java/com/macro/mall/portal/service/impl/AlipayServiceImpl.java:73 |
| alipay | pageExecute of AlipayTradeWapPayRequest: the signed form the browser submits to the gateway | mall-portal/src/main/java/com/macro/mall/portal/service/impl/AlipayServiceImpl.java:171 |
| alipay | execute of AlipayTradeQueryRequest | mall-portal/src/main/java/com/macro/mall/portal/service/impl/AlipayServiceImpl.java:125 |
| rabbitmq | publish to the exchange mall.order.direct.ttl with an expiration | mall-portal/src/main/java/com/macro/mall/portal/component/CancelOrderSender.java:25 |
| rabbitmq | consume the queue mall.order.cancel | mall-portal/src/main/java/com/macro/mall/portal/component/CancelOrderReceiver.java:16 |
| elasticsearch | saveAll of the products | mall-search/src/main/java/com/macro/mall/search/service/impl/EsProductServiceImpl.java:47 |
| elasticsearch | search with filters, weights and sort | mall-search/src/main/java/com/macro/mall/search/service/impl/EsProductServiceImpl.java:152 |
| elasticsearch | search of related products | mall-search/src/main/java/com/macro/mall/search/service/impl/EsProductServiceImpl.java:204 |
| elasticsearch | aggregations of brands, categories and attributes | mall-search/src/main/java/com/macro/mall/search/service/impl/EsProductServiceImpl.java:238 |
| logstash | log events as JSON lines over TCP on 4560 to 4563, when logstash.enableInnerLog is true | mall-common/src/main/resources/logback-spring.xml:78 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| mysql/pms_product | mysql table | document/sql/mall.sql:1085 | entità | mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductServiceImpl.java::PmsProductServiceImpl.create, mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductServiceImpl.java::PmsProductServiceImpl.update, mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductServiceImpl.java::PmsProductServiceImpl.updateVerifyStatus, mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductServiceImpl.java::PmsProductServiceImpl.updatePublishStatus, mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductServiceImpl.java::PmsProductServiceImpl.updateRecommendStatus, mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductServiceImpl.java::PmsProductServiceImpl.updateNewStatus, mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductServiceImpl.java::PmsProductServiceImpl.updateDeleteStatus, mall-admin/src/main/java/com/macro/mall/service/impl/PmsBrandServiceImpl.java::PmsBrandServiceImpl.updateBrand, mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductCategoryServiceImpl.java::PmsProductCategoryServiceImpl.update | mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductServiceImpl.java::PmsProductServiceImpl.list, mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductServiceImpl.java::PmsProductServiceImpl.getUpdateInfo, mall-portal/src/main/java/com/macro/mall/portal/service/impl/PmsPortalProductServiceImpl.java::PmsPortalProductServiceImpl.search, mall-portal/src/main/java/com/macro/mall/portal/service/impl/PmsPortalProductServiceImpl.java::PmsPortalProductServiceImpl.detail, mall-portal/src/main/java/com/macro/mall/portal/service/impl/HomeServiceImpl.java::HomeServiceImpl.recommendProductList, mall-portal/src/main/java/com/macro/mall/portal/dao/HomeDao.java::HomeDao.getNewProductList, mall-portal/src/main/java/com/macro/mall/portal/dao/HomeDao.java::HomeDao.getHotProductList, mall-portal/src/main/java/com/macro/mall/portal/dao/HomeDao.java::HomeDao.getFlashProductList, mall-portal/src/main/java/com/macro/mall/portal/service/impl/PmsPortalBrandServiceImpl.java::PmsPortalBrandServiceImpl.productList, mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberCouponServiceImpl.java::UmsMemberCouponServiceImpl.listByProduct, mall-portal/src/main/java/com/macro/mall/portal/dao/PortalProductDao.java::PortalProductDao.getCartProduct, mall-portal/src/main/java/com/macro/mall/portal/dao/PortalProductDao.java::PortalProductDao.getPromotionProductList, mall-portal/src/main/java/com/macro/mall/portal/service/impl/MemberCollectionServiceImpl.java::MemberCollectionServiceImpl.add, mall-portal/src/main/java/com/macro/mall/portal/service/impl/MemberReadHistoryServiceImpl.java::MemberReadHistoryServiceImpl.create, mall-search/src/main/java/com/macro/mall/search/dao/EsProductDao.java::EsProductDao.getAllEsProductList |
| mysql/pms_brand | mysql table | document/sql/mall.sql:887 | entità | mall-admin/src/main/java/com/macro/mall/service/impl/PmsBrandServiceImpl.java::PmsBrandServiceImpl.createBrand, mall-admin/src/main/java/com/macro/mall/service/impl/PmsBrandServiceImpl.java::PmsBrandServiceImpl.updateBrand, mall-admin/src/main/java/com/macro/mall/service/impl/PmsBrandServiceImpl.java::PmsBrandServiceImpl.deleteBrand, mall-admin/src/main/java/com/macro/mall/service/impl/PmsBrandServiceImpl.java::PmsBrandServiceImpl.updateShowStatus, mall-admin/src/main/java/com/macro/mall/service/impl/PmsBrandServiceImpl.java::PmsBrandServiceImpl.updateFactoryStatus, mall-demo/src/main/java/com/macro/mall/demo/service/impl/DemoServiceImpl.java::DemoServiceImpl.createBrand, mall-demo/src/main/java/com/macro/mall/demo/service/impl/DemoServiceImpl.java::DemoServiceImpl.updateBrand, mall-demo/src/main/java/com/macro/mall/demo/service/impl/DemoServiceImpl.java::DemoServiceImpl.deleteBrand | mall-admin/src/main/java/com/macro/mall/service/impl/PmsBrandServiceImpl.java::PmsBrandServiceImpl.listAllBrand, mall-admin/src/main/java/com/macro/mall/service/impl/PmsBrandServiceImpl.java::PmsBrandServiceImpl.listBrand, mall-admin/src/main/java/com/macro/mall/service/impl/PmsBrandServiceImpl.java::PmsBrandServiceImpl.getBrand, mall-demo/src/main/java/com/macro/mall/demo/service/impl/DemoServiceImpl.java::DemoServiceImpl.listBrand, mall-demo/src/main/java/com/macro/mall/demo/service/impl/DemoServiceImpl.java::DemoServiceImpl.getBrand, mall-portal/src/main/java/com/macro/mall/portal/service/impl/PmsPortalBrandServiceImpl.java::PmsPortalBrandServiceImpl.detail, mall-portal/src/main/java/com/macro/mall/portal/service/impl/PmsPortalProductServiceImpl.java::PmsPortalProductServiceImpl.detail, mall-portal/src/main/java/com/macro/mall/portal/dao/HomeDao.java::HomeDao.getRecommendBrandList, mall-portal/src/main/java/com/macro/mall/portal/service/impl/MemberAttentionServiceImpl.java::MemberAttentionServiceImpl.add, mall-demo/src/main/java/com/macro/mall/demo/service/impl/DemoServiceImpl.java::DemoServiceImpl.listAllBrand |
| mysql/pms_product_category | mysql table | document/sql/mall.sql:1428 | entità | mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductCategoryServiceImpl.java::PmsProductCategoryServiceImpl.create, mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductCategoryServiceImpl.java::PmsProductCategoryServiceImpl.update, mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductCategoryServiceImpl.java::PmsProductCategoryServiceImpl.delete, mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductCategoryServiceImpl.java::PmsProductCategoryServiceImpl.updateNavStatus, mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductCategoryServiceImpl.java::PmsProductCategoryServiceImpl.updateShowStatus | mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductCategoryServiceImpl.java::PmsProductCategoryServiceImpl.getList, mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductCategoryServiceImpl.java::PmsProductCategoryServiceImpl.getItem, mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductCategoryServiceImpl.java::PmsProductCategoryServiceImpl.listWithChildren, mall-portal/src/main/java/com/macro/mall/portal/service/impl/HomeServiceImpl.java::HomeServiceImpl.getProductCateList, mall-portal/src/main/java/com/macro/mall/portal/service/impl/PmsPortalProductServiceImpl.java::PmsPortalProductServiceImpl.categoryTreeList |
| mysql/pms_product_category_attribute_relation | mysql table | document/sql/mall.sql:1492 | entità | mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductCategoryServiceImpl.java::PmsProductCategoryServiceImpl.create, mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductCategoryServiceImpl.java::PmsProductCategoryServiceImpl.update | mall-admin/src/main/java/com/macro/mall/dao/PmsProductAttributeDao.java::PmsProductAttributeDao.getProductAttrInfo |
| mysql/pms_product_attribute | mysql table | document/sql/mall.sql:1177 | entità | mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductAttributeServiceImpl.java::PmsProductAttributeServiceImpl.create, mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductAttributeServiceImpl.java::PmsProductAttributeServiceImpl.update, mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductAttributeServiceImpl.java::PmsProductAttributeServiceImpl.delete | mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductAttributeServiceImpl.java::PmsProductAttributeServiceImpl.getItem, mall-admin/src/main/java/com/macro/mall/dao/PmsProductAttributeDao.java::PmsProductAttributeDao.getProductAttrInfo, mall-admin/src/main/java/com/macro/mall/dao/PmsProductAttributeCategoryDao.java::PmsProductAttributeCategoryDao.getListWithAttr, mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductAttributeServiceImpl.java::PmsProductAttributeServiceImpl.getList, mall-portal/src/main/java/com/macro/mall/portal/service/impl/PmsPortalProductServiceImpl.java::PmsPortalProductServiceImpl.detail, mall-search/src/main/java/com/macro/mall/search/dao/EsProductDao.java::EsProductDao.getAllEsProductList |
| mysql/pms_product_attribute_category | mysql table | document/sql/mall.sql:1254 | entità | mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductAttributeCategoryServiceImpl.java::PmsProductAttributeCategoryServiceImpl.create, mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductAttributeCategoryServiceImpl.java::PmsProductAttributeCategoryServiceImpl.update, mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductAttributeCategoryServiceImpl.java::PmsProductAttributeCategoryServiceImpl.delete, mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductAttributeServiceImpl.java::PmsProductAttributeServiceImpl.create, mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductAttributeServiceImpl.java::PmsProductAttributeServiceImpl.delete | mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductAttributeCategoryServiceImpl.java::PmsProductAttributeCategoryServiceImpl.getItem, mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductAttributeCategoryServiceImpl.java::PmsProductAttributeCategoryServiceImpl.getList, mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductAttributeCategoryServiceImpl.java::PmsProductAttributeCategoryServiceImpl.getListWithAttr |
| mysql/pms_product_attribute_value | mysql table | document/sql/mall.sql:1282 | entità | mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductServiceImpl.java::PmsProductServiceImpl.create, mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductServiceImpl.java::PmsProductServiceImpl.update | mall-portal/src/main/java/com/macro/mall/portal/service/impl/PmsPortalProductServiceImpl.java::PmsPortalProductServiceImpl.detail, mall-search/src/main/java/com/macro/mall/search/dao/EsProductDao.java::EsProductDao.getAllEsProductList |
| mysql/pms_sku_stock | mysql table | document/sql/mall.sql:1660 | entità | mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductServiceImpl.java::PmsProductServiceImpl.create, mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductServiceImpl.java::PmsProductServiceImpl.handleUpdateSkuStockList, mall-admin/src/main/java/com/macro/mall/dao/PmsSkuStockDao.java::PmsSkuStockDao.replaceList, mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java::OmsPortalOrderServiceImpl.lockStock, mall-portal/src/main/java/com/macro/mall/portal/dao/PortalOrderDao.java::PortalOrderDao.updateSkuStock, mall-portal/src/main/java/com/macro/mall/portal/dao/PortalOrderDao.java::PortalOrderDao.releaseSkuStockLock | mall-portal/src/main/java/com/macro/mall/portal/service/impl/PmsPortalProductServiceImpl.java::PmsPortalProductServiceImpl.detail, mall-portal/src/main/java/com/macro/mall/portal/dao/PortalProductDao.java::PortalProductDao.getPromotionProductList, mall-admin/src/main/java/com/macro/mall/service/impl/PmsSkuStockServiceImpl.java::PmsSkuStockServiceImpl.getList |
| mysql/pms_product_ladder | mysql table | document/sql/mall.sql:1564 | entità | mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductServiceImpl.java::PmsProductServiceImpl.create, mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductServiceImpl.java::PmsProductServiceImpl.update | mall-portal/src/main/java/com/macro/mall/portal/service/impl/PmsPortalProductServiceImpl.java::PmsPortalProductServiceImpl.detail, mall-portal/src/main/java/com/macro/mall/portal/dao/PortalProductDao.java::PortalProductDao.getPromotionProductList |
| mysql/pms_product_full_reduction | mysql table | document/sql/mall.sql:1512 | entità | mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductServiceImpl.java::PmsProductServiceImpl.create, mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductServiceImpl.java::PmsProductServiceImpl.update | mall-portal/src/main/java/com/macro/mall/portal/service/impl/PmsPortalProductServiceImpl.java::PmsPortalProductServiceImpl.detail, mall-portal/src/main/java/com/macro/mall/portal/dao/PortalProductDao.java::PortalProductDao.getPromotionProductList |
| mysql/pms_member_price | mysql table | document/sql/mall.sql:988 | entità | mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductServiceImpl.java::PmsProductServiceImpl.create, mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductServiceImpl.java::PmsProductServiceImpl.update | mall-admin/src/main/java/com/macro/mall/dao/PmsProductDao.java::PmsProductDao.getUpdateInfo |
| mysql/pms_product_vertify_record | mysql table | document/sql/mall.sql:1640 | entità | mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductServiceImpl.java::PmsProductServiceImpl.updateVerifyStatus |  |
| mysql/oms_cart_item | mysql table | document/sql/mall.sql:288 | entità | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsCartItemServiceImpl.java::OmsCartItemServiceImpl.add, mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsCartItemServiceImpl.java::OmsCartItemServiceImpl.updateQuantity, mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsCartItemServiceImpl.java::OmsCartItemServiceImpl.delete, mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsCartItemServiceImpl.java::OmsCartItemServiceImpl.updateAttr, mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsCartItemServiceImpl.java::OmsCartItemServiceImpl.clear | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsCartItemServiceImpl.java::OmsCartItemServiceImpl.list, mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsCartItemServiceImpl.java::OmsCartItemServiceImpl.getCartItem |
| mysql/oms_order | mysql table | document/sql/mall.sql:444 | entità | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java::OmsPortalOrderServiceImpl.generateOrder, mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java::OmsPortalOrderServiceImpl.paySuccess, mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java::OmsPortalOrderServiceImpl.cancelOrder, mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java::OmsPortalOrderServiceImpl.confirmReceiveOrder, mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java::OmsPortalOrderServiceImpl.deleteOrder, mall-portal/src/main/java/com/macro/mall/portal/dao/PortalOrderDao.java::PortalOrderDao.updateOrderStatus, mall-admin/src/main/java/com/macro/mall/dao/OmsOrderDao.java::OmsOrderDao.delivery, mall-admin/src/main/java/com/macro/mall/service/impl/OmsOrderServiceImpl.java::OmsOrderServiceImpl.close, mall-admin/src/main/java/com/macro/mall/service/impl/OmsOrderServiceImpl.java::OmsOrderServiceImpl.delete, mall-admin/src/main/java/com/macro/mall/service/impl/OmsOrderServiceImpl.java::OmsOrderServiceImpl.updateReceiverInfo, mall-admin/src/main/java/com/macro/mall/service/impl/OmsOrderServiceImpl.java::OmsOrderServiceImpl.updateMoneyInfo, mall-admin/src/main/java/com/macro/mall/service/impl/OmsOrderServiceImpl.java::OmsOrderServiceImpl.updateNote | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java::OmsPortalOrderServiceImpl.list, mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java::OmsPortalOrderServiceImpl.detail, mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java::OmsPortalOrderServiceImpl.getOrderByOrderSn, mall-portal/src/main/java/com/macro/mall/portal/dao/PortalOrderDao.java::PortalOrderDao.getTimeOutOrders, mall-admin/src/main/java/com/macro/mall/dao/OmsOrderDao.java::OmsOrderDao.getList |
| mysql/oms_order_item | mysql table | document/sql/mall.sql:565 | entità | mall-portal/src/main/java/com/macro/mall/portal/dao/PortalOrderItemDao.java::PortalOrderItemDao.insertList | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java::OmsPortalOrderServiceImpl.detail, mall-portal/src/main/java/com/macro/mall/portal/dao/PortalOrderDao.java::PortalOrderDao.getDetail, mall-admin/src/main/java/com/macro/mall/dao/OmsOrderDao.java::OmsOrderDao.getDetail |
| mysql/oms_order_operate_history | mysql table | document/sql/mall.sql:692 | entità | mall-admin/src/main/java/com/macro/mall/dao/OmsOrderOperateHistoryDao.java::OmsOrderOperateHistoryDao.insertList, mall-admin/src/main/java/com/macro/mall/service/impl/OmsOrderServiceImpl.java::OmsOrderServiceImpl.updateReceiverInfo, mall-admin/src/main/java/com/macro/mall/service/impl/OmsOrderServiceImpl.java::OmsOrderServiceImpl.updateMoneyInfo, mall-admin/src/main/java/com/macro/mall/service/impl/OmsOrderServiceImpl.java::OmsOrderServiceImpl.updateNote | mall-admin/src/main/java/com/macro/mall/dao/OmsOrderDao.java::OmsOrderDao.getDetail |
| mysql/oms_order_return_apply | mysql table | document/sql/mall.sql:749 | entità | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderReturnApplyServiceImpl.java::OmsPortalOrderReturnApplyServiceImpl.create, mall-admin/src/main/java/com/macro/mall/service/impl/OmsOrderReturnApplyServiceImpl.java::OmsOrderReturnApplyServiceImpl.updateStatus, mall-admin/src/main/java/com/macro/mall/service/impl/OmsOrderReturnApplyServiceImpl.java::OmsOrderReturnApplyServiceImpl.delete | mall-admin/src/main/java/com/macro/mall/service/impl/OmsOrderReturnApplyServiceImpl.java::OmsOrderReturnApplyServiceImpl.list, mall-admin/src/main/java/com/macro/mall/service/impl/OmsOrderReturnApplyServiceImpl.java::OmsOrderReturnApplyServiceImpl.getItem |
| mysql/oms_order_return_reason | mysql table | document/sql/mall.sql:809 | entità | mall-admin/src/main/java/com/macro/mall/service/impl/OmsOrderReturnReasonServiceImpl.java::OmsOrderReturnReasonServiceImpl.create, mall-admin/src/main/java/com/macro/mall/service/impl/OmsOrderReturnReasonServiceImpl.java::OmsOrderReturnReasonServiceImpl.update, mall-admin/src/main/java/com/macro/mall/service/impl/OmsOrderReturnReasonServiceImpl.java::OmsOrderReturnReasonServiceImpl.delete, mall-admin/src/main/java/com/macro/mall/service/impl/OmsOrderReturnReasonServiceImpl.java::OmsOrderReturnReasonServiceImpl.updateStatus | mall-admin/src/main/java/com/macro/mall/service/impl/OmsOrderReturnReasonServiceImpl.java::OmsOrderReturnReasonServiceImpl.getItem, mall-admin/src/main/java/com/macro/mall/service/impl/OmsOrderReturnReasonServiceImpl.java::OmsOrderReturnReasonServiceImpl.list |
| mysql/oms_order_setting | mysql table | document/sql/mall.sql:835 | entità | mall-admin/src/main/java/com/macro/mall/service/impl/OmsOrderSettingServiceImpl.java::OmsOrderSettingServiceImpl.update | mall-admin/src/main/java/com/macro/mall/service/impl/OmsOrderSettingServiceImpl.java::OmsOrderSettingServiceImpl.getItem, mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java::OmsPortalOrderServiceImpl.generateOrder, mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java::OmsPortalOrderServiceImpl.sendDelayMessageCancelOrder, mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java::OmsPortalOrderServiceImpl.cancelTimeOutOrder |
| mysql/oms_company_address | mysql table | document/sql/mall.sql:419 | entità |  | mall-admin/src/main/java/com/macro/mall/service/impl/OmsCompanyAddressServiceImpl.java::OmsCompanyAddressServiceImpl.list, mall-admin/src/main/java/com/macro/mall/dao/OmsOrderReturnApplyDao.java::OmsOrderReturnApplyDao.getDetail |
| mysql/sms_coupon | mysql table | document/sql/mall.sql:1779 | entità | mall-admin/src/main/java/com/macro/mall/service/impl/SmsCouponServiceImpl.java::SmsCouponServiceImpl.create, mall-admin/src/main/java/com/macro/mall/service/impl/SmsCouponServiceImpl.java::SmsCouponServiceImpl.update, mall-admin/src/main/java/com/macro/mall/service/impl/SmsCouponServiceImpl.java::SmsCouponServiceImpl.delete, mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberCouponServiceImpl.java::UmsMemberCouponServiceImpl.add | mall-admin/src/main/java/com/macro/mall/service/impl/SmsCouponServiceImpl.java::SmsCouponServiceImpl.list, mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberCouponServiceImpl.java::UmsMemberCouponServiceImpl.listByProduct, mall-portal/src/main/java/com/macro/mall/portal/dao/PortalProductDao.java::PortalProductDao.getAvailableCouponList, mall-portal/src/main/java/com/macro/mall/portal/dao/SmsCouponHistoryDao.java::SmsCouponHistoryDao.getCouponList |
| mysql/sms_coupon_history | mysql table | document/sql/mall.sql:1814 | entità | mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberCouponServiceImpl.java::UmsMemberCouponServiceImpl.add, mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java::OmsPortalOrderServiceImpl.updateCouponStatus | mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberCouponServiceImpl.java::UmsMemberCouponServiceImpl.listHistory, mall-portal/src/main/java/com/macro/mall/portal/dao/SmsCouponHistoryDao.java::SmsCouponHistoryDao.getDetailList, mall-admin/src/main/java/com/macro/mall/service/impl/SmsCouponHistoryServiceImpl.java::SmsCouponHistoryServiceImpl.list |
| mysql/sms_coupon_product_relation | mysql table | document/sql/mall.sql:1873 | entità | mall-admin/src/main/java/com/macro/mall/service/impl/SmsCouponServiceImpl.java::SmsCouponServiceImpl.create, mall-admin/src/main/java/com/macro/mall/service/impl/SmsCouponServiceImpl.java::SmsCouponServiceImpl.update | mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberCouponServiceImpl.java::UmsMemberCouponServiceImpl.listByProduct, mall-portal/src/main/java/com/macro/mall/portal/dao/SmsCouponHistoryDao.java::SmsCouponHistoryDao.getDetailList |
| mysql/sms_coupon_product_category_relation | mysql table | document/sql/mall.sql:1855 | entità | mall-admin/src/main/java/com/macro/mall/service/impl/SmsCouponServiceImpl.java::SmsCouponServiceImpl.create, mall-admin/src/main/java/com/macro/mall/service/impl/SmsCouponServiceImpl.java::SmsCouponServiceImpl.update | mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberCouponServiceImpl.java::UmsMemberCouponServiceImpl.listByProduct, mall-portal/src/main/java/com/macro/mall/portal/dao/SmsCouponHistoryDao.java::SmsCouponHistoryDao.getDetailList |
| mysql/sms_flash_promotion | mysql table | document/sql/mall.sql:1894 | entità | mall-admin/src/main/java/com/macro/mall/service/impl/SmsFlashPromotionServiceImpl.java::SmsFlashPromotionServiceImpl.create, mall-admin/src/main/java/com/macro/mall/service/impl/SmsFlashPromotionServiceImpl.java::SmsFlashPromotionServiceImpl.update, mall-admin/src/main/java/com/macro/mall/service/impl/SmsFlashPromotionServiceImpl.java::SmsFlashPromotionServiceImpl.updateStatus, mall-admin/src/main/java/com/macro/mall/service/impl/SmsFlashPromotionServiceImpl.java::SmsFlashPromotionServiceImpl.delete | mall-admin/src/main/java/com/macro/mall/service/impl/SmsFlashPromotionServiceImpl.java::SmsFlashPromotionServiceImpl.getItem, mall-admin/src/main/java/com/macro/mall/service/impl/SmsFlashPromotionServiceImpl.java::SmsFlashPromotionServiceImpl.list, mall-portal/src/main/java/com/macro/mall/portal/service/impl/HomeServiceImpl.java::HomeServiceImpl.getFlashPromotion |
| mysql/sms_flash_promotion_session | mysql table | document/sql/mall.sql:1999 | entità | mall-admin/src/main/java/com/macro/mall/service/impl/SmsFlashPromotionSessionServiceImpl.java::SmsFlashPromotionSessionServiceImpl.create, mall-admin/src/main/java/com/macro/mall/service/impl/SmsFlashPromotionSessionServiceImpl.java::SmsFlashPromotionSessionServiceImpl.update, mall-admin/src/main/java/com/macro/mall/service/impl/SmsFlashPromotionSessionServiceImpl.java::SmsFlashPromotionSessionServiceImpl.updateStatus, mall-admin/src/main/java/com/macro/mall/service/impl/SmsFlashPromotionSessionServiceImpl.java::SmsFlashPromotionSessionServiceImpl.delete | mall-admin/src/main/java/com/macro/mall/service/impl/SmsFlashPromotionSessionServiceImpl.java::SmsFlashPromotionSessionServiceImpl.getItem, mall-admin/src/main/java/com/macro/mall/service/impl/SmsFlashPromotionSessionServiceImpl.java::SmsFlashPromotionSessionServiceImpl.list, mall-portal/src/main/java/com/macro/mall/portal/service/impl/HomeServiceImpl.java::HomeServiceImpl.getNextFlashPromotionSession, mall-portal/src/main/java/com/macro/mall/portal/service/impl/HomeServiceImpl.java::HomeServiceImpl.getFlashPromotionSession, mall-admin/src/main/java/com/macro/mall/service/impl/SmsFlashPromotionSessionServiceImpl.java::SmsFlashPromotionSessionServiceImpl.selectList |
| mysql/sms_flash_promotion_product_relation | mysql table | document/sql/mall.sql:1932 | entità | mall-admin/src/main/java/com/macro/mall/service/impl/SmsFlashPromotionProductRelationServiceImpl.java::SmsFlashPromotionProductRelationServiceImpl.create, mall-admin/src/main/java/com/macro/mall/service/impl/SmsFlashPromotionProductRelationServiceImpl.java::SmsFlashPromotionProductRelationServiceImpl.update, mall-admin/src/main/java/com/macro/mall/service/impl/SmsFlashPromotionProductRelationServiceImpl.java::SmsFlashPromotionProductRelationServiceImpl.delete | mall-admin/src/main/java/com/macro/mall/service/impl/SmsFlashPromotionProductRelationServiceImpl.java::SmsFlashPromotionProductRelationServiceImpl.getItem, mall-admin/src/main/java/com/macro/mall/service/impl/SmsFlashPromotionProductRelationServiceImpl.java::SmsFlashPromotionProductRelationServiceImpl.getCount, mall-portal/src/main/java/com/macro/mall/portal/dao/HomeDao.java::HomeDao.getFlashProductList, mall-admin/src/main/java/com/macro/mall/dao/SmsFlashPromotionProductRelationDao.java::SmsFlashPromotionProductRelationDao.getList |
| mysql/sms_home_advertise | mysql table | document/sql/mall.sql:2024 | entità | mall-admin/src/main/java/com/macro/mall/service/impl/SmsHomeAdvertiseServiceImpl.java::SmsHomeAdvertiseServiceImpl.create, mall-admin/src/main/java/com/macro/mall/service/impl/SmsHomeAdvertiseServiceImpl.java::SmsHomeAdvertiseServiceImpl.update, mall-admin/src/main/java/com/macro/mall/service/impl/SmsHomeAdvertiseServiceImpl.java::SmsHomeAdvertiseServiceImpl.updateStatus, mall-admin/src/main/java/com/macro/mall/service/impl/SmsHomeAdvertiseServiceImpl.java::SmsHomeAdvertiseServiceImpl.delete | mall-admin/src/main/java/com/macro/mall/service/impl/SmsHomeAdvertiseServiceImpl.java::SmsHomeAdvertiseServiceImpl.getItem, mall-admin/src/main/java/com/macro/mall/service/impl/SmsHomeAdvertiseServiceImpl.java::SmsHomeAdvertiseServiceImpl.list, mall-portal/src/main/java/com/macro/mall/portal/service/impl/HomeServiceImpl.java::HomeServiceImpl.getHomeAdvertiseList |
| mysql/sms_home_brand | mysql table | document/sql/mall.sql:2059 | entità | mall-admin/src/main/java/com/macro/mall/service/impl/SmsHomeBrandServiceImpl.java::SmsHomeBrandServiceImpl.create, mall-admin/src/main/java/com/macro/mall/service/impl/SmsHomeBrandServiceImpl.java::SmsHomeBrandServiceImpl.updateSort, mall-admin/src/main/java/com/macro/mall/service/impl/SmsHomeBrandServiceImpl.java::SmsHomeBrandServiceImpl.updateRecommendStatus, mall-admin/src/main/java/com/macro/mall/service/impl/SmsHomeBrandServiceImpl.java::SmsHomeBrandServiceImpl.delete | mall-admin/src/main/java/com/macro/mall/service/impl/SmsHomeBrandServiceImpl.java::SmsHomeBrandServiceImpl.list, mall-portal/src/main/java/com/macro/mall/portal/dao/HomeDao.java::HomeDao.getRecommendBrandList |
| mysql/sms_home_new_product | mysql table | document/sql/mall.sql:2085 | entità | mall-admin/src/main/java/com/macro/mall/service/impl/SmsHomeNewProductServiceImpl.java::SmsHomeNewProductServiceImpl.create, mall-admin/src/main/java/com/macro/mall/service/impl/SmsHomeNewProductServiceImpl.java::SmsHomeNewProductServiceImpl.updateSort, mall-admin/src/main/java/com/macro/mall/service/impl/SmsHomeNewProductServiceImpl.java::SmsHomeNewProductServiceImpl.updateRecommendStatus, mall-admin/src/main/java/com/macro/mall/service/impl/SmsHomeNewProductServiceImpl.java::SmsHomeNewProductServiceImpl.delete | mall-admin/src/main/java/com/macro/mall/service/impl/SmsHomeNewProductServiceImpl.java::SmsHomeNewProductServiceImpl.list, mall-portal/src/main/java/com/macro/mall/portal/dao/HomeDao.java::HomeDao.getNewProductList |
| mysql/sms_home_recommend_product | mysql table | document/sql/mall.sql:2111 | entità | mall-admin/src/main/java/com/macro/mall/service/impl/SmsHomeRecommendProductServiceImpl.java::SmsHomeRecommendProductServiceImpl.create, mall-admin/src/main/java/com/macro/mall/service/impl/SmsHomeRecommendProductServiceImpl.java::SmsHomeRecommendProductServiceImpl.updateSort, mall-admin/src/main/java/com/macro/mall/service/impl/SmsHomeRecommendProductServiceImpl.java::SmsHomeRecommendProductServiceImpl.updateRecommendStatus, mall-admin/src/main/java/com/macro/mall/service/impl/SmsHomeRecommendProductServiceImpl.java::SmsHomeRecommendProductServiceImpl.delete | mall-admin/src/main/java/com/macro/mall/service/impl/SmsHomeRecommendProductServiceImpl.java::SmsHomeRecommendProductServiceImpl.list, mall-portal/src/main/java/com/macro/mall/portal/dao/HomeDao.java::HomeDao.getHotProductList |
| mysql/sms_home_recommend_subject | mysql table | document/sql/mall.sql:2133 | entità | mall-admin/src/main/java/com/macro/mall/service/impl/SmsHomeRecommendSubjectServiceImpl.java::SmsHomeRecommendSubjectServiceImpl.create, mall-admin/src/main/java/com/macro/mall/service/impl/SmsHomeRecommendSubjectServiceImpl.java::SmsHomeRecommendSubjectServiceImpl.updateSort, mall-admin/src/main/java/com/macro/mall/service/impl/SmsHomeRecommendSubjectServiceImpl.java::SmsHomeRecommendSubjectServiceImpl.updateRecommendStatus, mall-admin/src/main/java/com/macro/mall/service/impl/SmsHomeRecommendSubjectServiceImpl.java::SmsHomeRecommendSubjectServiceImpl.delete | mall-admin/src/main/java/com/macro/mall/service/impl/SmsHomeRecommendSubjectServiceImpl.java::SmsHomeRecommendSubjectServiceImpl.list, mall-portal/src/main/java/com/macro/mall/portal/dao/HomeDao.java::HomeDao.getRecommendSubjectList |
| mysql/ums_member | mysql table | document/sql/mall.sql:2712 | entità | mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberServiceImpl.java::UmsMemberServiceImpl.register, mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberServiceImpl.java::UmsMemberServiceImpl.updatePassword, mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberServiceImpl.java::UmsMemberServiceImpl.updateIntegration | mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberServiceImpl.java::UmsMemberServiceImpl.getByUsername, mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberServiceImpl.java::UmsMemberServiceImpl.getById, mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberCacheServiceImpl.java::UmsMemberCacheServiceImpl.delMember |
| mysql/ums_member_level | mysql table | document/sql/mall.sql:2755 | entità |  | mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberServiceImpl.java::UmsMemberServiceImpl.register, mall-admin/src/main/java/com/macro/mall/service/impl/UmsMemberLevelServiceImpl.java::UmsMemberLevelServiceImpl.list |
| mysql/ums_member_receive_address | mysql table | document/sql/mall.sql:2833 | entità | mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberReceiveAddressServiceImpl.java::UmsMemberReceiveAddressServiceImpl.add, mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberReceiveAddressServiceImpl.java::UmsMemberReceiveAddressServiceImpl.update, mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberReceiveAddressServiceImpl.java::UmsMemberReceiveAddressServiceImpl.delete | mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberReceiveAddressServiceImpl.java::UmsMemberReceiveAddressServiceImpl.list, mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberReceiveAddressServiceImpl.java::UmsMemberReceiveAddressServiceImpl.getItem |
| mysql/ums_integration_consume_setting | mysql table | document/sql/mall.sql:2694 | entità |  | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java::OmsPortalOrderServiceImpl.generateConfirmOrder, mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java::OmsPortalOrderServiceImpl.getUseIntegrationAmount |
| mysql/ums_admin | mysql table | document/sql/mall.sql:2156 | entità | mall-admin/src/main/java/com/macro/mall/service/impl/UmsAdminServiceImpl.java::UmsAdminServiceImpl.register, mall-admin/src/main/java/com/macro/mall/service/impl/UmsAdminServiceImpl.java::UmsAdminServiceImpl.update, mall-admin/src/main/java/com/macro/mall/service/impl/UmsAdminServiceImpl.java::UmsAdminServiceImpl.updatePassword, mall-admin/src/main/java/com/macro/mall/service/impl/UmsAdminServiceImpl.java::UmsAdminServiceImpl.delete | mall-admin/src/main/java/com/macro/mall/service/impl/UmsAdminServiceImpl.java::UmsAdminServiceImpl.getAdminByUsername, mall-admin/src/main/java/com/macro/mall/service/impl/UmsAdminServiceImpl.java::UmsAdminServiceImpl.list, mall-demo/src/main/java/com/macro/mall/demo/config/SecurityConfig.java::SecurityConfig.userDetailsService |
| mysql/ums_admin_login_log | mysql table | document/sql/mall.sql:2186 | entità | mall-admin/src/main/java/com/macro/mall/service/impl/UmsAdminServiceImpl.java::UmsAdminServiceImpl.insertLoginLog |  |
| mysql/ums_admin_role_relation | mysql table | document/sql/mall.sql:2632 | entità | mall-admin/src/main/java/com/macro/mall/service/impl/UmsAdminServiceImpl.java::UmsAdminServiceImpl.updateRole | mall-admin/src/main/java/com/macro/mall/dao/UmsAdminRoleRelationDao.java::UmsAdminRoleRelationDao.getRoleList, mall-admin/src/main/java/com/macro/mall/dao/UmsAdminRoleRelationDao.java::UmsAdminRoleRelationDao.getResourceList, mall-admin/src/main/java/com/macro/mall/service/impl/UmsAdminCacheServiceImpl.java::UmsAdminCacheServiceImpl.delResourceListByRole |
| mysql/ums_role | mysql table | document/sql/mall.sql:3096 | entità | mall-admin/src/main/java/com/macro/mall/service/impl/UmsRoleServiceImpl.java::UmsRoleServiceImpl.create, mall-admin/src/main/java/com/macro/mall/service/impl/UmsRoleServiceImpl.java::UmsRoleServiceImpl.update, mall-admin/src/main/java/com/macro/mall/service/impl/UmsRoleServiceImpl.java::UmsRoleServiceImpl.delete | mall-admin/src/main/java/com/macro/mall/service/impl/UmsRoleServiceImpl.java::UmsRoleServiceImpl.list, mall-admin/src/main/java/com/macro/mall/dao/UmsAdminRoleRelationDao.java::UmsAdminRoleRelationDao.getRoleList |
| mysql/ums_role_menu_relation | mysql table | document/sql/mall.sql:3118 | entità | mall-admin/src/main/java/com/macro/mall/service/impl/UmsRoleServiceImpl.java::UmsRoleServiceImpl.allocMenu | mall-admin/src/main/java/com/macro/mall/dao/UmsRoleDao.java::UmsRoleDao.getMenuList |
| mysql/ums_role_resource_relation | mysql table | document/sql/mall.sql:3200 | entità | mall-admin/src/main/java/com/macro/mall/service/impl/UmsRoleServiceImpl.java::UmsRoleServiceImpl.allocResource | mall-admin/src/main/java/com/macro/mall/dao/UmsAdminRoleRelationDao.java::UmsAdminRoleRelationDao.getResourceList, mall-admin/src/main/java/com/macro/mall/dao/UmsRoleDao.java::UmsRoleDao.getResourceListByRoleId |
| mysql/ums_menu | mysql table | document/sql/mall.sql:2940 | entità | mall-admin/src/main/java/com/macro/mall/service/impl/UmsMenuServiceImpl.java::UmsMenuServiceImpl.create, mall-admin/src/main/java/com/macro/mall/service/impl/UmsMenuServiceImpl.java::UmsMenuServiceImpl.update, mall-admin/src/main/java/com/macro/mall/service/impl/UmsMenuServiceImpl.java::UmsMenuServiceImpl.delete, mall-admin/src/main/java/com/macro/mall/service/impl/UmsMenuServiceImpl.java::UmsMenuServiceImpl.updateHidden | mall-admin/src/main/java/com/macro/mall/service/impl/UmsMenuServiceImpl.java::UmsMenuServiceImpl.getItem, mall-admin/src/main/java/com/macro/mall/service/impl/UmsMenuServiceImpl.java::UmsMenuServiceImpl.list, mall-admin/src/main/java/com/macro/mall/dao/UmsRoleDao.java::UmsRoleDao.getMenuListByRoleId, mall-admin/src/main/java/com/macro/mall/service/impl/UmsMenuServiceImpl.java::UmsMenuServiceImpl.treeList, mall-admin/src/main/java/com/macro/mall/dao/UmsRoleDao.java::UmsRoleDao.getMenuList |
| mysql/ums_resource | mysql table | document/sql/mall.sql:3025 | entità | mall-admin/src/main/java/com/macro/mall/service/impl/UmsResourceServiceImpl.java::UmsResourceServiceImpl.create, mall-admin/src/main/java/com/macro/mall/service/impl/UmsResourceServiceImpl.java::UmsResourceServiceImpl.update, mall-admin/src/main/java/com/macro/mall/service/impl/UmsResourceServiceImpl.java::UmsResourceServiceImpl.delete | mall-admin/src/main/java/com/macro/mall/service/impl/UmsResourceServiceImpl.java::UmsResourceServiceImpl.getItem, mall-admin/src/main/java/com/macro/mall/service/impl/UmsResourceServiceImpl.java::UmsResourceServiceImpl.list, mall-admin/src/main/java/com/macro/mall/dao/UmsRoleDao.java::UmsRoleDao.getResourceListByRoleId, mall-admin/src/main/java/com/macro/mall/service/impl/UmsResourceServiceImpl.java::UmsResourceServiceImpl.listAll, mall-admin/src/main/java/com/macro/mall/dao/UmsAdminRoleRelationDao.java::UmsAdminRoleRelationDao.getResourceList |
| mysql/ums_resource_category | mysql table | document/sql/mall.sql:3074 | entità | mall-admin/src/main/java/com/macro/mall/service/impl/UmsResourceCategoryServiceImpl.java::UmsResourceCategoryServiceImpl.create, mall-admin/src/main/java/com/macro/mall/service/impl/UmsResourceCategoryServiceImpl.java::UmsResourceCategoryServiceImpl.update, mall-admin/src/main/java/com/macro/mall/service/impl/UmsResourceCategoryServiceImpl.java::UmsResourceCategoryServiceImpl.delete | mall-admin/src/main/java/com/macro/mall/service/impl/UmsResourceCategoryServiceImpl.java::UmsResourceCategoryServiceImpl.listAll |
| mysql/cms_subject | mysql table | document/sql/mall.sql:126 | entità |  | mall-admin/src/main/java/com/macro/mall/service/impl/CmsSubjectServiceImpl.java::CmsSubjectServiceImpl.listAll, mall-admin/src/main/java/com/macro/mall/service/impl/CmsSubjectServiceImpl.java::CmsSubjectServiceImpl.list, mall-portal/src/main/java/com/macro/mall/portal/service/impl/HomeServiceImpl.java::HomeServiceImpl.getSubjectList, mall-portal/src/main/java/com/macro/mall/portal/dao/HomeDao.java::HomeDao.getRecommendSubjectList |
| mysql/cms_subject_product_relation | mysql table | document/sql/mall.sql:199 | entità | mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductServiceImpl.java::PmsProductServiceImpl.create, mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductServiceImpl.java::PmsProductServiceImpl.update | mall-admin/src/main/java/com/macro/mall/dao/PmsProductDao.java::PmsProductDao.getUpdateInfo |
| mysql/cms_prefrence_area | mysql table | document/sql/mall.sql:81 | entità |  | mall-admin/src/main/java/com/macro/mall/service/impl/CmsPrefrenceAreaServiceImpl.java::CmsPrefrenceAreaServiceImpl.listAll |
| mysql/cms_prefrence_area_product_relation | mysql table | document/sql/mall.sql:103 | entità | mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductServiceImpl.java::PmsProductServiceImpl.create, mall-admin/src/main/java/com/macro/mall/service/impl/PmsProductServiceImpl.java::PmsProductServiceImpl.update | mall-admin/src/main/java/com/macro/mall/dao/PmsProductDao.java::PmsProductDao.getUpdateInfo |
| mongodb/memberBrandAttention | mongodb collection, named by Spring Data from the class | mall-portal/src/main/java/com/macro/mall/portal/domain/MemberBrandAttention.java:17 | entità | mall-portal/src/main/java/com/macro/mall/portal/service/impl/MemberAttentionServiceImpl.java::MemberAttentionServiceImpl.add, mall-portal/src/main/java/com/macro/mall/portal/service/impl/MemberAttentionServiceImpl.java::MemberAttentionServiceImpl.delete, mall-portal/src/main/java/com/macro/mall/portal/service/impl/MemberAttentionServiceImpl.java::MemberAttentionServiceImpl.clear | mall-portal/src/main/java/com/macro/mall/portal/service/impl/MemberAttentionServiceImpl.java::MemberAttentionServiceImpl.list, mall-portal/src/main/java/com/macro/mall/portal/service/impl/MemberAttentionServiceImpl.java::MemberAttentionServiceImpl.detail |
| mongodb/memberProductCollection | mongodb collection, named by Spring Data from the class | mall-portal/src/main/java/com/macro/mall/portal/domain/MemberProductCollection.java:17 | entità | mall-portal/src/main/java/com/macro/mall/portal/service/impl/MemberCollectionServiceImpl.java::MemberCollectionServiceImpl.add, mall-portal/src/main/java/com/macro/mall/portal/service/impl/MemberCollectionServiceImpl.java::MemberCollectionServiceImpl.delete, mall-portal/src/main/java/com/macro/mall/portal/service/impl/MemberCollectionServiceImpl.java::MemberCollectionServiceImpl.clear | mall-portal/src/main/java/com/macro/mall/portal/service/impl/MemberCollectionServiceImpl.java::MemberCollectionServiceImpl.list, mall-portal/src/main/java/com/macro/mall/portal/service/impl/MemberCollectionServiceImpl.java::MemberCollectionServiceImpl.detail |
| mongodb/memberReadHistory | mongodb collection, named by Spring Data from the class | mall-portal/src/main/java/com/macro/mall/portal/domain/MemberReadHistory.java:17 | entità | mall-portal/src/main/java/com/macro/mall/portal/service/impl/MemberReadHistoryServiceImpl.java::MemberReadHistoryServiceImpl.create, mall-portal/src/main/java/com/macro/mall/portal/service/impl/MemberReadHistoryServiceImpl.java::MemberReadHistoryServiceImpl.delete, mall-portal/src/main/java/com/macro/mall/portal/service/impl/MemberReadHistoryServiceImpl.java::MemberReadHistoryServiceImpl.clear | mall-portal/src/main/java/com/macro/mall/portal/service/impl/MemberReadHistoryServiceImpl.java::MemberReadHistoryServiceImpl.list |
| elasticsearch/pms | elasticsearch index | mall-search/src/main/java/com/macro/mall/search/domain/EsProduct.java:21 | entità | mall-search/src/main/java/com/macro/mall/search/service/impl/EsProductServiceImpl.java::EsProductServiceImpl.importAll, mall-search/src/main/java/com/macro/mall/search/service/impl/EsProductServiceImpl.java::EsProductServiceImpl.create, mall-search/src/main/java/com/macro/mall/search/service/impl/EsProductServiceImpl.java::EsProductServiceImpl.delete | mall-search/src/main/java/com/macro/mall/search/service/impl/EsProductServiceImpl.java::EsProductServiceImpl.search, mall-search/src/main/java/com/macro/mall/search/service/impl/EsProductServiceImpl.java::EsProductServiceImpl.recommend, mall-search/src/main/java/com/macro/mall/search/service/impl/EsProductServiceImpl.java::EsProductServiceImpl.searchRelatedInfo |
| redis/mall:ums:admin | redis key per user name, 24 hours | mall-admin/src/main/resources/application.yml:28 | entità | mall-admin/src/main/java/com/macro/mall/service/impl/UmsAdminCacheServiceImpl.java::UmsAdminCacheServiceImpl.setAdmin, mall-admin/src/main/java/com/macro/mall/service/impl/UmsAdminCacheServiceImpl.java::UmsAdminCacheServiceImpl.delAdmin | mall-admin/src/main/java/com/macro/mall/service/impl/UmsAdminCacheServiceImpl.java::UmsAdminCacheServiceImpl.getAdmin |
| redis/mall:ums:resourceList | redis key per administrator id, 24 hours | mall-admin/src/main/resources/application.yml:29 | entità | mall-admin/src/main/java/com/macro/mall/service/impl/UmsAdminCacheServiceImpl.java::UmsAdminCacheServiceImpl.setResourceList, mall-admin/src/main/java/com/macro/mall/service/impl/UmsAdminCacheServiceImpl.java::UmsAdminCacheServiceImpl.delResourceList, mall-admin/src/main/java/com/macro/mall/service/impl/UmsAdminCacheServiceImpl.java::UmsAdminCacheServiceImpl.delResourceListByRole, mall-admin/src/main/java/com/macro/mall/service/impl/UmsAdminCacheServiceImpl.java::UmsAdminCacheServiceImpl.delResourceListByRoleIds, mall-admin/src/main/java/com/macro/mall/service/impl/UmsAdminCacheServiceImpl.java::UmsAdminCacheServiceImpl.delResourceListByResource | mall-admin/src/main/java/com/macro/mall/service/impl/UmsAdminCacheServiceImpl.java::UmsAdminCacheServiceImpl.getResourceList |
| redis/mall:ums:member | redis key per user name, 24 hours | mall-portal/src/main/resources/application.yml:62 | entità | mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberCacheServiceImpl.java::UmsMemberCacheServiceImpl.setMember, mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberCacheServiceImpl.java::UmsMemberCacheServiceImpl.delMember | mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberCacheServiceImpl.java::UmsMemberCacheServiceImpl.getMember |
| redis/mall:ums:authCode | redis key per telephone, 90 seconds | mall-portal/src/main/resources/application.yml:60 | entità | mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberCacheServiceImpl.java::UmsMemberCacheServiceImpl.setAuthCode | mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberCacheServiceImpl.java::UmsMemberCacheServiceImpl.getAuthCode |
| redis/mall:oms:orderId | redis counter per day | mall-portal/src/main/resources/application.yml:61 | entità | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java::OmsPortalOrderServiceImpl.generateOrderSn | mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java::OmsPortalOrderServiceImpl.generateOrderSn |
| rabbitmq/mall.order.cancel.ttl | rabbitmq queue with a dead-letter exchange, per-message expiration | mall-portal/src/main/java/com/macro/mall/portal/domain/QueueEnum.java:18, mall-portal/src/main/java/com/macro/mall/portal/config/RabbitMqConfig.java:52 | coda | mall-portal/src/main/java/com/macro/mall/portal/component/CancelOrderSender.java::CancelOrderSender.sendMessage |  |
| rabbitmq/mall.order.cancel | rabbitmq queue, filled by the broker's dead-letter exchange | mall-portal/src/main/java/com/macro/mall/portal/domain/QueueEnum.java:14 | coda |  | mall-portal/src/main/java/com/macro/mall/portal/component/CancelOrderReceiver.java::CancelOrderReceiver.handle |
| minio/mall | object storage bucket | mall-admin/src/main/resources/application-dev.yml:25 | filesystem | mall-admin/src/main/java/com/macro/mall/controller/MinioController.java::MinioController.upload, mall-admin/src/main/java/com/macro/mall/controller/MinioController.java::MinioController.delete |  |
| log files | rolling log files, debug and error folders | mall-common/src/main/resources/logback-spring.xml:33, mall-common/src/main/resources/logback-spring.xml:57 | filesystem | mall-common/src/main/resources/logback-spring.xml |  |

## 13. Configuration

| declared_in | key | reads |
| --- | --- | --- |
| mall-admin/src/main/resources/application.yml:5, mall-portal/src/main/resources/application.yml:5, mall-search/src/main/resources/application.yml:5, document/sh/run.sh:23, pom.xml:254 | spring.profiles.active |  |
| mall-portal/src/main/resources/application-dev.yml:2, mall-portal/src/main/resources/application-prod.yml:2, mall-search/src/main/resources/application.yml:11, mall-demo/src/main/resources/application.yml:2 | server.port |  |
| mall-admin/src/main/resources/application-dev.yml:3, mall-admin/src/main/resources/application-prod.yml:3, mall-portal/src/main/resources/application-dev.yml:6, mall-portal/src/main/resources/application-prod.yml:6, mall-search/src/main/resources/application-dev.yml:3, mall-search/src/main/resources/application-prod.yml:3, mall-demo/src/main/resources/application.yml:8 | spring.datasource.url |  |
| mall-admin/src/main/resources/application-dev.yml:17, mall-admin/src/main/resources/application-prod.yml:17, mall-portal/src/main/resources/application-dev.yml:24, mall-portal/src/main/resources/application-prod.yml:24 | spring.data.redis.host |  |
| mall-portal/src/main/resources/application-dev.yml:20, mall-portal/src/main/resources/application-prod.yml:20 | spring.data.mongodb.host |  |
| mall-portal/src/main/resources/application-dev.yml:30, mall-portal/src/main/resources/application-prod.yml:30 | spring.rabbitmq.host |  |
| mall-search/src/main/resources/application-dev.yml:20, mall-search/src/main/resources/application-prod.yml:20 | spring.elasticsearch.uris |  |
| mall-admin/src/main/resources/application.yml:15, mall-portal/src/main/resources/application.yml:11, mall-search/src/main/resources/application.yml:14, mall-demo/src/main/resources/application.yml:22 | mybatis.mapper-locations |  |
| mall-admin/src/main/resources/application.yml:20, mall-portal/src/main/resources/application.yml:16 | jwt.tokenHeader | mall-security/src/main/java/com/macro/mall/security/component/JwtAuthenticationTokenFilter.java:31, mall-admin/src/main/java/com/macro/mall/controller/UmsAdminController.java:37, mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberController.java:29 |
| mall-admin/src/main/resources/application.yml:21, mall-portal/src/main/resources/application.yml:17 | jwt.secret | mall-security/src/main/java/com/macro/mall/security/util/JwtTokenUtil.java:32 |
| mall-admin/src/main/resources/application.yml:22, mall-portal/src/main/resources/application.yml:18 | jwt.expiration | mall-security/src/main/java/com/macro/mall/security/util/JwtTokenUtil.java:34 |
| mall-admin/src/main/resources/application.yml:23, mall-portal/src/main/resources/application.yml:19 | jwt.tokenHead | mall-security/src/main/java/com/macro/mall/security/util/JwtTokenUtil.java:36, mall-security/src/main/java/com/macro/mall/security/component/JwtAuthenticationTokenFilter.java:33, mall-admin/src/main/java/com/macro/mall/controller/UmsAdminController.java:39, mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberController.java:31 |
| mall-admin/src/main/resources/application.yml:35, mall-portal/src/main/resources/application.yml:23 | secure.ignored.urls | mall-security/src/main/java/com/macro/mall/security/config/IgnoreUrlsConfig.java:16 |
| mall-admin/src/main/resources/application.yml:26, mall-portal/src/main/resources/application.yml:58 | redis.database | mall-admin/src/main/java/com/macro/mall/service/impl/UmsAdminCacheServiceImpl.java:34, mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberCacheServiceImpl.java:22, mall-portal/src/main/java/com/macro/mall/portal/service/impl/OmsPortalOrderServiceImpl.java:58 |
| mall-admin/src/main/resources/application.yml:31, mall-portal/src/main/resources/application.yml:65 | redis.expire.common | mall-admin/src/main/java/com/macro/mall/service/impl/UmsAdminCacheServiceImpl.java:36, mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberCacheServiceImpl.java:24 |
| mall-portal/src/main/resources/application.yml:64 | redis.expire.authCode | mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberCacheServiceImpl.java:26, mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberServiceImpl.java:54 |
| mall-portal/src/main/resources/application.yml:69, mall-portal/src/main/resources/application-prod.yml:38 | mongo.insert.sqlEnable | mall-portal/src/main/java/com/macro/mall/portal/service/impl/MemberAttentionServiceImpl.java:25, mall-portal/src/main/java/com/macro/mall/portal/service/impl/MemberCollectionServiceImpl.java:23, mall-portal/src/main/java/com/macro/mall/portal/service/impl/MemberReadHistoryServiceImpl.java:28 |
| mall-portal/src/main/resources/application.yml:75 | rabbitmq.queue.name.cancelOrder |  |
| mall-admin/src/main/resources/application-dev.yml:24, mall-admin/src/main/resources/application-prod.yml:24 | minio.endpoint | mall-admin/src/main/java/com/macro/mall/controller/MinioController.java:32 |
| mall-admin/src/main/resources/application-dev.yml:25, mall-admin/src/main/resources/application-prod.yml:25 | minio.bucketName | mall-admin/src/main/java/com/macro/mall/controller/MinioController.java:34 |
| mall-admin/src/main/resources/application.yml:72 | aliyun.oss.endpoint | mall-admin/src/main/java/com/macro/mall/config/OssConfig.java:14, mall-admin/src/main/java/com/macro/mall/service/impl/OssServiceImpl.java:38 |
| mall-admin/src/main/resources/application.yml:79 | aliyun.oss.callback | mall-admin/src/main/java/com/macro/mall/service/impl/OssServiceImpl.java:34 |
| mall-portal/src/main/resources/application-dev.yml:45, mall-portal/src/main/resources/application-prod.yml:50 | alipay.* | mall-portal/src/main/java/com/macro/mall/portal/config/AlipayConfig.java::AlipayConfig |
| mall-demo/src/main/resources/application.yml:33 | host.mall.admin | mall-demo/src/main/java/com/macro/mall/demo/controller/RestTemplateDemoController.java:34 |
| mall-admin/src/main/resources/application-dev.yml:35, mall-admin/src/main/resources/application-prod.yml:37, mall-portal/src/main/resources/application-dev.yml:42, mall-portal/src/main/resources/application-prod.yml:48, mall-search/src/main/resources/application-dev.yml:28, mall-search/src/main/resources/application-prod.yml:30 | logstash.host | mall-common/src/main/resources/logback-spring.xml:15 |
| mall-admin/src/main/resources/application-dev.yml:36, mall-portal/src/main/resources/application-dev.yml:43, mall-search/src/main/resources/application-dev.yml:29 | logstash.enableInnerLog | mall-common/src/main/resources/logback-spring.xml:17 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | runner | scope | evidence | needs | note | in_daodan | targets | whole_system | ports | from_docs | configured_in | shell | port | port_in | before | surface |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | com.macro.mall:mall-portal |  | mall-portal | mvn, test | convention | dichiarato | mall-portal/pom.xml:9 | <packaging>jar</packaging> | Runs the test phase of the Portal API. | junit-jupiter | integration | mall-portal/src/test/java/com/macro/mall/portal/PortalProductDaoTests.java:22, pom.xml:71 | `{"commands": [{"name": "mvn install", "at": "mall-portal/pom.xml:23"}]}` | The root pom sets skipTests to true (pom.xml:35), so as it stands the command compiles the tests and runs none. | not measured |  |  |  |  |  |  |  |  |  |  |
| tests | com.macro.mall:mall-search |  | mall-search | mvn, test | convention | dichiarato | mall-search/pom.xml:9 | <packaging>jar</packaging> | Runs the test phase of the Search API. | junit-jupiter | integration | mall-search/src/test/java/com/macro/mall/search/MallSearchApplicationTests.java:21, pom.xml:71 | `{"commands": [{"name": "mvn install", "at": "mall-search/pom.xml:23"}]}` | The root pom sets skipTests to true (pom.xml:35), so as it stands the command compiles the tests and runs none. | not measured |  |  |  |  |  |  |  |  |  |  |
| tests | com.macro.mall:mall-demo |  | mall-demo | mvn, test | convention | dichiarato | mall-demo/pom.xml:9 | <packaging>jar</packaging> | Runs the test phase of the demo application. | junit-jupiter | integration | mall-demo/src/test/java/com/macro/mall/demo/MallDemoApplicationTests.java:13, pom.xml:71 | `{"commands": [{"name": "mvn install", "at": "mall-demo/pom.xml:22"}]}` | The root pom sets skipTests to true (pom.xml:35), so as it stands the command compiles the tests and runs none. | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | com.macro.mall:mall |  | . | mvn, install | convention | dichiarato | pom.xml:10 | <packaging>pom</packaging> | Builds the seven modules and puts the shared ones in the local Maven repository, where the others find them. |  |  |  | `{"tools": [{"name": "JDK 17", "at": "pom.xml:32"}, {"name": "a Docker daemon at the address of docker.host", "at": "pom.xml:36"}]}` | The package phase of mall-admin, mall-search and mall-portal also builds their images through the Docker daemon of docker.host, an address of a private network: without it the command stops there. | not measured | com.macro.mall:mall-common, com.macro.mall:mall-mbg, com.macro.mall:mall-security, com.macro.mall:mall-demo, com.macro.mall:mall-admin, com.macro.mall:mall-search, com.macro.mall:mall-portal |  |  |  |  |  |  |  |  |  |
| prepares |  |  | document/docker | docker, compose, -f, docker-compose-env.yml, up | convention | dichiarato | document/docker/docker-compose-env.yml:2 | services: | Starts the nine services the servers use. |  |  |  | `{"files": [{"name": "/mydata/nginx/conf on the host", "at": "document/docker/docker-compose-env.yml:28"}, {"name": "/mydata/logstash/logstash.conf on the host", "at": "document/docker/docker-compose-env.yml:60"}], "tools": [{"name": "docker", "at": "document/docker/docker-compose-env.yml:4"}]}` | MinIO is published on 9090, while the development profile of mall-admin looks for it on 9000 (application-dev.yml:24). The mounted folders hide the default configuration of Nginx and MySQL when they are empty. | not measured |  | yes | `[{"service": "mysql", "port": 3306, "port_in": "document/docker/docker-compose-env.yml:11"}, {"service": "redis", "port": 6379, "port_in": "document/docker/docker-compose-env.yml:23"}, {"service": "nginx", "port": 80, "port_in": "document/docker/docker-compose-env.yml:32"}, {"service": "rabbitmq", "port": 5672, "port_in": "document/docker/docker-compose-env.yml:39"}, {"service": "elasticsearch", "port": 9200, "port_in": "document/docker/docker-compose-env.yml:52"}, {"service": "logstash", "port": 4560, "port_in": "document/docker/docker-compose-env.yml:66"}, {"service": "kibana", "port": 5601, "port_in": "document/docker/docker-compose-env.yml:80"}, {"service": "mongo", "port": 27017, "port_in": "document/docker/docker-compose-env.yml:87"}, {"service": "minio", "port": 9090, "port_in": "document/docker/docker-compose-env.yml:98"}]` |  |  |  |  |  |  |  |
| prepares |  |  | document/docker | mysqld, --character-set-server=utf8mb4, --collation-server=utf8mb4_unicode_ci | project | dichiarato | document/docker/docker-compose-env.yml:6 | command: mysqld | The command of the MySQL container of the infrastructure stack. |  |  |  |  |  | not measured |  | yes |  |  |  |  |  |  |  |  |
| prepares |  |  | document/docker | redis-server, --appendonly, yes | project | dichiarato | document/docker/docker-compose-env.yml:19 | command: redis-server --appendonly yes | The command of the Redis container of the infrastructure stack. |  |  |  |  |  | not measured |  | yes |  |  |  |  |  |  |  |  |
| prepares |  |  | document/docker | server, /data, --console-address, :9001 | project | dichiarato | document/docker/docker-compose-env.yml:91 | command: server /data | The arguments of the MinIO container of the infrastructure stack. |  |  |  |  |  | not measured |  | yes |  |  |  |  |  |  |  |  |
| prepares | com.macro.mall:mall-search |  | . | elasticsearch-plugin, install, https://github.com/medcl/elasticsearch-analysis-ik/releases/download/v6.2.2/elasticsearch-analysis-ik-6.2.2.zip | project | dichiarato | document/reference/deploy-windows.md:38 | elasticsearch-plugin install | Installs the analyzer ik_max_word the index of the products needs. |  |  |  |  | It runs in the bin folder of Elasticsearch, and the version of the notes (6.2.2) is not the one of the compose file (7.17.3). | not measured |  |  |  | yes | mall-search/src/main/java/com/macro/mall/search/domain/EsProduct.java:36 |  |  |  |  |  |
| prepares | com.macro.mall:mall-portal |  | . | rabbitmq-plugins, enable, rabbitmq_management | project | dichiarato | document/reference/deploy-windows.md:69 | rabbitmq-plugins enable rabbitmq_management | Turns on the RabbitMQ pages where the notes create the account and the virtual host of the Portal API. |  |  |  |  | The image of the compose file already has the plugin. | not measured |  |  |  | yes |  |  |  |  |  |  |
| builds | com.macro.mall:mall |  | . | mvn, package | convention | dichiarato | pom.xml:10 | <packaging>pom</packaging> | Builds the jars of the seven modules and the images of the three servers. |  |  |  | `{"tools": [{"name": "JDK 17", "at": "pom.xml:32"}, {"name": "a Docker daemon at the address of docker.host", "at": "pom.xml:36"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | com.macro.mall:mall-admin |  | mall-admin | mvn, package | convention | dichiarato | mall-admin/pom.xml:61 | docker-maven-plugin | Builds the executable jar of the Admin API and the image mall/mall-admin. |  |  |  | `{"commands": [{"name": "mvn install", "at": "mall-admin/pom.xml:22"}], "tools": [{"name": "a Docker daemon at the address of docker.host", "at": "pom.xml:36"}]}` | The image is built because pom.xml:226 binds the plugin to the package phase. | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | com.macro.mall:mall-search |  | mall-search | mvn, package | convention | dichiarato | mall-search/pom.xml:45 | docker-maven-plugin | Builds the executable jar of the Search API and the image mall/mall-search. |  |  |  | `{"commands": [{"name": "mvn install", "at": "mall-search/pom.xml:23"}], "tools": [{"name": "a Docker daemon at the address of docker.host", "at": "pom.xml:36"}]}` | The image is built because pom.xml:226 binds the plugin to the package phase. | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | com.macro.mall:mall-portal |  | mall-portal | mvn, package | convention | dichiarato | mall-portal/pom.xml:61 | docker-maven-plugin | Builds the executable jar of the Portal API and the image mall/mall-portal. |  |  |  | `{"commands": [{"name": "mvn install", "at": "mall-portal/pom.xml:23"}], "tools": [{"name": "a Docker daemon at the address of docker.host", "at": "pom.xml:36"}]}` | The image is built because pom.xml:226 binds the plugin to the package phase. | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | com.macro.mall:mall-demo |  | mall-demo | mvn, package | convention | dichiarato | mall-demo/pom.xml:42 | spring-boot-maven-plugin | Builds the executable jar of the demo application. |  |  |  | `{"commands": [{"name": "mvn install", "at": "mall-demo/pom.xml:22"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | com.macro.mall:mall-admin |  | document/sh | docker, build, -t, ${group_name}/${app_name}:${app_version}, . | project | dichiarato | document/sh/run.sh:18 | docker build -t | Builds the image of the Admin API from the Dockerfile of the folder. |  |  |  | `{"files": [{"name": "mall-admin-1.0-SNAPSHOT.jar beside the Dockerfile", "at": "document/sh/Dockerfile:4"}], "tools": [{"name": "docker", "at": "document/sh/run.sh:18"}]}` |  | not measured |  |  |  |  |  | yes |  |  |  |  |
| starts | com.macro.mall:mall-admin |  | document/sh | java, -jar, /mall-admin-1.0-SNAPSHOT.jar | project | dichiarato | document/sh/Dockerfile:8 | ENTRYPOINT ["java" | Starts the Admin API in the container built from the Dockerfile. |  |  |  | `{"services": [{"name": "MySQL", "at": "document/sh/run.sh:21"}, {"name": "Redis", "at": "document/sh/run.sh:22"}]}` |  | not measured |  |  |  |  |  |  | 8080 | document/sh/Dockerfile:6 |  |  |
| starts | com.macro.mall:mall-admin |  | mall-admin | java, -jar, -Dspring.profiles.active=prod, /${project.build.finalName}.jar | project | dichiarato | pom.xml:254 | <entryPoint> | Starts the Admin API in the image the Maven plugin builds, with the production profile. |  |  |  | `{"services": [{"name": "MySQL", "at": "mall-admin/src/main/resources/application-prod.yml:3"}, {"name": "Redis", "at": "mall-admin/src/main/resources/application-prod.yml:17"}, {"name": "MinIO", "at": "mall-admin/src/main/resources/application-prod.yml:24"}]}` |  | not measured |  |  |  |  |  |  | 8080 | document/docker/docker-compose-app.yml:7 |  |  |
| starts | com.macro.mall:mall-search |  | mall-search | java, -jar, -Dspring.profiles.active=prod, /${project.build.finalName}.jar | project | dichiarato | pom.xml:254 | <entryPoint> | Starts the Search API in the image the Maven plugin builds, with the production profile. |  |  |  | `{"services": [{"name": "MySQL", "at": "mall-search/src/main/resources/application-prod.yml:3"}, {"name": "Elasticsearch", "at": "mall-search/src/main/resources/application-prod.yml:20"}]}` |  | not measured |  |  |  |  |  |  | 8081 | mall-search/src/main/resources/application.yml:11 |  |  |
| starts | com.macro.mall:mall-portal |  | mall-portal | java, -jar, -Dspring.profiles.active=prod, /${project.build.finalName}.jar | project | dichiarato | pom.xml:254 | <entryPoint> | Starts the Portal API in the image the Maven plugin builds, with the production profile. |  |  |  | `{"services": [{"name": "MySQL", "at": "mall-portal/src/main/resources/application-prod.yml:6"}, {"name": "MongoDB", "at": "mall-portal/src/main/resources/application-prod.yml:20"}, {"name": "Redis", "at": "mall-portal/src/main/resources/application-prod.yml:24"}, {"name": "RabbitMQ", "at": "mall-portal/src/main/resources/application-prod.yml:30"}]}` |  | not measured |  |  |  |  |  |  | 8085 | mall-portal/src/main/resources/application-prod.yml:2 |  |  |
| starts | com.macro.mall:mall-admin |  | document/sh | docker, run, -p, 8080:8080, --name, ${app_name}, --link, mysql:db, --link, redis:redis, -e, TZ="Asia/Shanghai", -v, /etc/localtime:/etc/localtime, -v, /mydata/app/${app_name}/logs:/var/logs, -d, mall/${app_name}:1.0-SNAPSHOT | project | dichiarato | document/sh/mall-admin.sh:9 | docker run -p 8080:8080 | Starts the container of the Admin API from its image. |  |  |  | `{"services": [{"name": "MySQL container named mysql", "at": "document/sh/mall-admin.sh:10"}, {"name": "Redis container named redis", "at": "document/sh/mall-admin.sh:11"}], "env": [{"name": "TZ", "at": "document/sh/mall-admin.sh:12"}], "tools": [{"name": "docker", "at": "document/sh/mall-admin.sh:9"}]}` | The lines before it stop and remove the old container and the images without a name. | not measured |  |  |  |  |  | yes | 8080 | document/sh/mall-admin.sh:9 |  |  |
| starts | com.macro.mall:mall-admin |  | document/sh | docker, run, -p, 8080:8080, --name, ${app_name}, --link, mysql:db, --link, redis:redis, -e, 'spring.profiles.active'=${profile_active}, -e, TZ="Asia/Shanghai", -v, /etc/localtime:/etc/localtime, -v, /mydata/app/${app_name}/logs:/var/logs, -d, ${group_name}/${app_name}:${app_version} | project | dichiarato | document/sh/run.sh:20 | docker run -p 8080:8080 | Starts the container of the Admin API from the image the same script builds, with the production profile. |  |  |  | `{"services": [{"name": "MySQL container named mysql", "at": "document/sh/run.sh:21"}, {"name": "Redis container named redis", "at": "document/sh/run.sh:22"}], "env": [{"name": "spring.profiles.active", "at": "document/sh/run.sh:23"}, {"name": "TZ", "at": "document/sh/run.sh:24"}], "tools": [{"name": "docker", "at": "document/sh/run.sh:20"}]}` |  | not measured |  |  |  |  |  | yes | 8080 | document/sh/run.sh:20 | `[{"root": "document/sh", "argv": ["docker", "build", "-t", "${group_name}/${app_name}:${app_version}", "."], "declared_in": "document/sh/run.sh:18"}]` |  |
| starts | com.macro.mall:mall-search |  | document/sh | docker, run, -p, 8081:8081, --name, ${app_name}, --link, mysql:db, --link, elasticsearch:es, -e, TZ="Asia/Shanghai", -v, /etc/localtime:/etc/localtime, -v, /mydata/app/${app_name}/logs:/var/logs, -d, mall/${app_name}:1.0-SNAPSHOT | project | dichiarato | document/sh/mall-search.sh:9 | docker run -p 8081:8081 | Starts the container of the Search API from its image. |  |  |  | `{"services": [{"name": "MySQL container named mysql", "at": "document/sh/mall-search.sh:10"}, {"name": "Elasticsearch container named elasticsearch", "at": "document/sh/mall-search.sh:11"}], "env": [{"name": "TZ", "at": "document/sh/mall-search.sh:12"}], "tools": [{"name": "docker", "at": "document/sh/mall-search.sh:9"}]}` |  | not measured |  |  |  |  |  | yes | 8081 | document/sh/mall-search.sh:9 |  |  |
| starts | com.macro.mall:mall-portal |  | document/sh | docker, run, -p, 8085:8085, --name, ${app_name}, --link, mysql:db, --link, redis:redis, --link, mongo:mongo, --link, rabbitmq:rabbit, -e, TZ="Asia/Shanghai", -v, /etc/localtime:/etc/localtime, -v, /mydata/app/${app_name}/logs:/var/logs, -d, mall/${app_name}:1.0-SNAPSHOT | project | dichiarato | document/sh/mall-portal.sh:9 | docker run -p 8085:8085 | Starts the container of the Portal API from its image. |  |  |  | `{"services": [{"name": "MySQL container named mysql", "at": "document/sh/mall-portal.sh:10"}, {"name": "Redis container named redis", "at": "document/sh/mall-portal.sh:11"}, {"name": "MongoDB container named mongo", "at": "document/sh/mall-portal.sh:12"}, {"name": "RabbitMQ container named rabbitmq", "at": "document/sh/mall-portal.sh:13"}], "env": [{"name": "TZ", "at": "document/sh/mall-portal.sh:14"}], "tools": [{"name": "docker", "at": "document/sh/mall-portal.sh:9"}]}` |  | not measured |  |  |  |  |  | yes | 8085 | document/sh/mall-portal.sh:9 |  |  |
| starts |  |  | document/docker | docker, compose, -f, docker-compose-app.yml, up | convention | dichiarato | document/docker/docker-compose-app.yml:2 | services: | Starts the three servers from their images, beside the services of the other compose file. |  |  |  | `{"services": [{"name": "MySQL container named mysql", "at": "document/docker/docker-compose-app.yml:14"}, {"name": "Elasticsearch container named elasticsearch", "at": "document/docker/docker-compose-app.yml:26"}, {"name": "Redis container named redis", "at": "document/docker/docker-compose-app.yml:39"}, {"name": "MongoDB container named mongo", "at": "document/docker/docker-compose-app.yml:40"}, {"name": "RabbitMQ container named rabbitmq", "at": "document/docker/docker-compose-app.yml:42"}], "env": [{"name": "TZ", "at": "document/docker/docker-compose-app.yml:12"}], "tools": [{"name": "docker", "at": "document/docker/docker-compose-app.yml:4"}]}` | The containers of the other file are named in external_links, so they must be running and on the same network, which the same folder gives by default. mall-admin has no link to Redis (docker-compose-app.yml:13), although its production profile looks for the host redis: only the shared network resolves it. | not measured |  | yes | `[{"service": "mall-admin", "port": 8080, "port_in": "document/docker/docker-compose-app.yml:7"}, {"service": "mall-search", "port": 8081, "port_in": "document/docker/docker-compose-app.yml:19"}, {"service": "mall-portal", "port": 8085, "port_in": "document/docker/docker-compose-app.yml:32"}]` |  |  |  |  |  | `[{"root": ".", "argv": ["mvn", "package"], "declared_in": "pom.xml:226"}, {"root": "document/docker", "argv": ["docker", "compose", "-f", "docker-compose-env.yml", "up"], "declared_in": "document/docker/docker-compose-env.yml:2"}]` |  |
| starts | com.macro.mall:mall-admin | Admin API documentation | mall-admin | mvn, spring-boot:run | convention | dichiarato | mall-admin/pom.xml:57 | spring-boot-maven-plugin | Starts the Admin API with the development profile; its pages are the Swagger UI at /swagger-ui.html. |  |  |  | `{"services": [{"name": "MySQL", "at": "mall-admin/src/main/resources/application-dev.yml:3"}, {"name": "Redis", "at": "mall-admin/src/main/resources/application-dev.yml:17"}], "commands": [{"name": "mvn install", "at": "mall-admin/pom.xml:22"}], "files": [{"name": "document/sql/mall.sql, imported", "at": "document/sql/mall.sql:1085"}]}` | The notes start it by running the main method of MallAdminApplication in an IDE (deploy-windows.md:92). README.md:185 says MySQL and Redis are enough for this module. | not measured |  |  |  |  |  |  | 8080 | document/reference/deploy-windows.md:93 |  | web |
| starts | com.macro.mall:mall-search | Search API documentation | mall-search | mvn, spring-boot:run | convention | dichiarato | mall-search/pom.xml:41 | spring-boot-maven-plugin | Starts the Search API with the development profile; its pages are the Swagger UI at /swagger-ui.html. |  |  |  | `{"services": [{"name": "MySQL", "at": "mall-search/src/main/resources/application-dev.yml:3"}, {"name": "Elasticsearch", "at": "mall-search/src/main/resources/application-dev.yml:20"}], "commands": [{"name": "mvn install", "at": "mall-search/pom.xml:23"}], "tools": [{"name": "the ik analysis plugin of Elasticsearch", "at": "mall-search/src/main/java/com/macro/mall/search/domain/EsProduct.java:36"}]}` | The notes start it by running the main method of MallSearchApplication in an IDE (deploy-windows.md:97); a search finds products only after the import of POST /esProduct/importAll. | not measured |  |  |  |  |  |  | 8081 | mall-search/src/main/resources/application.yml:11 |  | web |
| starts | com.macro.mall:mall-portal | Portal API documentation | mall-portal | mvn, spring-boot:run | convention | dichiarato | mall-portal/pom.xml:57 | spring-boot-maven-plugin | Starts the Portal API with the development profile; its pages are the Swagger UI at /swagger-ui.html. |  |  |  | `{"services": [{"name": "MySQL", "at": "mall-portal/src/main/resources/application-dev.yml:6"}, {"name": "MongoDB", "at": "mall-portal/src/main/resources/application-dev.yml:20"}, {"name": "Redis", "at": "mall-portal/src/main/resources/application-dev.yml:24"}, {"name": "RabbitMQ with the virtual host /mall and its account", "at": "mall-portal/src/main/resources/application-dev.yml:32"}], "commands": [{"name": "mvn install", "at": "mall-portal/pom.xml:23"}], "files": [{"name": "document/sql/mall.sql, imported", "at": "document/sql/mall.sql:1085"}]}` | The notes start it by running the main method of MallPortalApplication in an IDE (deploy-windows.md:104). | not measured |  |  |  |  |  |  | 8085 | mall-portal/src/main/resources/application-dev.yml:2 |  | web |
| starts | com.macro.mall:mall-demo | Demo API documentation | mall-demo | mvn, spring-boot:run | convention | dichiarato | mall-demo/pom.xml:42 | spring-boot-maven-plugin | Starts the demo application; its pages are the Swagger UI at /swagger-ui.html. |  |  |  | `{"services": [{"name": "MySQL", "at": "mall-demo/src/main/resources/application.yml:8"}], "commands": [{"name": "mvn install", "at": "mall-demo/pom.xml:22"}]}` | The routes under /template also need the Admin API on port 8080 (application.yml:33). | not measured |  |  |  |  |  |  | 8082 | mall-demo/src/main/resources/application.yml:2 |  | web |
| builds | com.macro.mall:mall-common |  | . | mvn, -pl, mall-common, package | convention | dichiarato | pom.xml:13 | <module>mall-common</module> | Compiles and packages the common library; it has no tests and no start. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | com.macro.mall:mall-mbg |  | . | mvn, -pl, mall-mbg, package | convention | dichiarato | pom.xml:14 | <module>mall-mbg</module> | Compiles and packages the generated model and mappers; it has no tests. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | com.macro.mall:mall-security |  | . | mvn, -pl, mall-security, package | convention | dichiarato | pom.xml:15 | <module>mall-security</module> | Compiles and packages the security library; it has no tests and no start. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | runner | scope | rests_on | needs | note | in_daodan | targets | before | whole_system | interactive | surface | port | port_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | com.macro.mall:mall-portal |  | mall-portal | mvn, test, -DskipTests=false | proposal | proposto | Runs the two tests of the Portal API against the running services. | The property skipTests of the root pom turns the tests off, and a property given on the command line wins over it. | junit-jupiter | integration | pom.xml:35, pom.xml:71, mall-portal/src/test/java/com/macro/mall/portal/MallPortalApplicationTests.java:9, mall-portal/src/test/java/com/macro/mall/portal/PortalProductDaoTests.java:22 | `{"services": [{"name": "MySQL", "at": "mall-portal/src/main/resources/application-dev.yml:6"}, {"name": "MongoDB", "at": "mall-portal/src/main/resources/application-dev.yml:20"}, {"name": "Redis", "at": "mall-portal/src/main/resources/application-dev.yml:24"}, {"name": "RabbitMQ", "at": "mall-portal/src/main/resources/application-dev.yml:30"}], "commands": [{"name": "mvn install", "at": "mall-portal/pom.xml:23"}], "files": [{"name": "document/sql/mall.sql, imported", "at": "document/sql/mall.sql:1085"}]}` | Both classes start the whole Spring context; PortalProductDaoTests expects the four products 26 to 29 of the sample data. | not measured |  |  |  |  |  |  |  |
| tests | com.macro.mall:mall-search |  | mall-search | mvn, test, -DskipTests=false | proposal | proposto | Runs the three tests of the Search API against the running services. | The property skipTests of the root pom turns the tests off, and a property given on the command line wins over it. | junit-jupiter | integration | pom.xml:35, pom.xml:71, mall-search/src/test/java/com/macro/mall/search/MallSearchApplicationTests.java:21 | `{"services": [{"name": "MySQL", "at": "mall-search/src/main/resources/application-dev.yml:3"}, {"name": "Elasticsearch", "at": "mall-search/src/main/resources/application-dev.yml:20"}], "commands": [{"name": "mvn install", "at": "mall-search/pom.xml:23"}], "files": [{"name": "document/sql/mall.sql, imported", "at": "document/sql/mall.sql:1085"}], "tools": [{"name": "the ik analysis plugin of Elasticsearch", "at": "mall-search/src/main/java/com/macro/mall/search/domain/EsProduct.java:36"}]}` | The test class starts the whole Spring context; testEsProductMapping writes the mapping of the index pms. | not measured |  |  |  |  |  |  |  |
| tests | com.macro.mall:mall-demo |  | mall-demo | mvn, test, -DskipTests=false | proposal | proposto | Runs the two tests of the demo application, which start its Spring context. | The property skipTests of the root pom turns the tests off, and a property given on the command line wins over it. | junit-jupiter | integration | pom.xml:35, pom.xml:71, mall-demo/src/test/java/com/macro/mall/demo/MallDemoApplicationTests.java:13 | `{"services": [{"name": "MySQL", "at": "mall-demo/src/main/resources/application.yml:8"}], "commands": [{"name": "mvn install", "at": "mall-demo/pom.xml:22"}]}` |  | not measured |  |  |  |  |  |  |  |
| prepares | com.macro.mall:mall-mbg |  | . | mvn, -pl, mall-mbg, exec:java, -Dexec.mainClass=com.macro.mall.Generator | proposal | proposto | Writes the model classes and the mappers again from the tables of the database. | The generator is a main class no plugin of the project runs, and its output folders are written from the root of the repository. |  |  | mall-mbg/src/main/java/com/macro/mall/Generator.java:17, mall-mbg/src/main/resources/generatorConfig.xml:38, mall-mbg/pom.xml:41 | `{"services": [{"name": "MySQL", "at": "mall-mbg/src/main/resources/generator.properties:2"}], "files": [{"name": "document/sql/mall.sql, imported", "at": "document/sql/mall.sql:1085"}]}` | The output folders are written with backslashes (generatorConfig.xml:38), which are folder separators only on Windows; the generated files are in the repository, so a start does not need it. | not measured | com.macro.mall:mall-mbg | `[{"root": ".", "argv": ["mvn", "install"]}]` |  |  |  |  |  |
| prepares |  |  | . | mysql, -h, localhost, -u, root, -p, mall, -e, source document/sql/mall.sql | proposal | proposto | Creates the tables and loads the sample data, with the administrators and the members. | The notes say to import the file in MySQL and give no command; the servers expect the database mall with its tables and sample data. |  |  | document/sql/mall.sql:24, mall-admin/src/main/resources/application-dev.yml:3, mall-admin/src/main/resources/application-dev.yml:4, document/reference/deploy-windows.md:22 | `{"services": [{"name": "MySQL", "at": "document/docker/docker-compose-env.yml:3"}]}` | The file holds no statement that creates the database. The client asks for the password of root. | not measured |  | `[{"root": ".", "argv": ["mysql", "-h", "localhost", "-u", "root", "-p", "-e", "create database mall character set utf8mb4"]}]` | yes | yes |  |  |  |
| debug | com.macro.mall:mall-admin | Admin API documentation | mall-admin | mvn, spring-boot:run, -Dspring-boot.run.jvmArguments=-agentlib:jdwp=transport=dt_socket,server=y,suspend=n,address=5005 | proposal | proposto | Starts the Admin API with a debugger port. | The module starts with the Spring Boot plugin, and JDWP is the way a debugger attaches to a Java process. |  |  | mall-admin/pom.xml:57, mall-admin/src/main/java/com/macro/mall/MallAdminApplication.java:12 |  |  | not measured |  | `[{"root": ".", "argv": ["mvn", "install"]}]` |  |  | web | 8080 | document/reference/deploy-windows.md:93 |
| debug | com.macro.mall:mall-search | Search API documentation | mall-search | mvn, spring-boot:run, -Dspring-boot.run.jvmArguments=-agentlib:jdwp=transport=dt_socket,server=y,suspend=n,address=5005 | proposal | proposto | Starts the Search API with a debugger port. | The module starts with the Spring Boot plugin, and JDWP is the way a debugger attaches to a Java process. |  |  | mall-search/pom.xml:41, mall-search/src/main/java/com/macro/mall/search/MallSearchApplication.java:9 |  |  | not measured |  | `[{"root": ".", "argv": ["mvn", "install"]}]` |  |  | web | 8081 | mall-search/src/main/resources/application.yml:11 |
| debug | com.macro.mall:mall-portal | Portal API documentation | mall-portal | mvn, spring-boot:run, -Dspring-boot.run.jvmArguments=-agentlib:jdwp=transport=dt_socket,server=y,suspend=n,address=5005 | proposal | proposto | Starts the Portal API with a debugger port. | The module starts with the Spring Boot plugin, and JDWP is the way a debugger attaches to a Java process. |  |  | mall-portal/pom.xml:57, mall-portal/src/main/java/com/macro/mall/portal/MallPortalApplication.java:9 |  |  | not measured |  | `[{"root": ".", "argv": ["mvn", "install"]}]` |  |  | web | 8085 | mall-portal/src/main/resources/application-dev.yml:2 |
| debug | com.macro.mall:mall-demo | Demo API documentation | mall-demo | mvn, spring-boot:run, -Dspring-boot.run.jvmArguments=-agentlib:jdwp=transport=dt_socket,server=y,suspend=n,address=5005 | proposal | proposto | Starts the demo application with a debugger port. | The module starts with the Spring Boot plugin, and JDWP is the way a debugger attaches to a Java process. |  |  | mall-demo/pom.xml:42, mall-demo/src/main/java/com/macro/mall/demo/MallDemoApplication.java:8 |  |  | not measured |  | `[{"root": ".", "argv": ["mvn", "install"]}]` |  |  | web | 8082 | mall-demo/src/main/resources/application.yml:2 |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| MYSQL_ROOT_PASSWORD | Password of the root account of the MySQL container. | yes |  | prepares | document/docker/docker-compose-env.yml:9 | yes |  | `[{"where": "compose", "at": "document/docker/docker-compose-env.yml:9", "how": "literal"}]` |  |
| MINIO_ROOT_USER | Name of the root account of the MinIO container, also its access key. | no |  | prepares | document/docker/docker-compose-env.yml:95 | no |  | `[{"where": "compose", "at": "document/docker/docker-compose-env.yml:95", "how": "literal"}]` |  |
| MINIO_ROOT_PASSWORD | Password of the root account of the MinIO container, also its secret key. | yes |  | prepares | document/docker/docker-compose-env.yml:96 | no |  | `[{"where": "compose", "at": "document/docker/docker-compose-env.yml:96", "how": "literal"}]` |  |
| cluster.name | Name of the Elasticsearch cluster. | no |  | prepares | document/docker/docker-compose-env.yml:45 | no |  | `[{"where": "compose", "at": "document/docker/docker-compose-env.yml:45", "how": "literal"}]` |  |
| discovery.type | Makes Elasticsearch start as a single node. | no |  | prepares | document/docker/docker-compose-env.yml:46 | yes |  | `[{"where": "compose", "at": "document/docker/docker-compose-env.yml:46", "how": "literal"}]` |  |
| ES_JAVA_OPTS | Memory of the Elasticsearch process. | no |  | prepares | document/docker/docker-compose-env.yml:47 | no |  | `[{"where": "compose", "at": "document/docker/docker-compose-env.yml:47", "how": "literal"}]` |  |
| elasticsearch.hosts | Address of Elasticsearch for Kibana. | no |  | prepares | document/docker/docker-compose-env.yml:78 | no |  | `[{"where": "compose", "at": "document/docker/docker-compose-env.yml:78", "how": "literal"}]` | reading the logs in Kibana |
| TZ | Time zone of the containers. | no |  | starts, prepares | document/docker/docker-compose-app.yml:12 | no |  | `[{"where": "compose", "at": "document/docker/docker-compose-app.yml:12", "how": "literal"}, {"where": "compose", "at": "document/docker/docker-compose-app.yml:24", "how": "literal"}, {"where": "compose", "at": "document/docker/docker-compose-app.yml:37", "how": "literal"}, {"where": "compose", "at": "document/docker/docker-compose-env.yml:58", "how": "literal"}, {"where": "script", "at": "document/sh/mall-admin.sh:12", "how": "literal"}, {"where": "script", "at": "document/sh/mall-portal.sh:14", "how": "literal"}, {"where": "script", "at": "document/sh/mall-search.sh:12", "how": "literal"}, {"where": "script", "at": "document/sh/run.sh:24", "how": "literal"}]` |  |
| spring.profiles.active | Chooses the development or the production profile of a server; the images set it as a Java property instead (pom.xml:254). | no | com.macro.mall:mall-admin, com.macro.mall:mall-search, com.macro.mall:mall-portal | starts, tests, debug | mall-admin/src/main/resources/application.yml:5 | no | mall-admin/src/main/resources/application.yml:5 | `[{"where": "script", "at": "document/sh/run.sh:23", "how": "reference"}]` |  |
| LOG_FILE | Folder of the log files; Spring Boot fills it from logging.file.name. | no | com.macro.mall:mall-common | starts | mall-common/src/main/resources/logback-spring.xml:13 | no | mall-common/src/main/resources/logback-spring.xml:13 |  |  |
| LOG_PATH | Parent folder of the log files; Spring Boot fills it from logging.file.path, which the production profiles set. | no | com.macro.mall:mall-common | starts | mall-common/src/main/resources/logback-spring.xml:13 | no | mall-common/src/main/resources/logback-spring.xml:13 |  |  |
| LOG_TEMP | Temporary folder the log files go under when no other is set. | no | com.macro.mall:mall-common | starts | mall-common/src/main/resources/logback-spring.xml:13 | no | mall-common/src/main/resources/logback-spring.xml:13 |  |  |
| LOG_FILE_MAX_SIZE | Size after which a log file rolls over. | no | com.macro.mall:mall-common | starts | mall-common/src/main/resources/logback-spring.xml:35 | no | mall-common/src/main/resources/logback-spring.xml:35 |  |  |
| LOG_FILE_MAX_HISTORY | Days the log files are kept. | no | com.macro.mall:mall-common | starts | mall-common/src/main/resources/logback-spring.xml:37 | no | mall-common/src/main/resources/logback-spring.xml:37 |  |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| com.macro.mall:mall-admin | Admin web | form | /login | An administrator of the sample data signs in with user name and password and receives a bearer token; the stored password is a hash. | mall-admin/src/main/java/com/macro/mall/controller/UmsAdminController.java:58 | mall-admin/src/main/java/com/macro/mall/service/impl/UmsAdminServiceImpl.java:104 | `{"from": "seed", "env": [], "at": "document/sql/mall.sql:2174", "user": "admin", "documented_in": "document/postman/mall-admin.postman_collection.json:75"}` | Administrator sign-in, Authorization of a back-office request, Order shipment, Product creation, Coupon creation, Staff role assignment |
| com.macro.mall:mall-admin | Admin web | form | /register | Anyone registers an administrator through an open route, but the account has no role, so the permission check refuses every route outside the white list. | mall-admin/src/main/java/com/macro/mall/controller/UmsAdminController.java:47 | mall-admin/src/main/java/com/macro/mall/service/impl/UmsAdminServiceImpl.java:104 | `{"from": "registration", "env": [], "at": "mall-admin/src/main/java/com/macro/mall/service/impl/UmsAdminServiceImpl.java:94"}` | Administrator registration |
| com.macro.mall:mall-portal | Mobile mall app | form | /login | A member of the sample data signs in with user name and password and receives a bearer token; the request collection names the account. | mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberController.java:48 | mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberServiceImpl.java:171 | `{"from": "seed", "env": [], "at": "document/sql/mall.sql:2740", "user": "test", "documented_in": "document/postman/mall-portal.postman_collection.json:27"}` | Member sign-in, Cart addition, Checkout preparation, Order placement, Coupon claim |
| com.macro.mall:mall-portal | Mobile mall app | form | /register | Anyone registers a member with a verification code, which GET /sso/getAuthCode returns in its answer, and signs in with it. | mall-portal/src/main/java/com/macro/mall/portal/controller/UmsMemberController.java:37 | mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberServiceImpl.java:171 | `{"from": "registration", "env": [], "at": "mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberServiceImpl.java:105"}` | Member registration, Member sign-in, Order placement |
| com.macro.mall:mall-admin | Admin API documentation | token | new Info().title( | The page opens without a login, but a route tried from it needs the bearer token of a signed-in administrator. | mall-admin/src/main/java/com/macro/mall/config/SpringDocConfig.java:28 | mall-security/src/main/java/com/macro/mall/security/component/JwtAuthenticationTokenFilter.java:47 | `{"from": "seed", "env": [], "at": "document/sql/mall.sql:2174", "user": "admin"}` | API documentation view, Order shipment, Product creation |
| com.macro.mall:mall-portal | Portal API documentation | token | new Info().title( | The page opens without a login, but a route outside the white list tried from it needs the bearer token of a signed-in member. | mall-portal/src/main/java/com/macro/mall/portal/config/SpringDocConfig.java:27 | mall-security/src/main/java/com/macro/mall/security/component/JwtAuthenticationTokenFilter.java:47 | `{"from": "registration", "env": [], "at": "mall-portal/src/main/java/com/macro/mall/portal/service/impl/UmsMemberServiceImpl.java:105"}` | API documentation view, Order placement |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Which screen of the two front ends calls which route. | The front ends live in other repositories (README.md:37 and README.md:45). An arrow from Admin web or Mobile mall app cites the route it would call, and the README for the pairing of front end and server; the request itself is not in this repository. It also holds for the form the browser submits to Alipay and for the file it uploads to Aliyun OSS. |
| Who calls the Search API. | Nothing in the repository calls a route under /esProduct: the Portal API searches MySQL (PmsPortalProductServiceImpl.java:70), and only deploy-windows.md:99 names the import, with an address to open in a browser although the route is a POST (EsProductController.java:32). |
| How the search index follows a change of a product. | No message, schedule or call does it: the index changes only when a route of the Search API is called. |
| A scheduled cancellation of unpaid orders. | OrderTimeOutCancelTask has a cron of ten minutes but its @Component is commented out (OrderTimeOutCancelTask.java:14), so no job runs and no node stands for it; scheduling is enabled (SpringTaskConfig) with no task. The same work is done only by POST /order/cancelTimeOutOrder. |
| Whether Alipay ever calls POST /alipay/notify. | The address is sent only when alipay.notifyUrl is not empty (AlipayServiceImpl.java:46) and it is empty in both profiles (application-dev.yml:51, application-prod.yml:56). The method returns the words «success» and «failure» from a @Controller without @ResponseBody (AlipayController.java:56), so Spring MVC takes them as a view name and the answer Alipay expects is not established. |
| The return of the points used on a cancelled order. | cancelOrder gives points back only when useIntegration is set on the stored order (OmsPortalOrderServiceImpl.java:320), but placement sets it after the insert (line 236, the insert is at 224) and never updates the row, so the step is left out of the cancellation flows. |
| Whether the Aliyun OSS callback is accepted. | Its path is not in the white list of the Admin API (mall-admin application.yml:35-50) and the service sends no bearer token, so the filter chain would refuse it; its address is also localhost (application.yml:79). |
| Whether the calls of the demo application reach the Admin API. | The join holds only through host.mall.admin (mall-demo application.yml:33); the calls send no token and the paths are not in the white list of the Admin API, so they would be refused. |
| The sending of the verification code to a telephone. | The code is generated and returned in the answer (UmsMemberServiceImpl.java:111, UmsMemberController.java:78): no message service is connected, and the area of communications is absent. |
| Log shipping in a checked-in configuration. | logstash.enableInnerLog is false in the three development profiles and missing in the production ones, where the default is false (logback-spring.xml:17): the arrows hold only when a deployment sets it. The Logstash output names localhost:9200 (logstash.conf:46), which is not the Elasticsearch container of the compose file. |
| The Druid monitoring pages under /druid. | Their user name and password are configured and the path is in the white lists, but no file sets stat-view-servlet.enabled, and whether the starter turns the pages on by default is not in the repository: they are not a node. |
| The actuator routes. | The root pom adds spring-boot-starter-actuator to every module and the white lists open /actuator/**, but no file says which endpoints are exposed: they are not a node. |
| What Nginx serves. | Its root /usr/share/nginx/html is mounted from a folder of the host (docker-compose-env.yml:29) that no file fills: that it serves the built front ends is a guess, and no proxy to a server is configured. |
| The release of stock, coupon and points when the staff closes an order. | POST /order/update/close changes only the status (OmsOrderServiceImpl.java:66): the locked stock, the coupon and the points are not given back, and no other code does it. |
| The entities of 76 tables one by one. | Each table is a model class and a mapper generated in a regular pattern: the five groups by prefix own all of them, and only the tables a flow or a screen names are nodes of their own. |
| The folders document/axure, document/mind, document/pdm, document/pos, document/postman, document/reference and document/resource. | Prototypes, mind maps, the database design, process diagrams, request collections, notes and pictures: documentation that nothing builds or runs. |
| The automatic receipt and the automatic completion of an order. | The time limits are stored (Order setting) and the days before receipt are copied on the order (OmsPortalOrderServiceImpl.java:220), but no code acts on them. |

### Of the graph

| what | class |
| --- | --- |
| 225 routes of the Admin and Portal APIs are called by two front ends in other repositories (mall-admin-web and mall-app-web): no caller in code is here; 24 of their routes are named by the Postman collections, 3 by the demo application and 1 by the Aliyun callback address | caller_outside_repository |
| three requests of the Postman collections name a path no controller has: POST /coupon/add (mall-admin.postman_collection.json:13), GET /admin/token/refresh (line 173) and POST /order/confirmOrder (mall-portal.postman_collection.json:230); the collections are older than the code | unmatched_call |
| the addresses of the Postman requests begin with a variable ({{admin.mall}}, {{portal.mall}}) whose value is in no file: the join is by the variable's name, the method and the path | address_from_environment |
| the path of a route is the class mapping followed by the method mapping; the line cited holds the second part only, given in literal (DemoController writes the whole path, OssController writes callback without a slash) | path_in_two_places |
| the same paths exist in several servers: /brand/listAll, /brand/create, /brand/update/{id}, /brand/delete/{id}, /brand/list and /brand/{id} in mall-admin and mall-demo, GET /order/list in mall-admin and mall-portal, and the prefixes /order, /returnApply, /product, /brand and /home in both; only the port and the host tell them apart | same_path_two_services |
| the calls of mall-demo to mall-admin carry no token and their paths are not in the white list of mall-admin: the join holds by method and path, the call would be refused | refused_call |
| POST /aliyun/oss/callback is called by Aliyun OSS at an address of the configuration (http://localhost:8080/...): the path is not in the white list and the service has no token | refused_call |
| POST /alipay/notify has no configured caller: alipay.notifyUrl is empty in both profiles, and the method returns a word from a @Controller without @ResponseBody, which Spring MVC takes as a view name | webhook |
| no scheduled entry: OrderTimeOutCancelTask.cancelTimeOutOrder has @Scheduled(cron = 0 0/10 * ? * ?) but its @Component is commented out (OrderTimeOutCancelTask.java:14), so no bean exists, although SpringTaskConfig enables scheduling | disabled_job |
| the routes of Spring Boot Actuator, of the Druid pages and of springdoc (/v3/api-docs, /swagger-ui/**) come from libraries: no line of the project declares them beyond the paths of springdoc in application.yml and the white lists | framework_route |
| MyBatis binds a method of a mapper interface to a statement of an XML file by namespace and id: 76 generated mapper interfaces and 76 XML files in mall-mbg, and 28 hand-written DAO XML files (22 in mall-admin, 5 in mall-portal, 1 in mall-search); stores are joined through the service method that calls the mapper, not through the statement | generated_code |
| 27 of the 76 tables are read and written by no service: their model and mapper are generated and unused (cms_help, cms_help_category, cms_member_report, cms_subject_category, cms_subject_comment, cms_topic, cms_topic_category, cms_topic_comment, pms_album, pms_album_pic, pms_comment, pms_comment_replay, pms_feight_template, pms_product_operate_log, sms_flash_promotion_log, ums_admin_permission_relation, ums_growth_change_history, ums_integration_change_history, ums_member_login_log, ums_member_member_tag_relation, ums_member_product_category_relation, ums_member_rule_setting, ums_member_statistics_info, ums_member_tag, ums_member_task, ums_permission, ums_role_permission_relation) | unused_store |
| PmsProductServiceImpl.relateAndInsertList calls insertList of seven DAOs by reflection (line 310): the writes of member price, ladder, full reduction, stock unit, attribute value and the two relations have no direct call | reflection |
| the aspects reach their targets by a pointcut written as text: RedisCacheAspect by the name *CacheService, WebLogAspect by the package of the controllers | pointcut |
| the configuration key rabbitmq.queue.name.cancelOrder is read by no code: the queue names are constants of QueueEnum, and the listener repeats the name as a literal | unused_config |
| the technologies lombok, junit-jupiter, mockito and spring-boot of the root are inherited by every module through the parent; mall-search excludes spring-boot-starter-data-redis from mall-mbg | inherited_dependency |
| mall-admin/src/test/com/macro/mall/PmsDaoTests.java is outside src/test/java and no build configuration adds that folder: its two tests are never compiled | test_not_built |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| com.macro.mall:mall | The root project has no tests. | It only aggregates the seven modules. | no_tests |
| com.macro.mall:mall-common | The module has no tests. | There is no src/test folder. | no_tests |
| com.macro.mall:mall-mbg | The module has no tests. | There is no src/test folder. | no_tests |
| com.macro.mall:mall-security | The module has no tests. | There is no src/test folder. | no_tests |
| com.macro.mall:mall-admin | No test is ever built: PmsDaoTests, with two tests, is in src/test/com instead of src/test/java. | Maven compiles tests only from src/test/java and no configuration adds another folder. | no_tests |
| com.macro.mall:mall-admin | No test drives the Swagger UI page. | The page comes from a library. | no_ui_tests |
| com.macro.mall:mall-portal | No test drives the Swagger UI page. | The page comes from a library. | no_ui_tests |
| com.macro.mall:mall-search | No test drives the Swagger UI page. | The page comes from a library. | no_ui_tests |
| com.macro.mall:mall-demo | No test drives the Swagger UI page. | The page comes from a library. | no_ui_tests |
| com.macro.mall:mall | The root project is not started. | It only aggregates the modules. | not_started |
| com.macro.mall:mall-common | The module is not started. | It is a library of the servers. | not_started |
| com.macro.mall:mall-mbg | The module is not started as part of the system. | It is a library of generated code; its main class is the generator, a development tool. | not_started |
| com.macro.mall:mall-security | The module is not started. | It is a library of the servers. | not_started |
| com.macro.mall:mall-admin | docker stop, docker rm and docker rmi in mall-admin.sh and run.sh. | They clean up before a new container and are none of the five kinds. | other_kind |
| com.macro.mall:mall-portal | docker stop, docker rm and docker rmi in mall-portal.sh. | They clean up before a new container and are none of the five kinds. | other_kind |
| com.macro.mall:mall-search | docker stop, docker rm and docker rmi in mall-search.sh. | They clean up before a new container and are none of the five kinds. | other_kind |
| com.macro.mall:mall-admin | Passwords of MySQL and of the Druid pages and keys of MinIO: application-dev.yml lines 5, 14, 26 and 27; application-prod.yml lines 5, 14, 26 and 27; the signing key of the tokens: application.yml line 21. | They are written in the tracked profiles instead of coming from variables. The Redis password of line 20 is empty, and the Aliyun keys of application.yml lines 73 and 74 are placeholders. | secret_in_source |
| com.macro.mall:mall-portal | Passwords of MySQL, of the Druid pages and of RabbitMQ: application-dev.yml lines 8, 17 and 34; application-prod.yml lines 8, 17 and 34; the signing key of the tokens: application.yml line 17. | They are written in the tracked profiles instead of coming from variables. The Redis password of line 27 is empty, and the Alipay keys (application-dev.yml lines 48 and 49, application-prod.yml lines 53 and 54) are placeholders. | secret_in_source |
| com.macro.mall:mall-search | Passwords of MySQL and of the Druid pages: application-dev.yml lines 5 and 14; application-prod.yml lines 5 and 14. | They are written in the tracked profiles instead of coming from variables. | secret_in_source |
| com.macro.mall:mall-demo | Password of MySQL: application.yml line 10. | It is written in the configuration instead of coming from a variable. | secret_in_source |
| com.macro.mall:mall-mbg | Password of MySQL: generator.properties line 4. | It is written in the configuration of the generator instead of coming from a variable. | secret_in_source |
|  | Root passwords of MySQL and MinIO: document/docker/docker-compose-env.yml lines 9 and 96; the RabbitMQ accounts of the notes: document/reference/deploy-windows.md lines 71 and 72; hashed passwords of the sample accounts: document/sql/mall.sql lines 2173 to 2180 and 2740 to 2749; the sign-in requests of the Postman collections, at document/postman/mall-admin.postman_collection.json:75 and mall-portal.postman_collection.json:33. | They are written in the compose file, the notes, the seed and the collections. | secret_in_source |
| com.macro.mall:mall-admin | Which seeded administrator the sign-in request of the Postman collection names, and whether its password is the one of the seed. | The body of the request (document/postman/mall-admin.postman_collection.json:75) holds a password and was not read, and the seed holds hashes. | not_established |
| com.macro.mall:mall-portal | Payment needs a real Alipay application (id and keys). | The values of alipay in both profiles are placeholders (application-dev.yml lines 47 to 49). | external_account_required |
| com.macro.mall:mall-admin | The upload to Aliyun OSS needs a real account and bucket. | The keys of application.yml lines 73 and 74 are placeholders; the upload to MinIO works without it. | external_account_required |
|  | The commands of the two front ends, Admin web and Mobile mall app. | They live in the repositories mall-admin-web and mall-app-web (README.md:37 and README.md:45). | outside_repository |
|  | A build pipeline on Jenkins. | README.md names it and links a page outside the repository; no workflow or Jenkins file is tracked, so no command has the source ci. | outside_repository |
| com.macro.mall:mall-portal | The command that creates the virtual host /mall and the account of RabbitMQ. | The profiles need them (application-dev.yml lines 32 and 33), and the notes create them by hand in the RabbitMQ pages (deploy-windows.md lines 72 to 76). | not_established |
|  | The account reader of MySQL that the production profiles use. | application-prod.yml names it (line 4, and line 7 of mall-portal) and no file creates it. | not_established |
|  | The files of the host under /mydata. | The compose file mounts the configuration of Nginx, MySQL and Logstash from there, and no file of the project copies it. | not_established |
|  | The login of the Druid pages. | User name and password are configured (mall-admin application-dev.yml lines 13 and 14, and the same in mall-portal and mall-search), but no file turns the pages on, and the default of the starter is not in the repository. | not_established |
