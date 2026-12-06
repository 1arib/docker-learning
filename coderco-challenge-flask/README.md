# Distributed Visit Tracker

A containerised, horizontally scalable web application built using Flask, Redis, NGINX and Docker Compose.

Developed as part of my CoderCo DevOps learning journey, this project demonstrates practical implementation of containerisation, service discovery, distributed application architecture, persistent storage and load balancing.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Application logic |
| Flask | Web application framework |
| Redis | Shared application state and data persistence |
| Docker | Application containerisation |
| Docker Compose | Multi-container management and scaling |
| NGINX | Reverse proxy and load balancing |
| Git & GitHub | Version control |

## Key Features

- Multi-container application architecture.
- Multi-stage Docker builds.
- Horizontal scaling across multiple Flask replicas.
- Round-robin load balancing using NGINX.
- Internal container communication using Docker DNS.
- Shared application state using Redis.
- Persistent storage using Docker named volumes and AOF.
- Environment-based application configuration.

## System Architecture

```text
                 Client / Browser
                        |
                  localhost:5001
                        |
                 NGINX (Port 80)
                        |
              Round-Robin Load Balancing
                        |
          +-------------+-------------+
          |             |             |
       Flask 1       Flask 2       Flask 3
       :5001         :5001         :5001
          |             |             |
          +-------------+-------------+
                        |
                  Redis (:6379)
                        |
                 Persistent Volume
                  my-storage:/data
```

NGINX acts as the single entry point for incoming HTTP requests, distributing traffic across three Flask replicas. Each replica communicates with the same Redis instance, ensuring that the visit counter remains consistent regardless of which container handles the request.

Only NGINX publishes a port to the host machine. Flask and Redis communicate internally through the Docker Compose network.

## Project Structure

```text
coderco-challenge-flask/
├── flask/
│   ├── app.py
│   └── Dockerfile
├── redis/
│   └── Dockerfile
├── nginx/
│   ├── Dockerfile
│   └── nginx.conf
├── screenshots/
│   ├── container-architecture.png
│   ├── nginx-load-balancing.png
│   ├── redis-before.png
│   ├── redis-after.png
│   ├── shared-redis-state.png
│   └── working-application.png
├── docker-compose.yml
└── README.md
```

## Technical Implementation

### Multi-Stage Docker Builds

The Flask application uses a multi-stage Dockerfile to separate dependency installation from the final runtime environment.

Application source code and installed Python dependencies are copied from the build stage into the final stage.

This demonstrates the separation of build-time and runtime environments, a technique that can reduce image size by excluding unnecessary build-time dependencies.

### Docker Networking and Service Discovery

All services communicate through a shared Docker Compose network.

Docker's internal DNS resolves service names into container IP addresses, removing the need to hardcode IP addresses that may change when containers are recreated.

Each Flask replica operates within its own network namespace, allowing all three replicas to listen on port 5001 without conflicts.

NGINX publishes host port 5001 and forwards incoming traffic to its internal port 80.

### Horizontal Scaling and Load Balancing

Docker Compose creates multiple Flask replicas from the same application image.

NGINX resolves the Flask service name and distributes incoming requests across the available replicas using its default round-robin load-balancing algorithm.

This allows the application layer to scale horizontally while maintaining a single entry point for clients.

### Redis Shared State

Instead of maintaining independent counters within each Flask container, all replicas use a shared Redis instance.

The application uses the atomic Redis `INCR` operation to increment the visit counter.

This ensures consistent counter updates across multiple application replicas.

### Redis Data Persistence

Redis stores its live dataset in memory.

Append-Only File (AOF) persistence is enabled to record write operations to disk.

A named Docker volume is mounted at `/data`:

```yaml
volumes:
  - my-storage:/data
```

The named volume retains persistence files independently of the container lifecycle, allowing Redis to reconstruct its dataset after container removal and recreation.

### Environment Variables

Redis connection details are configured through Docker Compose:

```yaml
environment:
  - REDIS_HOST=redis
  - REDIS_PORT=6379
```

This separates application code from deployment configuration.

The same Flask image can therefore be reused across different environments without rebuilding it when connection details change.

## Getting Started

### Prerequisites

- Docker
- Docker Compose
- Git

### Build and Run

Navigate to the project directory and execute:

```bash
docker compose up --build -d --scale web=3
```

Verify that all containers are running:

```bash
docker compose ps
```

The application runs five containers:

- Three Flask application replicas.
- One NGINX reverse proxy and load balancer.
- One Redis database.

![Container Architecture](screenshots/container-architecture.png)

### Application Endpoints

| Endpoint | Description |
|---|---|
| http://localhost:5001/ | Displays a welcome message |
| http://localhost:5001/count | Increments and displays the shared visit counter |

![Working Application](screenshots/working-application.png)

## Testing and Validation

### Test 1 — Shared Application State

Nine consecutive HTTP requests were sent to the application using:

```bash
for i in {1..9}; do
    curl http://localhost:5001/count
    echo
done
```

The visit counter increased consistently from 62 to 70, demonstrating that the Flask replicas share a single Redis counter rather than maintaining independent application state.

![Shared Redis State](screenshots/shared-redis-state.png)

### Test 2 — NGINX Load Balancing

Flask container logs were monitored using:

```bash
docker compose logs -f web
```

The logs confirmed that incoming requests were distributed evenly across all three Flask replicas.

| Flask Replica | Requests Handled | Distribution |
|---|---:|---:|
| web-1 | 3 | 33.3% |
| web-2 | 3 | 33.3% |
| web-3 | 3 | 33.3% |
| **Total** | **9** | **100%** |

All nine requests returned HTTP status code `200 OK`.

The observed request sequence was:

```text
web-1 → web-3 → web-2
web-1 → web-3 → web-2
web-1 → web-3 → web-2
```

This demonstrates successful round-robin load balancing.

![NGINX Load Balancing](screenshots/nginx-load-balancing.png)

### Test 3 — Redis Data Persistence

To validate persistent storage, the Redis counter was retrieved directly before removing the application containers.

```bash
docker compose exec redis redis-cli GET visits
```

The counter returned a value of 70.

**Before container removal:**

![Redis Before Container Removal](screenshots/redis-before.png)

All application containers and the Compose network were then removed:

```bash
docker compose down
```

The removal was verified using:

```bash
docker compose ps
```

The application was subsequently recreated:

```bash
docker compose up -d --scale web=3
```

The Redis counter was retrieved again:

```bash
docker compose exec redis redis-cli GET visits
```

**After container recreation:**

![Redis After Container Recreation](screenshots/redis-after.png)

| Test Stage | Counter Value |
|---|---:|
| Before container removal | 70 |
| After container recreation | 70 |
| Data lost | 0 |

**Result: Passed**

Redis successfully recovered the previous counter value after all five containers were removed and recreated, demonstrating persistent storage using AOF and Docker named volumes.

### Test Results Summary

| Test | Result |
|---|---|
| Multi-container deployment | Passed |
| Horizontal scaling | Passed |
| Application functionality | Passed |
| Shared Redis state | Passed |
| Round-robin load balancing | Passed |
| Data persistence across container recreation | Passed |

## Stopping the Application

To stop and remove the application containers while retaining persistent data:

```bash
docker compose down
```

To remove the containers and persistent volumes:

```bash
docker compose down -v
```

**Warning:** Removing the named volume permanently deletes the persisted visit counter.

## Key Learning Outcomes

Through this project, I developed practical experience in:

- Building and managing Docker images and containers.
- Writing multi-stage Dockerfiles.
- Managing multi-container applications using Docker Compose.
- Understanding Docker networking and service discovery.
- Differentiating internal container ports from published host ports.
- Implementing reverse proxies and load balancing.
- Horizontally scaling stateless application replicas.
- Managing shared application state using Redis.
- Implementing persistent storage using AOF and named volumes.
- Separating application code from deployment configuration.
- Troubleshooting build-time and runtime failures.
- Validating infrastructure functionality through practical testing.

## Current Limitations

This project is currently designed as a local DevOps learning environment rather than a production deployment.

The application uses Flask's development server, while NGINX and Redis operate as single instances. Additional reliability, security and monitoring improvements would be required for a production environment.

## Future Development Roadmap

This project will continue to evolve as I progress through my DevOps learning journey.

### Phase 1 — Containerisation

- [x] Dockerise Flask and Redis.
- [x] Implement multi-stage Docker builds.
- [x] Configure Docker Compose.
- [x] Implement persistent storage.
- [x] Configure environment variables.
- [x] Implement horizontal scaling.
- [x] Configure NGINX load balancing.
- [x] Validate application functionality.

### Phase 2 — AWS Cloud Deployment

- [ ] Deploy the containerised application to AWS.
- [ ] Explore AWS container