#!/bin/bash

# ==============================================================================
# Script Name: backup.sh
# Description: Automated RMAN Full Database + Archivelog Backup for Crontab
# ==============================================================================

# 1. Set Strict Error Handling
set -o pipefail

# 2. Define Oracle Environment Variables (Crucial for Crontab!)
export ORACLE_BASE=/u01/app/oracle
export ORACLE_HOME=/u01/app/oracle/product/19.0.0/dbhome_1
export ORACLE_SID=ORCL
export PATH=$ORACLE_HOME/bin:/usr/local/bin:/bin:/usr/bin:/usr/local/sbin:/usr/sbin
export NLS_DATE_FORMAT="YYYY-MM-DD HH24:MI:SS"

# 3. Define Backup & Log Directories
BACKUP_DIR="/u02/backup/${ORACLE_SID}"
LOG_DIR="/u01/app/oracle/scripts/logs"
DATE_STR=$(date +"%Y%m%d_%H%M%S")
LOG_FILE="${LOG_DIR}/rman_backup_${ORACLE_SID}_${DATE_STR}.log"
LOCK_FILE="/tmp/rman_backup_${ORACLE_SID}.lock"

# Retention Settings
BACKUP_RETENTION_DAYS=7
LOG_RETENTION_DAYS=14

# Ensure directories exist
mkdir -p "${BACKUP_DIR}" "${LOG_DIR}"

# 4. Prevent Overlapping Runs (Lock File Mechanism)
if [ -f "${LOCK_FILE}" ]; then
    echo "[$(date)] ERROR: Lock file ${LOCK_FILE} exists. Another backup may be running." >> "${LOG_FILE}"
    exit 1
fi
trap 'rm -f "${LOCK_FILE}"' EXIT
touch "${LOCK_FILE}"

# 5. Execute RMAN Backup
echo "==========================================================" >> "${LOG_FILE}"
echo "Starting RMAN Backup for ${ORACLE_SID} at $(date)" >> "${LOG_FILE}"
echo "==========================================================" >> "${LOG_FILE}"

rman target / log="${LOG_FILE}" append << EOF
RUN {
    # Configure channels (adjust parallelism based on your CPU cores)
    ALLOCATE CHANNEL ch1 DEVICE TYPE DISK FORMAT '${BACKUP_DIR}/db_%d_%T_%U.bkp';
    ALLOCATE CHANNEL ch2 DEVICE TYPE DISK FORMAT '${BACKUP_DIR}/db_%d_%T_%U.bkp';

    # Enable Controlfile & SPFILE Autobackup
    CONFIGURE CONTROLFILE AUTOBACKUP ON;
    CONFIGURE CONTROLFILE AUTOBACKUP FORMAT FOR DEVICE TYPE DISK TO '${BACKUP_DIR}/cf_%F';

    # Cross-check existing backups and delete expired ones
    CROSSCHECK BACKUP;
    CROSSCHECK ARCHIVELOG ALL;
    DELETE NOPROMPT EXPIRED BACKUP;
    DELETE NOPROMPT EXPIRED ARCHIVELOG ALL;

    # Perform Compressed Full Backup + Archivelogs
    BACKUP AS COMPRESSED BACKUPSET DATABASE PLUS ARCHIVELOG DELETE INPUT;

    # Apply Retention Policy & Clean Up Obsolete Backups
    DELETE NOPROMPT OBSOLETE RECOVERY WINDOW OF ${BACKUP_RETENTION_DAYS} DAYS;

    RELEASE CHANNEL ch1;
    RELEASE CHANNEL ch2;
}
EXIT;
EOF

RMAN_EXIT_CODE=$?

# 6. Check Status & Clean Up Old Log Files
echo "==========================================================" >> "${LOG_FILE}"
if [ ${RMAN_EXIT_CODE} -eq 0 ]; then
    echo "SUCCESS: RMAN Backup completed cleanly at $(date)" >> "${LOG_FILE}"
else
    echo "FAILURE: RMAN Backup failed with exit code ${RMAN_EXIT_CODE} at $(date)" >> "${LOG_FILE}"
    # Optional: Trigger an email alert on failure (requires mailx/sendmail)
    # mail -s "CRITICAL: Oracle RMAN Backup Failed on $(hostname) - ${ORACLE_SID}" dba@yourdomain.com < "${LOG_FILE}"
fi
echo "==========================================================" >> "${LOG_FILE}"

# Delete log files older than LOG_RETENTION_DAYS
find "${LOG_DIR}" -name "rman_backup_${ORACLE_SID}_*.log" -type f -mtime +${LOG_RETENTION_DAYS} -delete

exit ${RMAN_EXIT_CODE}
