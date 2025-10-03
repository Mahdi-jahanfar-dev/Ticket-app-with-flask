# Ticket‑App with Flask

A simple ticketing application built with Flask. Users authenticate via JWT, and the whole project is containerized and runnable via Docker Compose.

## Features

- User registration & login with **JWT (JSON Web Tokens)** authentication
- Create, read, update, delete (CRUD) tickets
- Dockerized: each component runs in its own container
- Orchestrated via **docker-compose** for easy setup

## Architecture / Tech Stack

- Backend: Python + Flask
- Authentication: JWT
- Containerization: Docker, Docker Compose
- Wait-for-it (or similar script) to ensure services start in proper order

## Repository Structure

```
.
├── app/
│   ├── __init__.py
│   ├── models.py
│   ├── routes.py
│   └── …
├── app.py
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── wait-for-it.sh
├── .env
└── README.md
```

- `app/` — the Flask application code (models, routes, etc.)
- `app.py` — entry point for the Flask app
- `Dockerfile` — Docker image definition for the Flask service
- `docker-compose.yml` — defines the services and how they connect
- `wait-for-it.sh` — helper script to wait for dependent services (e.g., database) before starting
- `.env` — environment variables (e.g. secret keys, database URL)
- `requirements.txt` — Python dependencies

## Prerequisites

- Docker installed
- Docker Compose installed

## Getting Started

1. **Clone this repository**
   ```bash
   git clone https://github.com/Mahdi-jahanfar-dev/Ticket-app-with-flask.git
   cd Ticket-app-with-flask
   ```

2. **Create `.env` file**
   Copy `.env.example` (if exists) or create `.env` containing necessary variables, e.g.:
   ```
   FLASK_ENV=development
   SECRET_KEY=your_secret_key
   JWT_SECRET_KEY=your_jwt_secret
   DATABASE_URL=postgres://user:password@db:5432/ticketdb
   ```

3. **Build and run with Docker Compose**
   ```bash
   docker-compose up --build
   ```

   This will build the Docker images and start all services (Flask app, database, etc.).

4. **Access the application**
   By default, the Flask app may run on `http://localhost:5000` (or another port you’ve configured). Use an API client (e.g. Postman) or frontend (if any) to register, log in, and manage tickets.

## API Endpoints (example)

Here are sample endpoints you might have (adjust as per your implementation):

| Method | Endpoint       | Description                        |
|--------|----------------|------------------------------------|
| POST   | /register      | Register a new user                |
| POST   | /login         | Log in and obtain JWT              |
| GET    | /tickets       | Get list of tickets (auth required)|
| POST   | /tickets       | Create a new ticket                |
| GET    | /tickets/<id>  | Get details of a ticket            |
| PUT    | /tickets/<id>  | Update a ticket                    |
| DELETE | /tickets/<id>  | Delete a ticket                    |

Authentication: Most of these routes require including JWT in the `Authorization: Bearer <token>` HTTP header.

## Environment Variables

| Variable         | Purpose                                 |
|------------------|------------------------------------------|
| `SECRET_KEY`     | Flask secret key                         |
| `JWT_SECRET_KEY` | Secret used to sign JWTs                 |
| `DATABASE_URL`   | Database connection string (e.g. Postgres) |
