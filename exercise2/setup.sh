#!/bin/bash

# Docker setup script for TDT4225 Assignment 2 MySQL Database

echo "🚀 Setting up MySQL 8.0.39 database with Docker..."

# Check if Docker is running
if ! docker info >/dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker and try again."
    exit 1
fi

# Stop and remove existing containers if they exist
echo "🧹 Cleaning up existing containers..."
docker-compose down -v 2>/dev/null || true

# Build and start the services
echo "🏗️  Building and starting services..."
docker-compose up -d --build

# Wait for MySQL to be ready
echo "⏳ Waiting for MySQL to be ready..."
until docker-compose exec mysql mysqladmin ping -h"localhost" --silent; do
    echo "   Still waiting for MySQL..."
    sleep 2
done

echo "✅ MySQL 8.0.39 is ready!"
echo ""
echo "📋 Connection details:"
echo "   Host: localhost"
echo "   Port: 3306"
echo "   Database: tdt4225_db"
echo "   Username: tdt4225_user"
echo "   Password: tdt4225_password"
echo "   Root Password: root_password_123"
echo ""
echo "🔧 Useful commands:"
echo "   Start services:     docker-compose up -d"
echo "   Stop services:      docker-compose down"
echo "   View logs:          docker-compose logs -f"
echo "   MySQL shell:        docker-compose exec mysql mysql -u tdt4225_user -p tdt4225_db"
echo "   Python shell:       docker-compose exec python-app python"
echo ""
echo "🎉 Setup complete! Your MySQL database is running."