# Example Voting App (`voting-app`)

Written by `python tests/references/case_pages.py` from the references in `examples/voting-app/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/dockersamples/example-voting-app |
| commit | 63e9150ca17af4ed05880d4245e486481f73fcb4 |
| licence | Apache-2.0 |
| why | smallest real polyglot system: Python, Node.js and .NET services joined only by a Redis list, a Postgres table and host names written in code |
| made | 2026-11-29 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 36 |
| flows | 16 |
| flow steps | 59 |
| modules | 4 |
| entry points | 36 |
| routes joined to callers | 13 |
| external calls | 22 |
| stores | 6 |
| declared commands | 25 |
| proposed commands | 3 |
| environment variables | 11 |
| of which secret | 3 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | where | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Example Voting App | altro |  |  |  | A sample application made of several Docker containers: a page to vote between two options, a Redis queue, a .NET worker that records the votes in Postgres and a page that shows the results in real time. | . | `[{"at": "README.md:1", "has": "Example Voting App"}, {"at": "README.md:9", "has": "Redis for messaging and Postgres for storage"}]` |  |  |  |  |  |  |  |
| Vote app | applicazione |  | Example Voting App | Docker Compose, Docker Swarm, Kubernetes | The Python (Flask) web app where a person votes between two options: one page and one route, which puts every vote in the Redis list. | vote | `[{"at": "vote/app.py:13", "has": "app = Flask(__name__)"}, {"at": "docker-compose.yml:8", "has": "context: ./vote"}]` |  |  |  |  |  |  |  |
| Cats vs Dogs! | schermata |  | Vote app | Browser | The vote page: two buttons, one per option, and the name of the container that answered. The title is «{{option_a}} vs {{option_b}}!», Cats vs Dogs! when OPTION_A and OPTION_B are not set; after a vote the chosen option is checked and disabled. | vote/templates/index.html, vote/static/stylesheets/style.css | `[{"at": "vote/templates/index.html:5", "has": "<title>{{option_a}} vs {{option_b}}!</title>"}, {"at": "vote/app.py:9", "has": "os.getenv('OPTION_A', \"Cats\")"}]` |  |  |  |  |  |  |  |
| Vote routes | servizio o API |  | Vote app |  | The only Flask route, for GET and POST: it reads or creates the voter id, on POST it pushes the vote to the Redis list votes, and it returns the page. | vote/app.py | `[{"at": "vote/app.py:24", "has": "@app.route(\"/\", methods=['POST','GET'])"}, {"at": "vote/app.py:37", "has": "redis.rpush('votes', data)"}]` | GET /, POST / |  |  |  |  |  |  |
| Voter id | entità |  | Vote app | Browser | The cookie voter_id: a random hexadecimal number that the vote app gives the browser at its first request and that goes with every vote. | store:vote cookies/voter_id | `[{"at": "vote/app.py:46", "has": "resp.set_cookie('voter_id', voter_id)"}, {"at": "vote/app.py:28", "has": "random.getrandbits(64)"}]` |  |  |  |  |  |  |  |
| Result app | applicazione |  | Example Voting App | Docker Compose, Docker Swarm, Kubernetes | The Node.js (Express and Socket.IO) web app that shows the results of the vote in real time: it serves an AngularJS page, reads the counts from Postgres every second and sends them to the connected browsers. | result | `[{"at": "result/server.js:5", "has": "app = express()"}, {"at": "result/package.json:2", "has": "\"name\": \"result\""}]` |  |  |  |  |  |  |  |
| Cats vs Dogs -- Result | schermata |  | Result app | Browser | The result page: the percentages of the two options, two background bars and the total number of votes, updated at every scores event. The names Cats and Dogs are written in the page. | result/views | `[{"at": "result/views/index.html:5", "has": "<title>Cats vs Dogs -- Result</title>"}, {"at": "result/views/app.js:7", "has": "app.controller('statsCtrl'"}]` |  |  |  |  |  |  |  |
| Result page routes | servizio o API |  | Result app |  | The HTTP routes of Express: the static files of the folder views, which also answer GET / with index.html, and the route GET / declared after them. | result/server.js::app | `[{"at": "result/server.js:68", "has": "app.use(express.static(__dirname + '/views'))"}, {"at": "result/server.js:70", "has": "app.get('/', function (req, res) {"}]` | GET / |  |  |  |  |  |  |
| Scores channel | servizio o API |  | Result app |  | The Socket.IO server attached to the HTTP server: at every connection it sends the welcome message, and to all connected browsers the scores event with the scores. | result/server.js::io | `[{"at": "result/server.js:7", "has": "io = require('socket.io')(server)"}, {"at": "result/server.js:11", "has": "io.on('connection', function (socket) {"}]` |  |  |  |  |  |  |  |
| Vote count poll | lavoro a orario |  | Result app |  | The loop that, once the database answers, counts every second the votes per option in the table votes and emits them as the scores event. | result/server.js::getVotes, result/server.js::collectVotesFromResult | `[{"at": "result/server.js:52", "has": "setTimeout(function() {getVotes(client) }, 1000);"}, {"at": "result/server.js:43", "has": "function getVotes(client) {"}]` |  |  |  |  |  |  |  |
| End-to-end test | altro |  | Result app |  | The test of the whole system: a container (sut) that sends one vote to the vote app, waits ten seconds and checks with PhantomJS that the result page says «1 vote». | result/tests, result/docker-compose.test.yml | `[{"at": "result/tests/tests.sh:10", "has": "phantomjs render.js http://result \| grep -q '1 vote'"}, {"at": "result/docker-compose.test.yml:5", "has": "sut:"}]` |  |  |  |  |  |  |  |
| Worker | coda |  | Example Voting App | Docker Compose, Docker Swarm, Kubernetes | The .NET program that consumes the queue: every 100 ms it pops one vote from the Redis list votes and writes it to the Postgres table votes, which it creates at start if missing. | worker | `[{"at": "worker/Program.cs:40", "has": "redis.ListLeftPopAsync(\"votes\")"}, {"at": "worker/Program.cs:15", "has": "public static int Main(string[] args)"}]` |  |  |  |  |  |  |  |
| Votes queue | coda |  | Example Voting App | Redis | The Redis list votes: the vote app appends every vote to it as JSON, the worker pops them one at a time. | store:redis/votes, healthchecks/redis.sh | `[{"at": "vote/app.py:37", "has": "rpush('votes'"}, {"at": "docker-compose.yml:55", "has": "image: redis:alpine"}]` |  |  |  |  |  |  |  |
| Votes database | database |  | Example Voting App | Postgres | The Postgres database of the votes: one table, votes, created by the worker when it opens the connection; no schema or migration file. | worker/Program.cs::OpenDbConnection, healthchecks/postgres.sh | `[{"at": "worker/Program.cs:96", "has": "CREATE TABLE IF NOT EXISTS votes"}, {"at": "docker-compose.yml:65", "has": "image: postgres:15-alpine"}]` |  |  |  |  |  |  |  |
| Vote | entità |  | Votes database | Votes database, Votes queue | The vote of one voter: in the queue a JSON object with voter_id and vote, in the table votes a row with id (unique, the voter id) and vote (a or b). | store:db/votes, store:redis/votes | `[{"at": "worker/Program.cs:97", "has": "id VARCHAR(255) NOT NULL UNIQUE"}, {"at": "vote/app.py:36", "has": "{'voter_id': voter_id, 'vote': vote}"}]` |  |  |  |  |  |  |  |
| Vote seeder | altro |  | Example Voting App | Docker Compose | The seed container, which starts only with the Compose profile seed: it sends 3000 votes to the vote app with Apache Bench, 2000 for a and 1000 for b. | seed-data | `[{"at": "seed-data/generate-votes.sh:3", "has": "create 3000 votes (2000 for option a, 1000 for option b)"}, {"at": "docker-compose.yml:82", "has": "build: ./seed-data"}]` |  |  |  |  |  |  |  |
| posta and postb files | filesystem | external | Vote seeder |  | The two files holding the request bodies (vote=a and vote=b): make-data.py writes them in /seed while the image is built, ab reads them at every send. |  | `[{"at": "seed-data/make-data.py:9", "has": "outfile = open('posta', 'w')"}, {"at": "seed-data/generate-votes.sh:5", "has": "-p postb"}]` |  | seed-data/make-data.py:4, seed-data/make-data.py:9, seed-data/generate-votes.sh:4 |  |  |  |  |  |
| Deployment files | altro |  | Example Voting App |  | The files that say how to run the system: with Docker Compose, as a Docker Swarm stack, on Kubernetes. | docker-compose.yml, docker-compose.images.yml, docker-stack.yml, k8s-specifications | `[{"at": "docker-compose.yml:5", "has": "services:"}, {"at": "README.md:33", "has": "The folder k8s-specifications contains the YAML specifications"}]` |  |  |  |  |  |  |  |
| Compose files | altro |  | Deployment files | Docker Compose | The two Docker Compose files: docker-compose.yml builds the images from source for development, with the health checks and the profile seed; docker-compose.images.yml uses the images already published. | docker-compose.yml, docker-compose.images.yml | `[{"at": "docker-compose.yml:9", "has": "target: dev"}, {"at": "docker-compose.images.yml:1", "has": "for running in docker compose with prebuilt images"}]` |  |  |  |  |  |  |  |
| Swarm stack | altro |  | Deployment files | Docker Swarm | The stack for Docker Swarm: the five services from the published images, with two replicas for vote and for worker. | docker-stack.yml | `[{"at": "docker-stack.yml:1", "has": "this file is meant for Docker Swarm stacks only"}]` |  |  |  |  |  |  |  |
| Kubernetes specifications | altro |  | Deployment files | Kubernetes | The Kubernetes manifests: a Deployment for each of the five services and a Service for db, redis, vote and result. | k8s-specifications | `[{"at": "k8s-specifications/vote-deployment.yaml:2", "has": "kind: Deployment"}, {"at": "k8s-specifications/vote-service.yaml:8", "has": "type: NodePort"}]` |  |  |  |  |  |  |  |
| Image build workflows | altro |  | Example Voting App | Github Actions | The three workflows, one each for vote, result and worker: at every push or pull request on main that touches the service's folder they call a reusable workflow that builds the Docker image. | .github/workflows | `[{"at": ".github/workflows/call-docker-build-vote.yaml:1", "has": "name: Build Vote"}, {"at": ".github/workflows/call-docker-build-worker.yaml:66", "has": "context: worker"}]` |  |  |  |  |  |  |  |
| Reusable Docker build workflow | altro | unseen | Image build workflows |  | The workflow that really builds and publishes the images: the three workflows of the project pass it the context, the names, the tags and the platforms. |  | `[{"at": ".github/workflows/call-docker-build-result.yaml:26", "has": "uses: dockersamples/.github/.github/workflows/reusable-docker-build.yaml@main"}]` |  |  | repository github.com/dockersamples/.github, file .github/workflows/reusable-docker-build.yaml, branch main |  |  |  |  |
| Voter | attore | external |  |  | The person who opens the vote page and chooses one of the two options. |  | `[{"at": "vote/templates/index.html:18", "has": "<button id=\"a\" type=\"submit\" name=\"vote\""}]` |  | vote/templates/index.html:18, vote/templates/index.html:19 |  |  |  |  |  |
| Viewer | attore | external |  |  | The person who opens the result page and watches the results change. |  | `[{"at": "README.md:57", "has": "shows the results of the voting in real time"}]` |  | result/views/index.html:5, README.md:57 |  |  |  |  |  |
| Developer | attore | external |  |  | The person who starts the system locally, seeds it with test votes or deploys it on Swarm or on Kubernetes. |  | `[{"at": "README.md:14", "has": "docker compose up"}]` |  | README.md:14, README.md:28, README.md:38, docker-compose.yml:80 |  |  |  |  |  |
| Browser | dispositivo | external |  |  | The browser in which the vote page and the result page run. |  | `[{"at": "README.md:17", "has": "http://localhost:8080"}, {"at": "docker-compose.yml:22", "has": "\"8080:80\""}]` |  | docker-compose.yml:22, docker-compose.yml:37, README.md:17 |  |  |  |  |  |
| Redis | coda | external |  |  | The Redis server, from the image redis:alpine: it holds the list votes. |  | `[{"at": "vote/app.py:21", "has": "Redis(host=\"redis\", db=0, socket_timeout=5)"}, {"at": "worker/Program.cs:116", "has": "ConnectionMultiplexer.Connect(ipAddress)"}]` |  | vote/app.py:21, worker/Program.cs:116, docker-compose.yml:55, k8s-specifications/redis-deployment.yaml:18, docker-stack.yml:10 |  | redis | provider | queue of the votes between the vote app and the worker | Redis protocol to the host redis, written in the code |
| Postgres | database | external |  |  | The Postgres server, from the image postgres:15-alpine: it holds the table votes on a Docker volume. |  | `[{"at": "worker/Program.cs:77", "has": "new NpgsqlConnection(connectionString)"}, {"at": "result/server.js:20", "has": "var pool = new Pool({"}]` |  | worker/Program.cs:77, result/server.js:20, docker-compose.yml:65, k8s-specifications/db-deployment.yaml:18, docker-stack.yml:15 |  | postgresql | provider | database of the votes | SQL connection to the host db, written in the code |
| Docker Compose | altro | external |  |  | Docker Compose, which builds the images and starts the containers on one machine. |  | `[{"at": "docker-compose.yml:3", "has": "docker-compose v1.27+ required"}]` |  | docker-compose.yml:5, docker-compose.images.yml:7, README.md:14 |  | docker-compose | provider | start of all the containers on one machine | Compose files read by the command docker compose |
| Docker Swarm | altro | external |  |  | Docker Swarm, the cluster on which the stack runs from the published images. |  | `[{"at": "README.md:28", "has": "docker stack deploy --compose-file docker-stack.yml vote"}]` |  | docker-stack.yml:1, README.md:28 |  | docker-swarm | provider | running the stack with several replicas | stack deployed with docker stack deploy |
| Kubernetes | servizio o API | external |  |  | The Kubernetes cluster on which the manifests create Deployments and Services. |  | `[{"at": "README.md:38", "has": "kubectl create -f k8s-specifications/"}]` |  | k8s-specifications/vote-deployment.yaml:1, README.md:38 |  | kubernetes | provider | running the services in a cluster | manifests created with kubectl |
| Github Actions | servizio o API | external |  |  | GitHub Actions, which runs the three build workflows. |  | `[{"at": ".github/workflows/call-docker-build-vote.yaml:6", "has": "push:"}]` |  | .github/workflows/call-docker-build-vote.yaml:4, .github/workflows/call-docker-build-result.yaml:4, .github/workflows/call-docker-build-worker.yaml:4 |  | github.actions | provider | build of the images at every change of a service | workflows of the repository started by push and pull request |
| Docker Hub | servizio o API | external |  |  | Docker Hub: it holds the images dockersamples/examplevotingapp_vote, _result and _worker. |  | `[{"at": ".github/workflows/call-docker-build-vote.yaml:47", "has": "dockerhub-enable: true"}, {"at": "docker-stack.yml:25", "has": "image: dockersamples/examplevotingapp_vote"}]` |  | .github/workflows/call-docker-build-vote.yaml:47, docker-stack.yml:25, k8s-specifications/vote-deployment.yaml:18, docker-compose.images.yml:9 |  | docker-hub | provider | registry of the published images and of the base images | push from the build workflow, pull from Compose, Swarm and Kubernetes |
| GitHub Container Registry | servizio o API | external |  |  | The registry ghcr.io, to which the workflow sends the same images. |  | `[{"at": ".github/workflows/call-docker-build-vote.yaml:54", "has": "ghcr.io/dockersamples/example-voting-app-vote"}]` |  | .github/workflows/call-docker-build-vote.yaml:48, .github/workflows/call-docker-build-vote.yaml:54 |  |  | provider | second registry of the published images | push from the build workflow |
| Dependabot | servizio o API | external |  |  | Dependabot, configured for the github-actions ecosystem only. |  | `[{"at": ".github/dependabot.yml:4", "has": "package-ecosystem: \"github-actions\""}]` |  | .github/dependabot.yml:4 |  | dependabot | provider | update of the GitHub Actions the workflows use | configuration in the repository, monthly check |

## 4. Flows

### Vote between the two options

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Voter, Cats vs Dogs!, Vote routes, Voter id, Votes queue |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Voter | click on the button of one of the two options |

**Effects**

| node | what |
| --- | --- |
| Votes queue | the vote appended to the list votes |
| Cats vs Dogs! | the chosen option checked and disabled, the other one dimmed |
| Voter id | the cookie voter_id set again |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Voter | Cats vs Dogs! | choice of one of the two options | attiva | vote/templates/index.html:18 | name="vote" class="a" value="a" |
| 2 | Cats vs Dogs! | Vote routes | chosen option (a or b) | chiama | vote/templates/index.html:17 | method="POST" action="/" |
| 3 | Voter id | Vote routes | voter id | legge | vote/app.py:26 | request.cookies.get('voter_id') |
| 4 | Vote routes | Votes queue | vote with the voter id, as JSON | scrive | vote/app.py:37 | redis.rpush('votes', data) |
| 5 | Vote routes | Voter id | voter id | scrive | vote/app.py:46 | resp.set_cookie('voter_id', voter_id) |
| 6 | Vote routes | Cats vs Dogs! | page with the chosen option | trasferisce | vote/app.py:44 | vote=vote, |

### Opening of the vote page

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Voter, Vote routes, Voter id, Cats vs Dogs! |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Voter | GET / of the vote app (http://localhost:8080 with Compose) |

**Effects**

| node | what |
| --- | --- |
| Cats vs Dogs! | the page with the two buttons |
| Voter id | the cookie voter_id given to the browser |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Voter | Vote routes | request of the page | chiama | vote/app.py:24 | @app.route("/", methods=['POST','GET']) |
| 2 | Voter id | Vote routes | voter id, when the browser already has one | legge | vote/app.py:26 | request.cookies.get('voter_id') |
| 3 | Vote routes | Voter id | new random voter id, when the cookie is missing | scrive | vote/app.py:46 | resp.set_cookie('voter_id', voter_id) |
| 4 | Vote routes | Cats vs Dogs! | page with the two options and the name of the container | trasferisce | vote/app.py:39 | make_response(render_template( |

### Recording of the vote in the database

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo |
| nodes | Worker, Votes queue, Votes database, Vote |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Worker | at start it opens the connections to db and to redis and creates the table |
| messaggio | Worker | a vote in the Redis list votes, looked for every 100 ms |

**Effects**

| node | what |
| --- | --- |
| Vote | one row per voter: inserted, or updated when the voter had already voted |
| Votes queue | the vote removed from the list |
| Votes database | the table votes exists |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Worker | Votes database | table votes, created if missing | scrive | worker/Program.cs:96 | CREATE TABLE IF NOT EXISTS votes |
| 2 | Votes queue | Worker | the oldest vote, popped from the list | legge | worker/Program.cs:40 | redis.ListLeftPopAsync("votes") |
| 3 | Worker | Vote | row with the voter id and the vote | scrive | worker/Program.cs:138 | INSERT INTO votes (id, vote) VALUES (@id, @vote) |
| 4 | Worker | Vote | new vote of the same voter, in place of the earlier one | scrive | worker/Program.cs:145 | UPDATE votes SET vote = @vote WHERE id = @id |

### Live update of the results

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo, funzionale |
| nodes | Vote count poll, Vote, Scores channel, Cats vs Dogs -- Result |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Vote count poll | every second, once the connection to the database succeeds |

**Effects**

| node | what |
| --- | --- |
| Cats vs Dogs -- Result | percentages, background bars and total of the votes updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Vote | Vote count poll | number of votes per option | legge | result/server.js:44 | SELECT vote, COUNT(id) AS count FROM votes GROUP BY vote |
| 2 | Vote count poll | Scores channel | scores of a and of b, as JSON | chiama | result/server.js:49 | io.sockets.emit("scores", JSON.stringify(votes)) |
| 3 | Scores channel | Cats vs Dogs -- Result | scores event with the scores | trasferisce | result/views/app.js:12 | socket.on('scores', function (json) { |

### Opening of the result page

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Viewer, Result page routes, Cats vs Dogs -- Result, Scores channel |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Viewer | GET / of the result app (http://localhost:8081 with Compose) |

**Effects**

| node | what |
| --- | --- |
| Cats vs Dogs -- Result | the page made visible and listening to the scores event |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Viewer | Result page routes | request of the page | chiama | result/server.js:68 | express.static(__dirname + '/views') |
| 2 | Result page routes | Cats vs Dogs -- Result | page, scripts and style sheet | trasferisce | result/views/index.html:41 | <script src="app.js"></script> |
| 3 | Cats vs Dogs -- Result | Scores channel | Socket.IO connection | chiama | result/views/app.js:2 | var socket = io.connect(); |
| 4 | Scores channel | Cats vs Dogs -- Result | welcome message | trasferisce | result/server.js:13 | socket.emit('message', { text : 'Welcome!' }); |

### Vote from the button to the scores

| field | value |
| --- | --- |
| area | funzioni principali |
| types | dati |
| nodes | Cats vs Dogs!, Votes queue, Vote, Scores channel, Cats vs Dogs -- Result |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Cats vs Dogs! | the value of the pressed button |

**Effects**

| node | what |
| --- | --- |
| Cats vs Dogs -- Result | the percentages of a and of b |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Cats vs Dogs! | Votes queue | value a or b of the button, field vote of the JSON in the list | stessa informazione | vote/app.py:36 | json.dumps({'voter_id': voter_id, 'vote': vote}) |
| 2 | Votes queue | Vote | fields voter_id and vote of the JSON, columns id and vote of the table | stessa informazione | worker/Program.cs:53 | UpdateVote(pgsql, vote.voter_id, vote.vote) |
| 3 | Vote | Scores channel | column vote, counted into the keys a and b of the scores | stessa informazione | result/server.js:60 | votes[row.vote] = parseInt(row.count) |
| 4 | Scores channel | Cats vs Dogs -- Result | keys a and b of the scores, shown as percentages | stessa informazione | result/views/app.js:14 | parseInt(data.a \|\| 0) |

### Labels of the two options

| field | value |
| --- | --- |
| area | funzioni principali |
| types | dati |
| nodes | Vote routes, Cats vs Dogs!, Cats vs Dogs -- Result |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Vote routes | OPTION_A and OPTION_B read when the vote app starts |

**Effects**

| node | what |
| --- | --- |
| Cats vs Dogs -- Result | Cats and Dogs, even when the vote app shows other names |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Vote routes | Cats vs Dogs! | names of the options, from OPTION_A and OPTION_B or else Cats and Dogs | trasferisce | vote/app.py:41 | option_a=option_a, |
| 2 | Cats vs Dogs! | Cats vs Dogs -- Result | names of the two options, fixed in the result page | stessa informazione | result/views/index.html:23 | <div class="label">Cats</div> |

### Service names redis and db

| field | value |
| --- | --- |
| area | esercizio |
| types | dati |
| nodes | Vote routes, Worker, Result app, Compose files, Swarm stack, Kubernetes specifications |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Worker | the connections to the hosts db and redis are opened |
| rotta | Vote routes | first connection to Redis of a POST / request |
| avvio di un processo | Result app | the pool to the host db is opened |

**Effects**

| node | what |
| --- | --- |
| Compose files | the services are named redis and db, as in the code |
| Swarm stack | the same service names |
| Kubernetes specifications | the same names in the Services db and redis |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Vote routes | Compose files | host name redis, written in the code | stessa informazione | vote/app.py:21 | Redis(host="redis" |
| 2 | Worker | Compose files | host names redis and db, written in the code | stessa informazione | worker/Program.cs:20 | OpenRedisConnection("redis") |
| 3 | Result app | Compose files | host name db, written in the code | stessa informazione | result/server.js:21 | @db/postgres |
| 4 | Compose files | Swarm stack | service names redis and db | stessa informazione | docker-stack.yml:14 | db: |
| 5 | Compose files | Kubernetes specifications | service names redis and db | stessa informazione | k8s-specifications/redis-service.yaml:6 | name: redis |

### Local start with Docker Compose

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Compose files, Vote app, Result app, Worker, Votes queue, Votes database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | docker compose up in the project's folder |

**Effects**

| node | what |
| --- | --- |
| Vote app | listening on http://localhost:8080 |
| Result app | listening on http://localhost:8081, with the Node inspector on 9229 |
| Worker | started after redis and db are healthy |
| Votes queue | Redis started |
| Votes database | Postgres started |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Compose files | command docker compose up | attiva | README.md:14 | docker compose up |
| 2 | Compose files | Votes queue | container from the image redis:alpine | attiva | docker-compose.yml:55 | image: redis:alpine |
| 3 | Compose files | Votes database | container from the image postgres:15-alpine, with the volume db-data | attiva | docker-compose.yml:65 | image: postgres:15-alpine |
| 4 | Compose files | Vote app | image built at the stage dev, port 8080 | attiva | docker-compose.yml:9 | target: dev |
| 5 | Compose files | Result app | image built, start with nodemon, port 8081 | attiva | docker-compose.yml:30 | entrypoint: nodemon --inspect=0.0.0.0 server.js |
| 6 | Compose files | Worker | image built from the folder worker | attiva | docker-compose.yml:45 | context: ./worker |

### Health check of the containers

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Compose files, Votes queue, Votes database, Vote routes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Compose files | every 5 seconds for redis and db, every 15 for vote |

**Effects**

| node | what |
| --- | --- |
| Votes queue | redis healthy: vote and worker can start |
| Votes database | db healthy: result and worker can start |
| Vote routes | vote healthy: seed can start |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Compose files | Votes queue | ping to Redis | chiama | docker-compose.yml:59 | test: /healthchecks/redis.sh |
| 2 | Compose files | Votes database | SELECT 1 with psql | chiama | docker-compose.yml:73 | test: /healthchecks/postgres.sh |
| 3 | Compose files | Vote routes | GET http://localhost with curl | chiama | docker-compose.yml:14 | "curl", "-f", "http://localhost" |

### Seeding with test votes

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Compose files, Vote seeder, posta and postb files, Vote routes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | docker compose --profile seed up -d |

**Effects**

| node | what |
| --- | --- |
| Vote routes | 3000 POST / requests received, each without a cookie and so with a new voter |
| posta and postb files | the two files read by ab |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Compose files | command with the profile seed | attiva | docker-compose.yml:80 | docker compose --profile seed up -d |
| 2 | Compose files | Vote seeder | container seed, once vote is healthy | attiva | docker-compose.yml:82 | build: ./seed-data |
| 3 | Vote seeder | posta and postb files | request bodies, vote=a and vote=b, while the image is built | scrive | seed-data/make-data.py:9 | outfile = open('posta', 'w') |
| 4 | posta and postb files | Vote seeder | body of the request to send | legge | seed-data/generate-votes.sh:4 | -p posta |
| 5 | Vote seeder | Vote routes | 3000 votes, 2000 for a and 1000 for b | chiama | seed-data/generate-votes.sh:4 | http://vote/ |

### End-to-end test of the count

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | End-to-end test, Vote routes, Result page routes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | End-to-end test | /app/tests.sh, the command of the sut image of result/docker-compose.test.yml |

**Effects**

| node | what |
| --- | --- |
| End-to-end test | exits with 0 when the page holds «1 vote», with 1 otherwise |
| Vote routes | one vote for b received |
| Result page routes | the page served to the headless browser |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | End-to-end test | Vote routes | one vote for b | chiama | result/tests/tests.sh:7 | curl -sS -X POST --data "vote=b" http://vote |
| 2 | End-to-end test | Result page routes | result page, rendered with PhantomJS after ten seconds | chiama | result/tests/tests.sh:10 | phantomjs render.js http://result |

### Publication of the images

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Image build workflows, Reusable Docker build workflow, Docker Hub, GitHub Container Registry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | push or pull request to main that touches vote/**, result/** or worker/**, or the workflow itself |

**Effects**

| node | what |
| --- | --- |
| Docker Hub | image tagged latest on the default branch; also before and after for vote and result |
| GitHub Container Registry | the same image on ghcr.io |
| Reusable Docker build workflow | the build for amd64, arm64 and arm/v7, outside the repository |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Image build workflows | push or pull request on main that touches the service's folder | attiva | .github/workflows/call-docker-build-vote.yaml:11 | - 'vote/**' |
| 2 | Image build workflows | Reusable Docker build workflow | context, image names, tag rules and platforms | chiama | .github/workflows/call-docker-build-vote.yaml:26 | reusable-docker-build.yaml@main |
| 3 | Image build workflows | Docker Hub | images dockersamples/examplevotingapp_vote, _result and _worker | trasferisce | .github/workflows/call-docker-build-vote.yaml:55 | dockersamples/examplevotingapp_vote |
| 4 | Image build workflows | GitHub Container Registry | the same images, named example-voting-app-vote, -result and -worker | trasferisce | .github/workflows/call-docker-build-vote.yaml:54 | ghcr.io/dockersamples/example-voting-app-vote |

### Deployment on Docker Swarm

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Swarm stack, Docker Hub, Docker Swarm |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | docker stack deploy --compose-file docker-stack.yml vote, on a swarm that already exists |

**Effects**

| node | what |
| --- | --- |
| Docker Swarm | vote on port 8080 and result on 8081 |
| Docker Hub | the images pulled |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Swarm stack | command docker stack deploy | attiva | README.md:28 | docker stack deploy --compose-file docker-stack.yml vote |
| 2 | Docker Hub | Swarm stack | published images of vote, result and worker | legge | docker-stack.yml:25 | image: dockersamples/examplevotingapp_vote |
| 3 | Swarm stack | Docker Swarm | five services, with two replicas for vote and for worker | attiva | docker-stack.yml:31 | replicas: 2 |

### Deployment on Kubernetes

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Kubernetes specifications, Docker Hub, Kubernetes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | kubectl create -f k8s-specifications/ |

**Effects**

| node | what |
| --- | --- |
| Kubernetes | vote on port 31000 and result on 31001 of every node of the cluster |
| Docker Hub | the images pulled |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Kubernetes specifications | command kubectl create | attiva | README.md:38 | kubectl create -f k8s-specifications/ |
| 2 | Docker Hub | Kubernetes specifications | published images of vote, result and worker | legge | k8s-specifications/vote-deployment.yaml:18 | image: dockersamples/examplevotingapp_vote |
| 3 | Kubernetes specifications | Kubernetes | five Deployments and four Services | attiva | k8s-specifications/vote-service.yaml:13 | nodePort: 31000 |

### Monthly update of the GitHub Actions

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, operativo |
| nodes | Dependabot, Image build workflows |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Dependabot | every month |

**Effects**

| node | what |
| --- | --- |
| Image build workflows | a pull request when an action in use has a new version |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Image build workflows | Dependabot | versions of the actions the workflows use | legge | .github/dependabot.yml:4 | package-ecosystem: "github-actions" |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | no |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | no |
| integrazioni esterne | no |
| comunicazioni | no |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| npm-package | result | result/package.json |
| dotnet-project | worker | worker/Worker.csproj |
| python-project | vote | vote/requirements.txt |

## 6. Modules

| name | type | root | tool | manifest | lockfile | dockerfile | languages | toolchains | technologies | start | test | runnable | description | build |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| result | web | result | npm | result/package.json | result/package-lock.json | result/Dockerfile | javascript, markup, css, shell | `[{"tool": "node", "version": "18", "declared_in": "result/Dockerfile"}, {"tool": "node", "version": "8.9", "declared_in": "result/tests/Dockerfile"}]` | express, socketio, angularjs, pg, async, cookie-parser, method-override, stoppable, nodemon, tini, phantomjs, npm, yarn, docker, docker-compose | `{"command": "node server.js", "declared_in": "result/Dockerfile", "port": 80}` | `{"command": "/app/tests.sh", "declared_in": "result/tests/Dockerfile", "needs": "the whole system of result/docker-compose.test.yml: vote, result, worker, redis and db"}` | yes | Node.js Express web app that shows the results of the vote live over Socket.IO, read from Postgres. |  |
| Worker | worker | worker | dotnet | worker/Worker.csproj |  | worker/Dockerfile | csharp | `[{"tool": "dotnet", "version": "7.0", "declared_in": "worker/Dockerfile"}, {"tool": "dotnet", "version": "net7.0", "declared_in": "worker/Worker.csproj"}]` | dotnet, stackexchange.redis, npgsql, json-net, docker | `{"command": "dotnet Worker.dll", "declared_in": "worker/Dockerfile", "port": null}` |  | yes | .NET worker that takes the votes from the Redis list and stores them in Postgres. | `{"command": "dotnet publish -c release -o /app -a $TARGETARCH --self-contained false --no-restore", "declared_in": "worker/Dockerfile"}` |
|  | web | vote | pip | vote/requirements.txt |  | vote/Dockerfile | python, markup, css, javascript | `[{"tool": "python", "version": "3.11", "declared_in": "vote/Dockerfile"}]` | flask, jinja, redis-py, gunicorn, watchdog, jquery, jquery-cookie, fontawesome, pip, docker | `{"command": "gunicorn app:app -b 0.0.0.0:80 --log-file - --access-logfile - --workers 4 --keep-alive 0", "declared_in": "vote/Dockerfile", "port": 80}` |  | yes | Python Flask web app where a voter chooses between two options; it pushes the vote to Redis. |  |
|  | cli | seed-data | docker |  |  | seed-data/Dockerfile | python, shell | `[{"tool": "python", "version": "3.9", "declared_in": "seed-data/Dockerfile"}]` | apache-bench, docker | `{"command": "/seed/generate-votes.sh", "declared_in": "seed-data/Dockerfile", "port": null}` |  | yes | Container with a shell script that sends generated votes to the vote app with Apache Bench. |  |

## 7. Edges between modules

| kind | from | to | declared_in | direction | at | read_at | via | variant |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| queue | vote | Worker | docker-compose.yml:54, k8s-specifications/redis-service.yaml:6, docker-stack.yml:9 | writer to reader | vote/app.py:37 | worker/Program.cs:40 | the Redis list votes on the host redis: rpush in vote, ListLeftPopAsync in the worker; no manifest names the other side |  |
| database table | Worker | result | docker-compose.yml:64, k8s-specifications/db-service.yaml:6, docker-stack.yml:14 | writer to reader | worker/Program.cs:138 | result/server.js:44 | the Postgres table votes on the host db: the worker creates and writes it, result counts its rows |  |
| http | seed-data | vote | docker-compose.yml:85 |  | seed-data/generate-votes.sh:4 |  | http://vote/, the Compose service name written in the script |  |
| http | result | vote | result/docker-compose.test.yml:8, result/docker-compose.test.yml:15 |  | result/tests/tests.sh:7 |  | http://vote, the service name of result/docker-compose.test.yml; only the test container calls it | tests |
| container | result | Worker | result/docker-compose.test.yml:10 |  | result/docker-compose.test.yml:35 |  | the test Compose file of result builds ../vote/ and ../worker/ to have the whole system | tests |

## 8. External services and projects

| name | type | declared_in | registry | image | used_by | url |
| --- | --- | --- | --- | --- | --- | --- |
|  | coda | docker-compose.yml, docker-compose.images.yml, docker-stack.yml, k8s-specifications/redis-deployment.yaml, k8s-specifications/redis-service.yaml, result/docker-compose.test.yml, vote/requirements.txt, worker/Worker.csproj | redis | redis:alpine | vote/app.py::get_redis, vote/app.py::hello, worker/Program.cs::Program.OpenRedisConnection, worker/Program.cs::Program.Main, healthchecks/redis.sh |  |
|  | database | docker-compose.yml, docker-compose.images.yml, docker-stack.yml, k8s-specifications/db-deployment.yaml, k8s-specifications/db-service.yaml, result/docker-compose.test.yml, result/package.json, worker/Worker.csproj | postgresql | postgres:15-alpine; postgres:9.4 in result/docker-compose.test.yml | worker/Program.cs::Program.OpenDbConnection, worker/Program.cs::Program.UpdateVote, worker/Program.cs::Program.Main, result/server.js:20, result/server.js::getVotes, healthchecks/postgres.sh |  |
|  | altro | vote/Dockerfile, result/Dockerfile, result/tests/Dockerfile, worker/Dockerfile, seed-data/Dockerfile | docker |  |  |  |
|  | altro | docker-compose.yml, docker-compose.images.yml, result/docker-compose.test.yml | docker-compose |  |  |  |
|  | altro | docker-stack.yml | docker-swarm |  |  |  |
|  | servizio o API | k8s-specifications | kubernetes |  |  |  |
|  | servizio o API | .github/workflows/call-docker-build-vote.yaml, .github/workflows/call-docker-build-result.yaml, .github/workflows/call-docker-build-worker.yaml | github.actions |  |  |  |
| dockersamples reusable Docker build workflow | altro | .github/workflows/call-docker-build-vote.yaml, .github/workflows/call-docker-build-result.yaml, .github/workflows/call-docker-build-worker.yaml |  |  | .github/workflows/call-docker-build-vote.yaml:26, .github/workflows/call-docker-build-result.yaml:26, .github/workflows/call-docker-build-worker.yaml:26 | github.com/dockersamples/.github, .github/workflows/reusable-docker-build.yaml@main |
|  | servizio o API | .github/workflows/call-docker-build-vote.yaml, .github/workflows/call-docker-build-result.yaml, .github/workflows/call-docker-build-worker.yaml, docker-compose.images.yml, docker-stack.yml, k8s-specifications/vote-deployment.yaml, k8s-specifications/result-deployment.yaml, k8s-specifications/worker-deployment.yaml | docker-hub |  | docker-stack.yml:25, docker-stack.yml:34, docker-stack.yml:41, docker-compose.images.yml:9, docker-compose.images.yml:20, docker-compose.images.yml:31, k8s-specifications/vote-deployment.yaml:18, k8s-specifications/result-deployment.yaml:18, k8s-specifications/worker-deployment.yaml:18, vote/Dockerfile:2, result/Dockerfile:1, result/tests/Dockerfile:1, seed-data/Dockerfile:1 |  |
| GitHub Container Registry | servizio o API | .github/workflows/call-docker-build-vote.yaml, .github/workflows/call-docker-build-result.yaml, .github/workflows/call-docker-build-worker.yaml |  |  | .github/workflows/call-docker-build-vote.yaml:54, .github/workflows/call-docker-build-result.yaml:54, .github/workflows/call-docker-build-worker.yaml:54 | ghcr.io |
| Microsoft Artifact Registry | servizio o API | worker/Dockerfile |  |  | worker/Dockerfile:11, worker/Dockerfile:25 | mcr.microsoft.com |
|  | servizio o API | .github/dependabot.yml | dependabot |  |  |  |
| code.jquery.com | servizio o API | vote/templates/index.html |  |  | vote/templates/index.html:29 | http://code.jquery.com/jquery-latest.min.js |
| cdnjs | servizio o API | vote/templates/index.html |  |  | vote/templates/index.html:30 | //cdnjs.cloudflare.com/ajax/libs/jquery-cookie/1.4.1/jquery.cookie.js |
| BootstrapCDN | servizio o API | vote/templates/index.html |  |  | vote/templates/index.html:11 | https://maxcdn.bootstrapcdn.com/font-awesome/4.4.0/css/font-awesome.min.css |
| Google Fonts | servizio o API | vote/static/stylesheets/style.css, result/views/stylesheets/style.css |  |  | vote/static/stylesheets/style.css:1, result/views/stylesheets/style.css:1 | //fonts.googleapis.com/css?family=Open+Sans:400,700,600 |

## 9. Entry points

### route

| kind | module | method | path | handler | at | literal | static | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | vote | GET | / | vote/app.py::hello | vote/app.py:24 |  |  |  |
|  | vote | POST | / | vote/app.py::hello | vote/app.py:24 |  |  |  |
| static files, the route Flask adds by itself for the folder static | vote | GET | /static/<path:filename> | vote/app.py:13 | vote/app.py:13 | Flask(__name__) | vote/static |  |
| static files; it answers / with index.html | result | GET | /* | result/server.js:68 | result/server.js:68 |  | result/views |  |
|  | result | GET | / | result/server.js:70 | result/server.js:70 |  |  | shadowed by the static middleware of line 68, which answers / first; its body uses path, which no line requires |
| Socket.IO transport (polling and websocket), served by the socket.io server attached to the HTTP server | result | GET | /socket.io/ | result/server.js:7 | result/server.js:7 | socket.io |  |  |

### page

| module | template | title | rendered_by | at | route | styles | scripts | inline_script | remote | controller |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| vote | vote/templates/index.html | {{option_a}} vs {{option_b}}! | vote/app.py::hello | vote/app.py:39 | / | vote/static/stylesheets/style.css |  | vote/templates/index.html:33 | http://code.jquery.com/jquery-latest.min.js, //cdnjs.cloudflare.com/ajax/libs/jquery-cookie/1.4.1/jquery.cookie.js, https://maxcdn.bootstrapcdn.com/font-awesome/4.4.0/css/font-awesome.min.css, //fonts.googleapis.com/css?family=Open+Sans:400,700,600 |  |
| result | result/views/index.html | Cats vs Dogs -- Result | result/server.js:68 | result/server.js:68 | / | result/views/stylesheets/style.css | result/views/socket.io.js, result/views/angular.min.js, result/views/app.js |  | //fonts.googleapis.com/css?family=Open+Sans:400,700,600 | statsCtrl of the AngularJS module catsvsdogs (result/views/app.js:7) |

### action

| label | in | at | does | form |
| --- | --- | --- | --- | --- |
| {{option_a}} (Cats by default) | vote/templates/index.html | vote/templates/index.html:18 | POST / with vote=a (submit button of form #choice) | vote/templates/index.html:17 |
| {{option_b}} (Dogs by default) | vote/templates/index.html | vote/templates/index.html:19 | POST / with vote=b (submit button of form #choice) | vote/templates/index.html:17 |

### main

| module | symbol | how | runs_in |
| --- | --- | --- | --- |
| vote | vote/app.py::app | gunicorn app:app in the final image; in the dev stage python app.py runs app.run on port 80 with debug (vote/app.py:51) |  |
| result | result/server.js | node server.js, the CMD of the image and the main of package.json; Compose replaces it with nodemon --inspect=0.0.0.0 server.js |  |
| Worker | worker/Program.cs::Program.Main | dotnet Worker.dll, the ENTRYPOINT of the image |  |
| seed-data | seed-data/generate-votes.sh | CMD of the seed image |  |
| seed-data | seed-data/make-data.py | run once while the image is built (RUN python make-data.py) |  |
| result | result/tests/tests.sh | CMD of the sut image of result/docker-compose.test.yml |  |
| result | result/tests/render.js | run by phantomjs from tests.sh with the URL as its argument |  |
|  | healthchecks/redis.sh | healthcheck of the redis container, mounted from ./healthchecks | Docker Compose |
|  | healthchecks/postgres.sh | healthcheck of the db container, mounted from ./healthchecks | Docker Compose |

### scheduled

| module | what | symbol | at | every | started_at | runs_in |
| --- | --- | --- | --- | --- | --- | --- |
| result | vote count poll: counts the rows of votes per option and emits scores | result/server.js::getVotes | result/server.js:52 | 1000 ms after each query, with setTimeout | result/server.js:39 |  |
| result | retry of the first connection to the database |  | result/server.js:25 | 1000 ms, at most 1000 times |  |  |
| Worker | queue poll: one left pop on the Redis list votes per turn, or a keep-alive SELECT 1 when the list is empty | worker/Program.cs::Program.Main | worker/Program.cs:32 | 100 ms |  |  |
|  | healthcheck of redis |  | docker-compose.yml:60 | 5 s |  | Docker Compose |
|  | healthcheck of db |  | docker-compose.yml:74 | 5 s |  | Docker Compose |
|  | healthcheck of vote: curl -f http://localhost |  | docker-compose.yml:15 | 15 s |  | Docker Compose |
|  | Dependabot updates of the GitHub Actions |  | .github/dependabot.yml:7 | month |  | Dependabot |

### event

| module | what | at | runs_in |
| --- | --- | --- | --- |
| result | Socket.IO connection of a browser: the server answers with message | result/server.js:11 |  |
| result | Socket.IO subscribe: the socket joins the room data.channel; no client of the repository emits it | result/server.js:15 |  |
| result | Socket.IO message, in the page: makes the body visible and starts listening to scores | result/views/app.js:34 |  |
| result | Socket.IO scores, in the page: updates percentages and total | result/views/app.js:12 |  |
| Worker | a vote popped from the Redis list votes | worker/Program.cs:40 |  |
|  | Build Vote: push or pull request to main that touches vote/** or the workflow | .github/workflows/call-docker-build-vote.yaml:6 | Github Actions |
|  | Build Result: push or pull request to main that touches result/** or the workflow | .github/workflows/call-docker-build-result.yaml:6 | Github Actions |
|  | Build Worker: push or pull request to main that touches worker/** or the workflow | .github/workflows/call-docker-build-worker.yaml:6 | Github Actions |
|  | service seed, started only with the Compose profile seed and after vote is healthy | docker-compose.yml:83 | Docker Compose |

### test

| module | what | at | runner |
| --- | --- | --- | --- |
| result | end to end: one vote posted to vote, then the result page must hold «1 vote» | result/tests/tests.sh:10 | phantomjs |

## 10. Routes and their callers

| module | method | path | from | caller | handler | address | resolves_to | sent_by | sent_at |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| vote | POST | / | vote | vote/templates/index.html:17 | vote/app.py::hello | /, the action of the form of the same page |  |  |  |
| vote | POST | / | seed-data | seed-data/generate-votes.sh:4 | vote/app.py::hello | http://vote/ | the Compose service vote, port 80 | ab -p posta: a body file makes ab send POST |  |
| vote | POST | / | seed-data | seed-data/generate-votes.sh:5 | vote/app.py::hello | http://vote/ | the Compose service vote, port 80 | ab -p postb |  |
| vote | POST | / | seed-data | seed-data/generate-votes.sh:6 | vote/app.py::hello | http://vote/ | the Compose service vote, port 80 | ab -p posta |  |
| vote | POST | / | result | result/tests/tests.sh:7 | vote/app.py::hello | http://vote | the service vote of result/docker-compose.test.yml, port 80 |  |  |
| vote | GET | / | Docker Compose healthcheck, inside the vote container | docker-compose.yml:14 | vote/app.py::hello | http://localhost |  |  |  |
| vote | GET | /static/stylesheets/style.css | vote | vote/templates/index.html:10 | vote/app.py:13 | url_for('static', filename='stylesheets/style.css') |  |  |  |
| result | GET | / | result | result/tests/tests.sh:10 | result/server.js:68 | http://result | the service result of result/docker-compose.test.yml, port 80 |  | result/tests/render.js:12 |
| result | GET | /stylesheets/style.css | result | result/views/index.html:10 | result/server.js:68 | /stylesheets/style.css |  |  |  |
| result | GET | /socket.io.js | result | result/views/index.html:39 | result/server.js:68 | socket.io.js, relative to the base /index.html |  |  |  |
| result | GET | /angular.min.js | result | result/views/index.html:40 | result/server.js:68 | angular.min.js, relative to the base /index.html |  |  |  |
| result | GET | /app.js | result | result/views/index.html:41 | result/server.js:68 | app.js, relative to the base /index.html |  |  |  |
| result | GET | /socket.io/ | result | result/views/app.js:2 | result/server.js:7 | io.connect() with no argument: the page's own origin and the default path of Socket.IO |  |  |  |

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| redis | connection to the host redis, database 0, socket timeout 5 s, kept on flask.g for the request | vote/app.py:21 |
| redis | RPUSH votes with the JSON {voter_id, vote} | vote/app.py:37 |
| redis | DNS lookup of the host redis: the worker connects by IPv4 address | worker/Program.cs:127 |
| redis | connection, retried every second on RedisConnectionException | worker/Program.cs:116 |
| redis | LPOP votes, every 100 ms | worker/Program.cs:40 |
| postgresql | connection to the host db, retried every second | worker/Program.cs:78 |
| postgresql | CREATE TABLE IF NOT EXISTS votes, at every connection | worker/Program.cs:100 |
| postgresql | INSERT INTO votes (id, vote) | worker/Program.cs:141 |
| postgresql | UPDATE votes SET vote WHERE id, when the insert fails (the voter already has a row) | worker/Program.cs:146 |
| postgresql | keep-alive SELECT 1, when the list is empty | worker/Program.cs:58 |
| postgresql | connection from the pool to the host db, retried up to 1000 times | result/server.js:27 |
| postgresql | SELECT vote, COUNT(id) FROM votes GROUP BY vote, every second | result/server.js:44 |
| redis | redis-cli ping, the healthcheck of the redis container | healthchecks/redis.sh:6 |
| postgresql | SELECT 1 through psql, the healthcheck of the db container | healthchecks/postgres.sh:17 |
| code.jquery.com | jQuery latest, loaded by the browser over plain http | vote/templates/index.html:29 |
| cdnjs | jquery-cookie 1.4.1, loaded by the browser | vote/templates/index.html:30 |
| BootstrapCDN | the Font Awesome 4.4.0 style sheet, for the check icon of the chosen option | vote/templates/index.html:11 |
| Google Fonts | the Open Sans web font stylesheet, imported by CSS | vote/static/stylesheets/style.css:1 |
| Google Fonts | the Open Sans web font stylesheet, imported by CSS | result/views/stylesheets/style.css:1 |
| dockersamples reusable Docker build workflow | build of the vote image for amd64, arm64 and arm/v7; push to Docker Hub and ghcr.io | .github/workflows/call-docker-build-vote.yaml:26 |
| dockersamples reusable Docker build workflow | build of the result image for amd64, arm64 and arm/v7; push to Docker Hub and ghcr.io | .github/workflows/call-docker-build-result.yaml:26 |
| dockersamples reusable Docker build workflow | build of the worker image for amd64, arm64 and arm/v7; push to Docker Hub and ghcr.io | .github/workflows/call-docker-build-worker.yaml:26 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads | through |
| --- | --- | --- | --- | --- | --- | --- |
| redis/votes | Redis list on the host redis, database 0; each item is the JSON {voter_id, vote} | vote/app.py:37, worker/Program.cs:40 | coda | vote/app.py::hello | worker/Program.cs::Program.Main |  |
| db/votes | postgres table votes (id varchar unique, vote varchar) in the database postgres on the host db; no schema file, the worker creates it | worker/Program.cs:96 | entità | worker/Program.cs::Program.OpenDbConnection, worker/Program.cs::Program.UpdateVote | result/server.js::getVotes | `{"writes": ["worker/Program.cs::Program.Main"], "reads": ["result/server.js::collectVotesFromResult"]}` |
| vote cookies/voter_id | browser cookie, a random hexadecimal number; set again at every response | vote/app.py:46 | entità | vote/app.py::hello | vote/app.py::hello |  |
| seed-data files/posta, postb | two files in /seed of the seed image holding the request bodies vote=a and vote=b, written at image build | seed-data/make-data.py:4, seed-data/make-data.py:9 | filesystem | seed-data/make-data.py | seed-data/generate-votes.sh:4, seed-data/generate-votes.sh:5, seed-data/generate-votes.sh:6 |  |
| db-data | Docker volume mounted at /var/lib/postgresql/data of the db container; an emptyDir in Kubernetes | docker-compose.yml:70, docker-compose.yml:92, docker-stack.yml:20, k8s-specifications/db-deployment.yaml:33 | filesystem |  |  |  |
| result socket.io rooms | in-memory rooms of Socket.IO: a socket joins the room named by a subscribe event; nothing emits to a room | result/server.js:16 | altro | result/server.js:16 |  |  |

## 13. Configuration

| declared_in | key | reads | default |
| --- | --- | --- | --- |
|  | OPTION_A | vote/app.py:9 | Cats |
|  | OPTION_B | vote/app.py:10 | Dogs |
| result/Dockerfile:21 | PORT | result/server.js:9 | 4000 |
| vote/Dockerfile:19 | FLASK_ENV |  |  |
| docker-compose.yml:67, docker-compose.images.yml:53, docker-stack.yml:17, k8s-specifications/db-deployment.yaml:21, result/docker-compose.test.yml:50 | POSTGRES_USER | healthchecks/postgres.sh:5, healthchecks/postgres.sh:6 |  |
| docker-compose.yml:68, docker-compose.images.yml:54, docker-stack.yml:18, k8s-specifications/db-deployment.yaml:23, result/docker-compose.test.yml:51 | POSTGRES_PASSWORD | healthchecks/postgres.sh:7 |  |
|  | POSTGRES_DB | healthchecks/postgres.sh:6 |  |
| worker/Dockerfile:13 | TARGETARCH | worker/Dockerfile:19, worker/Dockerfile:22 |  |
| worker/Dockerfile:14 | BUILDPLATFORM | worker/Dockerfile:11, worker/Dockerfile:15 |  |
| worker/Dockerfile:12 | TARGETPLATFORM | worker/Dockerfile:15 |  |
|  | DOCKERHUB_USERNAME | .github/workflows/call-docker-build-vote.yaml:36, .github/workflows/call-docker-build-result.yaml:36, .github/workflows/call-docker-build-worker.yaml:36 |  |
|  | DOCKERHUB_TOKEN | .github/workflows/call-docker-build-vote.yaml:39, .github/workflows/call-docker-build-result.yaml:39, .github/workflows/call-docker-build-worker.yaml:39 |  |
| docker-compose.yml:54, docker-compose.images.yml:40, docker-stack.yml:9, k8s-specifications/redis-service.yaml:6, result/docker-compose.test.yml:42 | host name redis (a literal, not a variable) | vote/app.py:21, worker/Program.cs:20, worker/Program.cs:37 |  |
| docker-compose.yml:64, docker-compose.images.yml:50, docker-stack.yml:14, k8s-specifications/db-service.yaml:6, result/docker-compose.test.yml:47 | host name db (a literal, not a variable) | worker/Program.cs:19, worker/Program.cs:49, result/server.js:21 |  |
| docker-compose.yml:6, result/docker-compose.test.yml:14 | host name vote (a literal, not a variable) | seed-data/generate-votes.sh:4, seed-data/generate-votes.sh:5, seed-data/generate-votes.sh:6, result/tests/tests.sh:3, result/tests/tests.sh:7 |  |
| result/docker-compose.test.yml:24 | host name result (a literal, not a variable) | result/tests/tests.sh:10 |  |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | whole_system | from_docs | configured_in | ports | needs | note | in_daodan | before | surface | port | port_in | launcher | runner | scope | shell | targets | also_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts |  |  |  | . | docker, compose, up | project | dichiarato | README.md:14 | docker compose up | Builds the images of vote, result and worker and starts the whole system with redis and db. | yes | yes | docker-compose.yml:5 | `[{"service": "vote", "port": 8080, "port_in": "docker-compose.yml:22"}, {"service": "result", "port": 8081, "port_in": "docker-compose.yml:37"}, {"service": "result", "port": 9229, "port_in": "docker-compose.yml:38"}]` | `{"tools": [{"name": "docker compose", "at": "README.md:7"}]}` | vote is built at the stage dev (python app.py) and result starts with nodemon --inspect; the service seed does not start without the profile seed; port 9229 is the Node inspector, published on 127.0.0.1 only. | not measured |  |  |  |  |  |  |  |  |  |  |
| starts |  |  |  | . | docker, stack, deploy, --compose-file, docker-stack.yml, vote | project | dichiarato | README.md:28 | docker stack deploy --compose-file docker-stack.yml vote | Deploys the system as a Docker Swarm stack, from the published images. | yes | yes | docker-stack.yml:7 | `[{"service": "vote", "port": 8080, "port_in": "docker-stack.yml:27"}, {"service": "result", "port": 8081, "port_in": "docker-stack.yml:36"}]` |  | docker swarm init is needed only when there is no swarm yet; vote and worker have two replicas. | not measured | `[{"root": ".", "argv": ["docker", "swarm", "init"], "declared_in": "README.md:22"}]` |  |  |  |  |  |  |  |  |  |
| starts |  |  |  | . | kubectl, create, -f, k8s-specifications/ | project | dichiarato | README.md:38 | kubectl create -f k8s-specifications/ | Creates the Deployments and Services of the system in Kubernetes, in the current namespace. | yes | yes | k8s-specifications/vote-deployment.yaml:2 | `[{"service": "vote", "port": 31000, "port_in": "k8s-specifications/vote-service.yaml:13"}, {"service": "result", "port": 31001, "port_in": "k8s-specifications/result-service.yaml:13"}]` |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| starts | result | Cats vs Dogs -- Result |  | result | node, server.js | project | dichiarato | result/Dockerfile:25 | CMD ["node", "server.js"] | Starts the result server: the page, the Socket.IO channel and the count of the votes every second. |  |  |  |  | `{"services": [{"name": "db", "at": "result/server.js:21"}], "env": [{"name": "PORT", "at": "result/server.js:9"}]}` | In the image it runs under tini (ENTRYPOINT, result/Dockerfile:24); without PORT it listens on 4000; the host db is written in the code. | not measured | `[{"root": "result", "argv": ["npm", "ci"], "declared_in": "result/Dockerfile:15"}]` | web | 80 | result/Dockerfile:21 |  |  |  |  |  |  |
| starts | result | Cats vs Dogs -- Result |  | result | nodemon, --inspect=0.0.0.0, server.js | project | dichiarato | docker-compose.yml:30 | entrypoint: nodemon --inspect=0.0.0.0 server.js | Starts the result server for development: it restarts at every change and opens the Node inspector. |  |  |  |  | `{"services": [{"name": "db", "at": "docker-compose.yml:32"}], "env": [{"name": "PORT", "at": "result/server.js:9"}], "tools": [{"name": "nodemon", "at": "result/Dockerfile:11"}]}` | It is the entrypoint docker-compose.yml puts in place of the image's; port 80 of the container is published as 8081 (docker-compose.yml:37). | not measured | `[{"root": "result", "argv": ["npm", "install", "-g", "nodemon"], "declared_in": "result/Dockerfile:11"}, {"root": "result", "argv": ["npm", "ci"], "declared_in": "result/Dockerfile:15"}]` | web | 80 | result/Dockerfile:21 |  |  |  |  |  |  |
| debug | result | Cats vs Dogs -- Result |  | result | nodemon, --inspect=0.0.0.0, server.js | project | dichiarato | docker-compose.yml:30 | nodemon --inspect=0.0.0.0 server.js | Starts the result server with the Node inspector listening, for a debugger to attach. |  |  |  |  | `{"services": [{"name": "db", "at": "docker-compose.yml:32"}], "tools": [{"name": "nodemon", "at": "result/Dockerfile:11"}]}` | The same line as the development start; the inspector is published on 127.0.0.1:9229 only. | not measured |  | web | 9229 | docker-compose.yml:38 |  |  |  |  |  |  |
| debug | result | Cats vs Dogs -- Result |  | . |  | project | dichiarato | .vscode/launch.json:8 | "name": "Node: Results debugger" | Attaches the VS Code debugger to the Node inspector of the result container. |  |  |  |  | `{"commands": [{"name": "nodemon --inspect=0.0.0.0 server.js", "at": "docker-compose.yml:30"}]}` | remoteRoot is /app, while the working folder of the image is /usr/local/app (result/Dockerfile:8). | not measured |  | web | 9229 | .vscode/launch.json:11 | `{"tool": "vscode", "name": "Node: Results debugger", "type": "node", "request": "attach", "port": 9229, "address": "localhost", "remoteRoot": "/app", "localRoot": "${workspaceFolder}/result"}` |  |  |  |  |  |
| tests | result | Cats vs Dogs -- Result |  | result/tests | /app/tests.sh | project | dichiarato | result/tests/Dockerfile:12 | CMD ["/app/tests.sh"] | Runs the end-to-end test: a vote sent to the vote app must show up in the result page. |  |  |  |  | `{"services": [{"name": "vote", "at": "result/docker-compose.test.yml:8"}, {"name": "result", "at": "result/docker-compose.test.yml:9"}, {"name": "worker", "at": "result/docker-compose.test.yml:10"}, {"name": "redis", "at": "result/docker-compose.test.yml:42"}, {"name": "db", "at": "result/docker-compose.test.yml:47"}], "tools": [{"name": "phantomjs", "at": "result/tests/Dockerfile:9"}, {"name": "curl", "at": "result/tests/Dockerfile:6"}]}` | It is the command of the sut image: the hosts vote and result are the service names of result/docker-compose.test.yml, so it runs only in the network of that file. The only test of the project. | not measured |  | web | 80 | result/docker-compose.test.yml:26 |  | phantomjs | ui |  |  |  |
| tests | result | Cats vs Dogs -- Result | result/tests/tests.sh | result/tests | phantomjs, render.js, http://result, \|, grep, -q, '1 vote' | project | dichiarato | result/tests/tests.sh:10 | phantomjs render.js http://result \| grep -q '1 vote' | Renders the result page with PhantomJS and looks for «1 vote» in its content. |  |  |  |  | `{"services": [{"name": "vote", "at": "result/tests/tests.sh:3"}, {"name": "result", "at": "result/tests/tests.sh:10"}], "tools": [{"name": "phantomjs", "at": "result/tests/Dockerfile:9"}], "files": [{"name": "render.js", "at": "result/tests/render.js:12"}]}` | It is the line of tests.sh that does the test, the condition of an if: before it the script waits for port 80 of vote, sends one vote for b and waits ten seconds. | not measured | `[{"root": "result/tests", "argv": ["curl", "-sS", "-X", "POST", "--data", "vote=b", "http://vote"], "declared_in": "result/tests/tests.sh:7"}, {"root": "result/tests", "argv": ["sleep", "10"], "declared_in": "result/tests/tests.sh:8"}]` | web | 80 | result/docker-compose.test.yml:26 |  | phantomjs | ui | yes |  |  |
| prepares | result |  |  | result | npm, ci | project | dichiarato | result/Dockerfile:15 | RUN npm ci | Installs the dependencies of result from the lockfile. |  |  |  |  | `{"files": [{"name": "package-lock.json", "at": "result/Dockerfile:13"}]}` | A RUN step of the Dockerfile; the same instruction goes on with npm cache clean --force and moves node_modules to /node_modules. | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | result |  |  | result | npm, install, -g, nodemon | project | dichiarato | result/Dockerfile:11 | RUN npm install -g nodemon | Installs nodemon, which the development start of result needs. |  |  |  |  |  | A RUN step of the Dockerfile: nodemon is not among the dependencies of package.json. | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | result |  |  | result/tests | yarn, global, add, phantomjs-prebuilt | project | dichiarato | result/tests/Dockerfile:9 | RUN yarn global add phantomjs-prebuilt | Installs PhantomJS, the headless browser of the end-to-end test. |  |  |  |  |  | A RUN step of the test image (node:8.9-slim): PhantomJS is in no manifest. | not measured |  |  |  |  |  |  |  |  |  |  |
| starts | vote | Cats vs Dogs! |  | vote | gunicorn, app:app, -b, 0.0.0.0:80, --log-file, -, --access-logfile, -, --workers, 4, --keep-alive, 0 | project | dichiarato | vote/Dockerfile:32 | CMD ["gunicorn", "app:app", "-b", "0.0.0.0:80" | Starts the vote app with gunicorn, four workers, on port 80. |  |  |  |  | `{"services": [{"name": "redis", "at": "vote/app.py:21"}]}` | It is the command of the final stage of the image, the one of the published images; the host redis is written in the code and is needed only when a vote arrives. | not measured | `[{"root": "vote", "argv": ["pip", "install", "--no-cache-dir", "-r", "requirements.txt"], "declared_in": "vote/Dockerfile:14"}]` | web | 80 | vote/Dockerfile:32 |  |  |  |  |  |  |
| starts | vote | Cats vs Dogs! |  | vote | python, app.py | project | dichiarato | vote/Dockerfile:20 | CMD ["python", "app.py"] | Starts the vote app with Flask's development server, in debug, on port 80. |  |  | docker-compose.yml:9 |  | `{"services": [{"name": "redis", "at": "docker-compose.yml:11"}]}` | It is the command of the stage dev, which docker-compose.yml chooses with target: dev; the stage sets FLASK_ENV=development with an ENV instruction (vote/Dockerfile:19), which no line of the project reads; port 80 of the container is published as 8080 (docker-compose.yml:22). | not measured | `[{"root": "vote", "argv": ["pip", "install", "--no-cache-dir", "-r", "requirements.txt"], "declared_in": "vote/Dockerfile:14"}, {"root": "vote", "argv": ["pip", "install", "watchdog"], "declared_in": "vote/Dockerfile:18"}]` | web | 80 | vote/app.py:51 |  |  |  |  |  |  |
| prepares | vote |  |  | vote | pip, install, --no-cache-dir, -r, requirements.txt | project | dichiarato | vote/Dockerfile:14 | RUN pip install --no-cache-dir -r requirements.txt | Installs Flask, Redis and gunicorn, with no pinned versions. |  |  |  |  |  | A RUN step of the Dockerfile, shared by the two stages. | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | vote |  |  | vote | pip, install, watchdog | project | dichiarato | vote/Dockerfile:18 | RUN pip install watchdog | Installs watchdog, for the reload of the development server when a file changes. |  |  |  |  |  | A RUN step of the stage dev only. | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | Worker |  |  | worker | dotnet, publish, -c, release, -o, /app, -a, $TARGETARCH, --self-contained, false, --no-restore | project | dichiarato | worker/Dockerfile:22 | RUN dotnet publish -c release -o /app -a $TARGETARCH --self-contained false --no-restore | Compiles and publishes the worker to /app for the target architecture. |  |  |  |  | `{"tools": [{"name": "dotnet sdk 7.0", "at": "worker/Dockerfile:11"}], "env": [{"name": "TARGETARCH", "at": "worker/Dockerfile:13"}]}` | A RUN step of the stage build of the Dockerfile; TARGETARCH is an argument Docker sets by itself. | not measured | `[{"root": "worker", "argv": ["dotnet", "restore", "-a", "$TARGETARCH"], "declared_in": "worker/Dockerfile:19"}]` |  |  |  |  |  |  | yes |  |  |
| builds | Worker |  |  | worker | docker, buildx, build, --platform, linux/arm64/v8, . | project | dichiarato | worker/Dockerfile:8 | docker buildx build --platform "linux/arm64/v8" . | Builds the image of the worker for a platform other than the machine's. |  | yes | worker/Dockerfile:11 |  |  | It is the example of a comment of the Dockerfile, for 64-bit ARM: the platform is an example, not a value of the project. | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | Worker |  |  | worker | dotnet, restore, -a, $TARGETARCH | project | dichiarato | worker/Dockerfile:19 | RUN dotnet restore -a $TARGETARCH | Downloads the NuGet packages of the worker. |  |  |  |  | `{"tools": [{"name": "dotnet sdk 7.0", "at": "worker/Dockerfile:11"}], "env": [{"name": "TARGETARCH", "at": "worker/Dockerfile:13"}]}` | A RUN step of the Dockerfile, run with only the .csproj file copied. | not measured |  |  |  |  |  |  |  | yes |  |  |
| starts | Worker |  |  | worker | dotnet, Worker.dll | project | dichiarato | worker/Dockerfile:28 | ENTRYPOINT ["dotnet", "Worker.dll"] | Starts the worker, which moves the votes from the Redis list to the Postgres table. |  |  |  |  | `{"services": [{"name": "db", "at": "worker/Program.cs:19"}, {"name": "redis", "at": "worker/Program.cs:20"}], "commands": [{"name": "dotnet publish", "at": "worker/Dockerfile:22"}], "files": [{"name": "Worker.dll", "at": "worker/Dockerfile:27"}], "tools": [{"name": "dotnet runtime 7.0", "at": "worker/Dockerfile:25"}]}` | Worker.dll exists only after the publish, in /app of the image; no port: the worker does not listen; it waits for db and redis, retrying every second. | not measured |  |  |  |  |  |  |  |  |  |  |
| starts | seed-data |  |  | seed-data | /seed/generate-votes.sh | project | dichiarato | seed-data/Dockerfile:16 | CMD ["/seed/generate-votes.sh"] | Sends 3000 votes to the vote app with Apache Bench, 2000 for a and 1000 for b, and ends. |  |  |  |  | `{"services": [{"name": "vote", "at": "seed-data/generate-votes.sh:4"}], "tools": [{"name": "ab", "at": "seed-data/Dockerfile:6"}], "files": [{"name": "posta", "at": "seed-data/make-data.py:9"}, {"name": "postb", "at": "seed-data/make-data.py:4"}]}` | It is the command of the seed image; the host vote is the name of the Compose service. | not measured | `[{"root": "seed-data", "argv": ["python", "make-data.py"], "declared_in": "seed-data/Dockerfile:14"}]` |  |  |  |  |  |  |  |  |  |
| prepares | seed-data |  | seed-data/generate-votes.sh | seed-data | ab, -n, 1000, -c, 50, -p, posta, -T, application/x-www-form-urlencoded, http://vote/ | project | dichiarato | seed-data/generate-votes.sh:4 | ab -n 1000 -c 50 -p posta -T "application/x-www-form-urlencoded" http://vote/ | Sends 1000 votes for option a to the vote app, 50 at a time. |  |  |  |  | `{"services": [{"name": "vote", "at": "seed-data/generate-votes.sh:4"}], "tools": [{"name": "ab", "at": "seed-data/Dockerfile:6"}], "files": [{"name": "posta", "at": "seed-data/make-data.py:9"}]}` | A line of the script of the seed container, written twice: 2000 votes for a. | not measured |  |  |  |  |  |  |  |  | vote, Worker, result | seed-data/generate-votes.sh:6 |
| prepares | seed-data |  | seed-data/generate-votes.sh | seed-data | ab, -n, 1000, -c, 50, -p, postb, -T, application/x-www-form-urlencoded, http://vote/ | project | dichiarato | seed-data/generate-votes.sh:5 | ab -n 1000 -c 50 -p postb -T "application/x-www-form-urlencoded" http://vote/ | Sends 1000 votes for option b to the vote app, 50 at a time. |  |  |  |  | `{"services": [{"name": "vote", "at": "seed-data/generate-votes.sh:5"}], "tools": [{"name": "ab", "at": "seed-data/Dockerfile:6"}], "files": [{"name": "postb", "at": "seed-data/make-data.py:4"}]}` | A line of the script of the seed container. | not measured |  |  |  |  |  |  |  |  | vote, Worker, result |  |
| prepares | seed-data |  |  | . | docker, compose, --profile, seed, up, -d | project | dichiarato | docker-compose.yml:80 | docker compose --profile seed up -d | Seeds the system with test votes: it also starts the service seed, which runs once. |  | yes | docker-compose.yml:83 |  | `{"services": [{"name": "vote", "at": "docker-compose.yml:85"}]}` | The command is in a comment of the Compose file; it also starts the other services in the background, and seed starts once vote is healthy. | not measured |  |  |  |  |  |  |  |  | vote, Worker, result |  |
| prepares | seed-data |  |  | seed-data | python, make-data.py | project | dichiarato | seed-data/Dockerfile:14 | RUN python make-data.py | Writes the files posta and postb, the request bodies that ab sends. |  |  |  |  |  | A RUN step of the Dockerfile: the two files are made while the image is built. | not measured |  |  |  |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | whole_system | rests_on | ports | in_daodan | runner | scope | note | surface | before | needs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts |  |  | . | docker, compose, -f, docker-compose.images.yml, up | proposal | proposto | Starts the whole system from the images published on Docker Hub, building nothing. | The file declares the same system with the images already published and says what it is for, but no file writes the command that uses it. | yes | docker-compose.images.yml:1, docker-compose.images.yml:9, docker-compose.images.yml:14, docker-compose.images.yml:25 | `[{"service": "vote", "port": 8080, "port_in": "docker-compose.images.yml:14"}, {"service": "result", "port": 8081, "port_in": "docker-compose.images.yml:25"}]` | not measured |  |  |  |  |  |  |
| tests |  |  | result | docker, compose, -f, docker-compose.test.yml, up, --build, --exit-code-from, sut | proposal | proposto | Starts vote, result, worker, redis and db and the test container, and ends with the outcome of tests.sh. | The test Compose file declares the service sut and the whole system around it, but no file of the project writes the command that runs it: the Compose command that starts the services and returns the outcome of sut is the proposal. | yes | result/docker-compose.test.yml:5, result/docker-compose.test.yml:6, result/tests/Dockerfile:12, result/tests/tests.sh:10 |  | not measured | phantomjs | ui | Here vote is built at the final stage (gunicorn) and db is postgres:9.4. |  |  |  |
| debug | vote | Cats vs Dogs! | vote | python, -m, debugpy, --listen, 0.0.0.0:5678, app.py | proposal | proposto | Starts the vote app under debugpy, waiting for a debugger on port 5678. | The project declares no debug for the Python app: the proposal is the development start (python app.py) under debugpy, the documented convention of the runtime; port 5678 is debugpy's default, no file writes it. |  | vote/Dockerfile:20, vote/app.py:51, vote/requirements.txt:1 |  | not measured |  |  | debugpy is not among the dependencies; app.run has debug=True, so the Werkzeug reloader restarts the program in a child process; the page stays on port 80 (vote/app.py:51). | web | `[{"root": "vote", "argv": ["pip", "install", "debugpy"]}]` | `{"services": [{"name": "redis", "at": "vote/app.py:21"}]}` |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| OPTION_A | The name of the first option in the vote page; no file of the project sets it. | no | vote | starts | vote/app.py:9 | no | vote/app.py:9 |  |
| OPTION_B | The name of the second option in the vote page; no file of the project sets it. | no | vote | starts | vote/app.py:10 | no | vote/app.py:10 |  |
| PORT | The port the result server listens on: 80 in the image, 4000 when it is not set. | no | result | starts, debug, tests | result/server.js:9 | no | result/server.js:9 | `[{"where": "dockerfile", "at": "result/Dockerfile:21", "how": "literal"}]` |
| POSTGRES_USER | The user of the database, read by the db container and by its health check; the worker and result have it written in the code. | no |  | starts, tests | healthchecks/postgres.sh:5, healthchecks/postgres.sh:6 | no | healthchecks/postgres.sh:5 | `[{"where": "compose", "at": "docker-compose.yml:67", "how": "literal"}, {"where": "compose", "at": "docker-compose.images.yml:53", "how": "literal"}, {"where": "compose", "at": "docker-stack.yml:17", "how": "literal"}, {"where": "compose", "at": "result/docker-compose.test.yml:50", "how": "literal"}, {"where": "deployment", "at": "k8s-specifications/db-deployment.yaml:21", "how": "literal"}]` |
| POSTGRES_PASSWORD | The password of the database, read by the db container and by its health check; it must be the one the worker and result have written in the code. | yes |  | starts, tests | healthchecks/postgres.sh:7 | yes |  | `[{"where": "compose", "at": "docker-compose.yml:68", "how": "literal"}, {"where": "compose", "at": "docker-compose.images.yml:54", "how": "literal"}, {"where": "compose", "at": "docker-stack.yml:18", "how": "literal"}, {"where": "compose", "at": "result/docker-compose.test.yml:51", "how": "literal"}, {"where": "deployment", "at": "k8s-specifications/db-deployment.yaml:23", "how": "literal"}]` |
| POSTGRES_DB | The name of the database for the health check of db; when it is not set the user's name is used. | no |  | starts | healthchecks/postgres.sh:6 | no | healthchecks/postgres.sh:6 |  |
| TARGETARCH | The architecture the worker is compiled for: a build argument the Dockerfile declares with no value (worker/Dockerfile:13) and Docker BuildKit fills by itself. | no | Worker | builds, prepares | worker/Dockerfile:19, worker/Dockerfile:22 | yes |  |  |
| BUILDPLATFORM | The platform of the building machine, on which the stage build of the worker image runs: an argument declared with no value (worker/Dockerfile:14), which Docker BuildKit fills by itself. | no | Worker | builds | worker/Dockerfile:11, worker/Dockerfile:15 | yes |  |  |
| TARGETPLATFORM | The target platform, only printed during the build of the worker: an argument declared with no value (worker/Dockerfile:12), which Docker BuildKit fills by itself. | no | Worker | builds | worker/Dockerfile:15 | no |  |  |
| DOCKERHUB_USERNAME | The Docker Hub user the reusable workflow publishes the images with: a secret of the repository, passed by the three workflows. | yes |  | release | .github/workflows/call-docker-build-vote.yaml:36, .github/workflows/call-docker-build-result.yaml:36, .github/workflows/call-docker-build-worker.yaml:36 | yes |  | `[{"where": "ci", "at": ".github/workflows/call-docker-build-vote.yaml:36", "how": "secret"}, {"where": "ci", "at": ".github/workflows/call-docker-build-result.yaml:36", "how": "secret"}, {"where": "ci", "at": ".github/workflows/call-docker-build-worker.yaml:36", "how": "secret"}]` |
| DOCKERHUB_TOKEN | The Docker Hub token for the publication of the images: a secret of the repository, passed by the three workflows. | yes |  | release | .github/workflows/call-docker-build-vote.yaml:39, .github/workflows/call-docker-build-result.yaml:39, .github/workflows/call-docker-build-worker.yaml:39 | yes |  | `[{"where": "ci", "at": ".github/workflows/call-docker-build-vote.yaml:39", "how": "secret"}, {"where": "ci", "at": ".github/workflows/call-docker-build-result.yaml:39", "how": "secret"}, {"where": "ci", "at": ".github/workflows/call-docker-build-worker.yaml:39", "how": "secret"}]` |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| seed-data is not among the packages | it has no manifest: it is a unit only because docker-compose.yml builds it as the service seed (docker-compose.yml:82); its files belong to the node Vote seeder |
| what the reusable workflow dockersamples/.github/.github/workflows/reusable-docker-build.yaml@main does (the build steps, the publication, the tags) | it is outside the repository: the three workflows only call it. The two arrows to Docker Hub and ghcr.io cite what the project declares (dockerhub-enable, ghcr-enable, image-names), not the step that publishes; a comment of the workflow says pull requests build without publishing |
| who runs result/docker-compose.test.yml and result/tests | no workflow, script or document of the repository starts it: the service sut follows the convention of Docker Hub's automated tests, which the repository does not configure |
| the route GET / of result/server.js:70 is never reached | express.static is mounted before it (line 68) and answers / with views/index.html; the route also uses path, which no line requires: if it were reached it would throw |
| the Socket.IO event subscribe (result/server.js:15) has no arrow | the server listens to it and puts the socket in a room, but result/views/app.js never emits it and the scores are emitted to every socket |
| jQuery (code.jquery.com), jquery-cookie (cdnjs.cloudflare.com), Font Awesome (maxcdn.bootstrapcdn.com) and Google Fonts (fonts.googleapis.com), loaded by the vote page (vote/templates/index.html:11, 29, 30; vote/static/stylesheets/style.css:1) and the result page (result/views/stylesheets/style.css:1), are not nodes | they are libraries and fonts served by a CDN, that is static assets of the pages, not services the system exchanges data with; they are among the externals of graph.json |
| the reconnect branch of the worker (worker/Program.cs:46-50) does not write the vote it has just popped from the queue | when the connection to Postgres is not open the worker reopens it and goes on: that vote is lost. It is a fact of the code, not an arrow |
| README.md:61 says a later vote from the same browser is not registered | the code does the opposite: the worker updates the row (worker/Program.cs:145) and the page says the vote can be changed (vote/templates/index.html:22). The map follows the code |
| .vscode | tooling: a debug configuration that attaches to the Node inspector on port 9229; it is in commands.json |
| .github/dependabot.yml and .github/ISSUE_TEMPLATE | tooling and documentation of the repository: the first is cited by the Dependabot flow, the second is the issue template |
| README.md, LICENSE, MAINTAINERS, architecture.excalidraw.png, .gitignore, .gitattributes | documentation and repository files; the architecture picture is binary and was not opened |
| result/views/angular.min.js and result/views/socket.io.js | copies of AngularJS 1.4.14 and of the Socket.IO 4.7.2 client kept in the repository: code of others, members of the screen only because the page loads them |
| on which platform a real installation runs | the repository describes three ways (Compose, Swarm, Kubernetes) and does not say which is in use: the nodes of the three applications name them all in on |
| user and password of Postgres | they are written in the code (worker/Program.cs, result/server.js) and in the deployment files as the variables POSTGRES_USER and POSTGRES_PASSWORD: the lines that hold them are cited only for the host name, the values are never copied |

### Of the graph

| what | class |
| --- | --- |
| the host of every connection is a literal in the code (redis, db) or in a script (vote, result): no environment variable or configuration file carries it, and it resolves only because the Compose service, the Swarm service and the Kubernetes Service have the same name | address_hardcoded |
| vote, worker and result never call each other: vote pushes to the Redis list votes, the worker pops it and writes the Postgres table votes, result counts that table. The only links are the list and the table, read as string literals in three languages | link_through_store |
| the item of the list is JSON built in Python ({'voter_id', 'vote'}) and read in C# into an anonymous type with the same two names; the columns are id and vote: the same vote under three shapes, joined by field names only | link_through_store |
| vote and result both offer GET /, and the test script calls http://vote and http://result: a call joins a route only by its host, which is a service name; joining by method and path alone links the wrong service | forbidden_link |
| seed-data posts with ab -p: the method POST is implied by the body file and is not written; the body is in the files posta and postb that make-data.py writes while the image is built | indirect_call |
| result/server.js:70 declares GET / after express.static (line 68), which already answers / with views/index.html: the declared handler is never reached, and it uses path, which is not required anywhere | dead_code |
| result/server.js:15 listens to the Socket.IO event subscribe and joins a room, but result/views/app.js never emits subscribe and scores goes to every socket | dead_code |
| method-override and stoppable are dependencies of result/package.json that no file requires; cookie-parser and express.urlencoded are mounted and no route reads a cookie or a body | unused_dependency |
| the handlers of result are anonymous functions (the route, the Socket.IO listeners, the retry callbacks): they are cited by line | anonymous_handler |
| the Socket.IO path /socket.io/ is the library's default: no line of the server or of the page writes it | framework_wiring |
| Flask serves vote/static at /static by itself and finds templates/index.html by name: neither path is written as a route | framework_wiring |
| vote/requirements.txt names Flask, Redis and gunicorn with no version and there is no lockfile; Worker.csproj pins three packages and has no packages.lock.json; only result has a lockfile | no_lockfile |
| jQuery, jquery-cookie and Font Awesome come from CDN URLs in vote/templates/index.html, and Open Sans comes from Google Fonts in vote/static/stylesheets/style.css:1 and result/views/stylesheets/style.css:1; nodemon (npm install -g), watchdog (pip install in the dev stage), tini and curl (apt), phantomjs-prebuilt (yarn global add) and ab (apache2-utils) are installed by Dockerfile lines, not by a manifest | undeclared_dependency |
| result/views/angular.min.js (AngularJS 1.4.14) and result/views/socket.io.js (Socket.IO client 4.7.2) are checked-in copies; socket.io in package.json is the server | vendored |
| the three workflows only call dockersamples/.github/.github/workflows/reusable-docker-build.yaml@main: the build and push steps, their actions and versions are outside the repository | outside_repository |
| nothing in the repository runs result/docker-compose.test.yml: the sut service follows the Docker Hub automated-test convention; it also runs postgres:9.4 while every other file runs postgres:15-alpine, and its test image is node:8.9-slim | not_run |
| docker-compose.yml builds vote with target dev (python app.py, Flask debug, watchdog) and overrides result's entrypoint with nodemon --inspect; the published images run gunicorn and node server.js behind tini: what starts depends on the file used | build_variant |
| docker-compose.yml mounts ./vote and ./result over /usr/local/app: the code that runs in development is the working tree, and result's node_modules are moved to /node_modules in the image for that reason | note |
| .vscode/launch.json attaches to localhost:9229 with remoteRoot /app, while the image's WORKDIR is /usr/local/app | note |
| worker/Program.cs:46-50: when the Postgres connection is not open the worker reconnects and does not write the vote it has just popped; the vote is lost | note |
| the user and password of Postgres are literals in worker/Program.cs and result/server.js and values of POSTGRES_USER and POSTGRES_PASSWORD in the deployment files: cited by line, never copied | secret_in_source |
| README.md:61 says a second vote from the same browser is not registered; the code updates the row (worker/Program.cs:145) and the page says the vote can be changed | docs_disagree |
| run_and_observe needs redis and db up under those host names before vote, worker or result do anything; the worker and result wait and retry until they answer | needs_services |
| base images, npm, PyPI, NuGet, apt and yarn packages are fetched while the images are built: the registries are not listed among the externals, except the two the files name (Docker Hub, mcr.microsoft.com) | not_modelled |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| vote | vote has no tests | no test file in the folder vote and no runner among the dependencies; the end-to-end test that sends it a vote belongs to result | no_tests |
| Worker | the worker has no tests | worker holds only Program.cs and Worker.csproj: no test project | no_tests |
| seed-data | seed-data has no tests | two scripts and a Dockerfile, no test file | no_tests |
| result | result has only the end-to-end test of result/tests | no test of the code of server.js or of views/app.js | no_unit_tests |
| result | the script test of result/package.json (line 7) is not a test | it is npm's placeholder, which prints an error and exits with 1: it runs no test | not_established |
| vote | no test opens the screen Cats vs Dogs! | the end-to-end test sends the vote with curl (result/tests/tests.sh:7) and opens only the result page with the browser | no_ui_tests |
| Worker | no debug declared for the worker | no debug configuration, and for .NET attaching to a process is not one of the command-line conventions the brief lists | no_debug |
| seed-data | no debug for seed-data | it is a shell script that calls ab: there is no program to attach to | no_debug |
|  | no CI command: the three workflows have no run steps | they call the reusable workflow dockersamples/.github/.github/workflows/reusable-docker-build.yaml@main with the context, the image names, the tags and the platforms: the build and push commands are outside the repository | outside_repository |
|  | the health checks /healthchecks/redis.sh, /healthchecks/postgres.sh and curl -f http://localhost (docker-compose.yml:59, 73, 14), and kubectl delete -f k8s-specifications/ (README.md:46) | they are commands declared for the whole system, of no module, that do not test, start, build, prepare or debug: Docker runs the first ones inside the containers, the last one removes the deployment from Kubernetes | other_kind |
|  | no start of vote, result or worker outside the containers | the hosts redis and db are written in the code and no variable changes them: outside a network where those names resolve the worker and result keep waiting and vote records no vote, so no local start without Docker is proposed | no_start_outside_containers |
| result | which Node and which Postgres the end-to-end test is meant to run on | the test image is node:8.9-slim with PhantomJS and its db is postgres:9.4, while result runs on node:18-slim and the system on postgres:15-alpine | not_established |
| vote | FLASK_ENV=development, set by the stage dev (vote/Dockerfile:19), is not among the variables | no line of the project reads it: Flask would, and its version is not pinned; app.run has debug=True anyway | not_established |
|  | the user and the password of Postgres are written as literals in the programs and deployment files | the worker (worker/Program.cs:19, 49) and result (result/server.js:21) hardcode them in the connection strings, and the compose/deployment files set literal POSTGRES_PASSWORD values (docker-compose.yml:68, docker-compose.images.yml:54, docker-stack.yml:18, k8s-specifications/db-deployment.yaml:23, result/docker-compose.test.yml:51): changing POSTGRES_USER or POSTGRES_PASSWORD breaks the connections | secret_in_source |
|  | no login: logins is empty | the two pages open without credentials; the voter is known only by the cookie voter_id (vote/app.py:26) | no_login |
