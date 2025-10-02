# Docker MySQL Setup for TDT4225 Assignment 2

This project includes Docker configuration for running MySQL 8.0.39 database.

## Quick Start

1. **Run the setup script:**
   ```bash
   ./setup.sh
   ```

2. **Or manually start with Docker Compose:**
   ```bash
   docker-compose up -d
   ```

## What's Included

- **MySQL 8.0.39** database server
- **Python application** container with your project dependencies
- **Persistent data storage** using Docker volumes
- **Network isolation** with custom Docker network
- **Initialization scripts** for database setup

## Connection Details

- **Host:** localhost (or `mysql` from within Docker network)
- **Port:** 3306
- **Database:** tdt4225_db
- **Username:** tdt4225_user
- **Password:** tdt4225_password
- **Root Password:** root_password_123

## Useful Commands

### Docker Management
```bash
# Start services
docker-compose up -d

# Stop services
docker-compose down

# View logs
docker-compose logs -f

# Rebuild and restart
docker-compose up -d --build
```

### Database Access
```bash
# Access MySQL shell as user
docker-compose exec mysql mysql -u tdt4225_user -p tdt4225_db

# Access MySQL shell as root
docker-compose exec mysql mysql -u root -p

# Run Python scripts in container
docker-compose exec python-app python your_script.py
```

### Development Workflow
```bash
# Enter Python container for development
docker-compose exec python-app bash

# Run your Python application
docker-compose exec python-app python example.py
```

## Files Structure

```
├── docker-compose.yml      # Main Docker Compose configuration
├── Dockerfile             # Python application container
├── .env                   # Environment variables
├── setup.sh              # Quick setup script
├── sql/
│   └── init.sql          # Database initialization script
├── requirements.txt      # Python dependencies
└── README_DOCKER.md      # This file
```

## Database Schema

The initialization script (`sql/init.sql`) creates:
- A test table for verification
- A trips table for transportation data (based on your porto.csv)
- Proper user privileges

## Environment Variables

You can modify the database configuration in `.env`:
- `DB_HOST`: Database host
- `DB_DATABASE`: Database name
- `DB_USER`: Database user
- `DB_PASSWORD`: Database password
- `DB_PORT`: Database port

## Updating Your DbConnector

Update your `DbConnector.py` to use environment variables:

```python
import os
import mysql.connector as mysql

class DbConnector:
    def __init__(self,
                 HOST=os.getenv("DB_HOST", "localhost"),
                 DATABASE=os.getenv("DB_DATABASE", "tdt4225_db"),
                 USER=os.getenv("DB_USER", "tdt4225_user"),
                 PASSWORD=os.getenv("DB_PASSWORD", "tdt4225_password"),
                 PORT=int(os.getenv("DB_PORT", "3306"))):
        # ... rest of your code
```

## Troubleshooting

### Container won't start
```bash
# Check logs
docker-compose logs mysql

# Restart with fresh data
docker-compose down -v
docker-compose up -d
```

### Connection refused
- Ensure MySQL container is running: `docker-compose ps`
- Wait for MySQL to be fully ready (can take 30-60 seconds)
- Check if port 3306 is available on your host

### Permission issues
```bash
# Reset MySQL data volume
docker-compose down -v
docker volume rm tdt4225-assignment2_mysql_data
docker-compose up -d
```