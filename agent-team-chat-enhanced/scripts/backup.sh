#!/bin/bash
# Backup script for Agent Team Chat database

set -e

# Configuration
BACKUP_DIR="${BACKUP_DIR:-/opt/agent-team-chat/backups}"
DB_PATH="${ATC_DB_PATH:-/opt/agent-team-chat/data/data.db}"
RETENTION_DAYS="${BACKUP_RETENTION_DAYS:-30}"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
LOG_FILE="/var/log/agent-team-chat/backup.log"

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m'

log() {
    echo "[$(date +'%Y-%m-%d %H:%M:%S')] $1" | tee -a "$LOG_FILE"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1" | tee -a "$LOG_FILE"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1" | tee -a "$LOG_FILE"
}

# Create backup directory
mkdir -p "$BACKUP_DIR"
mkdir -p "$(dirname "$LOG_FILE")"

log "Starting backup..."

# Check if database exists
if [ ! -f "$DB_PATH" ]; then
    log_error "Database not found: $DB_PATH"
    exit 1
fi

# Get database size
DB_SIZE=$(du -h "$DB_PATH" | cut -f1)
log "Database size: $DB_SIZE"

# Backup database
BACKUP_FILE="$BACKUP_DIR/data_$TIMESTAMP.db"
log "Creating backup: $BACKUP_FILE"

# Use SQLite's backup command for consistency
sqlite3 "$DB_PATH" ".backup '$BACKUP_FILE'" 2>&1 | tee -a "$LOG_FILE"

if [ $? -eq 0 ]; then
    log_success "Database backed up successfully"
else
    log_error "Database backup failed"
    exit 1
fi

# Compress backup
log "Compressing backup..."
gzip "$BACKUP_FILE"
BACKUP_FILE="${BACKUP_FILE}.gz"

if [ -f "$BACKUP_FILE" ]; then
    BACKUP_SIZE=$(du -h "$BACKUP_FILE" | cut -f1)
    log_success "Backup compressed: $BACKUP_SIZE"
else
    log_error "Compression failed"
    exit 1
fi

# Calculate checksum
CHECKSUM=$(sha256sum "$BACKUP_FILE" | cut -d' ' -f1)
echo "$CHECKSUM  $(basename $BACKUP_FILE)" > "${BACKUP_FILE}.sha256"
log "Checksum: $CHECKSUM"

# Delete old backups
log "Cleaning up old backups (older than $RETENTION_DAYS days)..."
DELETED_COUNT=$(find "$BACKUP_DIR" -name "data_*.db.gz" -mtime +$RETENTION_DAYS -delete -print | wc -l)
log "Deleted $DELETED_COUNT old backup(s)"

# List remaining backups
BACKUP_COUNT=$(find "$BACKUP_DIR" -name "data_*.db.gz" | wc -l)
log "Total backups: $BACKUP_COUNT"

# Disk space check
DISK_USAGE=$(df -h "$BACKUP_DIR" | tail -1 | awk '{print $5}')
log "Disk usage: $DISK_USAGE"

log_success "Backup completed successfully"

# Exit successfully
exit 0
