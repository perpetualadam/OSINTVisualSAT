#!/bin/bash
# Contabo VPS deployment script for OSINT Visual SAT
# Also compatible with DigitalOcean, Linode, and other VPS providers

set -e

# Configuration
VPS_USER=${VPS_USER:-root}
VPS_HOST=${VPS_HOST:-"your-server.com"}
VPS_PORT=${VPS_PORT:-22}
APP_DIR="/opt/osint-visual-sat"
SERVICE_NAME="osint-visual-sat"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

log() {
    echo -e "${GREEN}[$(date +'%Y-%m-%d %H:%M:%S')]${NC} $1"
}

error() {
    echo -e "${RED}[ERROR]${NC} $1" >&2
}

# Check if we can connect to VPS
check_connection() {
    log "Checking connection to VPS..."
    if ssh -o ConnectTimeout=10 -p $VPS_PORT $VPS_USER@$VPS_HOST "echo 'Connection successful'"; then
        log "✅ VPS connection established"
    else
        error "❌ Cannot connect to VPS. Check your credentials and network."
        exit 1
    fi
}

# Setup VPS environment
setup_vps() {
    log "Setting up VPS environment..."
    
    ssh -p $VPS_PORT $VPS_USER@$VPS_HOST << 'EOF'
        # Update system
        apt-get update && apt-get upgrade -y
        
        # Install dependencies
        apt-get install -y \
            python3 python3-pip python3-dev python3-venv \
            nginx docker.io docker-compose \
            git curl wget unzip \
            build-essential \
            libopencv-dev ffmpeg \
            htop tmux nano
        
        # Enable Docker
        systemctl enable docker
        systemctl start docker
        usermod -aG docker $USER
        
        # Create app directory
        mkdir -p /opt/osint-visual-sat
        chown -R $USER:$USER /opt/osint-visual-sat
        
        # Create logs directory
        mkdir -p /var/log/osint-visual-sat
        
        echo "✅ VPS environment setup complete"
EOF
}

# Deploy application
deploy_app() {
    log "Deploying application to VPS..."
    
    # Create deployment package
    tar -czf osint-deploy.tar.gz \
        --exclude='__pycache__' \
        --exclude='.git' \
        --exclude='*.pyc' \
        --exclude='outputs/*' \
        --exclude='logs/*' \
        --exclude='cache/*' \
        *.py *.json *.txt *.md cloud/ requirements.txt install.sh
    
    # Upload to VPS
    scp -P $VPS_PORT osint-deploy.tar.gz $VPS_USER@$VPS_HOST:$APP_DIR/
    
    # Extract and setup on VPS
    ssh -p $VPS_PORT $VPS_USER@$VPS_HOST << EOF
        cd $APP_DIR
        tar -xzf osint-deploy.tar.gz
        rm osint-deploy.tar.gz
        
        # Install Python dependencies
        python3 -m venv venv
        source venv/bin/activate
        pip install --upgrade pip
        pip install -r requirements.txt
        
        # Create directories
        mkdir -p outputs logs models cache
        mkdir -p street/images satellite/sentinel_tiles
        
        # Set permissions
        chmod +x install.sh
        chown -R www-data:www-data outputs logs
        
        echo "✅ Application deployed"
EOF
    
    # Clean up local deployment package
    rm osint-deploy.tar.gz
}

# Setup systemd service
setup_service() {
    log "Setting up systemd service..."
    
    ssh -p $VPS_PORT $VPS_USER@$VPS_HOST << EOF
        # Create systemd service file
        cat > /etc/systemd/system/$SERVICE_NAME.service << 'SERVICE_EOF'
[Unit]
Description=OSINT Visual SAT Multi-Modal Geolocation Service
After=network.target

[Service]
Type=simple
User=www-data
Group=www-data
WorkingDirectory=$APP_DIR
Environment=PATH=$APP_DIR/venv/bin
ExecStart=$APP_DIR/venv/bin/python osint.py --server --host 0.0.0.0 --port 8000
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
SERVICE_EOF

        # Enable and start service
        systemctl daemon-reload
        systemctl enable $SERVICE_NAME
        systemctl start $SERVICE_NAME
        
        echo "✅ Systemd service configured"
EOF
}

# Setup Nginx reverse proxy
setup_nginx() {
    log "Setting up Nginx reverse proxy..."
    
    ssh -p $VPS_PORT $VPS_USER@$VPS_HOST << 'EOF'
        # Create Nginx configuration
        cat > /etc/nginx/sites-available/osint-visual-sat << 'NGINX_EOF'
server {
    listen 80;
    server_name _;
    
    client_max_body_size 50M;
    
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_connect_timeout 300s;
        proxy_send_timeout 300s;
        proxy_read_timeout 300s;
    }
    
    location /static/ {
        alias /opt/osint-visual-sat/static/;
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
    
    location /health {
        access_log off;
        return 200 "healthy\n";
        add_header Content-Type text/plain;
    }
}
NGINX_EOF

        # Enable site
        ln -sf /etc/nginx/sites-available/osint-visual-sat /etc/nginx/sites-enabled/
        rm -f /etc/nginx/sites-enabled/default
        
        # Test and reload Nginx
        nginx -t
        systemctl reload nginx
        
        echo "✅ Nginx configured"
EOF
}

# Setup SSL with Let's Encrypt (optional)
setup_ssl() {
    if [[ "$1" == "--ssl" ]] && [[ -n "$2" ]]; then
        local domain=$2
        log "Setting up SSL for domain: $domain"
        
        ssh -p $VPS_PORT $VPS_USER@$VPS_HOST << EOF
            # Install certbot
            apt-get install -y certbot python3-certbot-nginx
            
            # Get SSL certificate
            certbot --nginx -d $domain --non-interactive --agree-tos --email admin@$domain
            
            # Setup auto-renewal
            echo "0 12 * * * /usr/bin/certbot renew --quiet" | crontab -
            
            echo "✅ SSL configured for $domain"
EOF
    fi
}

# Setup monitoring
setup_monitoring() {
    log "Setting up monitoring..."
    
    ssh -p $VPS_PORT $VPS_USER@$VPS_HOST << 'EOF'
        # Create monitoring script
        cat > /opt/osint-visual-sat/monitor.sh << 'MONITOR_EOF'
#!/bin/bash
# Simple monitoring script

SERVICE_NAME="osint-visual-sat"
LOG_FILE="/var/log/osint-visual-sat/monitor.log"

check_service() {
    if systemctl is-active --quiet $SERVICE_NAME; then
        echo "$(date): Service $SERVICE_NAME is running" >> $LOG_FILE
    else
        echo "$(date): Service $SERVICE_NAME is down, restarting..." >> $LOG_FILE
        systemctl restart $SERVICE_NAME
    fi
}

check_disk_space() {
    DISK_USAGE=$(df / | awk 'NR==2 {print $5}' | sed 's/%//')
    if [ $DISK_USAGE -gt 80 ]; then
        echo "$(date): Disk usage is ${DISK_USAGE}%" >> $LOG_FILE
        # Clean up old logs
        find /var/log/osint-visual-sat -name "*.log" -mtime +7 -delete
    fi
}

check_memory() {
    MEM_USAGE=$(free | awk 'NR==2{printf "%.0f", $3*100/$2}')
    if [ $MEM_USAGE -gt 90 ]; then
        echo "$(date): Memory usage is ${MEM_USAGE}%" >> $LOG_FILE
    fi
}

check_service
check_disk_space
check_memory
MONITOR_EOF

        chmod +x /opt/osint-visual-sat/monitor.sh
        
        # Add to crontab
        echo "*/5 * * * * /opt/osint-visual-sat/monitor.sh" | crontab -
        
        echo "✅ Monitoring configured"
EOF
}

# Setup firewall
setup_firewall() {
    log "Setting up firewall..."
    
    ssh -p $VPS_PORT $VPS_USER@$VPS_HOST << EOF
        # Install and configure UFW
        apt-get install -y ufw
        
        # Default policies
        ufw default deny incoming
        ufw default allow outgoing
        
        # Allow SSH
        ufw allow $VPS_PORT/tcp
        
        # Allow HTTP/HTTPS
        ufw allow 80/tcp
        ufw allow 443/tcp
        
        # Enable firewall
        ufw --force enable
        
        echo "✅ Firewall configured"
EOF
}

# Check deployment status
check_status() {
    log "Checking deployment status..."
    
    ssh -p $VPS_PORT $VPS_USER@$VPS_HOST << EOF
        echo "=== Service Status ==="
        systemctl status $SERVICE_NAME --no-pager
        
        echo -e "\n=== Nginx Status ==="
        systemctl status nginx --no-pager
        
        echo -e "\n=== Disk Usage ==="
        df -h
        
        echo -e "\n=== Memory Usage ==="
        free -h
        
        echo -e "\n=== Recent Logs ==="
        journalctl -u $SERVICE_NAME --no-pager -n 10
EOF
}

# Main deployment function
main() {
    echo -e "${BLUE}"
    echo "╔══════════════════════════════════════════════════════════════╗"
    echo "║              OSINT Visual SAT VPS Deployment                ║"
    echo "║                 (Contabo/DigitalOcean/Linode)               ║"
    echo "╚══════════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
    
    # Parse arguments
    SSL_DOMAIN=""
    SKIP_SETUP=false
    
    for arg in "$@"; do
        case $arg in
            --ssl=*) SSL_DOMAIN="${arg#*=}" ;;
            --skip-setup) SKIP_SETUP=true ;;
            --status) check_status; exit 0 ;;
            --help)
                echo "Usage: $0 [options]"
                echo "Options:"
                echo "  --ssl=domain.com  Setup SSL for domain"
                echo "  --skip-setup      Skip VPS environment setup"
                echo "  --status          Check deployment status"
                echo "  --help            Show this help"
                echo ""
                echo "Environment variables:"
                echo "  VPS_USER          VPS username (default: root)"
                echo "  VPS_HOST          VPS hostname or IP"
                echo "  VPS_PORT          SSH port (default: 22)"
                exit 0
                ;;
        esac
    done
    
    # Check required variables
    if [[ -z "$VPS_HOST" ]]; then
        error "VPS_HOST environment variable is required"
        echo "Example: VPS_HOST=your-server.com $0"
        exit 1
    fi
    
    # Deployment steps
    check_connection
    
    if [[ "$SKIP_SETUP" != true ]]; then
        setup_vps
    fi
    
    deploy_app
    setup_service
    setup_nginx
    setup_firewall
    setup_monitoring
    
    if [[ -n "$SSL_DOMAIN" ]]; then
        setup_ssl --ssl "$SSL_DOMAIN"
    fi
    
    log "Waiting for service to start..."
    sleep 10
    
    check_status
    
    echo -e "${GREEN}"
    echo "╔══════════════════════════════════════════════════════════════╗"
    echo "║                 Deployment Complete!                        ║"
    echo "╚══════════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
    
    echo "Your OSINT Visual SAT is now running at:"
    echo "  HTTP:  http://$VPS_HOST"
    if [[ -n "$SSL_DOMAIN" ]]; then
        echo "  HTTPS: https://$SSL_DOMAIN"
    fi
    echo ""
    echo "Management commands:"
    echo "  Check status: VPS_HOST=$VPS_HOST $0 --status"
    echo "  SSH access:   ssh -p $VPS_PORT $VPS_USER@$VPS_HOST"
}

# Run main function
main "$@"
