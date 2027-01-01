#!/bin/bash

# ==============================================================================
# Script Name: oracle_rman_fra_backup.sh
# Description: Automated RMAN Full Database + Archivelog Backup to ASM (+FRA)
# ==============================================================================

set -o pipefail

# 1. Define Oracle Environment Variables (Crucial for Crontab!)
export ORACLE_BASE=/u01/app/oracle
export ORACLE_HOME=/u01/app/oracle/product/19.0.0/dbhome_1
export ORACLE_SID=ORCL
export PATH=$ORACLE_HOME/bin:/usr/local/bin:/bin:/usr/bin:/usr/local/sbin:/usr/sbin
export NLS_DATE_FORMAT="YYYY-MM-DD HH24:MI:SS"

# 2. Define ASM Destination & OS Log Directories
ASM_DISKGROUP="+FRA"
LOG_DIR="/u01/app/oracle/scripts/logs"
DATE_STR=$(date +"%Y%m%d_%H%M%S")
LOG_FILE="${LOG_DIR}/rman_fra_backup_${ORACLE_SID}_${DATE_STR}.log"
LOCK_FILE="/tmp/rman_fra_backup_${ORACLE_SID}.lock"

# Retention Settings
BACKUP_RETENTION_DAYS=7
LOG_RETENTION_DAYS=14

# Ensure OS log directory exists (ASM directories are managed automatically by OMF)
mkdir -p "${LOG_DIR}"

# 3. Prevent Overlapping Runs (Lock File Mechanism)
if [ -f "${LOCK_FILE}" ]; then
    echo "[$(date)] ERROR: Lock file ${LOCK_FILE} exists. Another backup may be running." >> "${LOG_FILE}"
    exit 1
fi
trap 'rm -f "${LOCK_FILE}"' EXIT
touch "${LOCK_FILE}"

# 4. Log Start & Check +FRA Space Usage Before Backup
echo "==========================================================" >> "${LOG_FILE}"
echo "Starting RMAN Backup to ${ASM_DISKGROUP} for ${ORACLE_SID} at $(date)" >> "${LOG_FILE}"
echo "==========================================================" >> "${LOG_FILE}"

echo "--- Pre-Backup FRA Space Usage ---" >> "${LOG_FILE}"
sqlplus -s / as sysdba << EOF >> "${LOG_FILE}"
SET LINESIZE 120 PAGESIZE 50
COLUMN name FORMAT A20
SELECT name,
       ROUND(space_limit/1024/1024/1024, 2) AS total_gb,
       ROUND(space_used/1024/1024/1024, 2) AS used_gb,
       ROUND(space_reclaimable/1024/1024/1024, 2) AS reclaimable_gb,
       ROUND((space_used - space_reclaimable)/space_limit * 100, 2) AS pct_used
FROM v\$recovery_file_dest;
EXIT;
EOF
echo "----------------------------------" >> "${LOG_FILE}"

# 5. Execute RMAN Backup to +FRA
rman target / log="${LOG_FILE}" append << EOF
RUN {
    # Configure channels pointing directly to +FRA (OMF handles filenames)
    ALLOCATE CHANNEL ch1 DEVICE TYPE DISK FORMAT '${ASM_DISKGROUP}';
    ALLOCATE CHANNEL ch2 DEVICE TYPE DISK FORMAT '${ASM_DISKGROUP}';

    # Enable Controlfile & SPFILE Autobackup to +FRA
    CONFIGURE CONTROLFILE AUTOBACKUP ON;
    CONFIGURE CONTROLFILE AUTOBACKUP FORMAT FOR DEVICE TYPE DISK TO '${ASM_DISKGROUP}/%F';

    # Cross-check existing backups and delete expired ones
    CROSSCHECK BACKUP;
    CROSSCHECK ARCHIVELOG ALL;
    DELETE NOPROMPT EXPIRED BACKUP;
    DELETE NOPROMPT EXPIRED ARCHIVELOG ALL;

    # Perform Compressed Full Backup + Archivelogs (deletes backed-up archivelogs)
    BACKUP AS COMPRESSED BACKUPSET DATABASE PLUS ARCHIVELOG DELETE INPUT;

    # Apply Retention Policy & Clean Up Obsolete Backups from +FRA
    DELETE NOPROMPT OBSOLETE RECOVERY WINDOW OF ${BACKUP_RETENTION_DAYS} DAYS;

    RELEASE CHANNEL ch1;
    RELEASE CHANNEL ch2;
}
EXIT;
EOF

RMAN_EXIT_CODE=$?

# 6. Check Status & Clean Up Old OS Log Files
echo "==========================================================" >> "${LOG_FILE}"
if [ ${RMAN_EXIT_CODE} -eq 0 ]; then
    echo "SUCCESS: RMAN Backup to ${ASM_DISKGROUP} completed cleanly at $(date)" >> "${LOG_FILE}"
else
    echo "FAILURE: RMAN Backup to ${ASM_DISKGROUP} failed with exit code ${RMAN_EXIT_CODE} at $(date)" >> "${LOG_FILE}"
    # Optional: Trigger an email alert on failure
    # mail -s "CRITICAL: Oracle RMAN FRA Backup Failed on $(hostname) - ${ORACLE_SID}" dba@yourdomain.com < "${LOG_FILE}"
fi
echo "==========================================================" >> "${LOG_FILE}"

# Delete OS log files older than LOG_RETENTION_DAYS
find "${LOG_DIR}" -name "rman_fra_backup_${ORACLE_SID}_*.log" -type f -mtime +${LOG_RETENTION_DAYS} -delete

exit ${RMAN_EXIT_CODE}
