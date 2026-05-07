# Deployment Guide

## Local Development

### 1. Setup Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (Linux/Mac)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Run Examples

```bash
# Run basic usage example
python examples/basic_usage.py
```

### 3. Start API Server

```bash
# Using CLI
python cli.py api --port 8000

# Or directly
python -m uvicorn src.api:app --reload --port 8000
```

Access API docs at: http://localhost:8000/docs

## Docker Deployment

### 1. Build and Run with Docker

```bash
# Build image
docker build -t prompt-database:latest .

# Run container
docker run -d \
  -p 8000:8000 \
  -v $(pwd)/data:/app/data \
  --name prompt-database \
  prompt-database:latest
```

### 2. Using Docker Compose

```bash
# Start services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## Production Deployment

### Option 1: Linux Server (Ubuntu)

```bash
# 1. Update system
sudo apt update && sudo apt upgrade -y

# 2. Install Python and dependencies
sudo apt install python3.10 python3-pip python3-venv

# 3. Clone repository
git clone <your-repo>
cd "Prompt Database"

# 4. Setup virtual environment
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 5. Create systemd service
sudo nano /etc/systemd/system/prompt-database.service
```

Add this content:

```ini
[Unit]
Description=Prompt Database API
After=network.target

[Service]
Type=simple
User=your-user
WorkingDirectory=/path/to/Prompt Database
Environment="PATH=/path/to/Prompt Database/venv/bin"
ExecStart=/path/to/Prompt Database/venv/bin/python -m uvicorn src.api:app --host 0.0.0.0 --port 8000
Restart=always

[Install]
WantedBy=multi-user.target
```

```bash
# 6. Enable and start service
sudo systemctl enable prompt-database
sudo systemctl start prompt-database
sudo systemctl status prompt-database
```

### Option 2: AWS Deployment

#### EC2 Instance

```bash
# 1. Launch EC2 instance (t3.medium or larger)
# 2. SSH into instance
ssh -i your-key.pem ubuntu@your-instance-ip

# 3. Follow Linux server steps above

# 4. Configure security group
# Allow inbound traffic on port 8000
```

#### ECS/Fargate

```bash
# 1. Build and push Docker image to ECR
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com
docker build -t prompt-database:latest .
docker tag prompt-database:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/prompt-database:latest
docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/prompt-database:latest

# 2. Create ECS task definition and service
# Use AWS Console or CLI to create ECS service with the image
```

### Option 3: Cloud Platforms

#### Heroku

```bash
# 1. Create Procfile
echo "web: uvicorn src.api:app --host 0.0.0.0 --port \$PORT" > Procfile

# 2. Deploy
heroku create your-app-name
git push heroku main
```

#### Railway.app

```bash
# 1. Connect GitHub repository
# 2. Railway auto-detects and deploys
# 3. Set environment variables in dashboard
```

#### Render.com

```bash
# 1. Create web service from GitHub
# 2. Set build command: pip install -r requirements.txt
# 3. Set start command: uvicorn src.api:app --host 0.0.0.0 --port 8000
```

## Nginx Reverse Proxy (Recommended for Production)

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

## SSL/TLS with Let's Encrypt

```bash
# Install certbot
sudo apt install certbot python3-certbot-nginx

# Get certificate
sudo certbot --nginx -d your-domain.com

# Auto-renewal is configured automatically
```

## Environment Variables

Create `.env` file:

```bash
VECTOR_DB_PATH=./data/chroma_db
SQL_DB_PATH=./data/prompts.db
EMBEDDING_MODEL=all-MiniLM-L6-v2
CONFIDENCE_HIGH=0.85
CONFIDENCE_MEDIUM=0.70
CONFIDENCE_LOW=0.60
API_HOST=0.0.0.0
API_PORT=8000
```

## Monitoring

### 1. Application Logs

```bash
# View systemd logs
sudo journalctl -u prompt-database -f

# Docker logs
docker logs -f prompt-database
```

### 2. Health Checks

```bash
# Check API health
curl http://localhost:8000/health
```

### 3. Performance Monitoring

Consider integrating:
- **Prometheus**: Metrics collection
- **Grafana**: Visualization
- **Sentry**: Error tracking
- **DataDog**: Full observability

## Backup

### Database Backup

```bash
# Backup script
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="/backups/prompt-database"

# Create backup directory
mkdir -p $BACKUP_DIR

# Backup SQLite database
cp ./data/prompts.db $BACKUP_DIR/prompts_$DATE.db

# Backup ChromaDB (entire directory)
tar -czf $BACKUP_DIR/chroma_db_$DATE.tar.gz ./data/chroma_db

# Keep only last 7 days of backups
find $BACKUP_DIR -mtime +7 -delete
```

Add to crontab:

```bash
# Daily backup at 2 AM
0 2 * * * /path/to/backup-script.sh
```

## Scaling

### Horizontal Scaling

1. **Load Balancer**: Use Nginx or AWS ALB
2. **Shared Storage**: Use NFS or S3 for database files
3. **Database Replication**: Consider PostgreSQL instead of SQLite

### Vertical Scaling

- Increase RAM for better embedding model performance
- Use faster CPUs for quicker similarity searches
- Consider GPU instances for large-scale operations

## Security Best Practices

1. **API Authentication**: Add JWT or API key authentication
2. **Rate Limiting**: Implement rate limiting to prevent abuse
3. **HTTPS Only**: Always use SSL/TLS in production
4. **Firewall**: Restrict access to necessary ports only
5. **Regular Updates**: Keep dependencies updated
6. **Secrets Management**: Use environment variables or secrets manager

## Performance Optimization

1. **Caching**: Add Redis for frequent queries
2. **Connection Pooling**: Use connection pools for database
3. **Async Processing**: Consider Celery for background tasks
4. **CDN**: Use CDN for static assets
5. **Database Indexing**: Optimize SQL queries with indexes

## Troubleshooting

### Common Issues

**Issue**: Model download fails

```bash
# Pre-download model
python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')"
```

**Issue**: Permission errors on data directory

```bash
# Fix permissions
chmod -R 755 data/
```

**Issue**: Port already in use

```bash
# Find process using port
lsof -i :8000
# Kill process
kill -9 <PID>
```

## Support

For deployment issues:
1. Check logs first
2. Verify configuration
3. Test with health endpoint
4. Review error messages

---

**Happy Deploying!** 🚀


