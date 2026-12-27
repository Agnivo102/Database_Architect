# Oracle DBA SQL Scripts - Plain-Language Guide

A practical guide to the Oracle SQL and command scripts in [`DB_Scripts`](DB_Scripts).

> **Simple rule:** run a script, read the result table or log, and investigate only when the value is unexpected or above a threshold.

## How to use this guide

1. Choose a section based on the problem you are investigating.
2. Open the script heading for the plain-language summary.
3. Review any placeholders such as `&SQL_ID`, `&SID`, or `&USERNAME` before running it.
4. Run SQL scripts in SQL*Plus or a compatible Oracle SQL tool.
5. Review the output before changing database settings or stopping work.

```mermaid
flowchart TD
    A[Database issue or check] --> B{What area?}
    B -->|Speed| C[Performance and SQL]
    B -->|Disk or memory| D[Health and capacity]
    B -->|Primary/standby| E[Data Guard]
    B -->|Backup job| F[Backup and recovery]
    B -->|Locked session| G[Sessions and locks]
    C --> H[Run script and read output]
    D --> H
    E --> H
    F --> H
    G --> H
    H --> I[Take action only where needed]
```

## Contents

- [Database Health and Capacity](#database-health-and-capacity) (19)
- [Performance and SQL Tuning](#performance-and-sql-tuning) (38)
- [Backup and Recovery](#backup-and-recovery) (6)
- [Data Guard and Standby](#data-guard-and-standby) (14)
- [RAC and ASM](#rac-and-asm) (6)
- [Sessions, Locks, and Blocking](#sessions-locks-and-blocking) (23)
- [Objects, Tables, and Statistics](#objects-tables-and-statistics) (17)
- [Links and Administration](#links-and-administration) (3)
- [Backup copy scripts (.bak)](#backup-copy-scripts-bak)
- [Complete file index](#complete-file-index)

## Database Health and Capacity

```mermaid
flowchart LR
    A[Run health script] --> B[Oracle views collect metrics]
    B --> C[Read the result table]
    C --> D{Is usage high or unusual?}
    D -->|Yes| E[Investigate and tune]
    D -->|No| F[Keep monitoring]
```

| Script | Simple purpose |
|---|---|
| [`Check_SGA_Usage.sql`](#checksgausagesql) | Check SGA Usage: It runs Oracle queries and presents the requested database information in a result table. |
| [`DATABASE SIZE , USED, FREE.txt`](#database-size-used-freetxt) | DATABASE SIZE , USED, FREE: It runs Oracle queries and presents the requested database information in a result table. |
| [`DB Growth Monthly.sql`](#db-growth-monthlysql) | Compares database growth month by month. |
| [`DB Server Details.sql`](#db-server-detailssql) | DB Server Details: It runs Oracle queries and presents the requested database information in a result table. |
| [`frag.sql`](#fragsql) | Frag: It reads object metadata to show table or index details. |
| [`fragment.sql`](#fragmentsql) | Fragment: It runs Oracle queries and presents the requested database information in a result table. |
| [`fragment1.sql`](#fragment1sql) | Fragment1: It reads object metadata to show table or index details. |
| [`How to check FRA location utilization in.txt`](#how-to-check-fra-location-utilization-intxt) | How to check FRA location utilization in: It runs Oracle queries and presents the requested database information in a result table. |
| [`How to find memory used by Oracle.txt`](#how-to-find-memory-used-by-oracletxt) | How to find memory used by Oracle: It runs Oracle queries and presents the requested database information in a result table. |
| [`Hugepages Details.sql`](#hugepages-detailssql) | Hugepages Details: It contains Oracle administration commands or queries for this database task. |
| [`Hugepages Details.sql.bak`](#hugepages-detailssqlbak) | Hugepages Details.sql: It contains Oracle administration commands or queries for this database task. |
| [`Index Fragmentation.sql`](#index-fragmentationsql) | Shows indexes that may be wasting space or becoming inefficient. |
| [`lastanal.sql`](#lastanalsql) | Lastanal: It reads object metadata to show table or index details. |
| [`Oracle License Details.sql`](#oracle-license-detailssql) | Oracle License Details: It contains Oracle administration commands or queries for this database task. |
| [`rman_tablespace_backup.sql`](#rmantablespacebackupsql) | Rman tablespace backup: It contains Oracle administration commands or queries for this database task. |
| [`rman_tablespace_backup.sql.bak`](#rmantablespacebackupsqlbak) | Rman tablespace backup.sql: It contains Oracle administration commands or queries for this database task. |
| [`sga.sql`](#sgasql) | Sga: It runs Oracle queries and presents the requested database information in a result table. |
| [`Tablespace_Utilization.sql`](#tablespaceutilizationsql) | Tablespace Utilization: It runs Oracle queries and presents the requested database information in a result table. |
| [`top25frag.sql`](#top25fragsql) | Top25frag: It reads object metadata to show table or index details. |

### Check_SGA_Usage.sql

Source: [`Check_SGA_Usage.sql`](DB_Scripts/Check_SGA_Usage.sql)

Check SGA Usage: It runs Oracle queries and presents the requested database information in a result table.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
col value format 999,999,999,999
col bytes format 999,999,999,999
break on report
compute sum of value on report
compute sum of bytes on report

select * 
from v$sgastat
order by upper(name)
/

select pool, sum(bytes) bytes
from v$sgastat
group by pool
order by pool
/

select * from v$sga
order by name
/
```
</details>

### DATABASE SIZE , USED, FREE.txt

Source: [`DATABASE SIZE , USED, FREE.txt`](DB_Scripts/DATABASE%20SIZE%20,%20USED,%20FREE.txt)

DATABASE SIZE , USED, FREE: It runs Oracle queries and presents the requested database information in a result table.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
col "Database Size" format a20
col "Free space" format a20
col "Used space" format a20
select round(sum(used.bytes) / 1024 / 1024 / 1024 ) || ' GB' "Database Size"
, round(sum(used.bytes) / 1024 / 1024 / 1024 ) -
round(free.p / 1024 / 1024 / 1024) || ' GB' "Used space"
, round(free.p / 1024 / 1024 / 1024) || ' GB' "Free space"
from (select bytes
from v$datafile
union all
select bytes
from v$tempfile
union all
select bytes
from v$log) used
, (select sum(bytes) as p
from dba_free_space) free
group by free.p
```
</details>

### DB Growth Monthly.sql

Source: [`DB Growth Monthly.sql`](DB_Scripts/DB%20Growth%20Monthly.sql)

Compares database growth month by month.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
select to_char(creation_time, 'MM-RRRR') "Month", sum(bytes)/1024/1024/1024 "Growth in GB
from sys.v_$datafile
where to_char(creation_time,'RRRR')='&YEAR_IN_YYYY_FORMAT'
group by to_char(creation_time, 'MM-RRRR')
order by to_char(creation_time, 'MM-RRRR');
```
</details>

### DB Server Details.sql

Source: [`DB Server Details.sql`](DB_Scripts/DB%20Server%20Details.sql)

DB Server Details: It runs Oracle queries and presents the requested database information in a result table.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
WITH 
rac AS (SELECT COUNT(*) instances, CASE COUNT(*) WHEN 1 THEN 'Single-instance' ELSE COUNT(*)||'-node RAC cluster' END db_type FROM gv$instance),
mem AS (SELECT SUM(value) target FROM gv$system_parameter2 WHERE name = 'memory_target'),
sga AS (SELECT SUM(value) target FROM gv$system_parameter2 WHERE name = 'sga_target'),
pga AS (SELECT SUM(value) target FROM gv$system_parameter2 WHERE name = 'pga_aggregate_target'),
db_block AS (SELECT value bytes FROM v$system_parameter2 WHERE name = 'db_block_size'),
db AS (SELECT name, platform_name FROM v$database),
 pdbs AS (SELECT * FROM v$pdbs), 
inst AS (SELECT  host_name, version db_version FROM v$instance),
data AS (SELECT  SUM(bytes) bytes, COUNT(*) files, COUNT(DISTINCT ts#) tablespaces FROM v$datafile),
temp AS (SELECT  SUM(bytes) bytes FROM v$tempfile),
log AS (SELECT SUM(bytes) * MAX(members) bytes FROM v$log),
control AS (SELECT  SUM(block_size * file_size_blks) bytes FROM v$controlfile),
 cell AS (SELECT COUNT(DISTINCT cell_name) cnt FROM v$cell_state),
core AS (SELECT  SUM(value) cnt FROM gv$osstat WHERE stat_name = 'NUM_CPU_CORES'),
cpu AS (SELECT  SUM(value) cnt FROM gv$osstat WHERE stat_name = 'NUM_CPUS'),
pmem AS (SELECT SUM(value) bytes FROM gv$osstat WHERE stat_name = 'PHYSICAL_MEMORY_BYTES')
SELECT 
       'Database name:' system_item, db.name system_value FROM db
UNION ALL
 SELECT '    pdb:'||name, 'Open Mode:'||open_mode FROM pdbs -- need 12c flag
  UNION ALL
SELECT 'Oracle Database version:', inst.db_version FROM inst
 UNION ALL
SELECT 'Database block size:', TRIM(TO_CHAR(db_block.bytes / POWER(2,10), '90'))||' KB' FROM db_block
 UNION ALL
SELECT 'Database size:', TRIM(TO_CHAR(ROUND((data.bytes + temp.bytes + log.bytes + control.bytes) / POWER(10,12), 3), '999,999,990.000'))||' TB'
  FROM db, data, temp, log, control
 UNION ALL
SELECT 'Datafiles:', data.files||' (on '||data.tablespaces||' tablespaces)' FROM data
 UNION ALL
SELECT 'Database configuration:', rac.db_type FROM rac
 UNION ALL
SELECT 'Database memory:',
CASE WHEN mem.target > 0 THEN 'MEMORY '||TRIM(TO_CHAR(ROUND(mem.target / POWER(2,30), 1), '999,990.0'))||' GB, ' END||
CASE WHEN sga.target > 0 THEN 'SGA '   ||TRIM(TO_CHAR(ROUND(sga.target / POWER(2,30), 1), '999,990.0'))||' GB, ' END||
CASE WHEN pga.target > 0 THEN 'PGA '   ||TRIM(TO_CHAR(ROUND(pga.target / POWER(2,30), 1), '999,990.0'))||' GB, ' END||
CASE WHEN mem.target > 0 THEN 'AMM' ELSE CASE WHEN sga.target > 0 THEN 'ASMM' ELSE 'MANUAL' END END
  FROM mem, sga, pga
 UNION ALL
 SELECT 'Hardware:', CASE WHEN cell.cnt > 0 THEN 'Engineered System '||
 CASE WHEN 'Intel(R) Xeon(R) CPU E5-2640 v3 @ 2.60GHz' LIKE '%5675%' THEN 'X2-2 ' END||
 CASE WHEN 'Intel(R) Xeon(R) CPU E5-2640 v3 @ 2.60GHz' LIKE '%2690%' THEN 'X3-2 ' END||
 CASE WHEN 'Intel(R) Xeon(R) CPU E5-2640 v3 @ 2.60GHz' LIKE '%2697%' THEN 'X4-2 ' END||
 CASE WHEN 'Intel(R) Xeon(R) CPU E5-2640 v3 @ 2.60GHz' LIKE '%2699%' THEN 'X5-2 or X-6 ' END||
 CASE WHEN 'Intel(R) Xeon(R) CPU E5-2640 v3 @ 2.60GHz' LIKE '%8160%' THEN 'X7-2 ' END||
 CASE WHEN 'Intel(R) Xeon(R) CPU E5-2640 v3 @ 2.60GHz' LIKE '%8870%' THEN 'X3-8 ' END||
 CASE WHEN 'Intel(R) Xeon(R) CPU E5-2640 v3 @ 2.60GHz' LIKE '%8895%' THEN 'X4-8 or X5-8 ' END||
 'with '||cell.cnt||' storage servers'
 ELSE 'Unknown' END FROM cell
  UNION ALL
SELECT 'Processor:', 'Intel(R) Xeon(R) CPU E5-2640 v3 @ 2.60GHz' FROM DUAL
 UNION ALL
SELECT 'Physical CPUs:', core.cnt||' cores'||CASE WHEN rac.instances > 0 THEN ', on '||rac.db_type END FROM rac, core
 UNION ALL
SELECT 'Oracle CPUs:', cpu.cnt||' CPUs (threads)'||CASE WHEN rac.instances > 0 THEN ', on '||rac.db_type END FROM rac, cpu
 UNION ALL
SELECT 'Physical RAM:', TRIM(TO_CHAR(ROUND(pmem.bytes / POWER(2,30), 1), '999,990.0'))||' GB'||CASE WHEN rac.instances > 0 THEN ', on '||rac.db_type END FROM rac, pmem
 UNION ALL
SELECT 'Operating system:', db.platform_name FROM db;
```
</details>

### frag.sql

Source: [`frag.sql`](DB_Scripts/frag.sql)

Frag: It reads object metadata to show table or index details.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
set lines 230
col owner for a23
col table_name for a23
select owner,table_name,blocks,num_rows,avg_row_len,round(((blocks*8/1024)),2) "TOTAL_SIZE_MB", round((num_rows*avg_row_len
/1024/1024),2) "ACTUAL_SIZE_MB", round(((blocks*8/1024)-(num_rows*avg_row_len/1024/1024)),2) "FRAGMENTED_SPACE_MB" from
dba_tables where owner in ('ARADMIN') and round(((blocks*8/1024)-(num_rows*avg_row_len/1024/1024)),2)
> 1024 order by 8 desc;
```
</details>

### fragment.sql

Source: [`fragment.sql`](DB_Scripts/fragment.sql)

Fragment: It runs Oracle queries and presents the requested database information in a result table.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
set lines 230
col table_name for a20
select table_name,avg_row_len,round(((blocks*16/1024)),2)||'MB' "TOTAL_SIZE",
round((num_rows*avg_row_len/1024/1024),2)||'Mb' "ACTUAL_SIZE",
round(((blocks*16/1024)-(num_rows*avg_row_len/1024/1024)),2) ||'MB' "FRAGMENTED_SPACE",
(round(((blocks*16/1024)-(num_rows*avg_row_len/1024/1024)),2)/round(((blocks*16/1024)),2))*100 "percentage"
from all_tables WHERE table_name='&TABLE_NAME';
```
</details>

### fragment1.sql

Source: [`fragment1.sql`](DB_Scripts/fragment1.sql)

Fragment1: It reads object metadata to show table or index details.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql

select owner,table_name,round((blocks*8),2)||' kb' "TABLE SIZE",round((num_rows*avg_row_len/1024),2)||' kb' "ACTUAL DATA" from dba_tables where table_name='&table';
```
</details>

### How to check FRA location utilization in.txt

Source: [`How to check FRA location utilization in.txt`](DB_Scripts/How%20to%20check%20FRA%20location%20utilization%20in.txt)

How to check FRA location utilization in: It runs Oracle queries and presents the requested database information in a result table.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
set linesize 500
col NAME for a50
select name, ROUND(SPACE_LIMIT/1024/1024/1024,2) "Allocated Space(GB)",
round(SPACE_USED/1024/1024/1024,2) "Used Space(GB)",
round(SPACE_RECLAIMABLE/1024/1024/1024,2) "SPACE_RECLAIMABLE (GB)" ,
(select round(ESTIMATED_FLASHBACK_SIZE/1024/1024/1024,2)
from V$FLASHBACK_DATABASE_LOG) "Estimated Space (GB)"
from V$RECOVERY_FILE_DEST;
```
</details>

### How to find memory used by Oracle.txt

Source: [`How to find memory used by Oracle.txt`](DB_Scripts/How%20to%20find%20memory%20used%20by%20Oracle.txt)

How to find memory used by Oracle: It runs Oracle queries and presents the requested database information in a result table.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
select decode( grouping(nm), 1, 'total', nm ) nm, round(sum(val/1024/1024)) mb
from
(
select 'sga' nm, sum(value) val
from v$sga
union all
select 'pga', sum(a.value)
from v$sesstat a, v$statname b
where b.name = 'session pga memory'
and a.statistic# = b.statistic#
)
group by rollup(nm);
```
</details>

### Hugepages Details.sql

Source: [`Hugepages Details.sql`](DB_Scripts/Hugepages%20Details.sql)

Hugepages Details: It contains Oracle administration commands or queries for this database task.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
#!/bin/bash

KERN=`uname -r | awk -F. '{ printf("%d.%d\n",$1,$2); }'`
HPG_SZ=`grep Hugepagesize /proc/meminfo | awk {'print $2'}`
NUM_PG=1
for SEG_BYTES in `ipcs -m | awk {'print $5'} | grep "[0-9][0-9]*"`
do
   MIN_PG=`echo "$SEG_BYTES/($HPG_SZ*1024)" | bc -q`
   if [ $MIN_PG -gt 0 ]; then
      NUM_PG=`echo "$NUM_PG+$MIN_PG+1" | bc -q`
   fi
done
echo $NUM_PG
case $KERN in
   '2.4') HUGETLB_POOL=`echo "$NUM_PG*$HPG_SZ/1024" | bc -q`;
          echo "Recommended setting: vm.hugetlb_pool = $HUGETLB_POOL" ;;
   '2.6' | '3.8' | '3.10' | '4.1' | '4.14' ) echo "Recommended setting: vm.nr_hugepages = $NUM_PG" ;;
    *) echo "Unrecognized kernel version $KERN. Exiting." ;;
esac
# End
```
</details>

### Hugepages Details.sql.bak

Source: [`Hugepages Details.sql.bak`](DB_Scripts/Hugepages%20Details.sql.bak)

Hugepages Details.sql: It contains Oracle administration commands or queries for this database task.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
#!/bin/bash

KERN=`uname -r | awk -F. '{ printf("%d.%d\n",$1,$2); }'`
HPG_SZ=`grep Hugepagesize /proc/meminfo | awk {'print $2'}`
NUM_PG=1
for SEG_BYTES in `ipcs -m | awk {'print $5'} | grep "[0-9][0-9]*"`
do
   MIN_PG=`echo "$SEG_BYTES/($HPG_SZ*1024)" | bc -q`
   if [ $MIN_PG -gt 0 ]; then
      NUM_PG=`echo "$NUM_PG+$MIN_PG+1" | bc -q`
   fi
done
echo $NUM_PG
case $KERN in
   '2.4') HUGETLB_POOL=`echo "$NUM_PG*$HPG_SZ/1024" | bc -q`;
          echo "Recommended setting: vm.hugetlb_pool = $HUGETLB_POOL" ;;
   '2.6' | '3.8' | '3.10' | '4.1' | '4.14' ) echo "Recommended setting: vm.nr_hugepages = $NUM_PG" ;;
    *) echo "Unrecognized kernel version $KERN. Exiting." ;;
esac
# End
```
</details>

### Index Fragmentation.sql

Source: [`Index Fragmentation.sql`](DB_Scripts/Index%20Fragmentation.sql)

Shows indexes that may be wasting space or becoming inefficient.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
REM ------------------------------------------------------------------------------------------------
REM #DESC      : Show fragemented indexes and space savings if rebuilt
REM Usage      : Input parameter: none
REM              Run as SYS
REM Description: This script gets info from statistics generated by "analyze statistics" so the 
REM              quality of the result set depends largely on the currency of the CBO statistics.
REM ------------------------------------------------------------------------------------------------

@plusenv

col idxname 	format a30 	head "Owner.Index"
col tabname 	format a30 	head "Owner.Index"
col owner 	format a8 	head "Owner.Index" trunc
col uniq	format a01	head "U"
col tsname	format a15	head "Tablespace" trunc
col sampsz 	format 9999999 head "Sample|Size"
col xtrblk	format 9999999	head "Extra|Blocks"
col lfcnt	format 9999999 head "Leaf|Blocks"
col blk		format 9999999 	head "Curr|Blocks"
col blvl	format 9	head "BL"
col currmb	format 999999	head "Curr|MB"
col newmb	format 99999	head "New|MB"
col pfitbl	format a06	head "PF-I-L"
col it		format 99	head "IT"
col lanal	format a06	head "LastAnal"
col density	format a04	head "Dens%" trunc

break on owner on tabname

select /*+ ordered */ 
  	 u.name  				owner
  	 ,t.table_name  				tabname
  	 ,o.name  				idxname
  	,decode(bitand(i.property, 1), 0,' ', 1, 'x','?') 	uniq
  	,ts.name 						tsname
  	,to_char(i.analyzetime,'YYMMDD') 			lanal
  	,i.samplesize 						sampsz 
  	,rpad(substr(to_char(100 * i.rowcnt * (sum(h.avgcln) + 11) / (i.leafcnt * (p.value - 66 - i.initrans * 24)), '999.00'),2),6,' ') 	density
  	,lpad(i.pctfree$,2,' ')||'-'||rpad(i.initrans,1,' ')||'-'||rpad(i.blevel,1,' ') 							pfitbl
  	,seg.blocks 						blk
  	,i.leafcnt 						lfcnt
  	,floor((1 - i.pctfree$/100) * i.leafcnt - i.rowcnt * (sum(h.avgcln) + 11) / (p.value - 66 - i.initrans * 24)  ) 			xtrblk
  	,round(seg.bytes/(1024*1024)) 				currmb
  	,(1 + i.pctfree$/100) * (i.rowcnt * (sum(h.avgcln) + 11) / (i.leafcnt * (p.value - 66 - i.initrans * 24)) * seg.bytes/(1024*1204)) 	newmb
from 	 sys.ind$  		i
  	,sys.icol$  		ic
  	,sys.hist_head$  	h
  	,(select value  value from v$parameter where name = 'db_block_size' )  p -- block size 
  	,sys.obj$  		o
  	,dba_indexes  		t
  	,sys.user$  		u
  	,sys.ts$ 		ts
  	,dba_segments 		seg
where 	 i.leafcnt 		> 1 
and	 i.type# 		in (1,4,6)                 -- exclude special types 
and	 ic.obj# 		= i.obj# 
and	 h.obj# 		= i.bo# 
and  	 h.intcol# 		= ic.intcol# 
and	 o.obj# 		= i.obj# 
and	 t.index_name 		= o.name     
and	 t.owner 		= u.name     
and	 o.owner# 		!= 0 
and	 u.user# 		= o.owner# 
and	 i.ts# 			= ts.ts# 
and	 u.name 		= seg.owner 
and	 o.name 		= seg.segment_name 
and 	 seg.blocks 		> i.leafcnt		-- if i.leafcnt > seg.blocks then statistics are not up-to-date
group by 
  	 u.name
  	 ,t.table_name
  	,decode(bitand(i.property, 1), 0,' ', 1, 'x','?')
  	,ts.name
  	,to_char(i.analyzetime,'YYMMDD')
  	,i.samplesize
  	,o.name
  	,i.rowcnt
  	,i.leafcnt
  	,i.initrans
  	,i.pctfree$
  	,p.value
  	,i.blevel
  	,i.leafcnt
  	,seg.bytes
  	,i.pctfree$
  	,i.initrans
  	,seg.blocks
having 	 50 * i.rowcnt * (sum(h.avgcln) + 11) < (i.leafcnt * (p.value - 66 - i.initrans * 24)) * (50 - i.pctfree$) 
and 	 floor((1 - i.pctfree$/100) * i.leafcnt - i.rowcnt * (sum(h.avgcln) + 11) / (p.value - 66 - i.initrans * 24)  ) > 0 
order by 1,2,12;
```
</details>

### lastanal.sql

Source: [`lastanal.sql`](DB_Scripts/lastanal.sql)

Lastanal: It reads object metadata to show table or index details.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
set lines 230
col owner for a12
col table_name for a45
select owner,table_name,num_rows,sample_size,last_analyzed,tablespace_name,global_stats from dba_tables where table_name='&table';
```
</details>

### Oracle License Details.sql

Source: [`Oracle License Details.sql`](DB_Scripts/Oracle%20License%20Details.sql)

Oracle License Details: It contains Oracle administration commands or queries for this database task.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
select
samp.dbid,
fu.name,
samp.version,
detected_usages,
total_samples,
decode(to_char(last_usage_date, 'MM/DD/YYYY, HH:MI:SS'),
NULL, 'FALSE',
to_char(last_sample_date, 'MM/DD/YYYY, HH:MI:SS'), 'TRUE',
'FALSE')
currently_used,
first_usage_date,
last_usage_date,
aux_count,
feature_info,
last_sample_date,
last_sample_period,
sample_interval,
mt.description
from
wri$_dbu_usage_sample samp,
wri$_dbu_feature_usage fu,
wri$_dbu_feature_metadata mt
where
samp.dbid = fu.dbid and
samp.version = fu.version and
fu.name = mt.name and
fu.name not like '_DBFUS_TEST%' and /* filter out test features */
bitand(mt.usg_det_method, 4) != 4 /* filter out disabled features */;
```
</details>

### rman_tablespace_backup.sql

Source: [`rman_tablespace_backup.sql`](DB_Scripts/rman_tablespace_backup.sql)

Rman tablespace backup: It contains Oracle administration commands or queries for this database task.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
configure controlfile autobackup on;
configure controlfile autobackup format for device type disk to '/backup/%F';
configure maxsetsize to unlimited;
configure device type disk parallelism 4;
run
{
allocate channel c1 type disk format '/backup/%I-%Y%M%D-%U' maxpiecesize 3G;
allocate channel c2 type disk format '/backup/%I-%Y%M%D-%U' maxpiecesize 3G;
backup tablespace USERS;
release channel c1 ;
release channel c2 ;
}
```
</details>

### rman_tablespace_backup.sql.bak

Source: [`rman_tablespace_backup.sql.bak`](DB_Scripts/rman_tablespace_backup.sql.bak)

Rman tablespace backup.sql: It contains Oracle administration commands or queries for this database task.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
configure controlfile autobackup on;
configure controlfile autobackup format for device type disk to '/archiva/backup/%F';
configure maxsetsize to unlimited;
configure device type disk parallelism 4;
run
{
allocate channel c1 type disk format '/archiva/backup/%I-%Y%M%D-%U' maxpiecesize 3G;
allocate channel c2 type disk format '/archiva/backup/%I-%Y%M%D-%U' maxpiecesize 3G;
backup tablespace USERS,TOOLS;
release channel c1 ;
release channel c2 ;
}
```
</details>

### sga.sql

Source: [`sga.sql`](DB_Scripts/sga.sql)

Sga: It runs Oracle queries and presents the requested database information in a result table.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
set linesi 190
set pagesi 10000
col COMPONENT format a30
col PARAMETER format a23
select COMPONENT,OPER_TYPE,OPER_MODE,PARAMETER,INITIAL_SIZE/(1024*1024) initial_size,TARGET_SIZE/(1024*1024) target_size,FINAL_SIZE/(1024*1024) final_size,STATUS,START_TIME,END_TIME from v$sga_resize_ops;
```
</details>

### Tablespace_Utilization.sql

Source: [`Tablespace_Utilization.sql`](DB_Scripts/Tablespace_Utilization.sql)

Tablespace Utilization: It runs Oracle queries and presents the requested database information in a result table.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
set pages 80
set lin 120
set echo off
set feed off
column PCT format 999.99
column tbspce format A30
col container for a30
select substr(f.tablespace_name,1,30) tbspce,
     round(f.tsbytes/(1024*1024),0) "ALLOCATED(MB)",
     round(nvl(s.segbytes,0)/(1024*1024),0) "USED(MB)",
     round((nvl(s.segbytes,0)/f.tsbytes)*100,2) PCT,
     lower(vc.name) as container
from
   (select con_id,tablespace_name,sum(bytes) tsbytes from cdb_data_files group by con_id,tablespace_name) f,
   (select con_id,tablespace_name,sum(bytes) segbytes from cdb_segments group by con_id,tablespace_name) s,
   v$containers vc
where f.con_id=s.con_id(+)
  and f.tablespace_name=s.tablespace_name(+)
  and f.con_id=vc.con_id
order by container, tbspce;
```
</details>

### top25frag.sql

Source: [`top25frag.sql`](DB_Scripts/top25frag.sql)

Top25frag: It reads object metadata to show table or index details.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
set lines 300
col owner for a23
select * from (
select owner,table_name,round((blocks*8),2) "size (kb)" ,
round((num_rows*avg_row_len/1024),2) "actual_data (kb)",
(round((blocks*8),2) - round((num_rows*avg_row_len/1024),2)) "wasted_space (kb)", ((round((blocks * 8), 2) - round((num_rows * avg_row_len / 1024), 2)) /
round((blocks * 8), 2)) * 100 - 10 "reclaimable space % "
from dba_tables
where owner in ('&SCHEMA_NAME' ) and (round((blocks*8),2) > round((num_rows*avg_row_len/1024),2))
order by 5 desc ) where rownum < 25;
```
</details>

## Performance and SQL Tuning

```mermaid
flowchart LR
    A[Find slow SQL or wait] --> B[Capture SQL ID / plan]
    B --> C[Compare AWR, waits, and reads]
    C --> D[Change SQL, index, or resources]
    D --> E[Compare elapsed time again]
```

| Script | Simple purpose |
|---|---|
| [`abc.sql`](#abcsql) | Abc: It contains Oracle administration commands or queries for this database task. |
| [`Archive Generation per hour.sql`](#archive-generation-per-hoursql) | Shows how much redo data is generated by hour. |
| [`AWR Retention.sql`](#awr-retentionsql) | Shows the AWR retention settings and how long Oracle keeps performance snapshots. |
| [`awr_plan.sql`](#awrplansql) | Awr plan: It reads historical performance data from AWR or DBA views and turns it into a trend or comparison. |
| [`BACKUP COMMANDS.txt`](#backup-commandstxt) | BACKUP COMMANDS: It contains Oracle administration commands or queries for this database task. |
| [`bestplan.sql`](#bestplansql) | Bestplan: It reads historical performance data from AWR or DBA views and turns it into a trend or comparison. |
| [`coe_xfr_sql_profile.sql`](#coexfrsqlprofilesql) | Coe xfr sql profile: It reads historical performance data from AWR or DBA views and turns it into a trend or comparison. |
| [`Cursor Flush.sql`](#cursor-flushsql) | Cursor Flush: It runs Oracle queries and presents the requested database information in a result table. |
| [`DB Time.sql`](#db-timesql) | Breaks down database time into useful activity types such as SQL and wait time. |
| [`dba_hist_snapshot.sql`](#dbahistsnapshotsql) | Dba hist snapshot: It reads historical performance data from AWR or DBA views and turns it into a trend or comparison. |
| [`dplan.sql`](#dplansql) | Dplan: It runs Oracle queries and presents the requested database information in a result table. |
| [`dplanawr.sql`](#dplanawrsql) | Dplanawr: It reads historical performance data from AWR or DBA views and turns it into a trend or comparison. |
| [`event.sql`](#eventsql) | Event: It runs Oracle queries and presents the requested database information in a result table. |
| [`Find SQL.sql`](#find-sqlsql) | Find SQL: It runs Oracle queries and presents the requested database information in a result table. |
| [`getbinds-sqlid.sql`](#getbinds-sqlidsql) | Looks up detailed information for a given SQL ID. |
| [`Latch Details.sql`](#latch-detailssql) | Latch Details: It runs Oracle queries and presents the requested database information in a result table. |
| [`pchange.sql`](#pchangesql) | Pchange: It reads historical performance data from AWR or DBA views and turns it into a trend or comparison. |
| [`PGA Intensive SQLs.sql`](#pga-intensive-sqlssql) | PGA Intensive SQLs: It reads historical performance data from AWR or DBA views and turns it into a trend or comparison. |
| [`plancursor.sql`](#plancursorsql) | Plancursor: It runs Oracle queries and presents the requested database information in a result table. |
| [`RMAN_Backup_Details.sql`](#rmanbackupdetailssql) | Lists RMAN backup jobs and their status and timing. |
| [`sql_changed_elapsedtime.sql`](#sqlchangedelapsedtimesql) | Sql changed elapsedtime: It reads historical performance data from AWR or DBA views and turns it into a trend or comparison. |
| [`sqlhist.sql`](#sqlhistsql) | Sqlhist: It reads historical performance data from AWR or DBA views and turns it into a trend or comparison. |
| [`sqlhistory.sql`](#sqlhistorysql) | Sqlhistory: It reads historical performance data from AWR or DBA views and turns it into a trend or comparison. |
| [`sqlid.sql`](#sqlidsql) | Looks up detailed information for a given SQL ID. |
| [`sqlid_info.sql`](#sqlidinfosql) | Sqlid info: It reads historical performance data from AWR or DBA views and turns it into a trend or comparison. |
| [`sqlid_phv.sql`](#sqlidphvsql) | Sqlid phv: It reads historical performance data from AWR or DBA views and turns it into a trend or comparison. |
| [`sqlidwaits.sql`](#sqlidwaitssql) | Sqlidwaits: It runs Oracle queries and presents the requested database information in a result table. |
| [`Sqls_doing_full_table_scan.sql`](#sqlsdoingfulltablescansql) | Sqls doing full table scan: It runs Oracle queries and presents the requested database information in a result table. |
| [`sqlstats_history_sqlid.sql`](#sqlstatshistorysqlidsql) | Looks up detailed information for a given SQL ID. |
| [`sqlwaitobj.sql`](#sqlwaitobjsql) | Sqlwaitobj: It runs Oracle queries and presents the requested database information in a result table. |
| [`Temp_TBS_Intensive_Sql.sql`](#temptbsintensivesqlsql) | Temp TBS Intensive Sql: It reads historical performance data from AWR or DBA views and turns it into a trend or comparison. |
| [`top_seg_pio.sql`](#topsegpiosql) | Shows segments with the highest physical I/O. |
| [`top_sqls.sql`](#topsqlssql) | Top sqls: It reads historical performance data from AWR or DBA views and turns it into a trend or comparison. |
| [`Trace_All_Sessions_of_User.sql`](#traceallsessionsofusersql) | Trace All Sessions of User: It contains Oracle administration commands or queries for this database task. |
| [`Useful SQL to query AWR data.sql`](#useful-sql-to-query-awr-datasql) | Useful SQL to query AWR data: It reads historical performance data from AWR or DBA views and turns it into a trend or comparison. |
| [`viewdef.sql`](#viewdefsql) | Viewdef: It runs Oracle queries and presents the requested database information in a result table. |
| [`waitevents_contributors.sql`](#waiteventscontributorssql) | Waitevents contributors: It reads historical performance data from AWR or DBA views and turns it into a trend or comparison. |
| [`whats_changed.sql`](#whatschangedsql) | Whats changed: It reads historical performance data from AWR or DBA views and turns it into a trend or comparison. |

### abc.sql

Source: [`abc.sql`](DB_Scripts/abc.sql)

Abc: It contains Oracle administration commands or queries for this database task.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
abcd
```
</details>

### Archive Generation per hour.sql

Source: [`Archive Generation per hour.sql`](DB_Scripts/Archive%20Generation%20per%20hour.sql)

Shows how much redo data is generated by hour.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
-- When you want to see archivelog generation per hour

set linesize 140
set feedback off
set timing off
set pagesize 1000
col ARCHIVED format a8
col ins    format 99  heading "DB"
col member format a80
col status format a12
col archive_date format a20
col member format a60
col type   format a10
col group#  format 99999999
col min_archive_interval format a20
col max_archive_interval format a20
col h00 heading "H00" format  a3 
col h01 heading "H01" format  a3 
col h02 heading "H02" format  a3 
col h03 heading "H03" format  a3 
col h04 heading "H04" format  a3 
col h05 heading "H05" format  a3 
col h06 heading "H06" format  a3 
col h07 heading "H07" format  a3 
col h08 heading "H08" format  a3 
col h09 heading "H09" format  a3 
col h10 heading "H10" format  a3 
col h11 heading "H11" format  a3 
col h12 heading "H12" format  a3 
col h13 heading "H13" format  a3 
col h14 heading "H14" format  a3 
col h15 heading "H15" format  a3 
col h16 heading "H16" format  a3 
col h17 heading "H17" format  a3 
col h18 heading "H18" format  a3 
col h19 heading "H19" format  a3 
col h20 heading "H20" format  a3 
col h21 heading "H21" format  a3 
col h22 heading "H22" format  a3 
col h23 heading "H23" format  a3 
col total format a6
col date format a10

select * from v$logfile order by group#;
select * from v$log order by SEQUENCE#;

select max( sequence#) last_sequence, max(completion_time) completion_time, max(block_size) block_size from v$archived_log ;

SELECT instance ins,
       log_date "DATE" ,
       lpad(to_char(NVL( COUNT( * ) , 0 )),6,' ') Total,
       lpad(to_char(NVL( SUM( decode( log_hour , '00' , 1 ) ) , 0 )),3,' ') h00 ,
       lpad(to_char(NVL( SUM( decode( log_hour , '01' , 1 ) ) , 0 )),3,' ') h01 ,
       lpad(to_char(NVL( SUM( decode( log_hour , '02' , 1 ) ) , 0 )),3,' ') h02 ,
       lpad(to_char(NVL( SUM( decode( log_hour , '03' , 1 ) ) , 0 )),3,' ') h03 ,
       lpad(to_char(NVL( SUM( decode( log_hour , '04' , 1 ) ) , 0 )),3,' ') h04 ,
       lpad(to_char(NVL( SUM( decode( log_hour , '05' , 1 ) ) , 0 )),3,' ') h05 ,
       lpad(to_char(NVL( SUM( decode( log_hour , '06' , 1 ) ) , 0 )),3,' ') h06 ,
       lpad(to_char(NVL( SUM( decode( log_hour , '07' , 1 ) ) , 0 )),3,' ') h07 ,
       lpad(to_char(NVL( SUM( decode( log_hour , '08' , 1 ) ) , 0 )),3,' ') h08 ,
       lpad(to_char(NVL( SUM( decode( log_hour , '09' , 1 ) ) , 0 )),3,' ') h09 ,
       lpad(to_char(NVL( SUM( decode( log_hour , '10' , 1 ) ) , 0 )),3,' ') h10 ,
       lpad(to_char(NVL( SUM( decode( log_hour , '11' , 1 ) ) , 0 )),3,' ') h11 ,
       lpad(to_char(NVL( SUM( decode( log_hour , '12' , 1 ) ) , 0 )),3,' ') h12 ,
       lpad(to_char(NVL( SUM( decode( log_hour , '13' , 1 ) ) , 0 )),3,' ') h13 ,
       lpad(to_char(NVL( SUM( decode( log_hour , '14' , 1 ) ) , 0 )),3,' ') h14 ,
       lpad(to_char(NVL( SUM( decode( log_hour , '15' , 1 ) ) , 0 )),3,' ') h15 ,
       lpad(to_char(NVL( SUM( decode( log_hour , '16' , 1 ) ) , 0 )),3,' ') h16 ,
       lpad(to_char(NVL( SUM( decode( log_hour , '17' , 1 ) ) , 0 )),3,' ') h17 ,
       lpad(to_char(NVL( SUM( decode( log_hour , '18' , 1 ) ) , 0 )),3,' ') h18 ,
       lpad(to_char(NVL( SUM( decode( log_hour , '19' , 1 ) ) , 0 )),3,' ') h19 ,
       lpad(to_char(NVL( SUM( decode( log_hour , '20' , 1 ) ) , 0 )),3,' ') h20 ,
       lpad(to_char(NVL( SUM( decode( log_hour , '21' , 1 ) ) , 0 )),3,' ') h21 ,
       lpad(to_char(NVL( SUM( decode( log_hour , '22' , 1 ) ) , 0 )),3,' ') h22 ,
       lpad(to_char(NVL( SUM( decode( log_hour , '23' , 1 ) ) , 0 )),3,' ') h23  
FROM   (
        SELECT thread# INSTANCE ,
               TO_CHAR( first_time , 'YYYY-MM-DD' ) log_date ,
               TO_CHAR( first_time , 'hh24' ) log_hour 
        FROM   v$log_history 
       ) 
GROUP  BY 
       instance,log_date
ORDER  BY 
       log_date ; 
       
select trunc(min(completion_time - first_time))||'  Day  '||
       to_char(trunc(sysdate,'dd') + min(completion_time - first_time),'hh24:mm:ss')||chr(10) min_archive_interval, 
       trunc(max(completion_time - first_time))||'  Day  '||
       to_char(trunc(sysdate,'dd') + max(completion_time - first_time),'hh24:mm:ss')||chr(10) max_archive_interval
from gv$archived_log 
where sequence# <> ( select max(sequence#) from gv$archived_log ) ;

set feedback on
set timing on
```
</details>

### AWR Retention.sql

Source: [`AWR Retention.sql`](DB_Scripts/AWR%20Retention.sql)

Shows the AWR retention settings and how long Oracle keeps performance snapshots.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
col dbid format 999999999999
col interval_minutes format 99999 head 'INTERVAL|MINUTES'
col retention_days format 999999 head 'RETENTION|DAYS'
col topnsql format a20


select
	dbid
	, (extract ( hour from snap_interval) * 60 )
	  + (extract ( minute from snap_interval) ) interval_minutes
	, extract( day from retention) retention_days
	, topnsql
from dba_hist_wr_control
/
```
</details>

### awr_plan.sql

Source: [`awr_plan.sql`](DB_Scripts/awr_plan.sql)

Awr plan: It reads historical performance data from AWR or DBA views and turns it into a trend or comparison.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
select * from table(dbms_xplan.display_awr('&sql_id',null,null,'ALL'));
```
</details>

### BACKUP COMMANDS.txt

Source: [`BACKUP COMMANDS.txt`](DB_Scripts/BACKUP%20COMMANDS.txt)

BACKUP COMMANDS: It contains Oracle administration commands or queries for this database task.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
BACKUP QUERIES
------------------------
1.SCHEMA BACKUP WITH Ignore table
---------------------------------------------------
nohup mysqldump -uroot -pmito  --databases zabbixDB  --routines --single-transaction --set-gtid-purged=OFF --ignore-table=zabbixDB.acknowledges --ignore-table=zabbixDB.alerts --ignore-table=zabbixDB.auditlog --ignore-table=zabbixDB.auditlog_details --ignore-table=zabbixDB.events --ignore-table=zabbixDB.event_recovery  --ignore-table=zabbixDB.event_tag --ignore-table=zabbixDB.history --ignore-table=zabbixDB.history_log --ignore-table=zabbixDB.history_str --ignore-table=zabbixDB.history_text --ignore-table=zabbixDB.history_uint --ignore-table=zabbixDB.problem --ignore-table=zabbixDB.problem_tag --ignore-table=zabbixDB.sessions --ignore-table=zabbixDB.trends --ignore-table=zabbixDB.trends_uint --ignore-table=zabbixDB.history_uint_backup --ignore-table=zabbixDB.history_uint zabbixDB >  /backup/full_bkp/pmse01lx0042v/zabbixDB.sql &


2. SCHEMA BACKUP
---------------------------
mysqldump -u root -pmito --databases grafana --triggers --routines --events --single-transaction --set-gtid-purged=OFF > /backup/full_bkp/pmse01lx0042v/grafana.sql


3.FullDB(LOGICAL)
---------------------------
mysqldump -u root -p  --all-databases --triggers --routines --events --single-transaction --set-gtid-purged=OFF > /backup/full_bkp/pmse01lx0042v/all.sql
```
</details>

### bestplan.sql

Source: [`bestplan.sql`](DB_Scripts/bestplan.sql)

Bestplan: It reads historical performance data from AWR or DBA views and turns it into a trend or comparison.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
-- Note that I have modified this script slightly to include snaps with 0 executions.
-- This is to account for situations with very long running statements (that generally
-- cross snapshot boundaries). In these situations, the executions_delta is incremented 
-- in the snapshot when the statement begins. There will be 0 executions_delta in
-- subsequent snapshots, but the time and lio's should still be considered.
set lines 155
col execs for 999,999,999
col etime for 999,999,999.9
col avg_etime for 999,999.999
col avg_cpu_time for 999,999.999
col avg_lio for 999,999,999.9
col avg_pio for 9,999,999.9
col begin_interval_time for a30
col node for 99999
break on plan_hash_value on startup_time skip 1
select sql_id, plan_hash_value, 
sum(execs) execs, 
-- sum(etime) etime, 
sum(etime)/sum(execs) avg_etime, 
sum(cpu_time)/sum(execs) avg_cpu_time,
sum(lio)/sum(execs) avg_lio, 
sum(pio)/sum(execs) avg_pio
from (
select ss.snap_id, ss.instance_number node, begin_interval_time, sql_id, plan_hash_value,
nvl(executions_delta,0) execs,
elapsed_time_delta/1000000 etime,
(elapsed_time_delta/decode(nvl(executions_delta,0),0,1,executions_delta))/1000000 avg_etime,
buffer_gets_delta lio,
disk_reads_delta pio,
cpu_time_delta/1000000 cpu_time,
(buffer_gets_delta/decode(nvl(buffer_gets_delta,0),0,1,executions_delta)) avg_lio,
(cpu_time_delta/decode(nvl(executions_delta,0),0,1,executions_delta)) avg_cpu_time
from DBA_HIST_SQLSTAT S, DBA_HIST_SNAPSHOT SS
where sql_id = nvl('&sql_id','4dqs2k5tynk61')
and ss.snap_id = S.snap_id
and ss.instance_number = S.instance_number 
-- and executions_delta > 0
)
group by sql_id, plan_hash_value
order by 5
/
```
</details>

### coe_xfr_sql_profile.sql

Source: [`coe_xfr_sql_profile.sql`](DB_Scripts/coe_xfr_sql_profile.sql)

Coe xfr sql profile: It reads historical performance data from AWR or DBA views and turns it into a trend or comparison.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
SPO coe_xfr_sql_profile.log;
SET DEF ON TERM OFF ECHO ON FEED OFF VER OFF HEA ON LIN 2000 PAGES 100 LONG 8000000 LONGC 800000 TRIMS ON TI OFF TIMI OFF SERVEROUT ON SIZE 1000000 NUMF "" SQLP SQL>;
SET SERVEROUT ON SIZE UNL;
REM
REM $Header: 215187.1 coe_xfr_sql_profile.sql 11.4.5.5 2013/03/01 carlos.sierra $
REM
REM Copyright (c) 2000-2013, Oracle Corporation. All rights reserved.
REM
REM AUTHOR
REM   carlos.sierra@oracle.com
REM
REM SCRIPT
REM   coe_xfr_sql_profile.sql
REM
REM DESCRIPTION
REM   This script generates another that contains the commands to
REM   create a manual custom SQL Profile out of a known plan from
REM   memory or AWR. The manual custom profile can be implemented
REM   into the same SOURCE system where the plan was retrieved,
REM   or into another similar TARGET system that has same schema
REM   objects referenced by the SQL that generated the known plan.
REM
REM PRE-REQUISITES
REM   1. Oracle Tuning Pack license.
REM
REM PARAMETERS
REM   1. SQL_ID (required)
REM   2. Plan Hash Value for which a manual custom SQL Profile is
REM      needed (required). A list of known plans is presented.
REM      You may choose from list provided or enter a valid phv
REM      from a version of the SQL modified with Hints.
REM
REM EXECUTION
REM   1. Connect into SQL*Plus as user with access to data dictionary.
REM      Do not use SYS.
REM   2. Execute script coe_xfr_sql_profile.sql passing SQL_ID and
REM      plan hash value (parameters can be passed inline or until
REM      requested).
REM
REM EXAMPLE
REM   # sqlplus system
REM   SQL> START coe_xfr_sql_profile.sql [SQL_ID] [PLAN_HASH_VALUE];
REM   SQL> START coe_xfr_sql_profile.sql gnjy0mn4y9pbm 2055843663;
REM   SQL> START coe_xfr_sql_profile.sql gnjy0mn4y9pbm;
REM   SQL> START coe_xfr_sql_profile.sql;
REM
REM NOTES
REM   1. For possible errors see coe_xfr_sql_profile.log
REM   2. If SQLT is installed in SOURCE, you can use instead:
REM      sqlt/utl/sqltprofile.sql
REM   3. Be aware that using DBMS_SQLTUNE requires a license for
REM      Oracle Tuning Pack.
REM   4. Use a DBA user but not SYS.
REM   5. If you get "ORA-06532: Subscript outside of limit, ORA-06512: at line 1"
REM      Then you may consider this change (only in a test and disposable system):
REM      create or replace TYPE sys.sqlprof_attr AS VARRAY(5000) of VARCHAR2(500);
REM
SET TERM ON ECHO OFF;
PRO
PRO Parameter 1:
PRO SQL_ID (required)
PRO
DEF sql_id = '&1';
PRO
WITH
p AS (
SELECT plan_hash_value
  FROM gv$sql_plan
 WHERE sql_id = TRIM('&&sql_id.')
   AND other_xml IS NOT NULL
 UNION
SELECT plan_hash_value
  FROM dba_hist_sql_plan
 WHERE sql_id = TRIM('&&sql_id.')
   AND other_xml IS NOT NULL ),
m AS (
SELECT plan_hash_value,
       SUM(elapsed_time)/SUM(executions) avg_et_secs
  FROM gv$sql
 WHERE sql_id = TRIM('&&sql_id.')
   AND executions > 0
 GROUP BY
       plan_hash_value ),
a AS (
SELECT plan_hash_value,
       SUM(elapsed_time_total)/SUM(executions_total) avg_et_secs
  FROM dba_hist_sqlstat
 WHERE sql_id = TRIM('&&sql_id.')
   AND executions_total > 0
 GROUP BY
       plan_hash_value )
SELECT p.plan_hash_value,
       ROUND(NVL(m.avg_et_secs, a.avg_et_secs)/1e6, 3) avg_et_secs
  FROM p, m, a
 WHERE p.plan_hash_value = m.plan_hash_value(+)
   AND p.plan_hash_value = a.plan_hash_value(+)
 ORDER BY
       avg_et_secs NULLS LAST;
PRO
PRO Parameter 2:
PRO PLAN_HASH_VALUE (required)
PRO
DEF plan_hash_value = '&2';
PRO
PRO Values passed to coe_xfr_sql_profile:
PRO ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
PRO SQL_ID         : "&&sql_id."
PRO PLAN_HASH_VALUE: "&&plan_hash_value."
PRO
SET TERM OFF ECHO ON;
WHENEVER SQLERROR EXIT SQL.SQLCODE;

-- trim parameters
COL sql_id NEW_V sql_id FOR A30;
COL plan_hash_value NEW_V plan_hash_value FOR A30;
SELECT TRIM('&&sql_id.') sql_id, TRIM('&&plan_hash_value.') plan_hash_value FROM DUAL;

VAR sql_text CLOB;
VAR sql_text2 CLOB;
VAR other_xml CLOB;
EXEC :sql_text := NULL;
EXEC :sql_text2 := NULL;
EXEC :other_xml := NULL;

-- get sql_text from memory
DECLARE
  l_sql_text VARCHAR2(32767);
BEGIN -- 10g see bug 5017909
  FOR i IN (SELECT DISTINCT piece, sql_text
              FROM gv$sqltext_with_newlines
             WHERE sql_id = TRIM('&&sql_id.')
             ORDER BY 1, 2)
  LOOP
    IF :sql_text IS NULL THEN
      DBMS_LOB.CREATETEMPORARY(:sql_text, TRUE);
      DBMS_LOB.OPEN(:sql_text, DBMS_LOB.LOB_READWRITE);
    END IF;
    -- removes NUL characters
    l_sql_text := REPLACE(i.sql_text, CHR(00), ' ');
    -- adds a NUL character at the end of each line
    DBMS_LOB.WRITEAPPEND(:sql_text, LENGTH(l_sql_text) + 1, l_sql_text||CHR(00));
  END LOOP;
  -- if found in memory then sql_text is not null
  IF :sql_text IS NOT NULL THEN
    DBMS_LOB.CLOSE(:sql_text);
  END IF;
EXCEPTION
  WHEN OTHERS THEN
    DBMS_OUTPUT.PUT_LINE('getting sql_text from memory: '||SQLERRM);
    :sql_text := NULL;
END;
/

SELECT :sql_text FROM DUAL;

-- get sql_text from awr
DECLARE
  l_sql_text VARCHAR2(32767);
  l_clob_size NUMBER;
  l_offset NUMBER;
BEGIN
  IF :sql_text IS NULL OR NVL(DBMS_LOB.GETLENGTH(:sql_text), 0) = 0 THEN
    SELECT sql_text
      INTO :sql_text2
      FROM dba_hist_sqltext
     WHERE sql_id = TRIM('&&sql_id.')
       AND sql_text IS NOT NULL
       AND ROWNUM = 1;
  END IF;
  -- if found in awr then sql_text2 is not null
  IF :sql_text2 IS NOT NULL THEN
    l_clob_size := NVL(DBMS_LOB.GETLENGTH(:sql_text2), 0);
    l_offset := 1;
    DBMS_LOB.CREATETEMPORARY(:sql_text, TRUE);
    DBMS_LOB.OPEN(:sql_text, DBMS_LOB.LOB_READWRITE);
    -- store in clob as 64 character pieces plus a NUL character at the end of each piece
    WHILE l_offset < l_clob_size
    LOOP
      IF l_clob_size - l_offset > 64 THEN
        l_sql_text := REPLACE(DBMS_LOB.SUBSTR(:sql_text2, 64, l_offset), CHR(00), ' ');
      ELSE -- last piece
        l_sql_text := REPLACE(DBMS_LOB.SUBSTR(:sql_text2, l_clob_size - l_offset + 1, l_offset), CHR(00), ' ');
      END IF;
      DBMS_LOB.WRITEAPPEND(:sql_text, LENGTH(l_sql_text) + 1, l_sql_text||CHR(00));
      l_offset := l_offset + 64;
    END LOOP;
    DBMS_LOB.CLOSE(:sql_text);
  END IF;
EXCEPTION
  WHEN OTHERS THEN
    DBMS_OUTPUT.PUT_LINE('getting sql_text from awr: '||SQLERRM);
    :sql_text := NULL;
END;
/

SELECT :sql_text2 FROM DUAL;
SELECT :sql_text FROM DUAL;

-- validate sql_text
SET TERM ON;
BEGIN
  IF :sql_text IS NULL THEN
    RAISE_APPLICATION_ERROR(-20100, 'SQL_TEXT for SQL_ID &&sql_id. was not found in memory (gv$sqltext_with_newlines) or AWR (dba_hist_sqltext).');
  END IF;
END;
/
SET TERM OFF;

-- get other_xml from memory
BEGIN
  FOR i IN (SELECT other_xml
              FROM gv$sql_plan
             WHERE sql_id = TRIM('&&sql_id.')
               AND plan_hash_value = TO_NUMBER(TRIM('&&plan_hash_value.'))
               AND other_xml IS NOT NULL
             ORDER BY
                   child_number, id)
  LOOP
    :other_xml := i.other_xml;
    EXIT; -- 1st
  END LOOP;
EXCEPTION
  WHEN OTHERS THEN
    DBMS_OUTPUT.PUT_LINE('getting other_xml from memory: '||SQLERRM);
    :other_xml := NULL;
END;
/

-- get other_xml from awr
BEGIN
  IF :other_xml IS NULL OR NVL(DBMS_LOB.GETLENGTH(:other_xml), 0) = 0 THEN
    FOR i IN (SELECT other_xml
                FROM dba_hist_sql_plan
               WHERE sql_id = TRIM('&&sql_id.')
                 AND plan_hash_value = TO_NUMBER(TRIM('&&plan_hash_value.'))
                 AND other_xml IS NOT NULL
               ORDER BY
                     id)
    LOOP
      :other_xml := i.other_xml;
      EXIT; -- 1st
    END LOOP;
  END IF;
EXCEPTION
  WHEN OTHERS THEN
    DBMS_OUTPUT.PUT_LINE('getting other_xml from awr: '||SQLERRM);
    :other_xml := NULL;
END;
/

-- get other_xml from memory from modified SQL
BEGIN
  IF :other_xml IS NULL OR NVL(DBMS_LOB.GETLENGTH(:other_xml), 0) = 0 THEN
    FOR i IN (SELECT other_xml
                FROM gv$sql_plan
               WHERE plan_hash_value = TO_NUMBER(TRIM('&&plan_hash_value.'))
                 AND other_xml IS NOT NULL
               ORDER BY
                     child_number, id)
    LOOP
      :other_xml := i.other_xml;
      EXIT; -- 1st
    END LOOP;
  END IF;
EXCEPTION
  WHEN OTHERS THEN
    DBMS_OUTPUT.PUT_LINE('getting other_xml from memory: '||SQLERRM);
    :other_xml := NULL;
END;
/

-- get other_xml from awr from modified SQL
BEGIN
  IF :other_xml IS NULL OR NVL(DBMS_LOB.GETLENGTH(:other_xml), 0) = 0 THEN
    FOR i IN (SELECT other_xml
                FROM dba_hist_sql_plan
               WHERE plan_hash_value = TO_NUMBER(TRIM('&&plan_hash_value.'))
                 AND other_xml IS NOT NULL
               ORDER BY
                     id)
    LOOP
      :other_xml := i.other_xml;
      EXIT; -- 1st
    END LOOP;
  END IF;
EXCEPTION
  WHEN OTHERS THEN
    DBMS_OUTPUT.PUT_LINE('getting other_xml from awr: '||SQLERRM);
    :other_xml := NULL;
END;
/

SELECT :other_xml FROM DUAL;

-- validate other_xml
SET TERM ON;
BEGIN
  IF :other_xml IS NULL THEN
    RAISE_APPLICATION_ERROR(-20101, 'PLAN for SQL_ID &&sql_id. and PHV &&plan_hash_value. was not found in memory (gv$sql_plan) or AWR (dba_hist_sql_plan).');
  END IF;
END;
/
SET TERM OFF;

-- generates script that creates sql profile in target system:
SET ECHO OFF;
PRO coe_xfr_sql_profile_&&sql_id._&&plan_hash_value..sql.
SET FEED OFF LIN 666 TRIMS ON TI OFF TIMI OFF SERVEROUT ON SIZE 1000000 FOR WOR;
SET SERVEROUT ON SIZE UNL FOR WOR;
SPO OFF;
SPO coe_xfr_sql_profile_&&sql_id._&&plan_hash_value..sql;
DECLARE
  l_pos NUMBER;
  l_clob_size NUMBER;
  l_offset NUMBER;
  l_sql_text VARCHAR2(32767);
  l_len NUMBER;
  l_hint VARCHAR2(32767);
BEGIN
  DBMS_OUTPUT.PUT_LINE('SPO coe_xfr_sql_profile_&&sql_id._&&plan_hash_value..log;');
  DBMS_OUTPUT.PUT_LINE('SET ECHO ON TERM ON LIN 2000 TRIMS ON NUMF 99999999999999999999;');
  DBMS_OUTPUT.PUT_LINE('REM');
  DBMS_OUTPUT.PUT_LINE('REM $Header: 215187.1 coe_xfr_sql_profile_&&sql_id._&&plan_hash_value..sql 11.4.4.4 '||TO_CHAR(SYSDATE, 'YYYY/MM/DD')||' carlos.sierra $');
  DBMS_OUTPUT.PUT_LINE('REM');
  DBMS_OUTPUT.PUT_LINE('REM Copyright (c) 2000-2012, Oracle Corporation. All rights reserved.');
  DBMS_OUTPUT.PUT_LINE('REM');
  DBMS_OUTPUT.PUT_LINE('REM AUTHOR');
  DBMS_OUTPUT.PUT_LINE('REM   carlos.sierra@oracle.com');
  DBMS_OUTPUT.PUT_LINE('REM');
  DBMS_OUTPUT.PUT_LINE('REM SCRIPT');
  DBMS_OUTPUT.PUT_LINE('REM   coe_xfr_sql_profile_&&sql_id._&&plan_hash_value..sql');
  DBMS_OUTPUT.PUT_LINE('REM');
  DBMS_OUTPUT.PUT_LINE('REM DESCRIPTION');
  DBMS_OUTPUT.PUT_LINE('REM   This script is generated by coe_xfr_sql_profile.sql');
  DBMS_OUTPUT.PUT_LINE('REM   It contains the SQL*Plus commands to create a custom');
  DBMS_OUTPUT.PUT_LINE('REM   SQL Profile for SQL_ID &&sql_id. based on plan hash');
  DBMS_OUTPUT.PUT_LINE('REM   value &&plan_hash_value..');
  DBMS_OUTPUT.PUT_LINE('REM   The custom SQL Profile to be created by this script');
  DBMS_OUTPUT.PUT_LINE('REM   will affect plans for SQL commands with signature');
  DBMS_OUTPUT.PUT_LINE('REM   matching the one for SQL Text below.');
  DBMS_OUTPUT.PUT_LINE('REM   Review SQL Text and adjust accordingly.');
  DBMS_OUTPUT.PUT_LINE('REM');
  DBMS_OUTPUT.PUT_LINE('REM PARAMETERS');
  DBMS_OUTPUT.PUT_LINE('REM   None.');
  DBMS_OUTPUT.PUT_LINE('REM');
  DBMS_OUTPUT.PUT_LINE('REM EXAMPLE');
  DBMS_OUTPUT.PUT_LINE('REM   SQL> START coe_xfr_sql_profile_&&sql_id._&&plan_hash_value..sql;');
  DBMS_OUTPUT.PUT_LINE('REM');
  DBMS_OUTPUT.PUT_LINE('REM NOTES');
  DBMS_OUTPUT.PUT_LINE('REM   1. Should be run as SYSTEM or SYSDBA.');
  DBMS_OUTPUT.PUT_LINE('REM   2. User must have CREATE ANY SQL PROFILE privilege.');
  DBMS_OUTPUT.PUT_LINE('REM   3. SOURCE and TARGET systems can be the same or similar.');
  DBMS_OUTPUT.PUT_LINE('REM   4. To drop this custom SQL Profile after it has been created:');
  DBMS_OUTPUT.PUT_LINE('REM      EXEC DBMS_SQLTUNE.DROP_SQL_PROFILE(''coe_&&sql_id._&&plan_hash_value.'');');
  DBMS_OUTPUT.PUT_LINE('REM   5. Be aware that using DBMS_SQLTUNE requires a license');
  DBMS_OUTPUT.PUT_LINE('REM      for the Oracle Tuning Pack.');
  DBMS_OUTPUT.PUT_LINE('REM   6. If you modified a SQL putting Hints in order to produce a desired');
  DBMS_OUTPUT.PUT_LINE('REM      Plan, you can remove the artifical Hints from SQL Text pieces below.');
  DBMS_OUTPUT.PUT_LINE('REM      By doing so you can create a custom SQL Profile for the original');
  DBMS_OUTPUT.PUT_LINE('REM      SQL but with the Plan captured from the modified SQL (with Hints).');
  DBMS_OUTPUT.PUT_LINE('REM');
  DBMS_OUTPUT.PUT_LINE('WHENEVER SQLERROR EXIT SQL.SQLCODE;');
  DBMS_OUTPUT.PUT_LINE('REM');
  DBMS_OUTPUT.PUT_LINE('VAR signature NUMBER;');
  DBMS_OUTPUT.PUT_LINE('VAR signaturef NUMBER;');
  DBMS_OUTPUT.PUT_LINE('REM');
  DBMS_OUTPUT.PUT_LINE('DECLARE');
  DBMS_OUTPUT.PUT_LINE('sql_txt CLOB;');
  DBMS_OUTPUT.PUT_LINE('h       SYS.SQLPROF_ATTR;');
  DBMS_OUTPUT.PUT_LINE('PROCEDURE wa (p_line IN VARCHAR2) IS');
  DBMS_OUTPUT.PUT_LINE('BEGIN');
  DBMS_OUTPUT.PUT_LINE('DBMS_LOB.WRITEAPPEND(sql_txt, LENGTH(p_line), p_line);');
  DBMS_OUTPUT.PUT_LINE('END wa;');
  DBMS_OUTPUT.PUT_LINE('BEGIN');
  DBMS_OUTPUT.PUT_LINE('DBMS_LOB.CREATETEMPORARY(sql_txt, TRUE);');
  DBMS_OUTPUT.PUT_LINE('DBMS_LOB.OPEN(sql_txt, DBMS_LOB.LOB_READWRITE);');
  DBMS_OUTPUT.PUT_LINE('-- SQL Text pieces below do not have to be of same length.');
  DBMS_OUTPUT.PUT_LINE('-- So if you edit SQL Text (i.e. removing temporary Hints),');
  DBMS_OUTPUT.PUT_LINE('-- there is no need to edit or re-align unmodified pieces.');
  l_clob_size := NVL(DBMS_LOB.GETLENGTH(:sql_text), 0);
  l_offset := 1;
  WHILE l_offset < l_clob_size
  LOOP
    l_pos := DBMS_LOB.INSTR(:sql_text, CHR(00), l_offset);
    IF l_pos > 0 THEN
      l_len := l_pos - l_offset;
    ELSE -- last piece
      l_len := l_clob_size - l_pos + 1;
    END IF;
    l_sql_text := DBMS_LOB.SUBSTR(:sql_text, l_len, l_offset);
    /* cannot do such 3 replacement since a line could end with a comment using "--"
    l_sql_text := REPLACE(l_sql_text, CHR(10), ' '); -- replace LF with SP
    l_sql_text := REPLACE(l_sql_text, CHR(13), ' '); -- replace CR with SP
    l_sql_text := REPLACE(l_sql_text, CHR(09), ' '); -- replace TAB with SP
    */
    l_offset := l_offset + l_len + 1;
    IF l_len > 0 THEN
      IF INSTR(l_sql_text, '''[') + INSTR(l_sql_text, ']''') = 0 THEN
        l_sql_text := '['||l_sql_text||']';
      ELSIF INSTR(l_sql_text, '''{') + INSTR(l_sql_text, '}''') = 0 THEN
        l_sql_text := '{'||l_sql_text||'}';
      ELSIF INSTR(l_sql_text, '''<') + INSTR(l_sql_text, '>''') = 0 THEN
        l_sql_text := '<'||l_sql_text||'>';
      ELSIF INSTR(l_sql_text, '''(') + INSTR(l_sql_text, ')''') = 0 THEN
        l_sql_text := '('||l_sql_text||')';
      ELSIF INSTR(l_sql_text, '''"') + INSTR(l_sql_text, '"''') = 0 THEN
        l_sql_text := '"'||l_sql_text||'"';
      ELSIF INSTR(l_sql_text, '''|') + INSTR(l_sql_text, '|''') = 0 THEN
        l_sql_text := '|'||l_sql_text||'|';
      ELSIF INSTR(l_sql_text, '''~') + INSTR(l_sql_text, '~''') = 0 THEN
        l_sql_text := '~'||l_sql_text||'~';
      ELSIF INSTR(l_sql_text, '''^') + INSTR(l_sql_text, '^''') = 0 THEN
        l_sql_text := '^'||l_sql_text||'^';
      ELSIF INSTR(l_sql_text, '''@') + INSTR(l_sql_text, '@''') = 0 THEN
        l_sql_text := '@'||l_sql_text||'@';
      ELSIF INSTR(l_sql_text, '''#') + INSTR(l_sql_text, '#''') = 0 THEN
        l_sql_text := '#'||l_sql_text||'#';
      ELSIF INSTR(l_sql_text, '''%') + INSTR(l_sql_text, '%''') = 0 THEN
        l_sql_text := '%'||l_sql_text||'%';
      ELSIF INSTR(l_sql_text, '''$') + INSTR(l_sql_text, '$''') = 0 THEN
        l_sql_text := '$'||l_sql_text||'$';
      ELSE
        l_sql_text := CHR(96)||l_sql_text||CHR(96);
      END IF;
      DBMS_OUTPUT.PUT_LINE('wa(q'''||l_sql_text||''');');
    END IF;
  END LOOP;
  DBMS_OUTPUT.PUT_LINE('DBMS_LOB.CLOSE(sql_txt);');
  DBMS_OUTPUT.PUT_LINE('h := SYS.SQLPROF_ATTR(');
  DBMS_OUTPUT.PUT_LINE('q''[BEGIN_OUTLINE_DATA]'',');
  FOR i IN (SELECT /*+ opt_param('parallel_execution_enabled', 'false') */
                   SUBSTR(EXTRACTVALUE(VALUE(d), '/hint'), 1, 4000) hint
              FROM TABLE(XMLSEQUENCE(EXTRACT(XMLTYPE(:other_xml), '/*/outline_data/hint'))) d)
  LOOP
    l_hint := i.hint;
    WHILE NVL(LENGTH(l_hint), 0) > 0
    LOOP
      IF LENGTH(l_hint) <= 500 THEN
        DBMS_OUTPUT.PUT_LINE('q''['||l_hint||']'',');
        l_hint := NULL;
      ELSE
        l_pos := INSTR(SUBSTR(l_hint, 1, 500), ' ', -1);
        DBMS_OUTPUT.PUT_LINE('q''['||SUBSTR(l_hint, 1, l_pos)||']'',');
        l_hint := '   '||SUBSTR(l_hint, l_pos);
      END IF;
    END LOOP;
  END LOOP;
  DBMS_OUTPUT.PUT_LINE('q''[END_OUTLINE_DATA]'');');
  DBMS_OUTPUT.PUT_LINE(':signature := DBMS_SQLTUNE.SQLTEXT_TO_SIGNATURE(sql_txt);');
  DBMS_OUTPUT.PUT_LINE(':signaturef := DBMS_SQLTUNE.SQLTEXT_TO_SIGNATURE(sql_txt, TRUE);');
  DBMS_OUTPUT.PUT_LINE('DBMS_SQLTUNE.IMPORT_SQL_PROFILE (');
  DBMS_OUTPUT.PUT_LINE('sql_text    => sql_txt,');
  DBMS_OUTPUT.PUT_LINE('profile     => h,');
  DBMS_OUTPUT.PUT_LINE('name        => ''coe_&&sql_id._&&plan_hash_value.'',');
  DBMS_OUTPUT.PUT_LINE('description => ''coe &&sql_id. &&plan_hash_value. ''||:signature||'' ''||:signaturef||'''',');
  DBMS_OUTPUT.PUT_LINE('category    => ''DEFAULT'',');
  DBMS_OUTPUT.PUT_LINE('validate    => TRUE,');
  DBMS_OUTPUT.PUT_LINE('replace     => TRUE,');
  DBMS_OUTPUT.PUT_LINE('force_match => FALSE /* TRUE:FORCE (match even when different literals in SQL). FALSE:EXACT (similar to CURSOR_SHARING) */ );');
  DBMS_OUTPUT.PUT_LINE('DBMS_LOB.FREETEMPORARY(sql_txt);');
  DBMS_OUTPUT.PUT_LINE('END;');
  DBMS_OUTPUT.PUT_LINE('/');
  DBMS_OUTPUT.PUT_LINE('WHENEVER SQLERROR CONTINUE');
  DBMS_OUTPUT.PUT_LINE('SET ECHO OFF;');
  DBMS_OUTPUT.PUT_LINE('PRINT signature');
  DBMS_OUTPUT.PUT_LINE('PRINT signaturef');
  DBMS_OUTPUT.PUT_LINE('PRO');
  DBMS_OUTPUT.PUT_LINE('PRO ... manual custom SQL Profile has been created');
  DBMS_OUTPUT.PUT_LINE('PRO');
  DBMS_OUTPUT.PUT_LINE('SET TERM ON ECHO OFF LIN 80 TRIMS OFF NUMF "";');
  DBMS_OUTPUT.PUT_LINE('SPO OFF;');
  DBMS_OUTPUT.PUT_LINE('PRO');
  DBMS_OUTPUT.PUT_LINE('PRO COE_XFR_SQL_PROFILE_&&sql_id._&&plan_hash_value. completed');
END;
/
SPO OFF;
SET DEF ON TERM ON ECHO OFF FEED 6 VER ON HEA ON LIN 80 PAGES 14 LONG 80 LONGC 80 TRIMS OFF TI OFF TIMI OFF SERVEROUT OFF NUMF "" SQLP SQL>;
SET SERVEROUT OFF;
PRO
PRO Execute coe_xfr_sql_profile_&&sql_id._&&plan_hash_value..sql
PRO on TARGET system in order to create a custom SQL Profile
PRO with plan &&plan_hash_value linked to adjusted sql_text.
PRO
UNDEFINE 1 2 sql_id plan_hash_value
CL COL
PRO
PRO COE_XFR_SQL_PROFILE completed.
```
</details>

### Cursor Flush.sql

Source: [`Cursor Flush.sql`](DB_Scripts/Cursor%20Flush.sql)

Cursor Flush: It runs Oracle queries and presents the requested database information in a result table.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
First get the address, hash_value of the sql_id

select ADDRESS, HASH_VALUE from V$SQLAREA where SQL_ID like '5qd8a442c328k';

ADDRESS          HASH_VALUE
---------------  ------------
C000007067F39FF0  4000666812

Now flush the query

SQL> exec DBMS_SHARED_POOL.PURGE ('C000007067F39FF0, 4000666812', 'C');

Note : For RAC, same need to be executed on all the nodes .
```
</details>

### DB Time.sql

Source: [`DB Time.sql`](DB_Scripts/DB%20Time.sql)

Breaks down database time into useful activity types such as SQL and wait time.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
----------------------------------------------------------------------------------------
--
-- File name:   dbtime.sql
-- Purpose:     Find busiest time periods in AWR.
--
-- Usage:       This scripts prompts for three values, all of which can be left blank.
--
--              instance_number: set to limit to a single instance in RAC environment
--
--              begin_snap_id: set it you want to limit to a specific range, defaults to 0
--
--              end_snap_id: set it you want to limit to a specific range, defaults to 99999999
--
--
---------------------------------------------------------------------------------------
set lines 155
col dbtime for 999,999.99
col begin_timestamp for a40
select * from (
select begin_snap, end_snap, timestamp begin_timestamp, inst, a/1000000/60 DBtime from
(
select
 e.snap_id end_snap,
 lag(e.snap_id) over (order by e.snap_id) begin_snap,
 lag(s.end_interval_time) over (order by e.snap_id) timestamp,
 s.instance_number inst,
 e.value,
 nvl(value-lag(value) over (order by e.snap_id),0) a
from dba_hist_sys_time_model e, DBA_HIST_SNAPSHOT s
where s.snap_id = e.snap_id
 and e.instance_number = s.instance_number
 and to_char(e.instance_number) like nvl('&instance_number',to_char(e.instance_number))
 and stat_name             = 'DB time'
)
where  begin_snap between nvl('&begin_snap_id',0) and nvl('&end_snap_id',99999999)
and begin_snap=end_snap-1
order by dbtime desc
)
where rownum < 31
/
```
</details>

### dba_hist_snapshot.sql

Source: [`dba_hist_snapshot.sql`](DB_Scripts/dba_hist_snapshot.sql)

Dba hist snapshot: It reads historical performance data from AWR or DBA views and turns it into a trend or comparison.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
col snap_id		format 99999
col ServerTime		format a18
col MyTime		format a18
select 	 snap_id
	,to_char(BEGIN_INTERVAL_TIME,'YYYY/MM/DD HH24:MI')			  ServerTime
	,to_char(new_time(BEGIN_INTERVAL_TIME+(5.5/24),'GMT','GMT'),'YYYY/MM/DD HH24:MI') MyTime
from 	 dba_hist_snapshot
order by 1
;
select 	 to_char(min(BEGIN_INTERVAL_TIME),'YYYY/MM/DD HH24:MI')	MinServer
	,to_char(new_time(min(BEGIN_INTERVAL_TIME),'GMT','PDT'),'YYYY/MM/DD HH24:MI') MinMyTime
	,to_char(max(BEGIN_INTERVAL_TIME),'YYYY/MM/DD HH24:MI') MaxServer
	,to_char(new_time(max(BEGIN_INTERVAL_TIME),'GMT','PDT'),'YYYY/MM/DD HH24:MI') MaxMyTime
from     dba_hist_snapshot
;




[oracle@pmdb01b anish]$ cat pchange.sql
set lines 155
col execs for 999,999,999
col avg_etime for 999,999.999
col avg_lio for 999,999,999.9
col begin_interval_time for a30
col node for 99999
break on plan_hash_value on startup_time skip 1
select ss.snap_id, ss.instance_number node, begin_interval_time, sql_id, plan_hash_value,
nvl(executions_delta,0) execs,
(elapsed_time_delta/decode(nvl(executions_delta,0),0,1,executions_delta))/1000000 avg_etime,
(buffer_gets_delta/decode(nvl(buffer_gets_delta,0),0,1,executions_delta)) avg_lio
from DBA_HIST_SQLSTAT S, DBA_HIST_SNAPSHOT SS
where sql_id = nvl('&sql_id','4dqs2k5tynk61')
and ss.snap_id = S.snap_id
and ss.instance_number = S.instance_number
and executions_delta > 0
order by 1, 2, 3
/
```
</details>

### dplan.sql

Source: [`dplan.sql`](DB_Scripts/dplan.sql)

Dplan: It runs Oracle queries and presents the requested database information in a result table.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
set lines 150
select * from table(dbms_xplan.display_cursor('&sql_id','&child_no','typical'))
/
```
</details>

### dplanawr.sql

Source: [`dplanawr.sql`](DB_Scripts/dplanawr.sql)

Dplanawr: It reads historical performance data from AWR or DBA views and turns it into a trend or comparison.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
SELECT * FROM table(dbms_xplan.display_awr(nvl('&sql_id','a96b61z6vp3un'),nvl('&plan_hash_value',null),null,'typical +peeked_binds'))
/
```
</details>

### event.sql

Source: [`event.sql`](DB_Scripts/event.sql)

Event: It runs Oracle queries and presents the requested database information in a result table.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
set linesi 190
col name format a40
col parameter1 format a40
col parameter2 format a40
col parameter3 format a40
select name,parameter1,parameter2,parameter3 from v$event_name where name like '%&1%';
```
</details>

### Find SQL.sql

Source: [`Find SQL.sql`](DB_Scripts/Find%20SQL.sql)

Find SQL: It runs Oracle queries and presents the requested database information in a result table.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
accept sql_text -
prompt 'Enter sql_text :'
set pagesi 1000
set linesi 190
set verify off
column sql_text format a55
col sql_id format a20
col last_active_time format a30
select  sql_id,plan_hash_value,SQL_PLAN_BASELINE,max(last_active_time) last_active_time,max(sql_text) sql_text from v$sql where lower(sql_text) like lower('%&sql_text%') and sql_text not like '%where sql_text like%' group by sql_id,plan_hash_value,SQL_PLAN_BASELINE order by 4;
undef sql_text;
```
</details>

### getbinds-sqlid.sql

Source: [`getbinds-sqlid.sql`](DB_Scripts/getbinds-sqlid.sql)

Looks up detailed information for a given SQL ID.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql


col username format a15
col sid format 9999

col datatype_string format a15 head 'DATA TYPE'
col child_nume format 999999 head 'CHILD|NUMBER'
col position format 999 head 'POS'
col name format a20
col value_string format a40
col bind_string format a40
col type_name format a15


set line 200

col u_sql_id new_value u_sql_id noprint

set term on feed on echo off pause off verify off
prompt Which SQL_ID? :

set term off feed off
select '&1' u_sql_id from dual;
set term on feed on

var v_sql_id varchar2(30)
exec :v_sql_id := '&u_sql_id'

break on inst_id on child_address on child_number on plan_hash_value

with plans as (
   select distinct inst_id, address, sql_id, child_address, child_number, plan_hash_value
   from gv$sql_plan
   where sql_id = :v_sql_id
)
select
   b.inst_id
   , b.child_address
   , b.child_number
   , p.plan_hash_value
   , b.position
   , b.name
   , b.value_string
	, anydata.GETTYPENAME(b.value_anydata) type_name
	-- use the anydata values as they are sometimes more reliable dependent on oracle version
	, case anydata.GETTYPENAME(b.value_anydata)
		when 'SYS.VARCHAR' then  anydata.accessvarchar(b.value_anydata)
		when 'SYS.VARCHAR2' then anydata.accessvarchar2(b.value_anydata)
		when 'SYS.CHAR' then anydata.accesschar(b.value_anydata)
		when 'SYS.DATE' then to_char(anydata.accessdate(b.value_anydata),'yyyy-mm-dd hh24:mi:ss')
		when 'SYS.TIMESTAMP' then to_char(anydata.accesstimestamp(b.value_anydata),'yyyy-mm-dd hh24:mi:ss')
				when 'SYS.NUMBER' then to_char(anydata.accessnumber(b.value_anydata))
	end bind_string
from GV$SQL_BIND_CAPTURE b
join plans p on p.address = b.address
   and p.inst_id = b.inst_id
   and p.sql_id = b.sql_id
   and p.child_address = b.child_address
   and p.child_number = b.child_number
where b.sql_id = :v_sql_id
order by b.inst_id, b.child_address, b.child_number, b.position
/


undef 1
```
</details>

### Latch Details.sql

Source: [`Latch Details.sql`](DB_Scripts/Latch%20Details.sql)

Latch Details: It runs Oracle queries and presents the requested database information in a result table.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
select v.*
from
  (select
      name, inst_id,
      gets,
      misses,
      round(misses*100/(gets+1), 3) misses_gets_pct,
      spin_gets,
      sleep1,
      sleep2,
      sleep3,
      wait_time,
      round(wait_time/1000000) wait_time_seconds,
   rank () over
     (order by wait_time desc) as misses_rank
   from
      gv$latch
   where gets + misses + sleep1 + wait_time > 0
   order by
      wait_time desc
  ) v
where
   misses_rank <= 20;
```
</details>

### pchange.sql

Source: [`pchange.sql`](DB_Scripts/pchange.sql)

Pchange: It reads historical performance data from AWR or DBA views and turns it into a trend or comparison.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
set lines 155
col execs for 999,999,999
col avg_etime for 999,999.999
col avg_lio for 999,999,999.9
col begin_interval_time for a30
col node for 99999
break on plan_hash_value on startup_time skip 1
select ss.snap_id, ss.instance_number node, begin_interval_time, sql_id, plan_hash_value,
nvl(executions_delta,0) execs,
(elapsed_time_delta/decode(nvl(executions_delta,0),0,1,executions_delta))/1000000 avg_etime,
(buffer_gets_delta/decode(nvl(buffer_gets_delta,0),0,1,executions_delta)) avg_lio
from DBA_HIST_SQLSTAT S, DBA_HIST_SNAPSHOT SS
where sql_id = nvl('&sql_id','4dqs2k5tynk61')
and ss.snap_id = S.snap_id
and ss.instance_number = S.instance_number 
and executions_delta > 0
order by 1, 2, 3
/
```
</details>

### PGA Intensive SQLs.sql

Source: [`PGA Intensive SQLs.sql`](DB_Scripts/PGA%20Intensive%20SQLs.sql)

PGA Intensive SQLs: It reads historical performance data from AWR or DBA views and turns it into a trend or comparison.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
SELECT 
       h.sql_id,
       ROUND(MAX(h.pga_allocated)/POWER(2,30),1) max_pga_gb,
       DBMS_LOB.SUBSTR(s.sql_text, 1000) sql_text
  FROM dba_hist_active_sess_history h,
       dba_hist_sqltext s
 WHERE h.pga_allocated > 2*POWER(2,30)
   AND h.sql_id IS NOT NULL
   AND h.snap_id BETWEEN 83426 AND 84165
   AND h.dbid = '&dbid'
   AND s.sql_id(+) = h.sql_id AND s.dbid(+) = '&dbid'
   AND s.con_id(+) = h.con_id
 GROUP BY
       h.sql_id,
       DBMS_LOB.SUBSTR(s.sql_text, 1000)
 ORDER BY
       2 DESC, 1;
```
</details>

### plancursor.sql

Source: [`plancursor.sql`](DB_Scripts/plancursor.sql)

Plancursor: It runs Oracle queries and presents the requested database information in a result table.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
select plan_table_output from table(dbms_xplan.display_cursor('&sql_id',null,'TYPICAL'))
/
```
</details>

### RMAN_Backup_Details.sql

Source: [`RMAN_Backup_Details.sql`](DB_Scripts/RMAN_Backup_Details.sql)

Lists RMAN backup jobs and their status and timing.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
set lines 220
set pages 1000
col cf for 9,999
col df for 9,999
col elapsed_seconds heading "ELAPSED|SECONDS"
col i0 for 9,999
col i1 for 9,999
col l for 9,999
col output_mbytes for 9,999,999 heading "OUTPUT|MBYTES"
col session_recid for 999999 heading "SESSION|RECID"
col session_stamp for 99999999999 heading "SESSION|STAMP"
col status for a10 trunc
col time_taken_display for a10 heading "TIME|TAKEN"
col output_instance for 9999 heading "OUT|INST"
select
  j.session_recid, j.session_stamp,
  to_char(j.start_time, 'yyyy-mm-dd hh24:mi:ss') start_time,
  to_char(j.end_time, 'yyyy-mm-dd hh24:mi:ss') end_time,
  (j.output_bytes/1024/1024) output_mbytes, j.status, j.input_type,
  decode(to_char(j.start_time, 'd'), 1, 'Sunday', 2, 'Monday',
                                     3, 'Tuesday', 4, 'Wednesday',
                                     5, 'Thursday', 6, 'Friday',
                                     7, 'Saturday') dow,
  j.elapsed_seconds, j.time_taken_display,
  x.cf, x.df, x.i0, x.i1, x.l,
  ro.inst_id output_instance
from V$RMAN_BACKUP_JOB_DETAILS j
  left outer join (select
                     d.session_recid, d.session_stamp,
                     sum(case when d.controlfile_included = 'YES' then d.pieces else 0 end) CF,
                     sum(case when d.controlfile_included = 'NO'
                               and d.backup_type||d.incremental_level = 'D' then d.pieces else 0 end) DF,
                     sum(case when d.backup_type||d.incremental_level = 'D0' then d.pieces else 0 end) I0,
                     sum(case when d.backup_type||d.incremental_level = 'I1' then d.pieces else 0 end) I1,
                     sum(case when d.backup_type = 'L' then d.pieces else 0 end) L
                   from
                     V$BACKUP_SET_DETAILS d
                     join V$BACKUP_SET s on s.set_stamp = d.set_stamp and s.set_count = d.set_count
                   where s.input_file_scan_only = 'NO'
                   group by d.session_recid, d.session_stamp) x
    on x.session_recid = j.session_recid and x.session_stamp = j.session_stamp
  left outer join (select o.session_recid, o.session_stamp, min(inst_id) inst_id
                   from GV$RMAN_OUTPUT o
                   group by o.session_recid, o.session_stamp)
    ro on ro.session_recid = j.session_recid and ro.session_stamp = j.session_stamp
where j.start_time > trunc(sysdate)-&NUMBER_OF_DAYS
order by j.start_time;
```
</details>

### sql_changed_elapsedtime.sql

Source: [`sql_changed_elapsedtime.sql`](DB_Scripts/sql_changed_elapsedtime.sql)

Sql changed elapsedtime: It reads historical performance data from AWR or DBA views and turns it into a trend or comparison.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
WITH
per_time AS (
SELECT 
       h.dbid,
       h.sql_id,
       SYSDATE - CAST(s.end_interval_time AS DATE) days_ago,
       SUM(h.elapsed_time_total) / SUM(h.executions_total) time_per_exec
  FROM dba_hist_sqlstat h,
       dba_hist_snapshot s
 WHERE h.snap_id BETWEEN &beginsnap AND &endsnap
   AND h.dbid = &DBID
   AND h.executions_total > 0
   AND h.plan_hash_value > 0
   AND s.snap_id = h.snap_id
   AND s.dbid = h.dbid
   AND s.instance_number = h.instance_number
   AND CAST(s.end_interval_time AS DATE) > SYSDATE - 31
 GROUP BY
       h.dbid,
       h.sql_id,
       SYSDATE - CAST(s.end_interval_time AS DATE)
),
avg_time AS (
SELECT 
       dbid,
       sql_id,
       MEDIAN(time_per_exec) med_time_per_exec,
       STDDEV(time_per_exec) std_time_per_exec,
       AVG(time_per_exec)    avg_time_per_exec,
       MIN(time_per_exec)    min_time_per_exec,
       MAX(time_per_exec)    max_time_per_exec
  FROM per_time
 GROUP BY
       dbid,
       sql_id
HAVING COUNT(*) >= 10
   AND MAX(days_ago) - MIN(days_ago) >= 5
   AND MEDIAN(time_per_exec) > 1e4
),
time_over_median AS (
SELECT 
       h.dbid,
       h.sql_id,
       h.days_ago,
       (h.time_per_exec / a.med_time_per_exec) time_per_exec_over_med,
       a.med_time_per_exec,
       a.std_time_per_exec,
       a.avg_time_per_exec,
       a.min_time_per_exec,
       a.max_time_per_exec
  FROM per_time h, avg_time a
 WHERE a.sql_id = h.sql_id
),
ranked AS (
SELECT 
       RANK () OVER (ORDER BY ABS(REGR_SLOPE(t.time_per_exec_over_med, t.days_ago)) DESC) rank_num,
       t.dbid,
       t.sql_id,
       CASE WHEN REGR_SLOPE(t.time_per_exec_over_med, t.days_ago) > 0 THEN 'IMPROVING' ELSE 'REGRESSING' END change,
       ROUND(REGR_SLOPE(t.time_per_exec_over_med, t.days_ago), 3) slope,
       ROUND(AVG(t.med_time_per_exec)/1e6, 3) med_secs_per_exec,
       ROUND(AVG(t.std_time_per_exec)/1e6, 3) std_secs_per_exec,
       ROUND(AVG(t.avg_time_per_exec)/1e6, 3) avg_secs_per_exec,
       ROUND(MIN(t.min_time_per_exec)/1e6, 3) min_secs_per_exec,
       ROUND(MAX(t.max_time_per_exec)/1e6, 3) max_secs_per_exec
  FROM time_over_median t
 GROUP BY
       t.dbid,
       t.sql_id
HAVING ABS(REGR_SLOPE(t.time_per_exec_over_med, t.days_ago)) > 0.1
)
SELECT 
       DISTINCT
       r.rank_num,
       r.sql_id,
       r.change,
       r.slope,
       r.med_secs_per_exec med_secs_per_exec,
       r.std_secs_per_exec std_secs_per_exec,
       r.avg_secs_per_exec avg_secs_per_exec,
       r.min_secs_per_exec min_secs_per_exec,
       r.max_secs_per_exec max_secs_per_exec,
       COUNT(DISTINCT p.plan_hash_value) plans,
       REPLACE(DBMS_LOB.SUBSTR(s.sql_text, 1000), CHR(10)) sql_text
  FROM ranked r,
       dba_hist_sqltext s,
       dba_hist_sql_plan p
 WHERE r.rank_num <= 20
   AND s.dbid(+) = r.dbid AND s.sql_id(+) = r.sql_id
   AND p.dbid(+) = r.dbid AND p.sql_id(+) = r.sql_id
 GROUP BY
       r.rank_num,
       r.sql_id,
       r.change,
       r.slope,
       r.med_secs_per_exec,
       r.std_secs_per_exec,
       r.avg_secs_per_exec,
       r.min_secs_per_exec,
       r.max_secs_per_exec,
       REPLACE(DBMS_LOB.SUBSTR(s.sql_text, 1000), CHR(10))
 ORDER BY
       r.rank_num;
```
</details>

### sqlhist.sql

Source: [`sqlhist.sql`](DB_Scripts/sqlhist.sql)

Sqlhist: It reads historical performance data from AWR or DBA views and turns it into a trend or comparison.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
set lines 155
col execs for 999,999,999
col avg_etime for 999,999.999
col avg_lio for 999,999,999.9
col begin_interval_time for a30
col node for 99999
break on plan_hash_value on startup_time skip 1
select ss.snap_id, ss.instance_number node, begin_interval_time, sql_id, plan_hash_value,
nvl(executions_delta,0) execs,
(elapsed_time_delta/decode(nvl(executions_delta,0),0,1,executions_delta))/1000000 avg_etime,
(buffer_gets_delta/decode(nvl(buffer_gets_delta,0),0,1,executions_delta)) avg_lio
from DBA_HIST_SQLSTAT S, DBA_HIST_SNAPSHOT SS
where sql_id = nvl('&sql_id','4dqs2k5tynk61')
and ss.snap_id = S.snap_id
and ss.instance_number = S.instance_number 
and executions_delta > 0
order by 1, 2, 3
/
```
</details>

### sqlhistory.sql

Source: [`sqlhistory.sql`](DB_Scripts/sqlhistory.sql)

Sqlhistory: It reads historical performance data from AWR or DBA views and turns it into a trend or comparison.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
set linesize 400 pagesize 400
col END_INTERVAL_TIME for a29
col MODULE for a19
col SCHEMA for a10

select s.end_interval_time, h.instance_number as Inst_num, h.plan_hash_value as PHV, h.module, h.parsing_schema_name as SCHEMA, h.executions_delta,
h.rows_processed_delta, h.elapsed_time_delta from dba_hist_sqlstat h, dba_hist_snapshot s
WHERE  h.dbid = '&DBID' AND h.sql_id = '&SQLID' AND h.snap_id = s.snap_id AND h.dbid = s.dbid AND h.instance_number = s.instance_number
ORDER BY s.end_interval_time, h.instance_number;
```
</details>

### sqlid.sql

Source: [`sqlid.sql`](DB_Scripts/sqlid.sql)

Looks up detailed information for a given SQL ID.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
set lines 250
undef sql_id
accept sql_id prompt 'Enter sql_id : '

col apwpx               format 99999.999        head 'AppWms|PerX'
col bgpx                format 999999999        head 'BGets|PerX'
col conw                format 99999.999        head 'Conwms|PerX'
col cpx                 format 99999999.999     head 'CPUms|PerX'
col drpx                format 9999999.99       head 'DReads|PerX'
col fetchx              format 99999            head 'Fetchs|PerX'
col sortx               format 999              head 'Sorts|PerX'
col elpx                format 99999999.999     head 'Elapms|PerX'
col exec                format 999999999999     head 'Execs'
col iowpx               format 99999999.999     head 'IOWms|PerX'
col latime              format a11              head 'Last Active'
col lltime              format a09              head 'Last Load'
col maxsnapid           format 999999           head 'Max|SnapId'
col m                   format a01      trunc
col minsnapid           format 999999           head 'Min|SnapId'
col module              format a14      trunc   head 'Module'
col o                   format a01              head 'O'                trunc
col opt_mode            format a08      trunc   head 'Opt|Mode'         trunc
col parse_usr           format a08              head 'ParsUser'         trunc
col phash               format 9999999999       head 'PlanHash'
col phashp              format a12              head 'PlanHash   P'
col rwpx                format 999999.99        head 'RwsP|PerX'
col s_cn                format a07              head 'S:Child'          trunc
col sql_id              format a15              head 'SQL Id'
col sqltext             format a12      trunc   head 'Sql Text'
col ue                  format 999
col cpct                format 999              head 'CPU|Pct'          trunc
col ipct                format 999              head 'IO|Pct'           trunc
col btime               format a11              head 'Begin Time'
col smem                format 99999            head 'ShrMem|KB'

-- profile/baseline associated with sql_id
col name        format a26
col category    format a04              trunc
col created     format a14
col type        format a03              trunc
col status      format a03              trunc
col sql_text    format a80              trunc
col min_ago     format 9999             trunc   head 'Mins|Ago'
select   parsing_schema_name                                            parse_usr
        ,lpad(plan_hash_value,10,' ')||' '||
         case when sql_profile is not null then 'P'
              when sql_plan_baseline is not null then 'B'
              else ' '
         end                                                            phashp
        --,is_bind_sensitive||is_bind_aware||is_shareable       pas
        --,optimizer_mode                                       m
        --,is_obsolete                                          o
        ,users_executing                                                ue
        ,substr(object_status,1,1)||':'||lpad(child_number,5,' ')       s_cn
        --,to_char(to_date(last_load_time,'YYYY-MM-DD/HH24:MI:SS'),'MMDD HH24MI')       lltime
        ,to_char(last_active_time,'MMDD HH24:MI')                       latime
        ,(sysdate-last_active_time)*1440                                min_ago
        ,decode(executions,0,1,executions)                              exec
        ,cpu_time/decode(executions,0,1,executions)/1000                cpx
        ,elapsed_time/decode(executions,0,1,executions)/1000            elpx
        ,(cpu_time/elapsed_time)*100                                    cpct
        ,buffer_gets/decode(executions,0,1,executions)                  bgpx
        ,user_io_wait_time/decode(executions,0,1,executions)/1000       iowpx
        ,(user_io_wait_time/elapsed_time)*100                           ipct
        ,disk_reads/decode(executions,0,1,executions)                   drpx
        ,application_wait_time/decode(executions,0,1,executions)/1000   apwpx
        ,concurrency_wait_time/decode(executions,0,1,executions)/1000   conw
        ,rows_processed/decode(executions,0,1,executions)               rwpx
        ,sorts/decode(executions,0,1,executions)                        sortx
        ,fetches/decode(executions,0,1,executions)                      fetchx
        ,module                                                         module
        ,replace(sql_text,chr(13))                                      sqltext
from     v$sql
where    sql_id                 = '&&sql_id'
and      last_active_time       > sysdate-3
order by parsing_schema_name
        ,last_active_time
;
```
</details>

### sqlid_info.sql

Source: [`sqlid_info.sql`](DB_Scripts/sqlid_info.sql)

Sqlid info: It reads historical performance data from AWR or DBA views and turns it into a trend or comparison.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
- 
-- Given a sql_id, show both current and historical performance statistics
-- 
@plusenv
set lines 250
undef sql_id
accept sql_id prompt 'Enter sql_id : '

col apwpx 		format 99999.999 	head 'AppWms|PerX'
col bgpx 		format 999999999	head 'BGets|PerX'
col conw		format 99999.999	head 'Conwms|PerX'
col cpx 		format 99999999.999 	head 'CPUms|PerX'
col drpx 		format 9999999.99	head 'DReads|PerX'
col fetchx 		format 99999 		head 'Fetchs|PerX'
col sortx 		format 999 		head 'Sorts|PerX'
col elpx 		format 99999999.999 	head 'Elapms|PerX'
col exec		format 999999999999	head 'Execs'
col iowpx 		format 99999999.999 	head 'IOWms|PerX'
col latime		format a11		head 'Last Active'
col lltime		format a09		head 'Last Load'
col maxsnapid		format 999999		head 'Max|SnapId'
col m			format a01	trunc
col minsnapid		format 999999		head 'Min|SnapId'
col module		format a14	trunc	head 'Module'
col o			format a01		head 'O'		trunc
col opt_mode		format a08	trunc	head 'Opt|Mode'		trunc
col parse_usr		format a08		head 'ParsUser' 	trunc
col phash 		format 9999999999	head 'PlanHash'
col phashp		format a12		head 'PlanHash   P'
col rwpx 		format 999999.99	head 'RwsP|PerX'
col s_cn		format a07		head 'S:Child'		trunc
col sql_id		format a15		head 'SQL Id'
col sqltext		format a12	trunc	head 'Sql Text'
col ue			format 999
col cpct		format 999		head 'CPU|Pct'		trunc
col ipct		format 999		head 'IO|Pct'		trunc
col btime		format a11		head 'Begin Time'
col smem		format 99999		head 'ShrMem|KB'

break on sql_id on opt_mode on parse_usr skip 1
prompt
prompt	===== from dba_hist_sqlstat =====
select	 parsing_schema_name						parse_usr
	,plan_hash_value						phash
	,optimizer_mode							opt_mode
	,min(snap_id)							minsnapid
	,max(snap_id)							maxsnapid
	,avg(sharable_mem/1024)						smem
	,sum(decode(executions_delta,0,1,executions_delta))					exec
       	,sum(cpu_time_delta)/sum(decode(executions_delta,0,1,executions_delta))/1000		cpx
	,sum(elapsed_time_delta)/sum(decode(executions_delta,0,1,executions_delta))/1000	elpx
       	,(sum(cpu_time_delta)/sum(decode(elapsed_time_delta,0,1,elapsed_time_delta)))*100	cpct
       	,sum(buffer_gets_delta)/sum(decode(executions_delta,0,1,executions_delta))		bgpx
	,sum(iowait_delta)/sum(decode(executions_delta,0,1,executions_delta))/1000		iowpx
       	,(sum(iowait_delta)/sum(decode(elapsed_time_delta,0,1,elapsed_time_delta)))*100		ipct
	,sum(disk_reads_delta)/sum(decode(executions_delta,0,1,executions_delta))		drpx
	,sum(apwait_delta)/sum(decode(executions_delta,0,1,executions_delta))/1000		apwpx
	,sum(ccwait_delta)/sum(decode(executions_delta,0,1,executions_delta))/1000		conw
	,sum(rows_processed_delta)/sum(decode(executions_delta,0,1,executions_delta)) 		rwpx
	,sum(sorts_delta)/sum(decode(executions_delta,0,1,executions_delta)) 			sortx
	,sum(end_of_fetch_count_delta)/sum(decode(executions_delta,0,1,executions_delta)) 	fetchx
	,module								module
	,sql_id
from 	 dba_hist_sqlstat	ss
where	 sql_id	= '&&sql_id'
group by sql_id
	,parsing_schema_name
	,plan_hash_value
	,optimizer_mode
	,module
having	 sum(decode(executions_delta,0,1,executions_delta)) >0
order by min(ss.snap_id),parsing_schema_name
;

-- profile/baseline associated with sql_id
col name	format a26
col category	format a04		trunc
col created	format a14
col type	format a03		trunc
col status	format a03		trunc
col sql_text	format a80		trunc
col min_ago	format 9999		trunc	head 'Mins|Ago'
select 	 name
	,category
	,to_char(created,'YYYYMMDD HH24:MI')	created
	,type
	,status
	,replace(sql_text,chr(13)) 	sql_text
from 	 dba_sql_profiles
where 	 name like '%&&sql_id%'
;
select	 distinct b.sql_handle
	,to_char(b.created,'YYYYMMDD HH24:MI')    created
	,b.enabled
	,b.accepted
	,b.fixed
	,b.executions
from	 dba_sql_plan_baselines b
	,v$sql s
where	 b.plan_name	= s.sql_plan_baseline 
and	 s.sql_id	= '&&sql_id'
;
	
break on parse_usr
prompt	========== from v$sql ==========

select 	 parsing_schema_name						parse_usr
	,lpad(plan_hash_value,10,' ')||' '||
	 case when sql_profile is not null then 'P' 
	      when sql_plan_baseline is not null then 'B' 
              else ' ' 
	 end 								phashp
	--,is_bind_sensitive||is_bind_aware||is_shareable	pas
	--,optimizer_mode					m
	--,is_obsolete						o
	,users_executing						ue
	,substr(object_status,1,1)||':'||lpad(child_number,5,' ')	s_cn
	--,to_char(to_date(last_load_time,'YYYY-MM-DD/HH24:MI:SS'),'MMDD HH24MI')	lltime
	,to_char(last_active_time,'MMDD HH24:MI')    			latime
	,(sysdate-last_active_time)*1440				min_ago
	,decode(executions,0,1,executions)				exec
       	,cpu_time/decode(executions,0,1,executions)/1000		cpx
	,elapsed_time/decode(executions,0,1,executions)/1000		elpx
	,(cpu_time/elapsed_time)*100					cpct
       	,buffer_gets/decode(executions,0,1,executions) 			bgpx
	,user_io_wait_time/decode(executions,0,1,executions)/1000	iowpx
	,(user_io_wait_time/elapsed_time)*100				ipct
	,disk_reads/decode(executions,0,1,executions)			drpx
	,application_wait_time/decode(executions,0,1,executions)/1000	apwpx
	,concurrency_wait_time/decode(executions,0,1,executions)/1000	conw
       	,rows_processed/decode(executions,0,1,executions)		rwpx
	,sorts/decode(executions,0,1,executions)			sortx
       	,fetches/decode(executions,0,1,executions)			fetchx
	,module 							module
	,replace(sql_text,chr(13))					sqltext
from 	 v$sql	
where	 sql_id 		= '&&sql_id'
and	 last_active_time 	> sysdate-3
order by parsing_schema_name
	,last_active_time
;
```
</details>

### sqlid_phv.sql

Source: [`sqlid_phv.sql`](DB_Scripts/sqlid_phv.sql)

Sqlid phv: It reads historical performance data from AWR or DBA views and turns it into a trend or comparison.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
undef sql_id
undef plan_hash
set lines 170 pages 50000 long 20000 longc 20000  termout on

--------------------------------------------------------------------------------
-- Display plan_hash_value for current cursors as well as those from awr
--------------------------------------------------------------------------------

--@@sqlid_info

accept sql_id prompt 'Enter the sql id: '
accept plan_hash prompt 'Enter the desired plan hash: '
--------------------------------------------------------------------------------
-- Use input to capture required data for execution
--------------------------------------------------------------------------------
variable v_outline_xml clob;
variable v_sql_text clob;
variable v_exists number;

set feedback off
begin
  select   sql_text into :v_sql_text from (
    select sql_text from dba_hist_sqltext where sql_id = '&&sql_id'
    union all
    select s.sql_fulltext from v$sql s left outer join dba_hist_sqltext h
    on s.sql_id = h.sql_id where h.sql_id is null and s.sql_id = '&&sql_id'
    and s.child_number = ( select min(child_number) from v$sql where sql_id = '&&sql_id')
  ) where rownum<=1;
  --
  select other_xml into :v_outline_xml from (
    select other_xml from dba_hist_sql_plan where plan_hash_value = '&&plan_hash' and other_xml is not null
    union all 
    select other_xml from v$sql_plan where plan_hash_value = '&&plan_hash' and other_xml is not null) where  rownum<=1 ;
  --
  -- Check to see if this plan has ever been used for this sql.  If not, notify the user.
  select sign(sum(plan_count)) into :v_exists from (
    select count(*) as plan_count from dba_hist_sql_plan
    where sql_id = '&&sql_id' and plan_hash_value = '&&plan_hash'
    union all
    select count(*) as plan_count from v$sql_plan
    where sql_id = '&&sql_id' and plan_hash_value = '&&plan_hash'
  );
  --
  if (:v_exists < 1)
  then
    dbms_output.put_line(chr(10)||
      'WARNING: The plan &&plan_hash has never been applied to this sql &&sql_id.'
    );
  end if;
end;
/
set feedback on

--------------------------------------------------------------------------------
-- Make sure the user wants to continue and do the import
--------------------------------------------------------------------------------
accept do_it default 'N' prompt 'Pin the above sql to this plan? [N] '

declare
  v_profile sys.sqlprof_attr;
begin
  if (
    (:v_sql_text is null)
    or
    (:v_outline_xml is null)
  )
  then
    dbms_output.put_line(chr(10)||'FATAL: Missing required data.  Unable to prcceed for sql: &&sql_id, plan: &&plan_hash'||chr(10));
    --
  elsif (
    upper('&&do_it') in ('Y', 'YES')
  )
  then
    --
    -- Extract hint data from xml
    select substr(extractvalue(value(d), '/hint'),1,4000)
      bulk collect into v_profile from table( xmlsequence(extract(xmltype(:v_outline_xml), '/*/outline_data/hint'))) d;
    --
    -- Add the header and footer records
    v_profile.extend;
    for i in reverse 2..v_profile.count
    loop
      v_profile(i) := v_profile(i-1);
    end loop;
    v_profile(1)                := 'BEGIN_OUTLINE_DATA';
    v_profile.extend;
    v_profile(v_profile.count)  := 'END_OUTLINE_DATA';
    --
    -- Import the profile
    dbms_output.put_line(chr(10)||'Creating SQL Profile for sql: &&sql_id, plan: &&plan_hash'||chr(10));
    DBMS_SQLTUNE.IMPORT_SQL_PROFILE(
      sql_text => :v_sql_text,
      profile => v_profile,
      name => 'PROFILE_&&sql_id'
    );
    --
  else
    dbms_output.put_line(chr(10)||'Cancelling at user request.'||chr(10));
  end if;
end;
/
```
</details>

### sqlidwaits.sql

Source: [`sqlidwaits.sql`](DB_Scripts/sqlidwaits.sql)

Sqlidwaits: It runs Oracle queries and presents the requested database information in a result table.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
select event, sum(wait_time+time_waited) from v$active_session_history where sql_id='&sql_id' group by event order by 2
/
```
</details>

### Sqls_doing_full_table_scan.sql

Source: [`Sqls_doing_full_table_scan.sql`](DB_Scripts/Sqls_doing_full_table_scan.sql)

Sqls doing full table scan: It runs Oracle queries and presents the requested database information in a result table.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
select sql_id,object_owner,object_name from V$SQL_PLAN where
operation='TABLE ACCESS' and
options='FULL' and
object_owner not in ('SYS','SYSTEM','DBSNMP');
```
</details>

### sqlstats_history_sqlid.sql

Source: [`sqlstats_history_sqlid.sql`](DB_Scripts/sqlstats_history_sqlid.sql)

Looks up detailed information for a given SQL ID.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
- 
-- Given a sql_id show sql performance statistics betwwen 2 timestamps in PDT
-- 
@plusenv
accept sql_id prompt 'Enter sql_id : '
accept start_time_PDT   prompt 'Start Time in PDT (MM/DD HH24:MI) : '
accept   end_time_PDT   prompt 'End   Time in PDT (MM/DD HH24:MI) : '

col apwpx 		format 99999.999 	head 'AppWms|PerX'
col bgpx 		format 999999999	head 'BGets|PerX'
col conw		format 99999.999	head 'Conwms|PerX'
col cpx 		format 99999999.999 	head 'CPUms|PerX'
col drpx 		format 9999999.99	head 'DReads|PerX'
col fetchx 		format 99999 		head 'Fetchs|PerX'
col sortx 		format 999 		head 'Sorts|PerX'
col elpx 		format 99999999.999 	head 'Elapms|PerX'
col exec		format 999999999999	head 'Execs'
col iowpx 		format 99999999.999 	head 'IOWms|PerX'
col latime		format a11		head 'Last Active'
col lltime		format a09		head 'Last Load'
col maxsnapid		format 999999		head 'Max|SnapId'
col m			format a01	trunc
col snap_id		format 999999		
col phash 		format 9999999999	head 'PlanHash'
col rwpx 		format 999999.99	head 'RwsP|PerX'
col sql_id		format a15		head 'SQL Id'
col ue			format 999
col cpct		format 999		head 'CPU|Pct'		trunc
col ipct		format 999		head 'IO|Pct'		trunc
col btime		format a11		head 'Begin Time'

prompt
prompt	===== from dba_hist_sqlstat =====
select	 plan_hash_value						phash
	,ss.snap_id							snap_id
	,to_char(sn.begin_interval_time,'MM/DD HH24:MI')		btime
	,to_char(new_time(sn.begin_interval_time,'GMT','PDT'),'MM/DD HH24:MI')			btime_PDT
	,sum(decode(executions_delta,0,1,executions_delta))					exec
	,sum(decode(PARSE_CALLS_DELTA,0,1,PARSE_CALLS_DELTA))					parses
	,sum(decode(LOADS_DELTA,0,1,LOADS_DELTA))						loads
	,sum(decode(INVALIDATIONS_DELTA,0,1,INVALIDATIONS_DELTA))				invals
       	,sum(cpu_time_delta)/sum(decode(executions_delta,0,1,executions_delta))/1000		cpx
	,sum(elapsed_time_delta)/sum(decode(executions_delta,0,1,executions_delta))/1000	elpx
       	,(sum(cpu_time_delta)/sum(decode(elapsed_time_delta,0,1,elapsed_time_delta)))*100	cpct
       	,sum(buffer_gets_delta)/sum(decode(executions_delta,0,1,executions_delta))		bgpx
	,sum(iowait_delta)/sum(decode(executions_delta,0,1,executions_delta))/1000		iowpx
       	,(sum(iowait_delta)/sum(decode(elapsed_time_delta,0,1,elapsed_time_delta)))*100		ipct
	,sum(disk_reads_delta)/sum(decode(executions_delta,0,1,executions_delta))		drpx
	,sum(apwait_delta)/sum(decode(executions_delta,0,1,executions_delta))/1000		apwpx
	,sum(ccwait_delta)/sum(decode(executions_delta,0,1,executions_delta))/1000		conw
	,sum(rows_processed_delta)/sum(decode(executions_delta,0,1,executions_delta)) 		rwpx
	,sum(sorts_delta)/sum(decode(executions_delta,0,1,executions_delta)) 			sortx
	,sum(end_of_fetch_count_delta)/sum(decode(executions_delta,0,1,executions_delta)) 	fetchx
from 	 dba_hist_sqlstat	ss
	,dba_hist_snapshot	sn
where	 sql_id	= '&&sql_id'
and	 ss.snap_id		= sn.snap_id
and	 to_char(new_time(sn.begin_interval_time,'GMT','PDT'),'MM/DD HH24:MI') between '&&start_time_PDT' and '&&end_time_PDT'
and	 EXECUTIONS_DELTA	>0
group by sql_id
	,plan_hash_value
	,ss.snap_id
	,to_char(sn.begin_interval_time,'MM/DD HH24:MI')
	,to_char(new_time(sn.begin_interval_time,'GMT','PDT'),'MM/DD HH24:MI')
order by min(ss.snap_id)
;
--@sqlid_inf0.sql
```
</details>

### sqlwaitobj.sql

Source: [`sqlwaitobj.sql`](DB_Scripts/sqlwaitobj.sql)

Sqlwaitobj: It runs Oracle queries and presents the requested database information in a result table.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
select current_obj#,p3,sum(wait_time+time_Waited) from v$active_session_history where sql_id='&sql_id' group by current_obj#,p3
/
```
</details>

### Temp_TBS_Intensive_Sql.sql

Source: [`Temp_TBS_Intensive_Sql.sql`](DB_Scripts/Temp_TBS_Intensive_Sql.sql)

Temp TBS Intensive Sql: It reads historical performance data from AWR or DBA views and turns it into a trend or comparison.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
SELECT 
       h.sql_id,
       ROUND(MAX(h.temp_space_allocated)/POWER(10,9),1) max_temp_space_gb,
       DBMS_LOB.SUBSTR(s.sql_text, 1000) sql_text
  FROM dba_hist_active_sess_history h,
       dba_hist_sqltext s
 WHERE h.temp_space_allocated > 10*POWER(10,9)
   AND h.sql_id IS NOT NULL
   AND h.snap_id BETWEEN 83426 AND 84165
   AND h.dbid = '&DBID'
   AND s.sql_id(+) = h.sql_id AND s.dbid(+) = '&DBID'
   AND s.con_id(+) = h.con_id
 GROUP BY
       h.sql_id,
       DBMS_LOB.SUBSTR(s.sql_text, 1000)
 ORDER BY
       2 DESC, 1;
```
</details>

### top_seg_pio.sql

Source: [`top_seg_pio.sql`](DB_Scripts/top_seg_pio.sql)

Shows segments with the highest physical I/O.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
--
-- Top segments in terms of I/Os from AWR
--
@big_job
@plusenv
col objid	format 9999999 		head 'Obj Id'
col obj		format a43		head 'Owner.ObjectName'
col sname	format a30		head 'Sub Object'
col lreads	format 99,999,999,999	head 'Logical Reads'
col dbc		format 99,999,999,999	head 'DB Blk|Changes'
col pread	format 99,999,999,999	head '*Physical Rds*'
col pwrt	format 9,999,999,999	head 'Physical Wrts'
col bbw		format 99,999,999	head 'Bfr Busy|Waits'
col itlw	format 9,999,999	head 'ITL Waits'
col rlw		format 9,999,999	head 'Row Lock|Waits'
col spused	format 99,999,999	head 'Space Used'
col tscan	format 9,999,999	head 'Table|Scans'
col pct_lread	format 999		head 'Pct'
col pct_dbc	format 999		head 'Pct'
col pct_pread	format 999		head 'Pct'
col pct_pwrt	format 999		head 'Pct'

Prompt == Last 7 days ==
select 	 *
from	
(
select 	 s.obj# 			objid
	,o.owner||'.'||o.object_name 	obj
	,o.subobject_name		sname
	,sum(physical_reads_delta)	pread
	,100*ratio_to_report (sum(physical_reads_delta)) over () 	pct_pread
	,sum(physical_writes_delta)	pwrt
	,100*ratio_to_report (sum(physical_writes_delta)) over () 	pct_pwrt
	,sum(logical_reads_delta)	lreads
	,100*ratio_to_report (sum(logical_reads_delta)) over () 	pct_lread
	,sum(db_block_changes_delta)	dbc
	,100*ratio_to_report (sum(db_block_changes_delta)) over () 	pct_dbc
	,sum(buffer_busy_waits_delta)	bbw
	,sum(itl_waits_delta)		itlw
	,sum(row_lock_waits_delta)	rlw
	,sum(table_scans_delta)		tscan
from 	 dba_hist_seg_stat		s
	,dba_hist_seg_stat_obj		o
	,dba_hist_snapshot		sn
where 	 sn.snap_id			= s.snap_id
and	 sn.begin_interval_time		> sysdate - 7
and 	 o.obj# 			= s.obj#
and 	 o.dataobj# 			= s.dataobj#
group by s.obj#
	,o.owner||'.'||o.object_name
	,o.subobject_name
having	 sum(physical_reads_delta)	> 0
order by pread	desc
)
where 	 rownum 	<= 20
;
@big_job_off
```
</details>

### top_sqls.sql

Source: [`top_sqls.sql`](DB_Scripts/top_sqls.sql)

Top sqls: It reads historical performance data from AWR or DBA views and turns it into a trend or comparison.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
set serveroutput on
declare
clobsqltext CLOB;
v_start_snap_id number := 110;
v_end_snap_id number := 131;
begin
for v_sql_id in (select sql_id,count(*) cnt from (
select snap_id, sql_id,
buffer_gets_delta,
dense_rank() over (partition by snap_id order by buffer_gets_delta desc) gets_rank,
cpu_time_delta,
dense_rank() over (partition by snap_id order by cpu_time_delta desc) cpu_rank,
elapsed_time_delta,
dense_rank() over (partition by snap_id order by elapsed_time_delta desc) elapsed_rank
--,executions_delta
--,dense_rank() over (partition by snap_id order by executions_delta desc) executions_rank
from sys.wrh$_sqlstat
where snap_id>=v_start_snap_id and snap_id<=v_end_snap_id)
where gets_rank<=5 or cpu_rank<=5 or elapsed_rank<=5 
--or executions_rank<=5
group by sql_id
order by cnt desc)
loop
dbms_output.put_line('SQL='||v_sql_id.sql_id || ' was top SQL ' || v_sql_id.cnt || ' times');

for line in (select plan_table_output from table(DBMS_XPLAN.DISPLAY_AWR(v_sql_id.sql_id)))
loop
dbms_output.put_line(line.plan_table_output);
END LOOP;

for line in (select snap_id,executions_delta execs,
round(buffer_gets_delta/executions_delta,2) gets_per_exec,
round(rows_processed_delta/executions_delta,2) rows_per_exec,
round((elapsed_time_delta/1000000)/executions_delta,2) ela_per_exec
from sys.wrh$_sqlstat
where sql_id=v_sql_id.sql_id
and executions_delta > 0)
loop
dbms_output.put_line('snapshot = ' || line.snap_id || ' ** execs = ' || line.execs
|| ' ** gets_per_exec = ' || line.gets_per_exec || ' ** rows_per_exec ' || line.rows_per_exec || ' ** ela_per_exec '|| line.ela_per_exec);
end loop;

for line in ( select snap_id,name, position, datatype_string, value_string from dba_hist_sqlbind where sql_id=v_sql_id.sql_id)
loop
if line.value_string is not null then
dbms_output.put_line('**** bind variables for snapshot = ' || line.snap_id || ' name=' || line.name
|| ' position=' || line.position || ' datatype=' || line.datatype_string || ' value=' || line.value_string);
end if;
end loop;
end loop;
END;
/
```
</details>

### Trace_All_Sessions_of_User.sql

Source: [`Trace_All_Sessions_of_User.sql`](DB_Scripts/Trace_All_Sessions_of_User.sql)

Trace All Sessions of User: It contains Oracle administration commands or queries for this database task.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
--- CREATE THE BELOW TRIGGER TO ENABLE TRACE ALL SESSION OF USER ( SCOTT)
CREATE OR REPLACE TRIGGER USER_TRACE_TRG
AFTER LOGON ON DATABASE
BEGIN
    IF USER = 'SCOTT'
  THEN
    execute immediate 'alter session set events ''10046 trace name context forever, level 12''';
  END IF;
EXCEPTION
WHEN OTHERS THEN
NULL;
END;
/
```
</details>

### Useful SQL to query AWR data.sql

Source: [`Useful SQL to query AWR data.sql`](DB_Scripts/Useful%20SQL%20to%20query%20AWR%20data.sql)

Useful SQL to query AWR data: It reads historical performance data from AWR or DBA views and turns it into a trend or comparison.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
Useful SQL to query AWR data
1) Top CPU consuming Session in last 5 minutes

SELECT session_id,
       COUNT(*)
FROM   v$active_session_history
WHERE  session_state = 'ON CPU'
       AND sample_time > sysdate - ( 5 / ( 24 * 60 ) )
GROUP  BY session_id
ORDER  BY COUNT(*) DESC;


2) Top Waiting Session in last 5 minutes

SELECT session_id,
       COUNT(*)
FROM   v$active_session_history
WHERE  session_state = 'WAITING'
       AND sample_time > sysdate - ( 5 / ( 24 * 60 ) )
GROUP  BY session_id
ORDER  BY COUNT(*) DESC;


3) Top Waiting Event in last 5 minutes

SELECT event,
       COUNT(*)
FROM   v$active_session_history
WHERE  session_state = 'WAITING'
       AND sample_time > sysdate - ( 5 / ( 24 * 60 ) )
GROUP  BY event
ORDER  BY COUNT(*) DESC;


4) Top Active Machine in last 5 minutes

SELECT machine,
       COUNT(*)
FROM   v$active_session_history
WHERE sample_time > sysdate - ( 5 / ( 24 * 60 ) )
GROUP  BY machine
ORDER  BY COUNT(*) DESC;


5) Top SESSION by CPU usage, wait time and IO time in last 5 minutes

select
ash.session_id,
ash.session_serial#,
ash.user_id,
ash.program,
sum(decode(ash.session_state,'ON CPU',1,0)) "CPU",
sum(decode(ash.session_state,'WAITING',1,0)) -
sum(decode(ash.session_state,'WAITING',
decode(en.wait_class,'User I/O',1, 0 ), 0)) "WAITING" ,
sum(decode(ash.session_state,'WAITING',
decode(en.wait_class,'User I/O',1, 0 ), 0)) "IO" ,
sum(decode(session_state,'ON CPU',1,1)) "TOTAL"
from v$active_session_history ash,
v$event_name en
where en.event# = ash.event# AND SAMPLE_TIME >  SYSDATE - (5/(24*60))
group by session_id,user_id,session_serial#,program
order by sum(decode(session_state,'ON CPU',1,0));


6) Top SQL by CPU usage, wait time and IO time in last 5 minutes

SELECT ash.sql_id,
       SUM(DECODE(ash.session_state, 'ON CPU', 1, 0))        "CPU",
       SUM(DECODE(ash.session_state, 'WAITING', 1, 0))
               - SUM( DECODE(ash.session_state, 'WAITING', DECODE(en.wait_class, 'User I/O', 1, 0), 0)) "WAIT",
       SUM(DECODE(ash.session_state, 'WAITING',  DECODE(en.wait_class, 'User I/O', 1, 0),  0))        "IO",
       SUM(DECODE(ash.session_state, 'ON CPU', 1,   1))       "TOTAL"
FROM   v$active_session_history ash,
       v$event_name en
WHERE  sql_id IS NOT NULL AND SAMPLE_TIME >  SYSDATE - (5/(24*60))
       AND en.event# = ash.event#
GROUP  BY sql_id
ORDER  BY SUM(DECODE(session_state, 'ON CPU', 1, 0)) DESC;
```
</details>

### viewdef.sql

Source: [`viewdef.sql`](DB_Scripts/viewdef.sql)

Viewdef: It runs Oracle queries and presents the requested database information in a result table.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
select view_definition from v$fixed_view_definition where view_name like '%&View%'
/
```
</details>

### waitevents_contributors.sql

Source: [`waitevents_contributors.sql`](DB_Scripts/waitevents_contributors.sql)

Waitevents contributors: It reads historical performance data from AWR or DBA views and turns it into a trend or comparison.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
WITH
events AS (
SELECT 
       SUBSTR(TRIM(h.sql_id||' '||h.program||' '||
       CASE h.module WHEN h.program THEN NULL ELSE h.module END), 1, 128) source,
       h.dbid,
       COUNT(*) samples
  FROM dba_hist_active_sess_history h,
       dba_hist_snapshot s
 WHERE h.wait_class = TRIM('&Event_Class') AND h.event = TRIM('&Event_Name')
   AND h.snap_id BETWEEN &Begin_Snap AND &End_Snap
   AND h.dbid = &dbid
   AND s.snap_id = h.snap_id
   AND s.dbid = h.dbid
   AND s.instance_number = h.instance_number
 GROUP BY
       h.sql_id,
       h.program,
       h.module,
       h.dbid
 ORDER BY
       3 DESC
),
total AS (
SELECT SUM(samples) samples,
       SUM(CASE WHEN ROWNUM > 15 THEN samples ELSE 0 END) others
  FROM events
)
SELECT e.source,
       e.samples,
       ROUND(100 * e.samples / t.samples, 1) percent,
       (SELECT DBMS_LOB.SUBSTR(s.sql_text, 1000, 1) FROM dba_hist_sqltext s WHERE s.sql_id = SUBSTR(e.source, 1, 13) AND s.dbid = e.dbid AND ROWNUM = 1) sql_text
  FROM events e,
       total t
 WHERE ROWNUM  0.1
 UNION ALL
SELECT 'Others',
       others samples,
       ROUND(100 * others / samples, 1) percent,
       NULL sql_text
  FROM total
 WHERE others > 0
   AND ROUND(100 * others / samples, 1) > 0.1;
```
</details>

### whats_changed.sql

Source: [`whats_changed.sql`](DB_Scripts/whats_changed.sql)

Whats changed: It reads historical performance data from AWR or DBA views and turns it into a trend or comparison.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
----------------------------------------------------------------------------------------
--
-- File name:   whats_changed.sql
--
-- Purpose:     Find statements that have significantly different elapsed time than before.
--
-- Usage:       This scripts prompts for four values.
--
--              days_ago: how long ago was the change made that you wish to evaluate
--                        (this could easily be changed to a snap_id for more precision)
--
--              min_stddev: the minimum "normalized" standard deviation between plans
--                          (the default is 2 - which means twice as fast/slow)
--
--              min_etime:  only include statements that have an avg. etime > this value
--                          (the default is .1 second)
--
--
--              faster_slower: a flag to indicate if you want only Faster or Slower SQL
--                             (the default is both - use S% for slower and F% for faster)
--
-- Description: This scripts attempts to find statements with significantly different
--              average elapsed times per execution. It uses AWR data and computes a
--              normalized standard deviation between the average elapsed time per
--              execution before and after the date specified by the days_ago parameter.
--
--              The ouput includes the following:
--
--              SQL_ID - the sql_id of a statement that is in the shared pool (v$sqlarea)
--
--              EXECS - the total number of executions in the AWR tables
--
--              AVG_ETIME_BEFORE - the average elapsed time per execution before the REFERENCE_TIME
--
--              AVG_ETIME_AFTER - the average elapsed time per execution after  the REFERENCE_TIME
--
--              NORM_STDDEV - this is a normalized standard deviation (i.e. how many times slower/faster is it now)
--
-- See http://kerryosborne.oracle-guy.com for additional information.
----------------------------------------------------------------------------------------

accept days_ago -
       prompt 'Enter Days ago: ' -
       default '1'

set lines 155
col execs for 999,999,999
col before_etime for 999,990.99
col after_etime for 999,990.99
col before_avg_etime for 999,990.99 head AVG_ETIME_BEFORE
col after_avg_etime for 999,990.99 head AVG_ETIME_AFTER
col min_etime for 999,990.99
col max_etime for 999,990.99
col avg_etime for 999,990.999
col avg_lio for 999,999,990.9
col norm_stddev for 999,990.9999
col begin_interval_time for a30
col node for 99999
break on plan_hash_value on startup_time skip 1
select * from (
select sql_id, execs, before_avg_etime, after_avg_etime, norm_stddev,
       case when to_number(before_avg_etime) < to_number(after_avg_etime) then 'Slower' else 'Faster' end result
-- select *
from (
select sql_id, sum(execs) execs, sum(before_execs) before_execs, sum(after_execs) after_execs,
       sum(before_avg_etime) before_avg_etime, sum(after_avg_etime) after_avg_etime,
       min(avg_etime) min_etime, max(avg_etime) max_etime, stddev_etime/min(avg_etime) norm_stddev,
       case when sum(before_avg_etime) > sum(after_avg_etime) then 'Slower' else 'Faster' end better_or_worse
from (
select sql_id,
       period_flag,
       execs,
       avg_etime,
       stddev_etime,
       case when period_flag = 'Before' then execs else 0 end before_execs,
       case when period_flag = 'Before' then avg_etime else 0 end before_avg_etime,
       case when period_flag = 'After' then execs else 0 end after_execs,
       case when period_flag = 'After' then avg_etime else 0 end after_avg_etime
from (
select sql_id, period_flag, execs, avg_etime,
stddev(avg_etime) over (partition by sql_id) stddev_etime
from (
select sql_id, period_flag, sum(execs) execs, sum(etime)/sum(decode(execs,0,1,execs)) avg_etime from (
select sql_id, 'Before' period_flag,
nvl(executions_delta,0) execs,
(elapsed_time_delta)/1000000 etime
-- sum((buffer_gets_delta/decode(nvl(buffer_gets_delta,0),0,1,executions_delta))) avg_lio
from DBA_HIST_SQLSTAT S, DBA_HIST_SNAPSHOT SS
where ss.snap_id = S.snap_id
and ss.instance_number = S.instance_number
and executions_delta > 0
and elapsed_time_delta > 0
and ss.begin_interval_time <= sysdate-&&days_ago
union
select sql_id, 'After' period_flag,
nvl(executions_delta,0) execs,
(elapsed_time_delta)/1000000 etime
-- (elapsed_time_delta)/decode(nvl(executions_delta,0),0,1,executions_delta)/1000000 avg_etime
-- sum((buffer_gets_delta/decode(nvl(buffer_gets_delta,0),0,1,executions_delta))) avg_lio
from DBA_HIST_SQLSTAT S, DBA_HIST_SNAPSHOT SS
where ss.snap_id = S.snap_id
and ss.instance_number = S.instance_number
and executions_delta > 0
and elapsed_time_delta > 0
and ss.begin_interval_time > sysdate-&&days_ago
-- and s.snap_id >  7113
)
group by sql_id, period_flag
)
)
)
group by sql_id, stddev_etime
)
where norm_stddev > nvl(to_number('&min_stddev'),2)
and max_etime > nvl(to_number('&min_etime'),.1)
)
where result like nvl('&Faster_Slower',result)
order by norm_stddev
/
```
</details>

## Backup and Recovery

```mermaid
flowchart LR
    A[Backup or archive job runs] --> B[RMAN / Data Pump records details]
    B --> C[Script reports status and timing]
    C --> D{Job succeeded?}
    D -->|Yes| E[Retain according to policy]
    D -->|No| F[Check logs and retry]
```

| Script | Simple purpose |
|---|---|
| [`Archive log count of the day.txt`](#archive-log-count-of-the-daytxt) | Archive log count of the day: It runs Oracle queries and presents the requested database information in a result table. |
| [`Archive log generation details Day-wise.txt`](#archive-log-generation-details-day-wisetxt) | Archive log generation details Day wise: It runs Oracle queries and presents the requested database information in a result table. |
| [`Datapump Monitoring.sql`](#datapump-monitoringsql) | Checks the status and progress of active Data Pump jobs. |
| [`Datapump Script.sql`](#datapump-scriptsql) | Creates or restores a Data Pump export/import command example. |
| [`log_mining_steps.txt`](#logminingstepstxt) | Log mining steps: It runs Oracle queries and presents the requested database information in a result table. |
| [`rman_incremental_backup.sql`](#rmanincrementalbackupsql) | Rman incremental backup: It contains Oracle administration commands or queries for this database task. |

### Archive log count of the day.txt

Source: [`Archive log count of the day.txt`](DB_Scripts/Archive%20log%20count%20of%20the%20day.txt)

Archive log count of the day: It runs Oracle queries and presents the requested database information in a result table.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
select count(*)
from v$archived_log
where trunc(completion_time)=trunc(sysdate);
```
</details>

### Archive log generation details Day-wise.txt

Source: [`Archive log generation details Day-wise.txt`](DB_Scripts/Archive%20log%20generation%20details%20Day-wise.txt)

Archive log generation details Day wise: It runs Oracle queries and presents the requested database information in a result table.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
select to_char(COMPLETION_TIME,'DD-MON-YYYY'),count(*)
from v$archived_log group by to_char(COMPLETION_TIME,'DD-MON-YYYY')
order by to_char(COMPLETION_TIME,'DD-MON-YYYY');
```
</details>

### Datapump Monitoring.sql

Source: [`Datapump Monitoring.sql`](DB_Scripts/Datapump%20Monitoring.sql)

Checks the status and progress of active Data Pump jobs.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
SET lines 1000
COL owner_name FORMAT a10;
COL job_name FORMAT a20
COL state FORMAT a11
COL operation LIKE state
COL job_mode LIKE state
select * from dba_datapump_jobs where state='EXECUTING';


-- sql 2
SELECT SID, SERIAL#, opname, SOFAR, TOTALWORK,
ROUND(SOFAR/TOTALWORK*100,2) COMPLETE
FROM V$SESSION_LONGOPS
WHERE TOTALWORK != 0 AND SOFAR != TOTALWORK
order by 1;

-- sql 3
select sid, serial#, sofar, totalwork,
dp.owner_name, dp.state, dp.job_mode
from gv$session_longops sl, gv$datapump_job dp
where sl.opname = dp.job_name and sofar != totalwork;



-- Check current job details 

select x.job_name,b.state,b.job_mode,b.degree
, x.owner_name,z.sql_text, p.message
, p.totalwork, p.sofar
, round((p.sofar/p.totalwork)*100,2) done
, p.time_remaining
from dba_datapump_jobs b 
left join dba_datapump_sessions x on (x.job_name = b.job_name)
left join v$session y on (y.saddr = x.saddr)
left join v$sql z on (y.sql_id = z.sql_id)
left join v$session_longops p ON (p.sql_id = y.sql_id)
WHERE y.module='Data Pump Worker'
AND p.time_remaining > 0;
```
</details>

### Datapump Script.sql

Source: [`Datapump Script.sql`](DB_Scripts/Datapump%20Script.sql)

Creates or restores a Data Pump export/import command example.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
# SCRIPT
# ---------
#
# Set environment variables for ORACLE_HOME, ORACLE_SID,
# and DUMPDIR -- in case of datapump --, as well as PATH if needed.
#
#

trap '' 1 # to use nohup in a shell script

# Set these to appropriate values if needed:
#
#ORACLE_HOME=
#ORACLE_SID=
#DUMPDIR=

# Customize PATH if needed
#
#PATH=/bin:/usr/bin:${ORACLE_HOME}/bin:/usr/local/bin:/usr/lbin

#export ORACLE_HOME ORACLE_SID PATH

echo "Exporting $ORACLE_SID database. start `date`"
#
expdp system/password dumpfile=scott.dmp directory=DUMPDIR schemas=scott logfile=scott.log
#
echo "Export of $ORACLE_SID database completed at `date`"

#End of Script
```
</details>

### log_mining_steps.txt

Source: [`log_mining_steps.txt`](DB_Scripts/log_mining_steps.txt)

Log mining steps: It runs Oracle queries and presents the requested database information in a result table.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
If someone has wrongly executed the SQL and updated production data then you as DBA might need to troubleshoot.
DBA can do log mining and identify who has done what from which machine. 
Not only this you can generate undo SQL(recover data). 



Step 1: Specify the list of redo log files to be analyzed.
-----------------------------------------------------------------
Specify the redo log files which you want to analyze.


SQL> EXECUTE DBMS_LOGMNR.ADD_LOGFILE( -
LOGFILENAME => '/opt/data/oracle2/PRDWFMSO/FRA/PRDWFMSO/archivelog/2014_08_01/o1_mf_1_2514_9xpfvpf7_.arc',OPTIONS => DBMS_LOGMNR.NEW);

PL/SQL procedure successfully completed.





Step 2: Start LogMiner.
-----------------------------

SQL> EXECUTE DBMS_LOGMNR.START_LOGMNR(OPTIONS => DBMS_LOGMNR.DICT_FROM_ONLINE_CATALOG);

PL/SQL procedure successfully completed.





Step 3: Query the V$LOGMNR_CONTENTS view.
----------------------------------------------
Now when the mining is completed you can query the view in order to crept details fetched during mining session.
It will provide you details like username, XID, session details, actions, UNDO and REDO queries, timestamp,operation, session info etc.
 
Example:
SELECT username AS USR, (XIDUSN || '.' || XIDSLT || '.' ||  XIDSQN) AS XID,SQL_REDO, SQL_UNDO,TIMESTAMP,OS_USERNAME,MACHINE_NAME,SESSION# FROM V$LOGMNR_CONTENTS WHERE username='W6ADMIN' AND UPPER(SQL_REDO) LIKE '%REQ000000031283%';




Step 4: End the LogMiner session.
----------------------------------------------
SQL> EXECUTE DBMS_LOGMNR.END_LOGMNR();
```
</details>

### rman_incremental_backup.sql

Source: [`rman_incremental_backup.sql`](DB_Scripts/rman_incremental_backup.sql)

Rman incremental backup: It contains Oracle administration commands or queries for this database task.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
configure backup optimization on;
configure controlfile autobackup on;
configure controlfile autobackup format for device type disk to '/backup/%F';
configure maxsetsize to unlimited;
configure device type disk parallelism 4;
run
{
allocate channel c1 type disk format '/backup/%I-%Y%M%D-%U' maxpiecesize 3G;
allocate channel c2 type disk format '/backup/%I-%Y%M%D-%U' maxpiecesize 3G;
backup as compressed backupset incremental level 1 check logical database plus archivelog;
release channel c1 ;
release channel c2 ;

}
```
</details>

## Data Guard and Standby

```mermaid
flowchart LR
    A[Primary database] <-->|Redo transport| B[Standby database]
    B --> C[Apply redo]
    C --> D[Script checks lag and errors]
    D --> E{Standby is current?}
    E -->|Yes| F[Normal]
    E -->|No| G[Investigate gap]
```

| Script | Simple purpose |
|---|---|
| [`Change Max availabilty to max performance.txt`](#change-max-availabilty-to-max-performancetxt) | Change Max availabilty to max performance: It reads or provides RMAN backup and recovery information. |
| [`Check_Standby_Gap.sql`](#checkstandbygapsql) | Check Standby Gap: It runs Oracle queries and presents the requested database information in a result table. |
| [`CREATE CONTROL FILE SCRIPT.txt`](#create-control-file-scripttxt) | CREATE CONTROL FILE SCRIPT: It contains Oracle administration commands or queries for this database task. |
| [`DataGuard Configuration Check Script.sql`](#dataguard-configuration-check-scriptsql) | DataGuard Configuration Check Script: It reads Data Guard or redo destination information to show synchronization and recovery status. |
| [`DataGuard Configuration Check Script.sql.bak`](#dataguard-configuration-check-scriptsqlbak) | DataGuard Configuration Check Script.sql: It reads Data Guard or redo destination information to show synchronization and recovery status. |
| [`DB Diagnostic.sql`](#db-diagnosticsql) | Runs a broad database health check across sessions, waits, SQL, storage, and instance settings. |
| [`srdc_DGlogicalStby_diag.sql`](#srdcdglogicalstbydiagsql) | Srdc DGlogicalStby diag: It reads Data Guard or redo destination information to show synchronization and recovery status. |
| [`srdc_DGPhyStby_diag.sql`](#srdcdgphystbydiagsql) | Srdc DGPhyStby diag: It reads Data Guard or redo destination information to show synchronization and recovery status. |
| [`srdc_DGPrimary_diag.sql`](#srdcdgprimarydiagsql) | Srdc DGPrimary diag: It reads historical performance data from AWR or DBA views and turns it into a trend or comparison. |
| [`Standby Core Collection Script.sql`](#standby-core-collection-scriptsql) | Standby Core Collection Script: It reads Data Guard or redo destination information to show synchronization and recovery status. |
| [`Standby Core Collection Script.sql.bak`](#standby-core-collection-scriptsqlbak) | Standby Core Collection Script.sql: It reads Data Guard or redo destination information to show synchronization and recovery status. |
| [`StandBy_Important.sql`](#standbyimportantsql) | StandBy Important: It reads Data Guard or redo destination information to show synchronization and recovery status. |
| [`StandBy_Important.sql.bak`](#standbyimportantsqlbak) | StandBy Important.sql: It reads Data Guard or redo destination information to show synchronization and recovery status. |
| [`standby_monitor_lag_rac.sql`](#standbymonitorlagracsql) | Standby monitor lag rac: It runs Oracle queries and presents the requested database information in a result table. |

### Change Max availabilty to max performance.txt

Source: [`Change Max availabilty to max performance.txt`](DB_Scripts/Change%20Max%20availabilty%20to%20max%20performance.txt)

Change Max availabilty to max performance: It reads or provides RMAN backup and recovery information.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
SQL> ALTER SYSTEM SET LOG_ARCHIVE_DEST_2= 'SERVICE=dsprod ASYNC VALID_FOR=(ONLINE_LOGFILES,PRIMARY_ROLE) DB_UNIQUE_NAME=dsprod';

System altered.

SQL> select protection_mode from v$database;

PROTECTION_MODE
--------------------
MAXIMUM AVAILABILITY

SQL> ALTER DATABASE SET STANDBY DATABASE TO MAXIMIZE PERFORMANCE;

Database altered. 

SQL> select protection_mode from v$database;

PROTECTION_MODE
--------------------
MAXIMUM PERFORMANCE
```
</details>

### Check_Standby_Gap.sql

Source: [`Check_Standby_Gap.sql`](DB_Scripts/Check_Standby_Gap.sql)

Check Standby Gap: It runs Oracle queries and presents the requested database information in a result table.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
column applied_time for a30
set linesize 140
select to_char(sysdate,'mm-dd-yyyy hh24:mi:ss') "Current Time" from dual;
SELECT DB_NAME,  APPLIED_TIME, LOG_ARCHIVED-LOG_APPLIED LOG_GAP ,
(case when ((APPLIED_TIME is not null and (LOG_ARCHIVED-LOG_APPLIED) is null) or 
            (APPLIED_TIME is null and (LOG_ARCHIVED-LOG_APPLIED) is not null) or 
            ((LOG_ARCHIVED-LOG_APPLIED) > 5)) 
      then 'Error! Log Gap is ' 
      else 'OK!' 
 end) Status
FROM
(
SELECT INSTANCE_NAME DB_NAME
FROM GV$INSTANCE
where INST_ID = 1
),
(
SELECT MAX(SEQUENCE#) LOG_ARCHIVED
FROM V$ARCHIVED_LOG WHERE DEST_ID=1 AND ARCHIVED='YES' and THREAD#=1
),
(
SELECT MAX(SEQUENCE#) LOG_APPLIED
FROM V$ARCHIVED_LOG WHERE DEST_ID=2 AND APPLIED='YES' and THREAD#=1
),
(
SELECT TO_CHAR(MAX(COMPLETION_TIME),'DD-MON/HH24:MI') APPLIED_TIME
FROM V$ARCHIVED_LOG WHERE DEST_ID=2 AND APPLIED='YES' and THREAD#=1
)
UNION
SELECT DB_NAME,  APPLIED_TIME, LOG_ARCHIVED-LOG_APPLIED LOG_GAP,
(case when ((APPLIED_TIME is not null and (LOG_ARCHIVED-LOG_APPLIED) is null) or 
            (APPLIED_TIME is null and (LOG_ARCHIVED-LOG_APPLIED) is not null) or 
            ((LOG_ARCHIVED-LOG_APPLIED) > 5)) 
      then 'Error! Log Gap is ' 
      else 'OK!' 
 end) Status
from (
SELECT INSTANCE_NAME DB_NAME
FROM GV$INSTANCE
where INST_ID = 2
),
(
SELECT MAX(SEQUENCE#) LOG_ARCHIVED
FROM V$ARCHIVED_LOG WHERE DEST_ID=1 AND ARCHIVED='YES' and THREAD#=2
),
(
SELECT MAX(SEQUENCE#) LOG_APPLIED
FROM V$ARCHIVED_LOG WHERE DEST_ID=2 AND APPLIED='YES' and THREAD#=2
),
(
SELECT TO_CHAR(MAX(COMPLETION_TIME),'DD-MON/HH24:MI') APPLIED_TIME
FROM V$ARCHIVED_LOG WHERE DEST_ID=2 AND APPLIED='YES' and THREAD#=2
)
/
```
</details>

### CREATE CONTROL FILE SCRIPT.txt

Source: [`CREATE CONTROL FILE SCRIPT.txt`](DB_Scripts/CREATE%20CONTROL%20FILE%20SCRIPT.txt)

CREATE CONTROL FILE SCRIPT: It contains Oracle administration commands or queries for this database task.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
STARTUP NOMOUNT

CREATE CONTROLFILE REUSE DATABASE "ASRBLG" NORESETLOGS  ARCHIVELOG
    MAXLOGFILES 16
    MAXLOGMEMBERS 3
    MAXDATAFILES 100                    ( This script is based on ASRBLG db.  Replace ASRBLG with your database name)
    MAXINSTANCES 8
    MAXLOGHISTORY 292
LOGFILE
  GROUP 1 (
    '/u01/app/oracle/oradata/ASRBLG/onlinelog/redo_01log',
    '/u01/app/oracle/flash_recovery_area/ASRBLG/onlinelog/redo_02.log'
  ) SIZE 50M BLOCKSIZE 512,
  GROUP 2 (
    '/u01/app/oracle/oradata/ASRBLG/onlinelog/redo_03.log',
    '/u01/app/oracle/flash_recovery_area/ASRBLG/onlinelog/redo_4.log'
  ) SIZE 50M BLOCKSIZE 512,
  GROUP 3 (
    '/u01/app/oracle/oradata/ASRBLG/onlinelog/o1_mf_3_fz7zs4dm_.log',
    '/u01/app/oracle/flash_recovery_area/ASRBLG/onlinelog/o1_mf_3_fz7zs4xo_.log'
  ) SIZE 50M BLOCKSIZE 512
-- STANDBY LOGFILE
DATAFILE
  '/u01/app/oracle/oradata/ASRBLG/datafile/o1_mf_system_g051qx8d_.dbf',
  '/u01/app/oracle/oradata/ASRBLG/datafile/o1_mf_sysaux_g051yjph_.dbf',
  '/u01/app/oracle/oradata/ASRBLG/datafile/o1_mf_undotbs1_g051z3r2_.dbf',
  '/u01/app/oracle/oradata/ASRBLG/datafile/o1_mf_users_g051zlwo_.dbf',
  '/u01/app/oracle/oradata/ASRBLG/datafile/o1_mf_example_g0520f3d_.dbf'
CHARACTER SET WE8MSWIN1252;
```
</details>

### DataGuard Configuration Check Script.sql

Source: [`DataGuard Configuration Check Script.sql`](DB_Scripts/DataGuard%20Configuration%20Check%20Script.sql)

DataGuard Configuration Check Script: It reads Data Guard or redo destination information to show synchronization and recovery status.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
-- Written by Ludovico Caldara
-- Purpose   : Checks the health of a Data Guard configuration on ONE database
-- Run as    : SYSDBA , to execute on each DB in the config 
--             it does not check ALL the DBs in the configuration but only the current one
--             You can use a wrapper to check all the DBs in the configuration 
--             or all the standby instances on a server
-- Limitations: Does not work on RAC environments yet
--              Does not work on 11g databases (tested on 19c)
set serveroutput on
set lines 200
DECLARE
	v_dgconfig BINARY_INTEGER;
	v_num_errors BINARY_INTEGER;
	v_num_warnings BINARY_INTEGER;
	v_apply_lag INTERVAL DAY TO SECOND;
	v_transport_lag INTERVAL DAY TO SECOND;
	v_apply_th INTERVAL DAY TO SECOND;
	v_transport_th INTERVAL DAY TO SECOND;
	v_delay INTERVAL DAY TO SECOND;
	v_delaymins BINARY_INTEGER;
	v_flashback v$database.flashback_on%type;

	CURSOR c_dgconfig IS SELECT piv.*, obj.status FROM (
		SELECT object_id, attribute, value FROM x$drc
			WHERE object_id IN ( SELECT object_id FROM x$drc WHERE attribute = 'DATABASE')
	) drc PIVOT ( MAX ( value ) FOR attribute
		IN (
		'DATABASE' DATABASE ,
		'intended_state' intended_state ,
		'connect_string' connect_string ,
		'enabled' enabled ,
		'role' role ,
		'receive_from' receive_from ,
		'ship_to' ship_to ,
		'FSFOTargetValidity' FSFOTargetValidity
		)
	) piv JOIN x$drc obj ON ( obj.object_id = piv.object_id AND obj.attribute = 'DATABASE' )
	WHERE upper(piv.database)=sys_context('USERENV','DB_UNIQUE_NAME');

	CURSOR c_priconfig IS SELECT piv.*, obj.status FROM (
		SELECT object_id, attribute, value FROM x$drc
			WHERE object_id IN ( SELECT object_id FROM x$drc WHERE attribute = 'DATABASE')
	) drc PIVOT ( MAX ( value ) FOR attribute
		IN (
		'DATABASE' DATABASE ,
		'intended_state' intended_state ,
		'connect_string' connect_string ,
		'enabled' enabled ,
		'role' role ,
		'receive_from' receive_from ,
		'ship_to' ship_to ,
		'FSFOTargetValidity' FSFOTargetValidity
		)
	) piv JOIN x$drc obj ON ( obj.object_id = piv.object_id AND obj.attribute = 'DATABASE' )
	WHERE piv.role='PRIMARY';

	r_dgconfig c_dgconfig%ROWTYPE;
	r_priconfig c_priconfig%ROWTYPE;

	v_open_mode v$database.open_mode%TYPE;

	-- variables for the dbms_drs.do_control
	v_indoc VARCHAR2 ( 4000 );
	v_outdoc VARCHAR2 ( 4000 );
	v_rid NUMBER;
	v_context VARCHAR2(100);
	v_pieceno NUMBER ;
	/* xmltype does not work on mounted databases 
	v_y CLOB;
	v_z XMLTYPE;
	v_xml XMLTYPE;
	*/
	v_status VARCHAR2(100);
	v_error VARCHAR2(100);
	v_p_connect BINARY_INTEGER;
	v_s_connect BINARY_INTEGER;
	v_offline_datafiles BINARY_INTEGER;
	
BEGIN

	v_num_errors := 0;
	v_num_warnings := 0;
	v_p_connect := 0;
	v_s_connect := 0;

	dbms_output.put_line('Checking Data Guard Configuration for '||sys_context('USERENV','DB_UNIQUE_NAME'));
	dbms_output.put_line('--------------------------------------');
	-- get open_mode
	SELECT open_mode INTO v_open_mode FROM v$database;

	-- check if the configuration exists
	SELECT count(*) INTO v_dgconfig FROM x$drc;
	IF v_dgconfig = 0 THEN
		dbms_output.put_line('ERROR: Current database does not have a Data Guard config.');
		v_num_errors := v_num_errors + 1;
		GOTO stop_checks;
	else
		dbms_output.put_line('___OK: Current database has a Data Guard config.');
	END IF;

	-- fetch the current DB config in record
	OPEN c_dgconfig;
	BEGIN
		FETCH c_dgconfig INTO r_dgconfig;
	EXCEPTION
		WHEN NO_DATA_FOUND THEN 
			dbms_output.put_line('ERROR: Current database does not have a Data Guard config.');
			v_num_errors := v_num_errors + 1;
			GOTO stop_checks;
	END;

	-- fetch the primary DB config in record
	OPEN c_priconfig;
	BEGIN
		FETCH c_priconfig INTO r_priconfig;
	EXCEPTION
		WHEN NO_DATA_FOUND THEN 
			dbms_output.put_line('ERROR: There is no primary database in the config?');
			v_num_errors := v_num_errors + 1;
			GOTO stop_checks;
	END;

	-- enabled?
	IF r_dgconfig.enabled = 'YES' THEN
		dbms_output.put_line('___OK: Current database is enabled in Data Guard.');
	ELSE
		dbms_output.put_line('ERROR: Current database is not enabled in Data Guard.');
		v_num_errors := v_num_errors + 1;
	END IF;

	-- status SUCCESS?
	IF r_dgconfig.status = 'SUCCESS' THEN
		dbms_output.put_line('___OK: Data Guard status for the database is: '||r_dgconfig.status);
	ELSE
		dbms_output.put_line('ERROR: Data Guard status for the database is: '||r_dgconfig.status);
		v_num_errors := v_num_errors + 1;
	END IF;

	-- reachability of the primary
	BEGIN
		dbms_drs.CHECK_CONNECT (r_priconfig.database ,r_priconfig.database);
		dbms_output.put_line('___OK: Primary ('||r_priconfig.database||') is reachable.');
		v_p_connect := 1;
	EXCEPTION
		WHEN OTHERS THEN
		dbms_output.put_line('ERROR: Primary ('||r_priconfig.database||') unreachable. Error code ' || SQLCODE || ': ' || SQLERRM);
		v_num_errors := v_num_errors + 1;
	END;

	-- if we are not on the primary, check the current database connectivity as well through the broker
	IF r_priconfig.object_id <> r_dgconfig.object_id THEN
		BEGIN
			dbms_drs.CHECK_CONNECT (r_dgconfig.database ,r_dgconfig.database);
			dbms_output.put_line('___OK: current DB ('||r_dgconfig.database||') is reachable.');
			v_s_connect := 1;
		EXCEPTION
			WHEN OTHERS THEN
			dbms_output.put_line('ERROR: current DB ('||r_dgconfig.database||') unreachable. Error code ' || SQLCODE || ': ' || SQLERRM);
			v_num_errors := v_num_errors + 1;
		END;
	END IF;


	-- we check primary transport only if reachable
	IF v_p_connect = 1 THEN
		-- primary logxpt?
		v_indoc := '<DO_MONITOR version="19.1"><PROPERTY name="LogXptStatus" object_id="'||r_priconfig.object_id||'"/></DO_MONITOR>';
		v_pieceno  := 1;
		dbms_drs.do_control(v_indoc, v_outdoc, v_rid, v_pieceno, v_context);
	
		select regexp_substr(v_outdoc, '(<TD >)([[:alnum:]].*?)(</TD>)',1,3,'i',2) into v_status from dual;

		/* does not work on MOUNTED databases 
		v_y := TO_CLOB ( v_outdoc );
		v_z := XMLType ( v_y );

		select xt.status , xt.error into v_status, v_error from xmltable  ('/TABLE/TR' passing v_z columns 
			status varchar2(100) PATH 'TD[3]',
			error varchar2(100) PATH 'TD[4]'
		) xt ;
		*/

		IF v_status = 'VALID' THEN
			dbms_output.put_line('___OK: LogXptStatus of primary is VALID.');
		ELSE
			dbms_output.put_line('ERROR: LogXptStatus of primary is '||nvl(v_status,'NULL'));
			v_num_errors := v_num_errors + 1;
		END IF;
	END IF;

	-- flashback?
	SELECT flashback_on into v_flashback
	FROM v$database;
	IF v_flashback = 'YES' THEN
		dbms_output.put_line('___OK: Flashback Logging is enabled.');
	ELSE
		dbms_output.put_line('_WARN: Flashback Logging is disabled.');
		v_num_warnings := v_num_warnings + 1;
	END IF;

	-- role?
	IF r_dgconfig.ROLE = 'PRIMARY' THEN
		dbms_output.put_line('___OK: The database is PRIMARY, skipping standby checks.');
		GOTO stop_checks;
	ELSE
		dbms_output.put_line('___OK: The database is STANDBY, executing standby checks.');
	END IF;

	-- intended state?
	IF r_dgconfig.intended_state = 'PHYSICAL-APPLY-ON' THEN
		dbms_output.put_line('___OK: The database intended state is APPLY-ON.');
	ELSIF r_dgconfig.intended_state = 'PHYSICAL-APPLY-READY' THEN
		dbms_output.put_line('_WARN: The database intended state is APPLY-OFF.');
		v_num_warnings := v_num_warnings + 1;
	ELSE
		dbms_output.put_line('ERROR: The database intended state is '||r_dgconfig.intended_state);
		v_num_errors := v_num_errors + 1;
	END IF;

	-- real time apply?
	IF v_open_mode = 'READ ONLY WITH APPLY' THEN
		dbms_output.put_line('_WARN: Real Time Apply is used.');
		v_num_warnings := v_num_warnings + 1;
	ELSIF v_open_mode = 'MOUNTED' THEN
		dbms_output.put_line('___OK: The standby database is mounted.');
	ELSE
		dbms_output.put_line('ERROR: The database open_mode is '||v_open_mode);
		v_num_errors := v_num_errors + 1;
	END IF;
	

	-- offline datafiles?
	BEGIN
		select count(distinct con_id) into v_offline_datafiles from v$recover_file where online_status='OFFLINE' group by con_id;
		dbms_output.put_line('ERROR: There are '||v_offline_datafiles||' OFFLINE datafiles');
		v_num_errors := v_num_errors + 1;
	EXCEPTION WHEN NO_DATA_FOUND THEN
		dbms_output.put_line('___OK: There are no PDBs with OFFLINE datafiles');
	END;

	-- we get the delay as well, so that we can compute the apply threshold in a more intelligent way than the broker...
	v_delaymins := dbms_drs.get_property_obj(r_dgconfig.object_id,'DelayMins');
	v_delay := numtodsinterval(v_delaymins,'minute');

	IF v_delaymins > 0 THEN
		dbms_output.put_line('_WARN: Standby delayed by '||v_delaymins||' minutes.');
		v_num_warnings := v_num_warnings + 1;
	END IF;

	-- apply lag?
	v_apply_th := numtodsinterval(dbms_drs.get_property_obj(r_dgconfig.object_id,'ApplyLagThreshold'),'second');
	BEGIN
		SELECT TO_DSINTERVAL(value) into v_apply_lag FROM v$dataguard_stats WHERE name='apply lag';
		IF v_apply_lag > ( v_apply_th + v_delay ) THEN
			dbms_output.put_line('ERROR: apply lag is '||v_apply_lag);
			v_num_errors := v_num_errors + 1;
		ELSE
			dbms_output.put_line('___OK: apply lag is '||v_apply_lag);
		END IF;
	EXCEPTION WHEN OTHERS THEN
		dbms_output.put_line('ERROR: cannot determine apply lag.');
		v_num_errors := v_num_errors + 1;
	END;


	-- transport lag?
	v_transport_lag := numtodsinterval(dbms_drs.get_property_obj(r_dgconfig.object_id,'TransportLagThreshold'),'second');
	BEGIN
		SELECT TO_DSINTERVAL(value) into v_transport_lag FROM v$dataguard_stats WHERE name='transport lag';
		IF v_transport_lag > v_transport_th THEN
			dbms_output.put_line('ERROR: transport lag is '||v_transport_lag);
			v_num_errors := v_num_errors + 1;
		ELSE
			dbms_output.put_line('___OK: transport lag is '||v_transport_lag);
		END IF;
	EXCEPTION WHEN OTHERS THEN
		dbms_output.put_line('_WARN: cannot determine transport lag.');
		v_num_warnings := v_num_warnings + 1;
	END;
	

	<<stop_checks>>
	
	dbms_output.put_line('--------------------------------------');
	IF v_num_errors > 0 THEN
		dbms_output.put_line('RESULT: ERROR: '||to_char(v_num_errors)||' errors - '||to_char(v_num_warnings)||' warnings');
	ELSIF v_num_warnings > 0 THEN
		dbms_output.put_line('RESULT: _WARN: '||to_char(v_num_errors)||' errors - '||to_char(v_num_warnings)||' warnings');
	ELSE
		dbms_output.put_line('RESULT: ___OK: '||to_char(v_num_errors)||' errors - '||to_char(v_num_warnings)||' warnings');
	END IF;
END;
/
```
</details>

### DataGuard Configuration Check Script.sql.bak

Source: [`DataGuard Configuration Check Script.sql.bak`](DB_Scripts/DataGuard%20Configuration%20Check%20Script.sql.bak)

DataGuard Configuration Check Script.sql: It reads Data Guard or redo destination information to show synchronization and recovery status.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
-- Not my script 
-- Written by Ludovico Caldara
-- Purpose   : Checks the health of a Data Guard configuration on ONE database
-- Run as    : SYSDBA , to execute on each DB in the config 
--             it does not check ALL the DBs in the configuration but only the current one
--             You can use a wrapper to check all the DBs in the configuration 
--             or all the standby instances on a server
-- Limitations: Does not work on RAC environments yet
--              Does not work on 11g databases (tested on 19c)
set serveroutput on
set lines 200
DECLARE
	v_dgconfig BINARY_INTEGER;
	v_num_errors BINARY_INTEGER;
	v_num_warnings BINARY_INTEGER;
	v_apply_lag INTERVAL DAY TO SECOND;
	v_transport_lag INTERVAL DAY TO SECOND;
	v_apply_th INTERVAL DAY TO SECOND;
	v_transport_th INTERVAL DAY TO SECOND;
	v_delay INTERVAL DAY TO SECOND;
	v_delaymins BINARY_INTEGER;
	v_flashback v$database.flashback_on%type;

	CURSOR c_dgconfig IS SELECT piv.*, obj.status FROM (
		SELECT object_id, attribute, value FROM x$drc
			WHERE object_id IN ( SELECT object_id FROM x$drc WHERE attribute = 'DATABASE')
	) drc PIVOT ( MAX ( value ) FOR attribute
		IN (
		'DATABASE' DATABASE ,
		'intended_state' intended_state ,
		'connect_string' connect_string ,
		'enabled' enabled ,
		'role' role ,
		'receive_from' receive_from ,
		'ship_to' ship_to ,
		'FSFOTargetValidity' FSFOTargetValidity
		)
	) piv JOIN x$drc obj ON ( obj.object_id = piv.object_id AND obj.attribute = 'DATABASE' )
	WHERE upper(piv.database)=sys_context('USERENV','DB_UNIQUE_NAME');

	CURSOR c_priconfig IS SELECT piv.*, obj.status FROM (
		SELECT object_id, attribute, value FROM x$drc
			WHERE object_id IN ( SELECT object_id FROM x$drc WHERE attribute = 'DATABASE')
	) drc PIVOT ( MAX ( value ) FOR attribute
		IN (
		'DATABASE' DATABASE ,
		'intended_state' intended_state ,
		'connect_string' connect_string ,
		'enabled' enabled ,
		'role' role ,
		'receive_from' receive_from ,
		'ship_to' ship_to ,
		'FSFOTargetValidity' FSFOTargetValidity
		)
	) piv JOIN x$drc obj ON ( obj.object_id = piv.object_id AND obj.attribute = 'DATABASE' )
	WHERE piv.role='PRIMARY';

	r_dgconfig c_dgconfig%ROWTYPE;
	r_priconfig c_priconfig%ROWTYPE;

	v_open_mode v$database.open_mode%TYPE;

	-- variables for the dbms_drs.do_control
	v_indoc VARCHAR2 ( 4000 );
	v_outdoc VARCHAR2 ( 4000 );
	v_rid NUMBER;
	v_context VARCHAR2(100);
	v_pieceno NUMBER ;
	/* xmltype does not work on mounted databases 
	v_y CLOB;
	v_z XMLTYPE;
	v_xml XMLTYPE;
	*/
	v_status VARCHAR2(100);
	v_error VARCHAR2(100);
	v_p_connect BINARY_INTEGER;
	v_s_connect BINARY_INTEGER;
	v_offline_datafiles BINARY_INTEGER;
	
BEGIN

	v_num_errors := 0;
	v_num_warnings := 0;
	v_p_connect := 0;
	v_s_connect := 0;

	dbms_output.put_line('Checking Data Guard Configuration for '||sys_context('USERENV','DB_UNIQUE_NAME'));
	dbms_output.put_line('--------------------------------------');
	-- get open_mode
	SELECT open_mode INTO v_open_mode FROM v$database;

	-- check if the configuration exists
	SELECT count(*) INTO v_dgconfig FROM x$drc;
	IF v_dgconfig = 0 THEN
		dbms_output.put_line('ERROR: Current database does not have a Data Guard config.');
		v_num_errors := v_num_errors + 1;
		GOTO stop_checks;
	else
		dbms_output.put_line('___OK: Current database has a Data Guard config.');
	END IF;

	-- fetch the current DB config in record
	OPEN c_dgconfig;
	BEGIN
		FETCH c_dgconfig INTO r_dgconfig;
	EXCEPTION
		WHEN NO_DATA_FOUND THEN 
			dbms_output.put_line('ERROR: Current database does not have a Data Guard config.');
			v_num_errors := v_num_errors + 1;
			GOTO stop_checks;
	END;

	-- fetch the primary DB config in record
	OPEN c_priconfig;
	BEGIN
		FETCH c_priconfig INTO r_priconfig;
	EXCEPTION
		WHEN NO_DATA_FOUND THEN 
			dbms_output.put_line('ERROR: There is no primary database in the config?');
			v_num_errors := v_num_errors + 1;
			GOTO stop_checks;
	END;

	-- enabled?
	IF r_dgconfig.enabled = 'YES' THEN
		dbms_output.put_line('___OK: Current database is enabled in Data Guard.');
	ELSE
		dbms_output.put_line('ERROR: Current database is not enabled in Data Guard.');
		v_num_errors := v_num_errors + 1;
	END IF;

	-- status SUCCESS?
	IF r_dgconfig.status = 'SUCCESS' THEN
		dbms_output.put_line('___OK: Data Guard status for the database is: '||r_dgconfig.status);
	ELSE
		dbms_output.put_line('ERROR: Data Guard status for the database is: '||r_dgconfig.status);
		v_num_errors := v_num_errors + 1;
	END IF;

	-- reachability of the primary
	BEGIN
		dbms_drs.CHECK_CONNECT (r_priconfig.database ,r_priconfig.database);
		dbms_output.put_line('___OK: Primary ('||r_priconfig.database||') is reachable.');
		v_p_connect := 1;
	EXCEPTION
		WHEN OTHERS THEN
		dbms_output.put_line('ERROR: Primary ('||r_priconfig.database||') unreachable. Error code ' || SQLCODE || ': ' || SQLERRM);
		v_num_errors := v_num_errors + 1;
	END;

	-- if we are not on the primary, check the current database connectivity as well through the broker
	IF r_priconfig.object_id <> r_dgconfig.object_id THEN
		BEGIN
			dbms_drs.CHECK_CONNECT (r_dgconfig.database ,r_dgconfig.database);
			dbms_output.put_line('___OK: current DB ('||r_dgconfig.database||') is reachable.');
			v_s_connect := 1;
		EXCEPTION
			WHEN OTHERS THEN
			dbms_output.put_line('ERROR: current DB ('||r_dgconfig.database||') unreachable. Error code ' || SQLCODE || ': ' || SQLERRM);
			v_num_errors := v_num_errors + 1;
		END;
	END IF;


	-- we check primary transport only if reachable
	IF v_p_connect = 1 THEN
		-- primary logxpt?
		v_indoc := '<DO_MONITOR version="19.1"><PROPERTY name="LogXptStatus" object_id="'||r_priconfig.object_id||'"/></DO_MONITOR>';
		v_pieceno  := 1;
		dbms_drs.do_control(v_indoc, v_outdoc, v_rid, v_pieceno, v_context);
	
		select regexp_substr(v_outdoc, '(<TD >)([[:alnum:]].*?)(</TD>)',1,3,'i',2) into v_status from dual;

		/* does not work on MOUNTED databases 
		v_y := TO_CLOB ( v_outdoc );
		v_z := XMLType ( v_y );

		select xt.status , xt.error into v_status, v_error from xmltable  ('/TABLE/TR' passing v_z columns 
			status varchar2(100) PATH 'TD[3]',
			error varchar2(100) PATH 'TD[4]'
		) xt ;
		*/

		IF v_status = 'VALID' THEN
			dbms_output.put_line('___OK: LogXptStatus of primary is VALID.');
		ELSE
			dbms_output.put_line('ERROR: LogXptStatus of primary is '||nvl(v_status,'NULL'));
			v_num_errors := v_num_errors + 1;
		END IF;
	END IF;

	-- flashback?
	SELECT flashback_on into v_flashback
	FROM v$database;
	IF v_flashback = 'YES' THEN
		dbms_output.put_line('___OK: Flashback Logging is enabled.');
	ELSE
		dbms_output.put_line('_WARN: Flashback Logging is disabled.');
		v_num_warnings := v_num_warnings + 1;
	END IF;

	-- role?
	IF r_dgconfig.ROLE = 'PRIMARY' THEN
		dbms_output.put_line('___OK: The database is PRIMARY, skipping standby checks.');
		GOTO stop_checks;
	ELSE
		dbms_output.put_line('___OK: The database is STANDBY, executing standby checks.');
	END IF;

	-- intended state?
	IF r_dgconfig.intended_state = 'PHYSICAL-APPLY-ON' THEN
		dbms_output.put_line('___OK: The database intended state is APPLY-ON.');
	ELSIF r_dgconfig.intended_state = 'PHYSICAL-APPLY-READY' THEN
		dbms_output.put_line('_WARN: The database intended state is APPLY-OFF.');
		v_num_warnings := v_num_warnings + 1;
	ELSE
		dbms_output.put_line('ERROR: The database intended state is '||r_dgconfig.intended_state);
		v_num_errors := v_num_errors + 1;
	END IF;

	-- real time apply?
	IF v_open_mode = 'READ ONLY WITH APPLY' THEN
		dbms_output.put_line('_WARN: Real Time Apply is used.');
		v_num_warnings := v_num_warnings + 1;
	ELSIF v_open_mode = 'MOUNTED' THEN
		dbms_output.put_line('___OK: The standby database is mounted.');
	ELSE
		dbms_output.put_line('ERROR: The database open_mode is '||v_open_mode);
		v_num_errors := v_num_errors + 1;
	END IF;
	

	-- offline datafiles?
	BEGIN
		select count(distinct con_id) into v_offline_datafiles from v$recover_file where online_status='OFFLINE' group by con_id;
		dbms_output.put_line('ERROR: There are '||v_offline_datafiles||' OFFLINE datafiles');
		v_num_errors := v_num_errors + 1;
	EXCEPTION WHEN NO_DATA_FOUND THEN
		dbms_output.put_line('___OK: There are no PDBs with OFFLINE datafiles');
	END;

	-- we get the delay as well, so that we can compute the apply threshold in a more intelligent way than the broker...
	v_delaymins := dbms_drs.get_property_obj(r_dgconfig.object_id,'DelayMins');
	v_delay := numtodsinterval(v_delaymins,'minute');

	IF v_delaymins > 0 THEN
		dbms_output.put_line('_WARN: Standby delayed by '||v_delaymins||' minutes.');
		v_num_warnings := v_num_warnings + 1;
	END IF;

	-- apply lag?
	v_apply_th := numtodsinterval(dbms_drs.get_property_obj(r_dgconfig.object_id,'ApplyLagThreshold'),'second');
	BEGIN
		SELECT TO_DSINTERVAL(value) into v_apply_lag FROM v$dataguard_stats WHERE name='apply lag';
		IF v_apply_lag > ( v_apply_th + v_delay ) THEN
			dbms_output.put_line('ERROR: apply lag is '||v_apply_lag);
			v_num_errors := v_num_errors + 1;
		ELSE
			dbms_output.put_line('___OK: apply lag is '||v_apply_lag);
		END IF;
	EXCEPTION WHEN OTHERS THEN
		dbms_output.put_line('ERROR: cannot determine apply lag.');
		v_num_errors := v_num_errors + 1;
	END;


	-- transport lag?
	v_transport_lag := numtodsinterval(dbms_drs.get_property_obj(r_dgconfig.object_id,'TransportLagThreshold'),'second');
	BEGIN
		SELECT TO_DSINTERVAL(value) into v_transport_lag FROM v$dataguard_stats WHERE name='transport lag';
		IF v_transport_lag > v_transport_th THEN
			dbms_output.put_line('ERROR: transport lag is '||v_transport_lag);
			v_num_errors := v_num_errors + 1;
		ELSE
			dbms_output.put_line('___OK: transport lag is '||v_transport_lag);
		END IF;
	EXCEPTION WHEN OTHERS THEN
		dbms_output.put_line('_WARN: cannot determine transport lag.');
		v_num_warnings := v_num_warnings + 1;
	END;
	

	<<stop_checks>>
	
	dbms_output.put_line('--------------------------------------');
	IF v_num_errors > 0 THEN
		dbms_output.put_line('RESULT: ERROR: '||to_char(v_num_errors)||' errors - '||to_char(v_num_warnings)||' warnings');
	ELSIF v_num_warnings > 0 THEN
		dbms_output.put_line('RESULT: _WARN: '||to_char(v_num_errors)||' errors - '||to_char(v_num_warnings)||' warnings');
	ELSE
		dbms_output.put_line('RESULT: ___OK: '||to_char(v_num_errors)||' errors - '||to_char(v_num_warnings)||' warnings');
	END IF;
END;
/
```
</details>

### DB Diagnostic.sql

Source: [`DB Diagnostic.sql`](DB_Scripts/DB%20Diagnostic.sql)

Runs a broad database health check across sessions, waits, SQL, storage, and instance settings.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
#!/bin/bash
##############################################################################################
#  Name   : DGDiagnostic.sh                                                                  # 
#  Ver    : 21.1                                                                             #
#  Depend : srdc_DGPrimary_diag.sql, srdc_DGPhyStby_diag.sql and srdc_DGlogicalStby_diag.sql #
#  Date   : 25-Aug-2021                                                                     #
##############################################################################################

path=`pwd`
datetime=$(date "+%Y.%m.%d-%H.%M.%S")
file="dataguard_REDO_transport_check.out"
#sqlfile="srdc_DGPrimary_diag.sql"


if [ `ps -eaf|grep $ORACLE_SID|grep smon|wc -l` -eq 0 ];then
   echo ""
   echo "    Error"
   echo "    -----"
   echo "    DB is down. Please bring it first and then re-run the script."
   echo ""
   echo ""
 return 0
fi

if [ ! -f srdc_DGPrimary_diag.sql ]; then
   echo ""
   echo "    Error"
   echo "    -----"
   echo "    File srdc_DGPrimary_diag.sql doesn't exists in current directory ie \"$path\".  Script is exiting now.
    Please make sure file "DGDiagnostic.zip" from document 2219763.1 is downloaded / copied to current directory ,\"$path\",
    and extracted to ensure all the dependent files are in place.
    Once assured, re-run the script."
   echo ""
   echo ""
   return 0;
fi

if [ ! -f srdc_DGPhyStby_diag.sql ]; then
   echo ""
   echo "    Error"
   echo "    -----"
   echo "    File srdc_DGPhyStby_diag.sql doesn't exists in current directory ie \"$path\".  Script is exiting now.
    Please make sure file "DGDiagnostic.zip" from document 2219763.1 is downloaded / copied to current directory ,\"$path\",
    and extracted to ensure all the dependent files are in place.
    Once assured, re-run the script."
   echo ""
   echo ""
   return 0;
fi

if [ ! -f srdc_DGlogicalStby_diag.sql ]; then
   echo ""
   echo "    Error"
   echo "    -----"
   echo "    File srdc_DGlogicalStby_diag.sql doesn't exists in current directory ie \"$path\".  Script is exiting now.
    Please make sure file "DGDiagnostic.zip" from document 2219763.1 is downloaded / copied to current directory ,\"$path\",
    and extracted to ensure all the dependent files are in place.
    Once assured, re-run the script."
   echo ""
   echo ""
   return 0;
fi

echo "**********************************************"  >script-trace.log
echo "*********Script Version 25-Aug-2021 *********"   >>script-trace.log
echo "**********************************************"  >>script-trace.log
echo "                                              "  >>script-trace.log


sqlplus -s <<EOM>pd1.out
connect /as sysdba
whenever oserror exit 252
whenever sqlerror exit 252
set echo off feedback off timing off verify off pages 0 lines 200;
select value from v\$parameter where lower(name)='instance_name';
select db_unique_name from v\$database;
select database_role from v\$database;
select value  from v\$diag_info where name='Diag Trace';
select upper(value) from v\$parameter where lower(name)='instance_name';
exit
EOM

in=`cat pd1.out|grep -v '^\s*$'|head -1`
dn=`cat pd1.out|grep -v '^\s*$'|head -2|tail -1`
dr=`cat pd1.out|grep -v '^\s*$'|head -3|tail -1|awk '{print $1}'`
dp=`cat pd1.out|grep -v '^\s*$'|tail -2|head -1`
incap=`cat pd1.out|grep -v '^\s*$'|tail -1`

case $dr in
        'PRIMARY')
           sqlfile="srdc_DGPrimary_diag.sql"


# generate html file - data guard primary database#
echo "... Generating diagnostic output ..."
exit | sqlplus "/ as sysdba" @$sqlfile > /dev/null 2>&1

echo "################## Destination detail ####################" > $file
n='grep -v dest_id $file'
# use below query to get DESTINATION where status= ERROR
echo "... Collecting more info ..."
sqlplus -s <<EOM>>$file
connect /as sysdba
whenever oserror exit 252
whenever sqlerror exit 252
ALTER SESSION SET nls_date_format = 'DD-MON-YYYY HH24:MI:SS';
SELECT TO_CHAR(sysdate) time FROM dual;
col dest_id format 99
col destination for a15
col error format a80
col status for a10
col name for a25
set pages 200
set linesize 2000
col RedoTransport_Property for a50
SELECT destination,thread#, dest_id, gvad.status, error, fail_sequence FROM gv\$archive_dest gvad, gv\$instance gvi WHERE gvad.inst_id = gvi.inst_id AND destination is NOT NULL and gvad.status='ERROR' ORDER BY thread#, dest_id;
select name,value as RedoTransport_Property from v\$parameter where value like 'service%';
exit
EOM

echo "" >> $file
echo "" >> $file
echo "################## TNS_ADMIN set by the USER ####################" >> $file
export usertns=`env|grep '^TNS_ADMIN'|uniq`
if [ -z $usertns ]
  then echo "Current Oracle user TNS_ADMIN=$ORACLE_HOME/network/admin" >> $file
else echo "Current Oracle user $usertns"  >> $file
fi
echo "" >>$file
echo "" >>$file

echo "################## TNS_ADMIN as per Database $ORACLE_SID ####################" >> $file

export pid=`ps -eaf|grep smon|grep $ORACLE_SID\$|awk '{print $2}'`
case `uname -s` in
        'SunOS')
           export tns=`pargs -e $pid| grep '^TNS_ADMIN'|awk -F= '{print $2}'|head -1`
           export home=`pargs -e $pid| grep 'ORACLE_HOME'|awk -F= '{print $2}'`
           if [  -z $tns ]
             then echo "TNS_ADMIN=$home/network/admin" >> $file
            else
            echo "TNS_ADMIN=$tns"  >> $file
            fi
        ;;
        'HP-UX')
           export tns=`pargs -e $pid| grep '^TNS_ADMIN'|awk -F= '{print $2}'|head -1`
           export home=`pargs -e $pid| grep 'ORACLE_HOME'|awk -F= '{print $2}'`
           if [  -z $tns ]
             then echo "TNS_ADMIN=$home/network/admin" >> $file
           else
             echo "TNS_ADMIN=$tns" >> $file
            fi
        ;;
        *)
           export tns=`ps eww $pid | tr ' ' '\012' | grep = | grep '^TNS_ADMIN'|awk -F= '{print $2}'|head -1`
           export home=`ps eww $pid | tr ' ' '\012' | grep = | grep '^ORACLE_HOME'|awk -F= '{print $2}'|head -1`
           if [ -z $tns ] && [ -z $home ]
             then echo "Please connect to root and execute below command to get the TNS_ADMIN set for database "                          >> $file
                  echo "   #ps eww $pid | tr ' ' '\012' | grep = | grep '^TNS_ADMIN'|awk -F= '{print $2}'|head -1"                        >> $file
           elif [ -z $tns ]
		      then echo "TNS_ADMIN=$home/network/admin"                                                                                   >> $file
           else
             echo "TNS_ADMIN=$tns"                                                                                                        >> $file  
           fi
        ;;
esac
echo "" >>$file
echo "" >>$file

# get dest id
echo "... Getting tnsping ..."
echo "################## TNSPING ####################" >> $file
for dest in `grep -v DESTINATION $file | grep ERROR | awk '{print $1}'`
do
echo "tnsping $dest" >> $file
echo "===============" >> $file
tnsping $dest >> $file
echo "" >> $file

# check login
echo "... Connection check  ..."
echo "################## connect check ####################" >> $file
read -p "...... Please enter user name used for redo transport (i.e., SYS or REDO_TRANSPORT_USER) : " user
read -s -p "...... Please enter password  : " pass
echo ""
echo "sqlplus -L $user/*****@$dest" >> $file
echo "============================" >> $file
echo "....Performing SQL login check for destination : $dest......"
sqlplus -L "$user/$pass@$dest" as sysdba <<EOM>> $file
EOM
done
        ;;
        'PHYSICAL')
           sqlfile="srdc_DGPhyStby_diag.sql"
# generate html file - data guard primary database#
echo "... Generating diagnostic output ..."
exit | sqlplus "/ as sysdba" @$sqlfile > /dev/null 2>&1

#>$file
        ;;
        'LOGICAL')
           sqlfile="srdc_DGlogicalStby_diag.sql"
# generate html file - data guard primary database#
echo "... Generating diagnostic output ..."
exit | sqlplus "/ as sysdba" @$sqlfile > /dev/null 2>&1

#>$file
        ;;		
esac

### Copy the alert log and broker log to current directory 
SID=`ps -eaf|grep smon| grep -v grep|awk -F"smon" '{print $NF}'|sed 's/^_//'|grep ^$ORACLE_SID$`
case `uname -s` in
        'SunOS')
          echo "....Copying the alert log (and broker log if broker configured) to current directory ......"
          
          alertlog=`ls -lrt $dp/alert*.log|tail -1|awk '{print $NF}'|awk -F"/" '{print $NF}'|sed 's/alert_//'|sed 's/.log//'`
          cp $dp/alert_$alertlog.log  $path/alert_$alertlog\_$dr.log
          
          brokerlog=`ls -lrt $dp/drc* 2>/dev/null|tail -1|awk '{print $NF}'|awk -F"/" '{print $NF}'|sed 's/.log//'|sed 's/drc//'  2>/dev/null` 
          cp $dp/drc$brokerlog.log  $path/srdc_broker_log_drc_$brokerlog\_$dr.log                         2>/dev/null
		;;

        *)
          echo "....Copying the alert log (and broker log if broker configured) to current directory ......"
          
          alertlog=`ls -lrt $dp/alert*.log|tail -1|awk '{print $NF}'|awk -F"/" '{print $NF}'|sed 's/alert_//'|sed 's/.log//'`
          cp $dp/alert_$alertlog.log  $path/alert_$alertlog\_$dr.log
          
          brokerlog=`ls -lrt $dp/drc* 2>/dev/null |tail -1|awk '{print $NF}'|awk -F"/" '{print $NF}'|sed 's/.log//'|sed 's/drc//'  2>/dev/null` 
          cp $dp/drc$brokerlog.log  $path/srdc_broker_log_drc_$brokerlog\_$dr.log                           2>/dev/null
		;;  
esac

###############################
## Get Applied patch details ##
 
echo "....Collecting the applied patch details....."
$ORACLE_HOME/OPatch/opatch lsinventory -details > lsinventory\_$in\_$dr.log 

############################################
## Collect broker configuration details   ##
sqlplus -s <<EOM>>pd1.out
connect /as sysdba
set heading off feedback off
whenever oserror exit 252
whenever sqlerror exit 252
select dataguard_broker FROM v\$database;
exit
EOM

status=`cat pd1.out|grep ENABLED`

sqlplus -s <<EOM>>pd11.out
connect /as sysdba
set heading off feedback off
whenever oserror exit 252
whenever sqlerror exit 252
 select distinct ( substr (version, 0 , length(version) - instr ( reverse(version) , '.' , 1 ,4))) from v\$instance;
exit
EOM
version=`cat pd11.out|grep -v '^\s*$'`
rm -f pd11.out

echo "....Collecting Broker configuration in current directory ..."

#export status=`ps -eaf|grep dmon|grep ^$ORACLE_SID$`

if [ $status ]
then 
   brokerfile=SRDC_DataGuard_Broker_Config_${dr}_$datetime.log
   
   echo "++++ SRDC_DATAGUARD_BROKER_CONFIG ++++"  >> $path/$brokerfile
   
   echo "++++++++++ show configuration +++++++++++"            >> $path/$brokerfile
   echo "show configuration"|${ORACLE_HOME}/bin/dgmgrl /       >> $path/$brokerfile
   cp $path/$brokerfile $path/brtmp.log
   echo -e "\n" >> $path/$brokerfile
   
   echo "++++++++++ show configuration verbose +++++++++++" >> $path/$brokerfile
   echo "show configuration verbose"|${ORACLE_HOME}/bin/dgmgrl / >> $path/$brokerfile
   echo  -e "\n" >> $path/$brokerfile

echo ".......Collecting primary details..."   

   echo "++++++++++ show database($PRI) verbose - primary +++++++++++" >> $path/$brokerfile
   PRI=`cat $path/brtmp.log|grep 'Primary database'|awk '{print $1}'|uniq`
   echo "show database verbose '$PRI'"|${ORACLE_HOME}/bin/dgmgrl /                                             > $path/pd.out
   cat $path/pd.out >> $path/$brokerfile
   echo -e "\n" >> $path/$brokerfile

  if [ $version -ge 11 ]; then   
   echo "++++++++++ validate database verbose ($PRI) - primary +++++++++++" >> $path/$brokerfile
   PRI=`cat $path/brtmp.log|grep 'Primary database'|awk '{print $1}'|uniq`
   echo "validate database verbose '$PRI'"|${ORACLE_HOME}/bin/dgmgrl /                                             > $path/pd.out
   cat $path/pd.out >> $path/$brokerfile
   echo -e "\n" >> $path/$brokerfile   
  fi 
   
for pi in `sed -n '/Instance(s):/,/Properties/{/Instance(s):/!{/Properties/!p;};}' $path/pd.out|grep -v ORA-|grep -vi warn|grep -vi error|grep -v '^\s*$'|sed "s/^\s*//"`
   do
   echo "++++++++++ show instance($pi) verbose - primary +++++++++++"                                             >> $path/$brokerfile
echo ".........Collecting primary instance details (instance :$pi)..."                                           
   echo "show instance verbose '$pi' on database '$PRI'"|${ORACLE_HOME}/bin/dgmgrl /                                                 >> $path/$brokerfile
   echo -e  "\n" >> $path/$brokerfile
   done

   
echo ".......Collecting Secondary details..."  
for sec in `cat $path/brtmp.log|grep database |grep -v 'Primary database'|grep -vi warn|grep -vi error|awk '{print $1}'|uniq`
do
   echo "++++++++++ show database($sec) verbose - secondary +++++++++++"                                            >> $path/$brokerfile
   echo "show database verbose '$sec'"|${ORACLE_HOME}/bin/dgmgrl /                                                  > $path/sd.out
   cat $path/sd.out >> $path/$brokerfile
   echo -e "\n" >> $path/$brokerfile
   
   if [ $version -ge 11 ]; then  
     echo "++++++++++ validate database verbose ($sec) - secondary +++++++++++"                                        >> $path/$brokerfile
     echo "validate database verbose '$sec'"|${ORACLE_HOME}/bin/dgmgrl /                                               > $path/sd.out
     cat $path/sd.out >> $path/$brokerfile
     echo -e "\n" >> $path/$brokerfile
   fi
   
for si in `sed -n '/Instance(s):/,/Properties/{/Instance(s):/!{/Properties/!p;};}' $path/sd.out|grep -v ORA-|grep -vi warn|grep -vi error|grep -v '^\s*$'|sed "s/^\s*//"`
   do
   echo "++++++++++ show instance($si) verbose - secondary +++++++++++"                                             >> $path/$brokerfile
echo ".........Collecting standby instance details (instance :$si)..."    
   echo "show instance verbose '$si' on database '$sec'"|${ORACLE_HOME}/bin/dgmgrl /                                                   >> $path/$brokerfile
   echo  -e "\n" >> $path/$brokerfile
   done
   
done   
   
   echo  -e "\n" >> $path/$brokerfile
   
   echo "++++++++++ FSFO Details +++++++++++"                                                                          >> $path/$brokerfile
   echo "show fast_start failover"|${ORACLE_HOME}/bin/dgmgrl /                                                         >> $path/$brokerfile
   echo  -e "\n" >> $path/$brokerfile                                                                                  
   echo "++++++++++ Observer Details +++++++++++"                                                                      >> $path/$brokerfile
   echo "show observer"|${ORACLE_HOME}/bin/dgmgrl /                                                                    >> $path/$brokerfile

   echo  -e "\n" >> $path/$brokerfile
   
   if [ $version -ge 17 ]; then 
      echo "++++++++++ Network configuration  Checks   +++++++++++"                                                        >> $path/$brokerfile
      echo  -e "\n" >> $path/$brokerfile
      echo "validate network configuration for all"|${ORACLE_HOME}/bin/dgmgrl /                                            >> $path/$brokerfile
      echo  -e "\n" >> $path/$brokerfile   
      
      echo "++++++++++ Static connect identifier Checks  +++++++++++"                                                       >> $path/$brokerfile
      echo  -e "\n" >> $path/$brokerfile   
      echo "validate static connect identifier for all"|${ORACLE_HOME}/bin/dgmgrl /                                         >> $path/$brokerfile
      echo  -e "\n" >> $path/$brokerfile 
   fi 
fi

##################################################################
## Copy tnsnames.ora and sqlnet.ora file  to current directory  ##

echo "....Copying the tnsnames.ora to current directory ......"

if [ -n "$TNS_ADMIN" ]
then
   cp $TNS_ADMIN/tnsnames.ora $path/tnsnames_$in\_$dr.ora                                                                 2>/dev/null
   cp $TNS_ADMIN/sqlnet.ora $path/sqlnet_$in\_$dr.ora                                                                     2>/dev/null
else                                                                                                                      
  cp $ORACLE_HOME/network/admin/tnsnames.ora $path/tnsnames_$in\_$dr.ora                                                  2>/dev/null
  cp $ORACLE_HOME/network/admin/sqlnet.ora $path/sqlnet_$in\_$dr.ora                                                      2>/dev/null  
fi

echo "....Gathering the listener details to current directory ......"
echo "Listeners running on server "                                                                                       >  listener_details\_$dr.log
echo "============================ "                                                                                      >> listener_details\_$dr.log
ps -eaf|grep lsnr|grep -v grep                                                                                            >> listener_details\_$dr.log
echo " "                                                                                                                  >> listener_details\_$dr.log
echo " "                                                                                                                  >> listener_details\_$dr.log

     ps -eaf|grep lsnr|grep -i -v grep|grep -i -v scan |sed 's/-inherit'//|sed 's/-no_crs_notify//'|awk '{print $(NF-1) " " $NF}'|while read t
     do
      echo " "                                                                                                             >> listener_details\_$dr.log
      echo " "                                                                                                             >> listener_details\_$dr.log
      echo "============================ "                                                                                 >> listener_details\_$dr.log
      echo "Listener details running from ORACLE_HOME : `echo  $t|awk '{print $1}'|awk -F"bin" '{print $1}'`"              >> listener_details\_$dr.log
      echo "Listener name                             : `echo  $t|awk '{print $2}'`"                                       >> listener_details\_$dr.log	  	  
      echo "---"                                                                                                           >> listener_details\_$dr.log
      echo "  "                                                                                                            >> listener_details\_$dr.log
      `echo  $t|awk '{print $1}'|awk -F"bin" '{print $1}'`/bin/lsnrctl status `echo $t|awk '{print $2}'`     2>/dev/null   >> listener_details\_$dr.log
     done

	 ps -eaf|grep lsnr|grep -i -v grep|sed s/-inherit//|sed 's/-no_crs_notify//'|awk '{print $(NF-1)}'|sed 's/\/bin\/tnslsnr//'|grep -v sed|sort -u|while read t
	 do 
      echo " "                                                                                                             >> listener_details\_$dr.log
      echo " " 
      echo "============================ "                                                                                 >> listener_details\_$dr.log
      echo "Details of listener.ora from  ORACLE_HOME : `echo  $t`"                                                        >> listener_details\_$dr.log
      echo "---"                                                                                                           >> listener_details\_$dr.log
	  `echo cat $t/network/admin/listener.ora 2>/dev/null`                                                                             >> listener_details\_$dr.log
	 done
	 

case $dr in
        'PHYSICAL')

############################################################
# copy the PRnn trace file from Physical standby database ##
case `uname -s` in
        'SunOS')
		  export PRN_TRACE=`/usr/xpg4/bin/awk -v A=9 '/Slave exiting with ORA-600 exception|ERROR: ORA-00752/{f=A+1} f{print;f--}' $dp/alert_$alertlog.log|grep "_pr[0-9a-z][0-9a-z]_"|tail -1|awk -F"file" '{print $2}'|awk -F: '{print $1}'`
		  if [ ! -z $PRN_TRACE ] 
           then  
echo "....Copying the PRnn trace......"				   
		   `cp $PRN_TRACE $path/ 2>/dev/null`
		  fi 
		   
        ;;
        'HP-UX')
		  export PRN_TRACE=`awk -v A=9 '/Slave exiting with ORA-600 exception|ERROR: ORA-00752/{f=A+1} f{print;f--}' $dp/alert_$alertlog.log|grep "_pr[0-9a-z][0-9a-z]_"|tail -1|awk -F"file" '{print $2}'|awk -F: '{print $1}'`
		  if [ ! -z $PRN_TRACE ] 
           then
echo "....Copying the PRnn trace......"		
		   `cp $PRN_TRACE $path/ 2>/dev/null`
		  fi
        ;;
        *)
		  export PRN_TRACE=`awk -v A=9 '/Slave exiting with ORA-600 exception|ERROR: ORA-00752/{f=A+1} f{print;f--}' $dp/alert_$alertlog.log|grep "_pr[0-9a-z][0-9a-z]_"|tail -1|awk -F"file" '{print $2}'|awk -F: '{print $1}'`
		  if [ ! -z $PRN_TRACE ] 
           then  
echo "....Copying the PRnn trace......"		   
		   `cp $PRN_TRACE $path/ 2>/dev/null`
		  fi	
        ;;
esac
        ;;
esac


############################
## Prepare tar ball files ##

echo "....Preparing the tar of all the files generated ......"
case $dr in
        'PRIMARY')
		
diag=`ls -lrt SRDC_DG_PRIM_DIAG*|grep -i $in|tail -1|awk '{print $NF}'`

# Chek the files created in current directory 

ls -lrt srdc_DGPrimary_diag.sql srdc_DGPhyStby_diag.sql srdc_DGlogicalStby_diag.sql 2>/dev/null        >> script-trace.log
echo ""                                                                                                >> script-trace.log
ls -lrt|tail -16                                                                                       >> script-trace.log
echo ""                                                                                                >> script-trace.log
echo "DB Parameters"                                                                                   >> script-trace.log
echo "=============="                                                                                  >> script-trace.log
cat pd1.out                                                                                            >> script-trace.log
ls -lrt $dp/alert*.log                                                                                 >> script-trace.log
ls -lrt $dp/drc*  2>/dev/null |grep -i $in                                                             >> script-trace.log
rm -f pd1.out pd.out sd.out brtmp.log


#tar -zcf SRDC_PRIMARY_Details.tar.gz $(ls $diag dataguard_REDO_transport_check.out $alertlog\_$dr.log tnsnames_$in\_$dr.ora)
tar -cf SRDC_PRIMARY_Details_$datetime.tar $(ls $diag dataguard_REDO_transport_check.out alert_$alertlog\_$dr.log tnsnames_$in\_$dr.ora  listener_details\_$dr.log script-trace.log srdc_broker_log_drc_$brokerlog\_$dr.log $brokerfile sqlnet_$in\_$dr.ora lsinventory\_$in\_$dr.log 2>/dev/null) && gzip -9f SRDC_PRIMARY_Details_$datetime.tar
echo ""
echo ""
echo  "Please upload the following file to Oracle support:"
echo "        ""$path"/SRDC_PRIMARY_Details_$datetime.tar.gz
        ;;
		
#################################################
## Prepart tar ball for standby database files ##	
	
        'PHYSICAL')

diag=`ls -lrt SRDC_DG_PHYSTBY_DIAG*|grep -i $in|tail -1|awk '{print $NF}'`

ls -lrt srdc_DGPrimary_diag.sql srdc_DGPhyStby_diag.sql srdc_DGlogicalStby_diag.sql 2>/dev/null        >> script-trace.log
echo ""                                                                                                >> script-trace.log
ls -lrt|tail -16                                                                                       >> script-trace.log
echo ""                                                                                                >> script-trace.log
echo "pd1.out"                                                                                         >> script-trace.log
echo "======="                                                                                         >> script-trace.log
cat pd1.out                                                                                            >> script-trace.log
ls -lrt $dp/alert*.log                                                                                 >> script-trace.log
rm -f pd1.out pd.out sd.out brtmp.log


#tar -zcf SRDC_PHYSICAL_Details.tar.gz $(ls $diag alert_$in\_$dr.log listener_details_$dr.log *_pr[0-9a-z][0-9a-z]_*.trc)
tar -cf SRDC_PHYSICAL_Details_$datetime.tar $(ls $diag alert_$alertlog\_$dr.log tnsnames_$in\_$dr.ora listener_details\_$dr.log $in\_pr[0-9a-z][0-9a-z]\_*.trc script-trace.log srdc_broker_log_drc_$brokerlog\_$dr.log $brokerfile sqlnet_$in\_$dr.ora lsinventory\_$in\_$dr.log 2>/dev/null) && gzip -9f SRDC_PHYSICAL_Details_$datetime.tar
echo ""
echo ""
echo "Please upload the following file to Oracle support:"
echo "        ""$path"/SRDC_PHYSICAL_Details_$datetime.tar.gz
        ;;

#################################################
## Prepart tar ball for standby database files ##	
	
        'LOGICAL')

diag=`ls -lrt SRDC_DG_LOGICSTBY_DIAG*|grep -i $in|tail -1|awk '{print $NF}'`

ls -lrt srdc_DGPrimary_diag.sql srdc_DGPhyStby_diag.sql srdc_DGlogicalStby_diag.sql 2>/dev/null        >> script-trace.log
echo ""                                                                                                >> script-trace.log
ls -lrt|tail -16                                                                                       >> script-trace.log
echo ""                                                                                                >> script-trace.log
echo "pd1.out"                                                                                         >> script-trace.log
echo "======="                                                                                         >> script-trace.log
cat pd1.out                                                                                            >> script-trace.log
ls -lrt $dp/alert*.log                                                                                 >> script-trace.log
rm -f pd1.out pd.out sd.out brtmp.log


#tar -zcf SRDC_LOGICSTBY_Details.tar.gz $(ls $diag alert_$in\_$dr.log listener_details_$dr.log *_pr[0-9a-z][0-9a-z]_*.trc)
tar -cf SRDC_LOGICSTBY_Details_$datetime.tar $(ls $diag alert_$alertlog\_$dr.log tnsnames_$in\_$dr.ora listener_details\_$dr.log $in\_pr[0-9a-z][0-9a-z]\_*.trc script-trace.log srdc_broker_log_drc_$brokerlog\_$dr.log $brokerfile sqlnet_$in\_$dr.ora lsinventory\_$in\_$dr.log 2>/dev/null) && gzip -9f SRDC_LOGICSTBY_Details_$datetime.tar
echo ""
echo ""
echo "Please upload the following file to Oracle support:"
echo "        ""$path"/SRDC_LOGICSTBY_Details_$datetime.tar.gz
        ;;		
		
esac

echo ""
```
</details>

### srdc_DGlogicalStby_diag.sql

Source: [`srdc_DGlogicalStby_diag.sql`](DB_Scripts/srdc_DGlogicalStby_diag.sql)

Srdc DGlogicalStby diag: It reads Data Guard or redo destination information to show synchronization and recovery status.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
REM srdc_DGPhyStby_diag.sql - collect primary database information in dataguard environment
define SRDCNAME='DG_LOGICSTBY_DIAG'
set markup html on spool on

set TERMOUT off;

COLUMN SRDCSPOOLNAME NOPRINT NEW_VALUE SRDCSPOOLNAME 
select 'SRDC_'||upper('&&SRDCNAME')||'_'||upper(instance_name)||'_'||
      to_char(sysdate,'YYYYMMDD_HH24MISS') SRDCSPOOLNAME from v$instance;

REM 
spool &&SRDCSPOOLNAME..htm
Set heading on;

select '+----------------------------------------------------+' from dual 
union all 
select '| Script version:  '||'04-Nov-2021' from dual
union all
select '| Diagnostic-Name: '||'&&SRDCNAME' from dual 
union all 
select '| Timestamp: '|| to_char(systimestamp,'YYYY-MM-DD HH24:MI:SS TZH:TZM') from dual 
union all 
select '| Machine: '||host_name from v$instance 
union all 
select '| Version: '||version from v$instance 
union all 
select '| DBName: '||name from v$database 
union all 
select '| Instance: '||instance_name from v$instance 
union all 
select '+----------------------------------------------------+' from dual
/

set echo off
set feedback off
column timecol new_value timestamp
column spool_extension new_value suffix
SELECT TO_CHAR(sysdate,'yyyymmdd_hh24mi') timecol, '.html' spool_extension FROM dual;
column output new_value dbname
SELECT value || '_' output FROM v$parameter WHERE name = 'db_unique_name';
set linesize 2000
set pagesize 50000
set numformat 999999999999999
set trim on
set trims on
set markup html on
set markup html entmap off
set feedback on

ALTER SESSION SET nls_date_format = 'DD-MON-YYYY HH24:MI:SS';
select sysdate from dual;
select decode(count(cell_path),0,'Non-Exadata','Exadata') "System" from v$cell;	

set echo on

-- In the following output the DATABASE_ROLE should be LOGICAL STANDBY as that is what this script is intended to be run on.
-- PLATFORM_ID should match the PLATFORM_ID of the standby(s) or conform to the supported options in
-- Note: 413484.1 Data Guard Support for Heterogeneous Primary and Physical Standbys in Same Data Guard Configuration
-- Note: 1085687.1 Data Guard Support for Heterogeneous Primary and Logical Standbys in Same Data Guard Configuration
-- OPEN_MODE should be READ WRITE.
-- LOG_MODE should be ARCHIVELOG.
-- FLASHBACK can be YES (recommended) or NO.
-- If PROTECTION_LEVEL is different from PROTECTION_MODE then for some reason the mode listed in PROTECTION_MODE experienced a need to downgrade.
-- Once the error condition has been corrected the PROTECTION_LEVEL should match the PROTECTION_MODE after the next log switch;

SELECT database_role role, name, dbid, db_unique_name, platform_id, open_mode, log_mode, flashback_on, protection_mode, protection_level FROM v$database;
Select dbid, name, cdb container from v$database;
 
-- FORCE_LOGGING is not mandatory but is recommended.
-- REMOTE_ARCHIVE should be ENABLE.
-- SUPPLEMENTAL_LOG_DATA_PK and SUPPLEMENTAL_LOG_DATA_UI must be enabled if this is a logical standby.
-- During normal operations it is acceptable for SWITCHOVER_STATUS to be NOT ALLOWED.
-- DG_BROKER can be ENABLED (recommended) or DISABLED.

column force_logging format a13 tru
column remote_archive format a14 tru
column supplemental_log_data_pk format a24 tru
column supplemental_log_data_ui format a24 tru
column dataguard_broker format a16 tru

SELECT force_logging, remote_archive, supplemental_log_data_pk, supplemental_log_data_ui, switchover_status, dataguard_broker  FROM v$database;  

-- The following query gives us information about catpatch. From this we can tell if the catalog version doesn''t match the image version it was started with.

column version format a10 tru

SELECT version, modified, status FROM dba_registry WHERE comp_id = 'CATPROC';

-- password informaton

Select username, sysdba,sysoper,sysasm, u.account_status "ACCOUNT_STATUS", u.authentication_type "AUTHENTICATION_TYPE" 
from V$PWFILE_USERS U join DBA_USERS using (username);

-- Check how many threads are enabled and started for this database. If the number of instances below does not match then not all instances are up.

SELECT thread#, instance, status FROM v$thread;

-- The number of instances returned below is the number currently running.  If it does not match the number returned in Threads above then not all instances are up.
-- VERSION should match the version from CATPROC above.
-- ARCHIVER can be (STOPPED | STARTED | FAILED). FAILED means that the archiver failed to archive a log last time, but will try again within 5 minutes.
-- LOG_SWITCH_WAIT the ARCHIVE LOG/CLEAR LOG/CHECKPOINT event log switching is waiting for.
-- Note that if ALTER SYSTEM SWITCH LOGFILE is hung, but there is room in the current online redo log, then the value is NULL.

column host_name format a32 wrap  
SELECT thread#, instance_name, host_name, version, archiver, log_switch_wait, startup_time FROM gv$instance ORDER BY thread#;

-- Check how often logs are switching. Log switches should not regularly be occuring in < 20 mins.
-- Excessive log switching is a performance overhead. Whilst rapid log switching is not in itself a Data Guard issue it can affect Data guard.
-- It may also indicate a problem with log shipping. Use redo log size = 4GB or redo log size >= peak redo rate x 20 minutes.

SELECT fs.log_switches_under_20_mins, ss.log_switches_over_20_mins FROM (SELECT  SUM(COUNT (ROUND((b.first_time - a.first_time) * 1440) )) "LOG_SWITCHES_UNDER_20_MINS"  FROM v$archived_log a, v$archived_log b WHERE a.sequence# + 1 = b.sequence# AND a.dest_id = 1 AND a.thread# = b.thread#  AND a.dest_id = b.dest_id AND a.dest_id = (SELECT MIN(dest_id) FROM gv$archive_dest WHERE target='PRIMARY' AND destination IS NOT NULL) AND ROUND((b.first_time - a.first_time) * 1440)  < 20 GROUP BY ROUND((b.first_time - a.first_time) * 1440))  fs, (SELECT  SUM(COUNT (ROUND((b.first_time - a.first_time) * 1440) )) "LOG_SWITCHES_OVER_20_MINS"  FROM v$archived_log a, v$archived_log b WHERE a.sequence# + 1 = b.sequence# AND a.dest_id = 1 AND a.thread# = b.thread#  AND a.dest_id = b.dest_id AND a.dest_id = (SELECT MIN(dest_id) FROM gv$archive_dest WHERE target='PRIMARY' AND destination IS NOT NULL) AND ROUND((b.first_time - a.first_time) * 1440)  > 19 GROUP BY ROUND((b.first_time - a.first_time) * 1440)) ss;

-- Check the number and size of online redo logs on each thread.

SELECT thread#, group#, sequence#, bytes, archived ,status FROM v$log ORDER BY thread#, group#;

-- The following query is run to see if standby redo logs have been created in preparation for switchover.
-- The standby redo logs should be the same size as the online redo logs.<br>There should be (( # of online logs per thread + 1) * # of threads) standby redo logs.
-- A value of 0 for the thread# means the log has never been allocated.

SELECT thread#, group#, sequence#, bytes, archived, status FROM v$standby_log ORDER BY thread#, group#;

-- This query produces a list of defined archive destinations. It shows if they are enabled, what process is servicing that destination,
-- if the destination is local or remote.

column destination format a35 wrap
column process format a7
column ID format 99
column mid format 99

SELECT thread#, dest_id, destination, target, schedule, process FROM gv$archive_dest gvad, gv$instance gvi WHERE gvad.inst_id = gvi.inst_id AND destination is NOT NULL ORDER BY thread#, dest_id;

-- This select will give further detail on the destinations as to what options have been set.
-- Register indicates whether or not the archived redo log is registered in the remote destination control fileOptions.

set numwidth 8
column archiver format a8
column affirm format a6
column error format a55 wrap
column register format a8

SELECT thread#, dest_id, gvad.archiver, transmit_mode, affirm, async_blocks, net_timeout, max_failure, delay_mins, reopen_secs reopen, register, binding FROM gv$archive_dest gvad, gv$instance gvi WHERE gvad.inst_id = gvi.inst_id AND destination is NOT NULL ORDER BY thread#, dest_id;
 
-- The following select will show any errors that occured the last time an attempt to archive to the destination was attempted.
-- If ERROR is blank and status is VALID then the archive completed correctly.

SELECT thread#, dest_id, gvad.status, error, fail_sequence FROM gv$archive_dest gvad, gv$instance gvi WHERE gvad.inst_id = gvi.inst_id AND destination is NOT NULL ORDER BY thread#, dest_id;

-- The query below will determine if any error conditions have been reached by querying the v$dataguard_status view (view only available in 9.2.0 and above).

column message format a80

SELECT gvi.thread#, timestamp, message FROM gv$dataguard_status gvds, gv$instance gvi WHERE gvds.inst_id = gvi.inst_id AND severity in ('Error','Fatal') ORDER BY timestamp, thread#;

-- Query v$managed_standby to see the status of processes involved in the shipping redo on this system.
-- Does not include processes needed to apply redo.

SELECT inst_id, thread#, process, pid, status, client_process, client_pid, sequence#, block#, active_agents, known_agents FROM gv$managed_standby ORDER BY thread#, pid;

-- v$dataguard_process

SELECT instance, thread#, name, pid, ACTION, client_role, client_pid, sequence#, block#, 
dest_id from v$dataguard_process order by thread#, pid;

-- Verify that the last sequence# received and the last sequence# applied to the standby database.

SELECT r.thread#, rmax "Last Sequence Received" , appmax "Last Sequence APPLIED" FROM (SELECT thread#, MAX(sequence#) rmax FROM dba_logstdby_log  WHERE resetlogs_change# = (SELECT MAX(resetlogs_change#) FROM v$rfs_thread ) GROUP BY thread#) r,(SELECT thread#, MAX(sequence#) appmax FROM dba_logstdby_log WHERE resetlogs_change# = (SELECT MAX(resetlogs_change#) FROM v$rfs_thread) AND applied = 'YES' GROUP BY thread#)  a  WHERE r.thread# = a.thread#;

-- Check if there are any gaps in the logs being sent to the standby.  Detects multiple gaps across threads.

         SELECT a.thread#, a.sequence# + 1 "LOW_SEQUENCE#", b.sequence# -1 "HIGH_SEQUENCE#"
         FROM
         (SELECT thread#, rownum rnum, sequence# FROM dba_logstdby_log) a,
         (SELECT thread#, rownum rnum , sequence# FROM dba_logstdby_log) b
         where a.rnum +1 = b.rnum and a.sequence# +1 <> b.sequence# AND a.thread# = b.thread# and rownum < 21 ORDER BY a.thread#, low_sequence#; 
		 
-- Verify that log apply services on the standby are currently  running.
-- If the query against V$LOGSTDBY returns no rows then logical apply is not running.

column status format a50 wrap
column type format a11
set numwidth 15

SELECT type, status, high_scn FROM v$logstdby;

-- The DBA_LOGSTDBY_PROGRESS view describes the progress of SQL apply operations on the logical standby databases.
-- The APPLIED_SCN indicates that committed transactions at or below that SCN have been applied.
-- The NEWEST_SCN is the maximum SCN to which data could be applied if no more logs were received.
-- This is usually the MAX(NEXT_CHANGE#)-1 from DBA_LOGSTDBY_LOG.
-- The value of NEWEST_SCN and APPLIED_SCN are equal then all available changes have been applied.
-- If your APPLIED_SCN is below NEWEST_SCN and is increasing then SQL apply is currently processing changes.

set numwidth 15

SELECT
  (CASE
    WHEN newest_scn = applied_scn THEN 'Done'
    WHEN newest_scn <= applied_scn + 9 THEN 'Done?'
    WHEN newest_scn > (SELECT MAX(next_change#) FROM dba_logstdby_log)
    THEN 'Near done'
    WHEN (SELECT COUNT(*) FROM dba_logstdby_log
          WHERE (next_change#, thread#) NOT IN
                  (SELECT first_change#, thread# FROM dba_logstdby_log)) > 1
    THEN 'Gap'
    WHEN newest_scn > applied_scn THEN 'Not Done'
    ELSE '---' END) "Fin?",
    newest_scn, applied_scn, read_scn FROM dba_logstdby_progress;

-- Check the newest time, applied time and read time from dba_logstdby_progress.

SELECT newest_time, applied_time, read_time FROM dba_logstdby_progress;

-- Determine if apply is lagging behind and by how much.
-- Archives which are applied is not listed here

set numwidth 15
column trd format 99

SELECT thread#, sequence#, first_change#, next_change#, dict_begin beg, dict_end end, TO_CHAR(timestamp, 'hh:mi:ss') timestamp, (CASE WHEN l.next_change# < p.read_scn THEN 'YES' WHEN l.first_change# < p.applied_scn THEN 'CURRENT' ELSE 'NO' END) applied FROM dba_logstdby_log l, dba_logstdby_progress p where applied not in ('YES') ORDER BY thread#, first_change#;

-- Get a history on logical standby apply activity.

set numwidth 15

SELECT event_time time, commit_scn, current_scn, event, status FROM dba_logstdby_events ORDER BY event_time, commit_scn, current_scn;

-- Dump logical standby stats.'

column name format a40
column value format a20

SELECT * FROM v$logstdby_stats;

-- Dump logical standby parameters.

column name format a33 wrap
column value format a33 wrap
column type format 99

SELECT name, value, type FROM system.logstdby$parameters ORDER BY type, name;

-- Gather log miner session and dictionary information.

set numwidth 15

SELECT * FROM system.logmnr_session$;
SELECT * FROM system.logmnr_dictionary$;
SELECT * FROM system.logmnr_dictstate$;
SELECT * FROM v$logmnr_session;

-- Query the log miner dictionary for key tables necessary to process changes for logical standby.
-- Label security will move AUD$ from SYS to SYSTEM.
-- A synonym will remain in SYS but Logical Standby does not support this.

set numwidth 5
column name format a9 wrap
column owner format a6 wrap

SELECT o.logmnr_uid, o.obj#, o.objv#, u.name owner, o.name FROM system.logmnr_obj$ o, system.logmnr_user$ u WHERE o.logmnr_uid = u.logmnr_uid AND o.owner# = u.user# AND o.name IN ('JOB$', 'JOBSEQ', 'SEQ$', 'AUD$', 'FGA_LOG$', 'IND$', 'COL$', 'LOGSTDBY$PARAMETER') ORDER BY u.name;
 
-- Non-default init parameters. For a RAC DB Thread# = * means the value is the same for all threads (SID=*)
-- Threads with different values are shown with their individual thread# and values.

column num noprint
column name format a28

SELECT num, '*' "THREAD#", name, value FROM v$PARAMETER WHERE NUM IN (SELECT num FROM v$parameter WHERE (isdefault = 'FALSE' OR ismodified <> 'FALSE') AND name NOT LIKE 'nls%'
MINUS
SELECT num FROM gv$parameter gvp, gv$instance gvi WHERE num IN (SELECT DISTINCT gvpa.num FROM gv$parameter gvpa, gv$parameter gvpb WHERE gvpa.num = gvpb.num AND  gvpa.value <> gvpb.value AND (gvpa.isdefault = 'FALSE' OR gvpa.ismodified <> 'FALSE') AND gvpa.name NOT LIKE 'nls%') AND gvi.inst_id = gvp.inst_id  AND (gvp.isdefault = 'FALSE' OR gvp.ismodified <> 'FALSE') AND gvp.name NOT LIKE 'nls%')
UNION
SELECT num, TO_CHAR(thread#) "THREAD#", name, value FROM gv$parameter gvp, gv$instance gvi WHERE num IN (SELECT DISTINCT gvpa.num FROM gv$parameter gvpa, gv$parameter gvpb WHERE gvpa.num = gvpb.num AND gvpa.value <> gvpb.value AND (gvpa.isdefault = 'FALSE' OR gvpa.ismodified <> 'FALSE') AND gvp.name NOT LIKE 'nls%') AND gvi.inst_id = gvp.inst_id  AND (gvp.isdefault = 'FALSE' OR gvp.ismodified <> 'FALSE') AND gvp.name NOT LIKE 'nls%' ORDER BY 1, 2;

-- Flashback Database and Restore Point Details 

select scn,database_incarnation#,guarantee_flashback_database,storage_size,
time,restore_point_time,preserved,name from v$restore_point;

select * from v$restore_point;
select min(first_change#),min(first_time)  from v$flashback_database_logfile;
select oldest_flashback_scn, oldest_flashback_time, retention_target from v$flashback_database_log;

-- GV$ARCHIVE_DEST full details

select * from gv$archive_dest;

-- DBA_LOGSTDBY_UNSUPPORTED 

select * from dba_logstdby_unsupported;

-- Controlfile Details

show parameter control_file_record_keep;
select * from v$controlfile_record_section;

spool off
set markup html off entmap on
set echo on
exit
```
</details>

### srdc_DGPhyStby_diag.sql

Source: [`srdc_DGPhyStby_diag.sql`](DB_Scripts/srdc_DGPhyStby_diag.sql)

Srdc DGPhyStby diag: It reads Data Guard or redo destination information to show synchronization and recovery status.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
REM srdc_DGPhyStby_diag.sql - collect primary database information in dataguard environment
define SRDCNAME='DG_PHYSTBY_DIAG'
set markup html on spool on

set TERMOUT off;

COLUMN SRDCSPOOLNAME NOPRINT NEW_VALUE SRDCSPOOLNAME 
select 'SRDC_'||upper('&&SRDCNAME')||'_'||upper(value)||'_'||
      to_char(sysdate,'YYYYMMDD_HH24MISS') SRDCSPOOLNAME from v$parameter where lower(name)='instance_name';

REM 
spool &&SRDCSPOOLNAME..htm
Set heading off;

select '+----------------------------------------------------+' from dual 
union all 
select '| Script version:  '||'25-Aug-2021' from dual
union all
select '| Diagnostic-Name: '||'&&SRDCNAME' from dual 
union all 
select '| Timestamp: '|| to_char(systimestamp,'YYYY-MM-DD HH24:MI:SS TZH:TZM') from dual 
union all 
select '| Machine: '||host_name from v$instance 
union all 
select '| Version: '||version from v$instance 
union all 
select '| DBName: '||name from v$database 
union all 
select '| Instance: '||instance_name from v$instance 
union all 
select '+----------------------------------------------------+' from dual
/
 
Set heading on;
set linesize 2000
set pagesize 50000
set numformat 999999999999999
set trim on
set trims on
set markup html on
set markup html entmap off
set feedback on
set echo on
ALTER SESSION SET nls_date_format = 'DD-MON-YYYY HH24:MI:SS';
select sysdate from dual;

-- EXADATA
select decode(count(cell_path),0,'Non-Exadata','Exadata') "System" from v$cell;								

-- MIRA
select decode (count(distinct inst_id),0,'NO_MRP',1,'SIRA','MIRA') "APPLYMODE" from gv$process where upper(pname) like 'PR%';
							   
-- The following select will give us the generic information about how this standby is setup.
-- The DATABASE_ROLE should be STANDBY as that is what this script is intended to be run on.
-- PLATFORM_ID should match the PLATFORM_ID of the primary or conform to the supported options in
-- Note: 413484.1 Data Guard Support for Heterogeneous Primary and Physical Standbys in Same Data Guard Configuration.
-- FLASHBACK can be YES (recommended) or NO.
-- If PROTECTION_LEVEL is different from PROTECTION_MODE then for some reason the mode listed in PROTECTION_MODE experienced a need to downgrade.
-- Once the error condition has been corrected the PROTECTION_LEVEL should match the PROTECTION_MODE after the next log switch.

SELECT database_role role, name, db_unique_name, checkpoint_change#, current_scn, resetlogs_change#,  
platform_id, open_mode, log_mode, flashback_on, protection_mode, protection_level FROM v$database;
Select dbid, name, cdb container from v$database;

-- FORCE_LOGGING is not mandatory but is recommended.
-- REMOTE_ARCHIVE should be ENABLE.
-- SUPPLEMENTAL_LOG_DATA_PK and SUPPLEMENTAL_LOG_DATA_UI must be enabled if this standby is associated with a primary that has a logical standby.
-- During normal operations it is acceptable for SWITCHOVER_STATUS to be NOT ALLOWED.
-- DATAGUARD_BROKER can be ENABLED (recommended) or DISABLED.
 
column force_logging format a13 tru
column supplemental_log_data_pk format a24 tru
column supplemental_log_data_ui format a24 tru

SELECT force_logging, remote_archive, supplemental_log_data_pk, supplemental_log_data_ui, switchover_status, standby_became_primary_scn, dataguard_broker FROM v$database;

-- Check how many threads are enabled and started for this database. If the number of instances below does not match, then not all instances are up.
-- VERSION should match the version from the primary database.
-- ARCHIVER can be (STOPPED | STARTED | FAILED). FAILED means that the archiver failed to archive a log last time, but will try again within 5 minutes.
-- LOG_SWITCH_WAIT the ARCHIVE LOG/CLEAR LOG/CHECKPOINT event log switching is waiting for.
-- Note that if ALTER SYSTEM SWITCH LOGFILE is hung, but there is room in the current online redo log, then the value is NULL.

column host_name format a32 wrap
SELECT thread#, instance_name, host_name, version, status, archiver, log_switch_wait, startup_time FROM gv$instance ORDER BY thread#;

--  Password file Users

col USERNAME format a30
SELECT USERNAME,SYSDBA,SYSOPER,SYSASM FROM V$PWFILE_USERS;
select file_name, format, is_asm, con_id from v$passwordfile_info;

-- Check incarnation of the database, the standby and primary must have the same CURRENT incarnation:

select incarnation#, resetlogs_change#, resetlogs_time, prior_resetlogs_change#, prior_resetlogs_time, 
status, resetlogs_id, prior_incarnation#, flashback_database_allowed from gv$database_incarnation;

-- Check the number and size of online redo logs on each thread.

SELECT thread#, group#, sequence#, bytes, archived ,l.status, blocksize, member FROM v$log l join v$logfile f using (GROUP#) ORDER BY thread#, group#;

-- The following query is run to see if standby redo logs have been created.
-- The standby redo logs should be the same size as the online redo logs.
-- There should be (( # of online logs per thread + 1) * # of threads) standby redo logs.
-- A value of 0 for the thread# means the log has never been allocated.

select thread#, group#, sequence#, bytes, archived, s.status , blocksize, member FROM v$standby_log s join v$logfile using (GROUP#) order by thread#, group#;

-- This query produces a list of defined archive destinations.
-- It shows if they are enabled, what process is servicing that destination, if the destination is local or remote, and if remote what the current mount ID is.
-- For a physical standby we should have at least one remote destination that points the primary set.
 
column destination format a35 wrap
column process format a7
column ID format 99
column mid format 99
 
select thread#,dest_id,dest_name,destination,target,gvi.status instance_status,gvad.status archive_status,process, mountid,valid_now,valid_type,valid_role,db_unique_name,error 
from gv$archive_dest gvad join gv$instance gvi
using (inst_id) where gvad.status='VALID' and destination is NOT NULL order by thread#, dest_id;
 
-- If the protection mode of the standby is set to anything higher than max performance then we need to make sure the remote destination that points to the primary is set with the correct options else we will have issues during switchover.
 
set numwidth 8
column archiver format a8
column ID format 99
column error format a55 wrap

SELECT thread#, dest_id, gvad.archiver, transmit_mode, affirm, async_blocks, net_timeout, delay_mins, reopen_secs reopen, register, binding FROM gv$archive_dest gvad, gv$instance gvi WHERE gvad.inst_id = gvi.inst_id AND destination is NOT NULL ORDER BY thread#, dest_id;
 
-- The query below will determine if any error conditions have been reached by querying the v$dataguard_status view (view only available in 9.2.0 and above).
 
column message format a80
select inst_id, thread#, facility, severity, dest_id, error_code, timestamp,message 
from gv$dataguard_status join gv$instance using (inst_id) 
where severity not in ('Informational') and message not like 'No SRLs created%' order by TIMESTAMP desc;

 
-- Query gv$managed_standby to see the status of processes involved in the shipping redo on this system.
-- Does not include processes needed to apply redo.
 
SELECT thread#, process, pid, status, client_process, client_pid, sequence#, block#, active_agents, known_agents FROM gv$managed_standby ORDER BY thread#, process;

select inst_id,thread#,sequence#,status from gv$managed_standby where process='MRP0';

SELECT instance, thread#, name, pid, action, client_role, client_pid, sequence#, block#, dest_id
from v$dataguard_process order by thread#, pid;

-- query gv$recovery_progress
select to_char(start_time,'dd-mon-yyyy HH:MI:SS') start_time, type, item, units, sofar, total, to_char(timestamp,'dd-mon-yyyy HH:MI:SS') timestamp from gv$recovery_progress where item like '%Apply Rate';


-- Verify the last sequence# received and the last sequence# applied to standby database.

SELECT al.thrd "Thread", almax "Last Seq Received", lhmax "Last Seq Applied" FROM (select thread# thrd, MAX(sequence#) almax FROM v$archived_log WHERE resetlogs_change#=(SELECT resetlogs_change# FROM v$database) GROUP BY thread#) al, (SELECT thread# thrd, MAX(sequence#) lhmax FROM v$log_history WHERE resetlogs_change#=(SELECT resetlogs_change# FROM v$database) GROUP BY thread#) lh WHERE al.thrd = lh.thrd;

-- Check the transport lag and apply lag from the V$DATAGUARD_STATS view.  This is only relevant when LGWR log transport and real time apply are in use.

SELECT * FROM v$dataguard_stats WHERE name LIKE '%lag%';

-- Check how often and how far the apply lags.

SELECT name, time, unit, count, TO_DATE(last_time_updated, 'MM/DD/YYYY HH24:MI:SS') FROM v$standby_event_histogram ORDER BY unit DESC, time;

-- The V$ARCHIVE_GAP fixed view on a physical standby database only returns the next gap that is currently blocking redo apply from continuing.
-- After resolving the identified gap and starting redo apply, query the V$ARCHIVE_GAP fixed view again on the physical standby database to determine the next gap sequence, if there is one.

SELECT * FROM v$archive_gap;

-- Check RFS PERF STATE
	
select event, total_waits, total_timeouts, time_waited, average_wait*10 from v$system_event where event like '%RFS%' order by 5 desc;   
	  
-- Check datfile perf state
	
select event, total_waits, total_timeouts, time_waited, average_wait*10 from v$system_event where event like '%db file%' order by 5 desc;   
   
-- order by time_waited and exclude the idle events 
   
column event format a40 truncate
column name format a35 truncate
column opname format a35 truncate
column value format 99999999999999 
select event, total_waits, time_waited, average_wait*10 from v$system_event where time_waited > 100 and
event not like 'rdbms ipc %' and event not like '%timer%'and lower(event) not like '%idle%' and lower(event) not like 'sql%net%' and event not like 'ges%' order by time_waited;

-- Non-default init parameters.
-- For a RAC DB Thread# = * means the value is the same for all threads (SID=*)
-- Threads with different values are shown with their individual thread# and values.

column num noprint

SELECT num, '*' "THREAD#", name, value FROM v$PARAMETER WHERE NUM IN (SELECT num FROM v$parameter WHERE (isdefault = 'FALSE' OR ismodified <> 'FALSE') AND name NOT LIKE 'nls%'
MINUS
SELECT num FROM gv$parameter gvp, gv$instance gvi WHERE num IN (SELECT DISTINCT gvpa.num FROM gv$parameter gvpa, gv$parameter gvpb WHERE gvpa.num = gvpb.num AND  gvpa.value <> gvpb.value AND (gvpa.isdefault = 'FALSE' OR gvpa.ismodified <> 'FALSE') AND gvpa.name NOT LIKE 'nls%') AND gvi.inst_id = gvp.inst_id  AND (gvp.isdefault = 'FALSE' OR gvp.ismodified <> 'FALSE') AND gvp.name NOT LIKE 'nls%')
UNION
SELECT num, TO_CHAR(thread#) "THREAD#", name, value FROM gv$parameter gvp, gv$instance gvi WHERE num IN (SELECT DISTINCT gvpa.num 
FROM gv$parameter gvpa, gv$parameter gvpb 
WHERE gvpa.num = gvpb.num AND gvpa.value <> gvpb.value
 AND (gvpa.isdefault = 'FALSE' OR gvpa.ismodified <> 'FALSE')
 AND gvp.name NOT LIKE 'nls%') AND gvi.inst_id = gvp.inst_id
 AND (gvp.isdefault = 'FALSE' OR gvp.ismodified <> 'FALSE') 
 AND gvp.name NOT LIKE 'nls%' ORDER BY 1, 2;

-- STANDBY LAST RECEIVED and LAST APPLIED

SELECT al.thrd "Thread", almax "Last Seq Received", lhmax "Last Seq Applied" 
FROM (select thread# thrd, MAX(sequence#) almax FROM v$archived_log WHERE 
resetlogs_change#=(SELECT resetlogs_change# FROM v$database) GROUP BY thread#) al, 
(SELECT thread# thrd, MAX(sequence#) lhmax FROM v$log_history WHERE 
resetlogs_change#=(SELECT resetlogs_change# 
FROM v$database) GROUP BY thread#) lh WHERE al.thrd = lh.thrd
and 'PHYSICAL STANDBY' =(select database_role from v$database); 


-- DATABASE INFORMATION
-- Check the state of the datafiles
-- Note: datafiles must be ONLINE 
-- Standby datafiles should never be *online* fuzzy.

select file#,tablespace_name tablespace,name datafile,checkpoint_change#,checkpoint_time, resetlogs_change#, resetlogs_time,bytes from v$datafile_header order by file#;

select status,checkpoint_change#,checkpoint_time, resetlogs_change#, resetlogs_time, count(*), fuzzy from v$datafile_header
group by status,checkpoint_change#,checkpoint_time, resetlogs_change#, resetlogs_time, fuzzy order by checkpoint_change# desc;

select min(fhrba_Seq) "Min Sequence", max(fhrba_Seq) "Max Sequence",min(fhscn) "Min SCN",max(fhscn) "Max SCN" from X$KCVFH;

-- CONTAINER DATABASE INFORMATION
--
show pdbs;
select con_id,name,open_mode,restricted from v$containers;

select 'ROOT',file#,tablespace_name tablespace,name datafile,checkpoint_change#,checkpoint_time, 
resetlogs_change#, resetlogs_time,bytes, con_id from v$datafile_header h 
where h.con_id=1
union
select p.name, file#,tablespace_name tablespace,h.name datafile,checkpoint_change#,checkpoint_time, 
resetlogs_change#, resetlogs_time,bytes,h.con_id
from v$datafile_header h, v$pdbs p 
where  h.con_id=p.con_id 
order by con_id, file#;

select 'ROOT',status,checkpoint_change#,checkpoint_time, resetlogs_change#, resetlogs_time, count(*), fuzzy,h.con_id from v$datafile_header h
where h.con_id=1
group by status,checkpoint_change#,checkpoint_time, resetlogs_change#,
resetlogs_time, fuzzy,h.con_id
UNION
select p.name,status,checkpoint_change#,checkpoint_time, resetlogs_change#, resetlogs_time, count(*), fuzzy,h.con_id from v$datafile_header h, v$pdbs p
where  h.con_id=p.con_id
group by p.name, status,checkpoint_change#,checkpoint_time, resetlogs_change#,
resetlogs_time, fuzzy,h.con_id
order by con_id;

-- Flashback Database and Restore Point Details 

select scn,database_incarnation#,guarantee_flashback_database,storage_size,
time,restore_point_time,preserved,name from v$restore_point;

select * from v$restore_point;
select min(first_change#),min(first_time)  from v$flashback_database_logfile;
select oldest_flashback_scn, oldest_flashback_time, retention_target from v$flashback_database_log;

-- GV$ARCHIVE_DEST full details

select * from gv$archive_dest;

-- Controlfile Details

show parameter control_file_record_keep;
select * from v$controlfile_record_section;

spool off
set markup html off entmap on
exit
```
</details>

### srdc_DGPrimary_diag.sql

Source: [`srdc_DGPrimary_diag.sql`](DB_Scripts/srdc_DGPrimary_diag.sql)

Srdc DGPrimary diag: It reads historical performance data from AWR or DBA views and turns it into a trend or comparison.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
REM srdc_DGPrimary_diag.sql - collect primary database information in dataguard environment
define SRDCNAME='DG_PRIM_DIAG'
set markup html on spool on

set TERMOUT off;

COLUMN SRDCSPOOLNAME NOPRINT NEW_VALUE SRDCSPOOLNAME
select 'SRDC_'||upper('&&SRDCNAME')||'_'||upper(value)||'_'||
      to_char(sysdate,'YYYYMMDD_HH24MISS') SRDCSPOOLNAME from v$parameter where lower(name)='instance_name';

REM
spool &&SRDCSPOOLNAME..htm
Set heading off;

select '+----------------------------------------------------+' from dual
union all
select '| Script version:  '||'25-Aug-2021' from dual
union all
select '| Diagnostic-Name: '||'&&SRDCNAME' from dual
union all
select '| Timestamp: '|| to_char(systimestamp,'YYYY-MM-DD HH24:MI:SS TZH:TZM') from dual
union all
select '| Machine: '||host_name from v$instance
union all
select '| Version: '||version from v$instance
union all
select '| DBName: '||name from v$database
union all
select '| Instance: '||instance_name from v$instance
union all
select '+----------------------------------------------------+' from dual
/

set heading on;
set echo off
set feedback off
column timecol new_value timestamp
column spool_extension new_value suffix
column output new_value dbname
set linesize 2000
set pagesize 50000
set numformat 999999999999999
set trim on
set trims on
set markup html on
set markup html entmap off
set feedback on

ALTER SESSION SET nls_date_format = 'DD-MON-YYYY HH24:MI:SS';
SELECT sysdate time FROM dual;
select decode(count(cell_path),0,'Non-Exadata','Exadata') "System" from v$cell;															   

set echo on

-- In the following output the DATABASE_ROLE should be PRIMARY as that is what this script is intended to be run on.
-- PLATFORM_ID should match the PLATFORM_ID of the standby(s) or conform to the supported options in
-- Note: 413484.1 Data Guard Support for Heterogeneous Primary and Physical Standbys in Same Data Guard Configuration
-- Note: 1085687.1 Data Guard Support for Heterogeneous Primary and Logical Standbys in Same Data Guard Configuration
-- OPEN_MODE should be READ WRITE.
-- LOG_MODE should be ARCHIVELOG.
-- FLASHBACK can be YES (recommended) or NO.
-- If PROTECTION_LEVEL is different from PROTECTION_MODE then for some reason the mode listed in PROTECTION_MODE experienced a need to downgrade.
-- Once the error condition has been corrected the PROTECTION_LEVEL should match the PROTECTION_MODE after the next log switch;

SELECT database_role role, name, db_unique_name, checkpoint_change#, current_scn, resetlogs_change#,  
platform_id, open_mode, log_mode, flashback_on, protection_mode, protection_level FROM v$database;
SELECT dbid, name, cdb from v$database;

-- Check is using Enterprise or Standard Edition

SELECT BANNER from v$version where BANNER like '%Oracle%';

-- FORCE_LOGGING is not mandatory but is recommended.
-- REMOTE_ARCHIVE should be ENABLE.
-- SUPPLEMENTAL_LOG_DATA_PK and SUPPLEMENTAL_LOG_DATA_UI must be enabled if the standby associated with this primary is a logical standby.
-- During normal operations it is acceptable for SWITCHOVER_STATUS to be SESSIONS ACTIVE or TO STANDBY.
-- DG_BROKER can be ENABLED (recommended) or DISABLED.;

column force_logging format a13 tru
column remote_archive format a14 tru
column supplemental_log_data_pk format a24 tru
column supplemental_log_data_ui format a24 tru
column dataguard_broker format a16 tru

SELECT force_logging, remote_archive, supplemental_log_data_pk, supplemental_log_data_ui, switchover_status, standby_became_primary_scn, dataguard_broker FROM v$database;

-- The following query gives us information about catpatch. From this we can tell if the catalog version doesn''t match the image version it was started with.

column version format a10 tru

SELECT version, modified, status FROM dba_registry WHERE comp_id = 'CATPROC';

-- Check how many threads are enabled and started for this database. If the number of instances below does not match then not all instances are up.

SELECT thread#, instance, status FROM v$thread;

-- The number of instances returned below is the number currently running.  If it does not match the number returned in Threads above then not all instances are up.
-- VERSION should match the version from CATPROC above.
-- ARCHIVER can be (STOPPED | STARTED | FAILED). FAILED means that the archiver failed to archive a log last time, but will try again within 5 minutes.
-- LOG_SWITCH_WAIT the ARCHIVE LOG/CLEAR LOG/CHECKPOINT event log switching is waiting for.
-- Note that if ALTER SYSTEM SWITCH LOGFILE is hung, but there is room in the current online redo log, then the value is NULL.

column host_name format a32 wrap
SELECT thread#, instance_name, host_name, version, archiver, log_switch_wait, startup_time FROM gv$instance ORDER BY thread#;

--  Password file Users

col USERNAME format a30
SELECT USERNAME,SYSDBA,SYSOPER,SYSASM,U.ACCOUNT_STATUS "ACCOUNT_STATUS",U.AUTHENTICATION_TYPE "AUTHENTICATION_TYPE" FROM V$PWFILE_USERS JOIN DBA_USERS U USING (USERNAME);

select file_name, format, is_asm, con_id from v$passwordfile_info;

-- Check incarnation of the database, the standby and primary must have the same CURRENT incarnation:

select incarnation#, resetlogs_change#, resetlogs_time, prior_resetlogs_change#, prior_resetlogs_time,
status, resetlogs_id, prior_incarnation#, flashback_database_allowed from gv$database_incarnation;

-- Number of log switches in less than 20min in last 24hours

 SELECT a.LOG_SWITCHES_UNDER_20_MINS "LOG_SWITCHES_UNDER_20_MINS", b.LOG_SWITCHES_OVER_20_MINS "LOG_SWITCHES_OVER_20_MINS" from
(select count(*) "LOG_SWITCHES_UNDER_20_MINS" from v$archived_log join v$archive_dest using (dest_id) where target='PRIMARY' AND destination IS NOT NULL and first_time > (sysdate -1) and (next_time-first_time) < 1/72) a ,
(select count(*) "LOG_SWITCHES_OVER_20_MINS" from v$archived_log join v$archive_dest using (dest_id) where target='PRIMARY' AND destination IS NOT NULL and first_time > (sysdate -1) and (next_time-first_time) > 1/72) b;


-- Details of time slot where number of log switches are more than 4 per hour in last 7 days

select Day||':00-59' "Day",LOG_SWITCHES_UNDER_20_MINS from (
with agg as(
select  to_char(First_time,'MON DD,YYYY HH24') Day,count(*) "LOG_SWITCHES_UNDER_20_MINS",dense_rank() over (partition by to_char(First_time,'MON DD,YYYY HH24') order by 2 desc) as rank 
from v$archived_log join v$archive_dest using (dest_id) where target='PRIMARY' AND destination IS NOT NULL
and (next_time-first_time) <= 1/72 and First_time > (sysdate-7)
group by to_char(First_time,'MON DD,YYYY HH24')
)
select Day,LOG_SWITCHES_UNDER_20_MINS from agg order by 1 desc )
where  LOG_SWITCHES_UNDER_20_MINS >4;


-- History: log switches details of last 7days

SELECT Day,LOG_SWITCHES_UNDER_20_MINS,LOG_SWITCHES_OVER_20_MINS from (
select  to_char(First_time,'MON DD,YYYY') Day,count(*) "LOG_SWITCHES_UNDER_20_MINS" from v$archived_log join v$archive_dest using (dest_id) where target='PRIMARY' AND destination IS NOT NULL
and (next_time-first_time) <= 1/72 and First_time > (sysdate-7) group by to_char(First_time,'MON DD,YYYY')) a 
join (select to_char(First_time,'MON DD,YYYY') Day,count(*) "LOG_SWITCHES_OVER_20_MINS" from v$archived_log join v$archive_dest using (dest_id) where target='PRIMARY' AND destination IS NOT NULL
and (next_time-first_time) > 1/72 and First_time > (sysdate-7) group by to_char(First_time,'MON DD,YYYY')) b using (Day)
order by Day desc;



-- Check the max redo generation speed of the day
-- and average speed of top 30 redo speed and recommendation of ORL size to ensure switch happening on every 20min

select time "Day" ,round(max(value/1024),2) "Max_Redo_KB/s",round(avg(value)/1024,2) "Avg_Redo(top30_mins)_KB/s",round(avg(value)*60*20/1024,0) "Recommended_ORL_size_KB"
from (
with agg as (
select to_char(BEGIN_TIME,'DD/MON/YYYY') time,value, dense_rank() over (partition by to_char(BEGIN_TIME,'DD/MON/YYYY') order by value desc) as rank
from dba_hist_sysmetric_history where metric_name = 'Redo Generated Per Sec' and to_char(BEGIN_TIME,'DD/MON/YYYY') > sysdate -7)
select time,value from agg where agg.rank <31
) group by time order by 1 desc;


column  minutes  format a12

SELECT (CASE WHEN bucket = 1 THEN '<= ' || TO_CHAR(bucket * 5) WHEN (bucket >1 AND bucket < 9) THEN TO_CHAR(bucket * 5 - 4) || ' TO ' || TO_CHAR(bucket * 5) WHEN bucket > 8 THEN '>= ' || TO_CHAR(bucket * 5 - 4) END) "MINUTES", switches "LOG_SWITCHES" FROM (SELECT bucket , COUNT(b.bucket) SWITCHES FROM (SELECT WIDTH_BUCKET(ROUND((b.first_time - a.first_time) * 1440), 0, 40, 8) bucket FROM v$archived_log a, v$archived_log b WHERE a.sequence# + 1 = b.sequence# AND a.dest_id = b.dest_id  AND a.thread# = b.thread#  AND a.dest_id = (SELECT MIN(dest_id) FROM gv$archive_dest WHERE target = 'PRIMARY' AND destination IS NOT NULL)) b GROUP BY bucket ORDER BY bucket);

-- Check the number and size of online redo logs on each thread.

SELECT thread#, group#, sequence#, bytes, archived ,status, blocksize FROM v$log ORDER BY thread#, group#;

-- To get the online redo log file location 

SELECT thread#, group#, sequence#, bytes, archived ,l.status, blocksize, member FROM v$log l join v$logfile f using (GROUP#) ORDER BY thread#, group#;

-- The following query is run to see if standby redo logs have been created in preparation for switchover.
-- The standby redo logs should be the same size as the online redo logs.<br>There should be (( # of online logs per thread + 1) * # of threads) standby redo logs.
-- A value of 0 for the thread# means the log has never been allocated.

SELECT thread#, group#, sequence#, bytes, archived, status, blocksize FROM v$standby_log order by thread#, group#;

-- This query provides the number of standby redo logs, per instance

column count(*) new_value count
column CHECK_NAME format a40
select inst_id, dest_id, standby_logfile_count from gv$archive_dest_status where status <> 'INACTIVE' and db_unique_name <> 'NONE' order by dest_id, inst_id;

-- This query produces a list of defined archive destinations. It shows if they are enabled, what process is servicing that destination,
-- if the destination is local or remote.

column destination format a35 wrap
column process format a7
column ID format 99
column mid format 99

SELECT thread#, dest_id, destination, target, schedule, process FROM gv$archive_dest gvad, gv$instance gvi WHERE gvad.inst_id = gvi.inst_id AND destination is NOT NULL ORDER BY thread#, dest_id;

-- This select will give further detail on the destinations as to what options have been set.
-- Register indicates whether or not the archived redo log is registered in the remote destination control fileOptions.

set numwidth 8
column archiver format a8
column affirm format a6
column error format a55 wrap
column register format a8

SELECT thread#, dest_id, gvad.archiver, transmit_mode, affirm, async_blocks, net_timeout, max_failure, delay_mins, reopen_secs reopen, register, binding FROM gv$archive_dest gvad, gv$instance gvi WHERE gvad.inst_id = gvi.inst_id AND destination is NOT NULL ORDER BY thread#, dest_id;

-- This shows if redo transport is configured

col name format a20
col value format a2000
column CHECK_NAME format a40
select name, inst_id, value from gv$parameter where name like 'log_archive_dest_%' and upper(value) like '%SERVICE%' order by inst_id;

-- The following select will show any errors that occured the last time an attempt to archive to the destination was attempted.
-- If ERROR is blank and status is VALID then the archive completed correctly.

SELECT thread#, dest_id, gvad.status, error, fail_sequence FROM gv$archive_dest gvad, gv$instance gvi WHERE gvad.inst_id = gvi.inst_id AND destination is NOT NULL ORDER BY thread#, dest_id;

-- The query below will determine if any error conditions have been reached by querying the v$dataguard_status view (view only available in 9.2.0 and above).

column message format a80

SELECT instance, thread#, name, pid, action, client_role, client_pid, sequence#, block#, dest_id
from v$dataguard_process order by thread#, pid;

SELECT gvi.thread#, timestamp, message FROM gv$dataguard_status gvds, gv$instance gvi WHERE gvds.inst_id = gvi.inst_id AND severity in ('Error','Fatal') ORDER BY timestamp, thread#;

-- Query v$managed_standby to see the status of processes involved in the shipping redo on this system.
-- Does not include processes needed to apply redo.

SELECT inst_id, thread#, process, pid, status, client_process, client_pid, sequence#, block#, active_agents, known_agents FROM gv$managed_standby ORDER BY thread#, pid;

-- The following query will determine the current sequence number and the last sequence archived.
-- If you are remotely archiving using the LGWR process then the archived sequence should be one higher than the current sequence.
-- If remotely archiving using the ARCH process then the archived sequence should be equal to the current sequence.
-- The applied sequence information is updated at log switch time.
-- The "Last Applied" value should be checked with the actual last log applied at the standby, only the standby is guaranteed to be correct.

SELECT cu.thread#, cu.dest_id, la.lastarchived "Last Archived", cu.currentsequence "Current Sequence", appl.lastapplied "Last Applied" FROM (select gvi.thread#, gvd.dest_id, MAX(gvd.log_sequence) currentsequence FROM gv$archive_dest gvd, gv$instance gvi WHERE gvd.status = 'VALID' AND gvi.inst_id = gvd.inst_id GROUP BY thread#, dest_id) cu, (SELECT thread#, dest_id, MAX(sequence#) lastarchived FROM gv$archived_log WHERE resetlogs_change# = (SELECT resetlogs_change# FROM v$database) AND archived = 'YES' GROUP BY thread#, dest_id) la, (SELECT thread#, dest_id, MAX(sequence#) lastapplied FROM gv$archived_log WHERE resetlogs_change# = (SELECT resetlogs_change# FROM v$database) AND applied = 'YES' GROUP BY thread#, dest_id) appl WHERE cu.thread# = la.thread# AND cu.thread# = appl.thread# AND cu.dest_id = la.dest_id AND cu.dest_id = appl.dest_id ORDER BY 1, 2;

-- The following select will attempt to gather as much information as possible from the standby.
-- Standby redo logs are not supported with Logical Standby until Version 10.1.
-- The ARCHIVED_SEQUENCE# from a logical standby is the sequence# created by the apply, not the sequence# sent from the primary.

set numwidth 8
column dest_id format 99
column Active format 99

SELECT dest_id, database_mode, recovery_mode, protection_mode, standby_logfile_count, standby_logfile_active FROM v$archive_dest_status WHERE destination IS NOT NULL;

-- Non-default init parameters. For a RAC DB Thread# = * means the value is the same for all threads (SID=*)
-- Threads with different values are shown with their individual thread# and values.

column num noprint

SELECT num, '*' "THREAD#", name, value FROM v$PARAMETER WHERE NUM IN (SELECT num FROM v$parameter WHERE (isdefault = 'FALSE' OR ismodified <> 'FALSE') AND name NOT LIKE 'nls%'
MINUS
SELECT num FROM gv$parameter gvp, gv$instance gvi WHERE num IN (SELECT DISTINCT gvpa.num FROM gv$parameter gvpa, gv$parameter gvpb WHERE gvpa.num = gvpb.num AND  gvpa.value <> gvpb.value AND (gvpa.isdefault = 'FALSE' OR gvpa.ismodified <> 'FALSE') AND gvpa.name NOT LIKE 'nls%') AND gvi.inst_id = gvp.inst_id  AND (gvp.isdefault = 'FALSE' OR gvp.ismodified <> 'FALSE') AND gvp.name NOT LIKE 'nls%')
UNION
SELECT num, TO_CHAR(thread#) "THREAD#", name, value FROM gv$parameter gvp, gv$instance gvi WHERE num IN (SELECT DISTINCT gvpa.num FROM gv$parameter gvpa, gv$parameter gvpb WHERE gvpa.num = gvpb.num AND gvpa.value <> gvpb.value AND (gvpa.isdefault = 'FALSE' OR gvpa.ismodified <> 'FALSE') AND gvp.name NOT LIKE 'nls%') AND gvi.inst_id = gvp.inst_id  AND (gvp.isdefault = 'FALSE' OR gvp.ismodified <> 'FALSE') AND gvp.name NOT LIKE 'nls%' ORDER BY 1, 2;

-- LAST APPLIED ARCHIVELOG FILES
--
select dest_id,thread#,sequence# "sequence#",first_time,first_change#,next_time,next_change# from v$archived_log
where (dest_id,thread#,sequence#) in
(select dest_id,thread#,max(sequence#) from v$archived_log where dest_id in
(select to_number(ltrim(name,'log_archive_dest_')) from v$parameter where lower(name) like 'log_archive_dest%' and upper(value) like '%SERVICE=%'
minus
select dest_id from v$archive_dest where VALID_ROLE  in ('STANDBY_ROLE')) and applied='YES' group by dest_id,thread#)
and activation# in (select activation# from v$database)
and 'PRIMARY' =(select database_role from v$database)
union
select dest_id,thread#,sequence# "sequence#",first_time,first_change#,next_time,next_change# from v$archived_log
where (dest_id,thread#,sequence#) in
(select dest_id,thread#,max(sequence#) from v$archived_log where dest_id in (select dest_id from v$archive_dest where destination is not null and upper(VALID_ROLE) in ('ALL_ROLES','STANDBY_ROLE') and dest_id <> 32) and applied='YES' group by dest_id,thread#)
and activation# in (select activation# from v$database)
and 'PHYSICAL STANDBY' =(select database_role from v$database)
;

-- ARCHIVELOG APPLY RANGE
--
select b.dest_id,a.thread#,a.sequence# "latest archivelog" ,b.sequence# "latest archive applied",a.sequence# - b.sequence# "# Not Applied" from
(select dest_id,thread#,max(sequence#) sequence# from v$archived_log
where dest_id in (select to_number(ltrim(name,'log_archive_dest_')) from v$parameter where lower(name) like 'log_archive_dest%' and upper(value) like '%SERVICE=%'
minus
select dest_id from v$archive_dest where VALID_ROLE  in ('STANDBY_ROLE'))
 and applied='YES' group by dest_id,thread#) b,
(select thread#,max(sequence#) sequence#  from v$archived_log where activation# in (select activation# from v$database) group by thread#) a
where a.thread#=b.thread#
and 'PRIMARY' =(select database_role from v$database)
union
select b.dest_id,a.thread#,a.sequence# "latest archivelog" ,b.sequence# "latest archive applied",a.sequence# - b.sequence# "# Not Applied" from
(select dest_id,thread#,max(sequence#) sequence# from v$archived_log where applied='YES' and  dest_id in ( select dest_id from v$archive_dest where destination is not null and upper(VALID_ROLE) in ('ALL_ROLES','STANDBY_ROLE') and dest_id <> 32 ) group by dest_id,thread#) b,
(select thread#,max(sequence#) sequence#  from v$archived_log where activation# in (select activation# from v$database) group by thread#) a
where a.thread#=b.thread#
and 'PHYSICAL STANDBY' =(select database_role from v$database);

-- DATABASE INFORMATION
--
select file#,tablespace_name tablespace,name datafile,checkpoint_change#,checkpoint_time, resetlogs_change#, resetlogs_time,bytes from v$datafile_header order by file#;

select status,checkpoint_change#,checkpoint_time, resetlogs_change#, resetlogs_time, count(*), fuzzy from v$datafile_header
group by status,checkpoint_change#,checkpoint_time, resetlogs_change#, resetlogs_time, fuzzy order by checkpoint_change# desc;

select min(fhrba_Seq), max(fhrba_Seq) from X$KCVFH;

-- CONTAINER DATABASE INFORMATION
--
show pdbs;
select con_id,name,open_mode,restricted from v$containers;

select 'ROOT',file#,tablespace_name tablespace,name datafile,checkpoint_change#,checkpoint_time, 
resetlogs_change#, resetlogs_time,bytes, con_id from v$datafile_header h 
where h.con_id=1
union
select p.name, file#,tablespace_name tablespace,h.name datafile,checkpoint_change#,checkpoint_time, 
resetlogs_change#, resetlogs_time,bytes,h.con_id
from v$datafile_header h, v$pdbs p 
where  h.con_id=p.con_id 
order by con_id, file#;

select 'ROOT',status,checkpoint_change#,checkpoint_time, resetlogs_change#, resetlogs_time, count(*), fuzzy,h.con_id from v$datafile_header h
where h.con_id=1
group by status,checkpoint_change#,checkpoint_time, resetlogs_change#,
resetlogs_time, fuzzy,h.con_id
UNION
select p.name,status,checkpoint_change#,checkpoint_time, resetlogs_change#, resetlogs_time, count(*), fuzzy,h.con_id from v$datafile_header h, v$pdbs p
where  h.con_id=p.con_id
group by p.name, status,checkpoint_change#,checkpoint_time, resetlogs_change#,
resetlogs_time, fuzzy,h.con_id
order by con_id;

-- Get statistics of Redo generation per hour of last 3 days in descending order

select Day||':00-59' "Day" ,round(max(value/1024),2) "Max_Redo_generation_KB/s",round(avg(value/1024),2) "Aveg_redo_in_hour_KB/s" from(
with agg as (
select to_char(BEGIN_TIME,'DD/MON/YYYY HH24') Day,value, dense_rank() over (partition by to_char(BEGIN_TIME,'DD/MON/YYYY HH24') order by value desc) as rank
from dba_hist_sysmetric_history where metric_name = 'Redo Generated Per Sec' and to_char(BEGIN_TIME,'DD/MON/YYYY') > sysdate -3 )
select Day,value from agg)
group by Day order by 1 desc;

-- Flashback Database and Restore Point Details 

select scn,database_incarnation#,guarantee_flashback_database,storage_size,
time,restore_point_time,preserved,name from v$restore_point;

select * from v$restore_point;
select min(first_change#),min(first_time)  from v$flashback_database_logfile;
select oldest_flashback_scn, oldest_flashback_time, retention_target from v$flashback_database_log;

-- GV$ARCHIVE_DEST full details

select * from gv$archive_dest;

-- Controlfile Details

show parameter control_file_record_keep;
select * from v$controlfile_record_section;

spool off
set markup html off entmap on
set echo on
exit
```
</details>

### Standby Core Collection Script.sql

Source: [`Standby Core Collection Script.sql`](DB_Scripts/Standby%20Core%20Collection%20Script.sql)

Standby Core Collection Script: It reads Data Guard or redo destination information to show synchronization and recovery status.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
-- NAME: new_dg_psby_diag.sql
--
-- Copyright 2002, Oracle Corporation
--       
-- LAST UPDATED: 02-Sep-2015
--
-- Usage: @new_dg_psby_diag
-- 
-- Oracle provided script to collect information on standby
-- (Run from sqlplus on PHYSICAL STANDBY, ACTIVE STANDBY as SYS)
--  Doc ID 1577406.1
-- PURPOSE:
--  
--  This script is to be used to assist in the collection of information to help
--  troubleshoot Data Guard issues involving a Physical or Active Standby.
--  
-- DISCLAIMER:
--  
--  This script is provided for educational purposes only. It is NOT   
--  supported by Oracle World Wide Technical Support.  
--  The script has been tested and appears to work as intended.  
--  You should always run new scripts on a test instance initially.  
--
--
-- Script output is as follows:
 
set echo off
set feedback off
column timecol new_value timestamp
column spool_extension new_value suffix
SELECT TO_CHAR(sysdate,'yyyymmdd_hh24mi') timecol, '.html' spool_extension FROM dual;
column output new_value dbname
SELECT value || '_' output FROM v$parameter WHERE name = 'db_unique_name';
spool new_dg_psby_diag_&&dbname&&timestamp&&suffix
set linesize 2000
set pagesize 50000
set numformat 999999999999999
set trim on
set trims on
set markup html on
set markup html entmap off
set feedback on

ALTER SESSION SET nls_date_format = 'DD-MON-YYYY HH24:MI:SS';
SELECT TO_CHAR(sysdate) time FROM dual;

set echo on


-- The following select will give us the generic information about how this standby is setup.
-- The DATABASE_ROLE should be STANDBY as that is what this script is intended to be run on.
-- PLATFORM_ID should match the PLATFORM_ID of the primary or conform to the supported options in
-- Note: 413484.1 Data Guard Support for Heterogeneous Primary and Physical Standbys in Same Data Guard Configuration.
-- FLASHBACK can be YES (recommended) or NO.
-- If PROTECTION_LEVEL is different from PROTECTION_MODE then for some reason the mode listed in PROTECTION_MODE experienced a need to downgrade.
-- Once the error condition has been corrected the PROTECTION_LEVEL should match the PROTECTION_MODE after the next log switch.

SELECT database_role role, name,dbid, db_unique_name, platform_id, open_mode, log_mode, flashback_on, protection_mode, protection_level FROM v$database;

-- FORCE_LOGGING is not mandatory but is recommended.
-- REMOTE_ARCHIVE should be ENABLE.
-- SUPPLEMENTAL_LOG_DATA_PK and SUPPLEMENTAL_LOG_DATA_UI must be enabled if this standby is associated with a primary that has a logical standby.
-- During normal operations it is acceptable for SWITCHOVER_STATUS to be NOT ALLOWED.
-- DATAGUARD_BROKER can be ENABLED (recommended) or DISABLED.
 
column force_logging format a13 tru
column supplemental_log_data_pk format a24 tru
column supplemental_log_data_ui format a24 tru

SELECT force_logging, remote_archive, supplemental_log_data_pk, supplemental_log_data_ui, switchover_status, dataguard_broker  FROM v$database;  

-- Check how many threads are enabled and started for this database. If the number of instances below does not match then not all instances are up.

SELECT thread#, instance, status FROM v$thread;

-- The number of instances returned below is the number currently running.  If it does not match the number returned in Threads above then not all instances are up.
-- VERSION should match the version from the primary database.
-- ARCHIVER can be (STOPPED | STARTED | FAILED). FAILED means that the archiver failed to archive a log last time, but will try again within 5 minutes.
-- LOG_SWITCH_WAIT the ARCHIVE LOG/CLEAR LOG/CHECKPOINT event log switching is waiting for.
-- Note that if ALTER SYSTEM SWITCH LOGFILE is hung, but there is room in the current online redo log, then the value is NULL.

column host_name format a32 wrap

SELECT thread#, instance_name, host_name, version, archiver, log_switch_wait FROM gv$instance ORDER BY thread#;
 
-- Check the number and size of online redo logs on each thread.

SELECT thread#, group#, sequence#, bytes, archived ,status FROM v$log ORDER BY thread#, group#;

-- The following query is run to see if standby redo logs have been created.
-- The standby redo logs should be the same size as the online redo logs.
-- There should be (( # of online logs per thread + 1) * # of threads) standby redo logs.
-- A value of 0 for the thread# means the log has never been allocated.

SELECT thread#, group#, sequence#, bytes, archived, status FROM v$standby_log order by thread#, group#;

-- This query produces a list of defined archive destinations.
-- It shows if they are enabled, what process is servicing that destination, if the destination is local or remote, and if remote what the current mount ID is.
-- For a physical standby we should have at least one remote destination that points the primary set.
 
column destination format a35 wrap
column process format a7
column ID format 99
column mid format 99
 
SELECT thread#, dest_id, destination, gvad.status, target, schedule, process, mountid mid FROM gv$archive_dest gvad, gv$instance gvi WHERE gvad.inst_id = gvi.inst_id AND destination is NOT NULL ORDER BY thread#, dest_id;
 
-- If the protection mode of the standby is set to anything higher than max performance then we need to make sure the remote destination that points to the primary is set with the correct options else we will have issues during switchover.
 
set numwidth 8
column archiver format a8
column ID format 99
column error format a55 wrap

SELECT thread#, dest_id, gvad.archiver, transmit_mode, affirm, async_blocks, net_timeout, delay_mins, reopen_secs reopen, register, binding FROM gv$archive_dest gvad, gv$instance gvi WHERE gvad.inst_id = gvi.inst_id AND destination is NOT NULL ORDER BY thread#, dest_id;
 
-- The following select will show any errors that occured the last time an attempt to archive to the destination was attempted.
-- If ERROR is blank and status is VALID then the archive completed correctly.

SELECT thread#, dest_id, gvad.status, error FROM gv$archive_dest gvad, gv$instance gvi WHERE gvad.inst_id = gvi.inst_id AND destination is NOT NULL ORDER BY thread#, dest_id;
 
-- The query below will determine if any error conditions have been reached by querying the v$dataguard_status view (view only available in 9.2.0 and above).
 
column message format a80

SELECT timestamp, gvi.thread#, message FROM gv$dataguard_status gvds, gv$instance gvi WHERE gvds.inst_id = gvi.inst_id AND severity in ('Error','Fatal') ORDER BY timestamp, thread#;
 
-- Query gv$managed_standby to see the status of processes involved in the shipping redo on this system.
-- Does not include processes needed to apply redo.
 
SELECT thread#, process, pid, status, client_process, client_pid, sequence#, block#, active_agents, known_agents FROM gv$managed_standby ORDER BY thread#, process;

-- Verify the last sequence# received and the last sequence# applied to standby database.

SELECT al.thrd "Thread", almax "Last Seq Received", lhmax "Last Seq Applied" FROM (select thread# thrd, MAX(sequence#) almax FROM v$archived_log WHERE resetlogs_change#=(SELECT resetlogs_change# FROM v$database) GROUP BY thread#) al, (SELECT thread# thrd, MAX(sequence#) lhmax FROM v$log_history WHERE resetlogs_change#=(SELECT resetlogs_change# FROM v$database) GROUP BY thread#) lh WHERE al.thrd = lh.thrd;

-- Check the transport lag and apply lag from the V$DATAGUARD_STATS view.  This is only relevant when LGWR log transport and real time apply are in use.

SELECT * FROM v$dataguard_stats WHERE name LIKE '%lag%';

-- Check how often and how far the apply lags.

SELECT name, time, unit, count, TO_DATE(last_time_updated, 'MM/DD/YYYY HH24:MI:SS') FROM v$standby_event_histogram ORDER BY unit DESC, time;

-- The V$ARCHIVE_GAP fixed view on a physical standby database only returns the next gap that is currently blocking redo apply from continuing.
-- After resolving the identified gap and starting redo apply, query the V$ARCHIVE_GAP fixed view again on the physical standby database to determine the next gap sequence, if there is one.

SELECT * FROM v$archive_gap;

-- Non-default init parameters.
-- For a RAC DB Thread# = * means the value is the same for all threads (SID=*)
-- Threads with different values are shown with their individual thread# and values.

column num noprint

SELECT num, '*' "THREAD#", name, value FROM v$PARAMETER WHERE NUM IN (SELECT num FROM v$parameter WHERE (isdefault = 'FALSE' OR ismodified <> 'FALSE') AND name NOT LIKE 'nls%'
MINUS
SELECT num FROM gv$parameter gvp, gv$instance gvi WHERE num IN (SELECT DISTINCT gvpa.num FROM gv$parameter gvpa, gv$parameter gvpb WHERE gvpa.num = gvpb.num AND  gvpa.value <> gvpb.value AND (gvpa.isdefault = 'FALSE' OR gvpa.ismodified <> 'FALSE') AND gvpa.name NOT LIKE 'nls%') AND gvi.inst_id = gvp.inst_id  AND (gvp.isdefault = 'FALSE' OR gvp.ismodified <> 'FALSE') AND gvp.name NOT LIKE 'nls%')
UNION
SELECT num, TO_CHAR(thread#) "THREAD#", name, value FROM gv$parameter gvp, gv$instance gvi WHERE num IN (SELECT DISTINCT gvpa.num FROM gv$parameter gvpa, gv$parameter gvpb WHERE gvpa.num = gvpb.num AND gvpa.value <> gvpb.value AND (gvpa.isdefault = 'FALSE' OR gvpa.ismodified <> 'FALSE') AND gvp.name NOT LIKE 'nls%') AND gvi.inst_id = gvp.inst_id  AND (gvp.isdefault = 'FALSE' OR gvp.ismodified <> 'FALSE') AND gvp.name NOT LIKE 'nls%' ORDER BY 1, 2;

spool off
set markup html off entmap on
set echo on
```
</details>

### Standby Core Collection Script.sql.bak

Source: [`Standby Core Collection Script.sql.bak`](DB_Scripts/Standby%20Core%20Collection%20Script.sql.bak)

Standby Core Collection Script.sql: It reads Data Guard or redo destination information to show synchronization and recovery status.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
-- NAME: new_dg_psby_diag.sql
--
-- Copyright 2002, Oracle Corporation
--       
-- LAST UPDATED: 02-Sep-2015
--
-- Usage: @new_dg_psby_diag
-- 
-- Not my script
-- Oracle provided script to collect information on standby
-- (Run from sqlplus on PHYSICAL STANDBY, ACTIVE STANDBY as SYS)
--  Doc ID 1577406.1
-- PURPOSE:
--  
--  This script is to be used to assist in the collection of information to help
--  troubleshoot Data Guard issues involving a Physical or Active Standby.
--  
-- DISCLAIMER:
--  
--  This script is provided for educational purposes only. It is NOT   
--  supported by Oracle World Wide Technical Support.  
--  The script has been tested and appears to work as intended.  
--  You should always run new scripts on a test instance initially.  
--
--
-- Script output is as follows:
 
set echo off
set feedback off
column timecol new_value timestamp
column spool_extension new_value suffix
SELECT TO_CHAR(sysdate,'yyyymmdd_hh24mi') timecol, '.html' spool_extension FROM dual;
column output new_value dbname
SELECT value || '_' output FROM v$parameter WHERE name = 'db_unique_name';
spool new_dg_psby_diag_&&dbname&&timestamp&&suffix
set linesize 2000
set pagesize 50000
set numformat 999999999999999
set trim on
set trims on
set markup html on
set markup html entmap off
set feedback on

ALTER SESSION SET nls_date_format = 'DD-MON-YYYY HH24:MI:SS';
SELECT TO_CHAR(sysdate) time FROM dual;

set echo on


-- The following select will give us the generic information about how this standby is setup.
-- The DATABASE_ROLE should be STANDBY as that is what this script is intended to be run on.
-- PLATFORM_ID should match the PLATFORM_ID of the primary or conform to the supported options in
-- Note: 413484.1 Data Guard Support for Heterogeneous Primary and Physical Standbys in Same Data Guard Configuration.
-- FLASHBACK can be YES (recommended) or NO.
-- If PROTECTION_LEVEL is different from PROTECTION_MODE then for some reason the mode listed in PROTECTION_MODE experienced a need to downgrade.
-- Once the error condition has been corrected the PROTECTION_LEVEL should match the PROTECTION_MODE after the next log switch.

SELECT database_role role, name,dbid, db_unique_name, platform_id, open_mode, log_mode, flashback_on, protection_mode, protection_level FROM v$database;

-- FORCE_LOGGING is not mandatory but is recommended.
-- REMOTE_ARCHIVE should be ENABLE.
-- SUPPLEMENTAL_LOG_DATA_PK and SUPPLEMENTAL_LOG_DATA_UI must be enabled if this standby is associated with a primary that has a logical standby.
-- During normal operations it is acceptable for SWITCHOVER_STATUS to be NOT ALLOWED.
-- DATAGUARD_BROKER can be ENABLED (recommended) or DISABLED.
 
column force_logging format a13 tru
column supplemental_log_data_pk format a24 tru
column supplemental_log_data_ui format a24 tru

SELECT force_logging, remote_archive, supplemental_log_data_pk, supplemental_log_data_ui, switchover_status, dataguard_broker  FROM v$database;  

-- Check how many threads are enabled and started for this database. If the number of instances below does not match then not all instances are up.

SELECT thread#, instance, status FROM v$thread;

-- The number of instances returned below is the number currently running.  If it does not match the number returned in Threads above then not all instances are up.
-- VERSION should match the version from the primary database.
-- ARCHIVER can be (STOPPED | STARTED | FAILED). FAILED means that the archiver failed to archive a log last time, but will try again within 5 minutes.
-- LOG_SWITCH_WAIT the ARCHIVE LOG/CLEAR LOG/CHECKPOINT event log switching is waiting for.
-- Note that if ALTER SYSTEM SWITCH LOGFILE is hung, but there is room in the current online redo log, then the value is NULL.

column host_name format a32 wrap

SELECT thread#, instance_name, host_name, version, archiver, log_switch_wait FROM gv$instance ORDER BY thread#;
 
-- Check the number and size of online redo logs on each thread.

SELECT thread#, group#, sequence#, bytes, archived ,status FROM v$log ORDER BY thread#, group#;

-- The following query is run to see if standby redo logs have been created.
-- The standby redo logs should be the same size as the online redo logs.
-- There should be (( # of online logs per thread + 1) * # of threads) standby redo logs.
-- A value of 0 for the thread# means the log has never been allocated.

SELECT thread#, group#, sequence#, bytes, archived, status FROM v$standby_log order by thread#, group#;

-- This query produces a list of defined archive destinations.
-- It shows if they are enabled, what process is servicing that destination, if the destination is local or remote, and if remote what the current mount ID is.
-- For a physical standby we should have at least one remote destination that points the primary set.
 
column destination format a35 wrap
column process format a7
column ID format 99
column mid format 99
 
SELECT thread#, dest_id, destination, gvad.status, target, schedule, process, mountid mid FROM gv$archive_dest gvad, gv$instance gvi WHERE gvad.inst_id = gvi.inst_id AND destination is NOT NULL ORDER BY thread#, dest_id;
 
-- If the protection mode of the standby is set to anything higher than max performance then we need to make sure the remote destination that points to the primary is set with the correct options else we will have issues during switchover.
 
set numwidth 8
column archiver format a8
column ID format 99
column error format a55 wrap

SELECT thread#, dest_id, gvad.archiver, transmit_mode, affirm, async_blocks, net_timeout, delay_mins, reopen_secs reopen, register, binding FROM gv$archive_dest gvad, gv$instance gvi WHERE gvad.inst_id = gvi.inst_id AND destination is NOT NULL ORDER BY thread#, dest_id;
 
-- The following select will show any errors that occured the last time an attempt to archive to the destination was attempted.
-- If ERROR is blank and status is VALID then the archive completed correctly.

SELECT thread#, dest_id, gvad.status, error FROM gv$archive_dest gvad, gv$instance gvi WHERE gvad.inst_id = gvi.inst_id AND destination is NOT NULL ORDER BY thread#, dest_id;
 
-- The query below will determine if any error conditions have been reached by querying the v$dataguard_status view (view only available in 9.2.0 and above).
 
column message format a80

SELECT timestamp, gvi.thread#, message FROM gv$dataguard_status gvds, gv$instance gvi WHERE gvds.inst_id = gvi.inst_id AND severity in ('Error','Fatal') ORDER BY timestamp, thread#;
 
-- Query gv$managed_standby to see the status of processes involved in the shipping redo on this system.
-- Does not include processes needed to apply redo.
 
SELECT thread#, process, pid, status, client_process, client_pid, sequence#, block#, active_agents, known_agents FROM gv$managed_standby ORDER BY thread#, process;

-- Verify the last sequence# received and the last sequence# applied to standby database.

SELECT al.thrd "Thread", almax "Last Seq Received", lhmax "Last Seq Applied" FROM (select thread# thrd, MAX(sequence#) almax FROM v$archived_log WHERE resetlogs_change#=(SELECT resetlogs_change# FROM v$database) GROUP BY thread#) al, (SELECT thread# thrd, MAX(sequence#) lhmax FROM v$log_history WHERE resetlogs_change#=(SELECT resetlogs_change# FROM v$database) GROUP BY thread#) lh WHERE al.thrd = lh.thrd;

-- Check the transport lag and apply lag from the V$DATAGUARD_STATS view.  This is only relevant when LGWR log transport and real time apply are in use.

SELECT * FROM v$dataguard_stats WHERE name LIKE '%lag%';

-- Check how often and how far the apply lags.

SELECT name, time, unit, count, TO_DATE(last_time_updated, 'MM/DD/YYYY HH24:MI:SS') FROM v$standby_event_histogram ORDER BY unit DESC, time;

-- The V$ARCHIVE_GAP fixed view on a physical standby database only returns the next gap that is currently blocking redo apply from continuing.
-- After resolving the identified gap and starting redo apply, query the V$ARCHIVE_GAP fixed view again on the physical standby database to determine the next gap sequence, if there is one.

SELECT * FROM v$archive_gap;

-- Non-default init parameters.
-- For a RAC DB Thread# = * means the value is the same for all threads (SID=*)
-- Threads with different values are shown with their individual thread# and values.

column num noprint

SELECT num, '*' "THREAD#", name, value FROM v$PARAMETER WHERE NUM IN (SELECT num FROM v$parameter WHERE (isdefault = 'FALSE' OR ismodified <> 'FALSE') AND name NOT LIKE 'nls%'
MINUS
SELECT num FROM gv$parameter gvp, gv$instance gvi WHERE num IN (SELECT DISTINCT gvpa.num FROM gv$parameter gvpa, gv$parameter gvpb WHERE gvpa.num = gvpb.num AND  gvpa.value <> gvpb.value AND (gvpa.isdefault = 'FALSE' OR gvpa.ismodified <> 'FALSE') AND gvpa.name NOT LIKE 'nls%') AND gvi.inst_id = gvp.inst_id  AND (gvp.isdefault = 'FALSE' OR gvp.ismodified <> 'FALSE') AND gvp.name NOT LIKE 'nls%')
UNION
SELECT num, TO_CHAR(thread#) "THREAD#", name, value FROM gv$parameter gvp, gv$instance gvi WHERE num IN (SELECT DISTINCT gvpa.num FROM gv$parameter gvpa, gv$parameter gvpb WHERE gvpa.num = gvpb.num AND gvpa.value <> gvpb.value AND (gvpa.isdefault = 'FALSE' OR gvpa.ismodified <> 'FALSE') AND gvp.name NOT LIKE 'nls%') AND gvi.inst_id = gvp.inst_id  AND (gvp.isdefault = 'FALSE' OR gvp.ismodified <> 'FALSE') AND gvp.name NOT LIKE 'nls%' ORDER BY 1, 2;

spool off
set markup html off entmap on
set echo on
```
</details>

### StandBy_Important.sql

Source: [`StandBy_Important.sql`](DB_Scripts/StandBy_Important.sql)

StandBy Important: It reads Data Guard or redo destination information to show synchronization and recovery status.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
-- Find which logs were applied in the last day
 SELECT SEQUENCE#, to_char(FIRST_TIME,'hh24:mi:ss dd/mm/yyyy'), to_char(NEXT_TIME,'hh24:mi:ss dd/mm/yyyy'),APPLIED FROM V$ARCHIVED_LOG where next_time>sysdate-1 ORDER BY SEQUENCE# ;


-- Find last applied log
  select to_char(max(FIRST_TIME),'hh24:mi:ss dd/mm/yyyy') FROM V$ARCHIVED_LOG where applied='YES';
 
-- What are the managed standby processes doing?
  SELECT PROCESS, STATUS, THREAD#, SEQUENCE#, BLOCK#, BLOCKS FROM V$MANAGED_STANDBY;
 
-- Are we on production or standby?
 SELECT DATABASE_ROLE, DB_UNIQUE_NAME INSTANCE, OPEN_MODE, PROTECTION_MODE, PROTECTION_LEVEL, SWITCHOVER_STATUS FROM V$DATABASE;
 
-- Check for errors
 SELECT MESSAGE FROM V$DATAGUARD_STATUS;
 
-- Check that the DB was openned correctly 
 SELECT RECOVERY_MODE FROM V$ARCHIVE_DEST_STATUS;

-- important lag statistics
 select * from v$dataguard_stats;


 -- configure log shipping on primary
alter system set log_archive_dest_3='SERVICE=DEVPCOMB LGWR ASYNC VALID_FOR=(ONLINE_LOGFILES, PRIMARY_ROLE) DB_UNIQUE_NAME=DEVPCOMB';
alter system set log_archive_dest_state_3='enable';


-- stopping and starting managed recovery on standby
alter database recover managed standby database cancel;
alter database recover managed standby database disconnect;
ALTER DATABASE RECOVER MANAGED STANDBY DATABASE USING CURRENT LOGFILE disconnect;


-- Manually register an archive log on standby
alter database register physical logfile '<fullpath/filename>';

-- Check if standby logs are configured right
set lines 100 pages 999
col member format a70
select	st.group#
,	st.sequence#
,	ceil(st.bytes / 1048576) mb
,	lf.member
from	v$standby_log	st
,	v$logfile	lf
where	st.group# = lf.group#
/



-- Gap Check

set linesize 400 pagesize 400
select inst_id,process, status, thread#, sequence#, block#, blocks from gv$managed_standby where process='MRP0';
select a.thread#, (select max (sequence#) from v$archived_log where archived='YES' and thread#=a.thread#) archived,max(a.sequence#) applied, (select max(sequence#) from v$archived_log where archived='YES' and thread#=a.thread#)-max(a.sequence#)gap
from v$archived_log a where a.applied='YES' group by a.thread# order by thread#;



-- Failover Stats

set linesize 140
col fo_time	format a20
col fo_pdt	format a20
col fo_reason	format a80
col min_ago	format 9999
select 	 LAST_FAILOVER_TIME fo_time
	,to_char(new_time(to_date(LAST_FAILOVER_TIME,'MM/DD/YYYY HH24:MI:SS'),'GMT','PDT'), 'MM/DD/YYY HH24:MI:SS') fo_pdt
	,(sysdate - to_date(LAST_FAILOVER_TIME,'MM/DD/YYYY HH24:MI:SS'))*24*60	min_ago
	,LAST_FAILOVER_REASON fo_reason
from V$FS_FAILOVER_STATS;
```
</details>

### StandBy_Important.sql.bak

Source: [`StandBy_Important.sql.bak`](DB_Scripts/StandBy_Important.sql.bak)

StandBy Important.sql: It reads Data Guard or redo destination information to show synchronization and recovery status.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
-- Find which logs were applied in the last day
 SELECT SEQUENCE#, to_char(FIRST_TIME,'hh24:mi:ss dd/mm/yyyy'), to_char(NEXT_TIME,'hh24:mi:ss dd/mm/yyyy'),APPLIED FROM V$ARCHIVED_LOG where next_time>sysdate-1 ORDER BY SEQUENCE# ;


-- Find last applied log
  select to_char(max(FIRST_TIME),'hh24:mi:ss dd/mm/yyyy') FROM V$ARCHIVED_LOG where applied='YES';
 
-- What are the managed standby processes doing?
  SELECT PROCESS, STATUS, THREAD#, SEQUENCE#, BLOCK#, BLOCKS FROM V$MANAGED_STANDBY;
 
-- Are we on production or standby?
 SELECT DATABASE_ROLE, DB_UNIQUE_NAME INSTANCE, OPEN_MODE, PROTECTION_MODE, PROTECTION_LEVEL, SWITCHOVER_STATUS FROM V$DATABASE;
 
-- Check for errors
 SELECT MESSAGE FROM V$DATAGUARD_STATUS;
 
-- Check that the DB was openned correctly 
 SELECT RECOVERY_MODE FROM V$ARCHIVE_DEST_STATUS;

-- important lag statistics
 select * from v$dataguard_stats;


 -- configure log shipping on primary
alter system set log_archive_dest_3='SERVICE=DEVPCOMB LGWR ASYNC VALID_FOR=(ONLINE_LOGFILES, PRIMARY_ROLE) DB_UNIQUE_NAME=DEVPCOMB';
alter system set log_archive_dest_state_3='enable';


-- stopping and starting managed recovery on standby
alter database recover managed standby database cancel;
alter database recover managed standby database disconnect;
ALTER DATABASE RECOVER MANAGED STANDBY DATABASE USING CURRENT LOGFILE disconnect;


-- Manually register an archive log on standby
alter database register physical logfile '<fullpath/filename>';

-- Check if standby logs are configured right
set lines 100 pages 999
col member format a70
select	st.group#
,	st.sequence#
,	ceil(st.bytes / 1048576) mb
,	lf.member
from	v$standby_log	st
,	v$logfile	lf
where	st.group# = lf.group#
/



-- Gap Check

set linesize 400 pagesize 400
select inst_id,process, status, thread#, sequence#, block#, blocks from gv$managed_standby where process='MRP0';
select a.thread#, (select max (sequence#) from v$archived_log where archived='YES' and thread#=a.thread#) archived,max(a.sequence#) applied, (select max(sequence#) from v$archived_log where archived='YES' and thread#=a.thread#)-max(a.sequence#)gap
from v$archived_log a where a.applied='YES' group by a.thread# order by thread#;
```
</details>

### standby_monitor_lag_rac.sql

Source: [`standby_monitor_lag_rac.sql`](DB_Scripts/standby_monitor_lag_rac.sql)

Standby monitor lag rac: It runs Oracle queries and presents the requested database information in a result table.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
-- Applicable for 2 NODE RAC ALSO

column applied_time for a30
set linesize 140
select to_char(sysdate,'mm-dd-yyyy hh24:mi:ss') "Current Time" from dual;
SELECT DB_NAME, APPLIED_TIME, LOG_ARCHIVED-LOG_APPLIED LOG_GAP ,
(case when ((APPLIED_TIME is not null and (LOG_ARCHIVED-LOG_APPLIED) is null) or
(APPLIED_TIME is null and (LOG_ARCHIVED-LOG_APPLIED) is not null) or
((LOG_ARCHIVED-LOG_APPLIED) > 5))
then 'Error! Log Gap is '
else 'OK!'
end) Status
FROM
(
SELECT INSTANCE_NAME DB_NAME
FROM GV$INSTANCE
where INST_ID = 1
),
(
SELECT MAX(SEQUENCE#) LOG_ARCHIVED
FROM V$ARCHIVED_LOG WHERE DEST_ID=1 AND ARCHIVED='YES' and THREAD#=1
),
(
SELECT MAX(SEQUENCE#) LOG_APPLIED
FROM V$ARCHIVED_LOG WHERE DEST_ID=2 AND APPLIED='YES' and THREAD#=1
),
(
SELECT TO_CHAR(MAX(COMPLETION_TIME),'DD-MON/HH24:MI') APPLIED_TIME
FROM V$ARCHIVED_LOG WHERE DEST_ID=2 AND APPLIED='YES' and THREAD#=1
)
UNION
SELECT DB_NAME, APPLIED_TIME, LOG_ARCHIVED-LOG_APPLIED LOG_GAP,
(case when ((APPLIED_TIME is not null and (LOG_ARCHIVED-LOG_APPLIED) is null) or
(APPLIED_TIME is null and (LOG_ARCHIVED-LOG_APPLIED) is not null) or
((LOG_ARCHIVED-LOG_APPLIED) > 5))
then 'Error! Log Gap is '
else 'OK!'
end) Status
from (
SELECT INSTANCE_NAME DB_NAME
FROM GV$INSTANCE
where INST_ID = 2
),
(
SELECT MAX(SEQUENCE#) LOG_ARCHIVED
FROM V$ARCHIVED_LOG WHERE DEST_ID=1 AND ARCHIVED='YES' and THREAD#=2
),
(
SELECT MAX(SEQUENCE#) LOG_APPLIED
FROM V$ARCHIVED_LOG WHERE DEST_ID=2 AND APPLIED='YES' and THREAD#=2
),
(
SELECT TO_CHAR(MAX(COMPLETION_TIME),'DD-MON/HH24:MI') APPLIED_TIME
FROM V$ARCHIVED_LOG WHERE DEST_ID=2 AND APPLIED='YES' and THREAD#=2
)
/
```
</details>

## RAC and ASM

```mermaid
flowchart LR
    A[RAC nodes] --> B[Collect cluster-wide metrics]
    B --> C[ASM disks and instances]
    C --> D[Compare node health]
    D --> E[Fix uneven load or disk issues]
```

| Script | Simple purpose |
|---|---|
| [`ASM Usage.sql`](#asm-usagesql) | Shows how much space is used in Oracle Automatic Storage Management (ASM) disk groups. |
| [`asmspace.sql`](#asmspacesql) | Asmspace: It reads ASM metadata to show disk group or disk health and capacity. |
| [`GG STOP START SCRIPT EVERY 6 HRS FOR CRON.txt`](#gg-stop-start-script-every-6-hrs-for-crontxt) | GG STOP START SCRIPT EVERY 6 HRS FOR CRON: It contains Oracle administration commands or queries for this database task. |
| [`RAC COMMANDS.txt`](#rac-commandstxt) | RAC COMMANDS: It contains Oracle administration commands or queries for this database task. |
| [`RAC_Important.sql`](#racimportantsql) | RAC Important: It runs Oracle queries and presents the requested database information in a result table. |
| [`Status_of_RAC_DB.sql`](#statusofracdbsql) | Status of RAC DB: It contains Oracle administration commands or queries for this database task. |

### ASM Usage.sql

Source: [`ASM Usage.sql`](DB_Scripts/ASM%20Usage.sql)

Shows how much space is used in Oracle Automatic Storage Management (ASM) disk groups.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
-- Not written by me but is a good script 
SET LINESIZE  145
SET PAGESIZE  9999
SET VERIFY    off
COLUMN group_name             FORMAT a20           HEAD 'Disk Group|Name'
COLUMN sector_size            FORMAT 99,999        HEAD 'Sector|Size'
COLUMN block_size             FORMAT 99,999        HEAD 'Block|Size'
COLUMN allocation_unit_size   FORMAT 999,999,999   HEAD 'Allocation|Unit Size'
COLUMN state                  FORMAT a11           HEAD 'State'
COLUMN type                   FORMAT a6            HEAD 'Type'
COLUMN total_mb               FORMAT 999,999,999   HEAD 'Total Size (MB)'
COLUMN used_mb                FORMAT 999,999,999   HEAD 'Used Size (MB)'
COLUMN pct_used               FORMAT 999.99        HEAD 'Pct. Used'

break on report on disk_group_name skip 1
compute sum label "Grand Total: " of total_mb used_mb on report

SELECT
    name                                     group_name
  , sector_size                              sector_size
  , block_size                               block_size
  , allocation_unit_size                     allocation_unit_size
  , state                                    state
  , type                                     type
  , total_mb                                 total_mb
  , (total_mb - free_mb)                     used_mb
  , ROUND((1- (free_mb / total_mb))*100, 2)  pct_used
FROM
    v$asm_diskgroup
ORDER BY
    name
/
```
</details>

### asmspace.sql

Source: [`asmspace.sql`](DB_Scripts/asmspace.sql)

Asmspace: It reads ASM metadata to show disk group or disk health and capacity.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
set lines 200
select GROUP_NUMBER,NAME,STATE,TYPE,TOTAL_MB/1024 "TOTAL GB",FREE_MB/1024 "FREE GB",VOTING_FILES from v$asm_diskgroup;
```
</details>

### GG STOP START SCRIPT EVERY 6 HRS FOR CRON.txt

Source: [`GG STOP START SCRIPT EVERY 6 HRS FOR CRON.txt`](DB_Scripts/GG%20STOP%20START%20SCRIPT%20EVERY%206%20HRS%20FOR%20CRON.txt)

GG STOP START SCRIPT EVERY 6 HRS FOR CRON: It contains Oracle administration commands or queries for this database task.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
0 */6 * * * /opt/app/product/scripts/gg_stop_start_wfm.sh

[oracle@osekilx410p ~]$ cat /opt/app/product/scripts/gg_stop_start_tm.sh
#!/bin/sh
export ORACLE_HOME=/opt/app/product/oracle/product/11.2.0/client_1
export LD_LIBRARY_PATH=$ORACLE_HOME/lib:$LD_LIBRARY_PATH
export GGHOME=/onetm_ods_gg/ogg_bigdata
export PATH=$PATH:.
MSGFILE="/tmp/mail.txt"
EMAILFILE="/tmp/email.txt"
EMAIL_ID=anish.kumar.roy@ericsson.com
export EMAIL_ID
SERVERNAME=`hostname`
cd $GGHOME
ggsci<<WEOF
kill replicat *
shell sleep 5
info all
start replicat *
shell sleep 5
info all
exit
WEOF
```
</details>

### RAC COMMANDS.txt

Source: [`RAC COMMANDS.txt`](DB_Scripts/RAC%20COMMANDS.txt)

RAC COMMANDS: It contains Oracle administration commands or queries for this database task.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
                                 
								   ***************************** RAC COMMANDS *****************************
								   
   https://support.oracle.com/epmos/faces/DocumentDisplay?_afrLoop=212178633169504&id=1481647.1&_afrWindowMode=0&_adf.ctrl-state=1jid57e59_153

*******************************************************************************************************************************************************************

                                           ************************** SRVCTL COMMANDS **************************

---------------------------
CHECK DATABASE DETAILS :-
---------------------------

$ srvctl status database -d orcl                                               <------------ CHECK DB STATUS

$ srvctl config database -d orcl                                               <------------ CHECK DB CONFIGURATION

$ srvctl config database                                                       <------------ TO KNOW WHICH DATABASE IS RUNNING

-------------------------------------------------------------------------------------------------------------------------------------------------------------------

-------------------------
STARTING DATABASE :-
-------------------------

$ srvctl start database -d orcl                                                  <------------ START DB NORMALLY

$ srvctl start database -d DB_NAME -o nomount                                    <------------  NOMOUNT MODE

$ srvctl start database -d orcl -o mount                                         <------------  MOUNT MODE

$ srvctl start database -d DB_NAME -o restrict                                   <------------  RESTRICTED MODE


-------------------------------------------------------------------------------------------------------------------------------------------------------------------

-------------------------
SHUTDOWN DATABASE :-
-------------------------

$ srvctl stop database -d orcl  /  $ srvctl stop database -d orcl -o normal     <------------ DB SHUTDOWN NORMAL

$ srvctl stop database -d orcl -o immediate                                     <------------ DB SHUTDOWN IMMEDIATE

$ srvctl stop database -d orcl -o transactional                                 <------------ DB SHUTDOWN TRANSACTIONAL 

$ srvctl stop database -d orcl -o abort                                         <------------ DB SHUTDOWN ABORT

-------------------------------------------------------------------------------------------------------------------------------------------------------------------

------------------------------
CREATING A SERVICE IN RAC :-
------------------------------

-d -- database
-s -- service
-r -- preferred instance(preferred_list)
-a -- available instance(available_list)
-P -- taf(transparent application failover)
-l -- role
-y --
-e --
-m -- failover method(instance)
-z -- retries after failover
-w -- wait after 1 retry 

-------------------------------------------------------------------------------------------------------------------------------------------------------------------
-------------------
ADDING SERVICES :-
-------------------

CASE 1 :-
$ srvctl add service -d orcl -s ser1 -r orcl1 -a orcl2 -P basic -l Primary -y automatic -e none -m none -z 10 -w 5

[ IN THIS CASE , -P -> taf(transparent application failover) WILL BE BASIC AND , -m -> failover method(instance) WILL BE NONE , 
 SO THAT THE LOAD WILL ONLY BE SWITCHED TO ORCL2 IN CASE OF APPLICATION FAILOVER ]
 
-------------------------------------------------------------------------------------------------------------------------------------------------------------------
 
CASE 2:- 
$ srvctl add service -d orcl -s ser2 -r orcl1 -a orcl2 -P basic -l Primary -y automatic -e none -m basic -z 10 -w 5

[IN THIS CASE, BOTH -P AND -M ARE SET TO BASIC , SO THAT LOAD WILL BE SHARED TO ORCL2 IN BOTH APPLICATION FAILOVER AND INSTANCE FAILOVER ]

-------------------------------------------------------------------------------------------------------------------------------------------------------------------

CASE 3:-
$ srvctl add service -d orcl -s ser3 -r orcl1,orcl2 -P basic -l Primary -y automatic -e none -m basic -z 10 -w 5

[IN THIS CASE,WE HAVE NOT GIVEN ANY AVAILABLE INSTANCE AND BOTH INSTANCES AS PREFERRED INSTANCE. SO,BOTH INSTANCES ORCL1 & ORCL2 ARE IN LOAD SHARING MODE ]
                                                                                                                                        ------------------
-------------------------------------------------------------------------------------------------------------------------------------------------------------------

CASE 4:-
$ srvctl add service -d orcl -s ser4 -r orcl1 -P basic -l Primary -y automatic -e none -m none -z 10 -w 5

[IN THIS CASE, WE HAVE NOT GIVEN ANY AVAILABLE INSTANCE SO THAT LOAD WILL ONLY COME TO ORCL1 WHICH IS GIVEN HERE AS PREFERRED INSTANCE]	.	

-------------------------------------------------------------------------------------------------------------------------------------------------------------------
----------------------------
STARTING SERVICE IN RAC :-
----------------------------

$ srvctl start service -s ser1 -d orcl

-------------------------------------------------------------------------------------------------------------------------------------------------------------------

------------------------------
CHECK SERVICE STATUS IN RAC :-
------------------------------

$ srvctl status service -s ser1 -d orcl

-------------------------------------------------------------------------------------------------------------------------------------------------------------------

-----------------------------------
CHECK CONFIGURATION OF SERVICE :-
-----------------------------------

$ srvctl config service -s ser1 -d orcl

-------------------------------------------------------------------------------------------------------------------------------------------------------------------

-------------------------------
RELOCATING A SERVICE IN RAC :-
-------------------------------

1) FIRST RELOACTE THE SERVICE :-
   $ srvctl relocate service -d orcl -s ser2 -oldinst orcl1 -newinst orcl2       

2) THEN, UPDATE THE CONFIGURATION OF SERVICE :-
   $ srvctl modify service -db orcl -service ser2 -modifyconfig -preferred "orcl2" -available "orcl1"      <------- Modify the preferred and available instance.
   
   # MAKE SURE THAT BOTH STEPS SHOULD BE DONE ,SO THAT AT THE TIME OF RESTARTING THE DB, THE SERVICE WILL NOT AUTOMATICALLY GETS RELOCATED TO OTHER NODE.
   
-------------------------------------------------------------------------------------------------------------------------------------------------------------------

-----------------------------
REMOVING A SERVICE IN RAC :-
-----------------------------

$ srvctl remove service -d orcl -s ser2

-------------------------------------------------------------------------------------------------------------------------------------------------------------------
                            
							************************* ASMCMD COMMANDS *************************
							

lsdg                                                                                       <--------- TO LIST ALL FILES

rm group_6.275.1062181375                                                                  <--------- TO REMOVE A FILE

cp +DATA/ORCL/ONLINELOG/group_6.275.1062181375 +FRA/ORCL/ONLINELOG/group_6                 <--------- TO COPY FILE TO ANOTHER LOCATION

-------------------------------------------------------------------------------------------------------------------------------------------------------------------

                             ************************* GRID COMMANDS *************************
							 

 crsctl stop crs                  <----------  STOP CRS NORMALLY
 
 crsctl stop crs -f               <----------  STOP CRS FORCEFULLY

 crsctl start crs -wait            <---------- START CRS

-------------------------------------------------------------------------------------------------------------------------------------------------------------------

SQL> alter database add logfile thread 1 group 6 ('+DATA','+FRA') size  50M;                <---------- ADD LOG FILE

SQL> alter system archive log all;                                                          <---------- TO MANUALLY ARCHIVE


*******************************************************************************************************************************************************************
```
</details>

### RAC_Important.sql

Source: [`RAC_Important.sql`](DB_Scripts/RAC_Important.sql)

RAC Important: It runs Oracle queries and presents the requested database information in a result table.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
-- enable and disable autorestart of CRS

 Run as root user

$GRID_HOME/bin/crsctl enable crs
CRS-4622: Oracle High Availability Services autostart is enabled.

$GRID_HOME/bin/crsctl disable crs
CRS-4621: Oracle High Availability Services autostart is disabled.




-- find cluster name
$GRID_HOME/bin/cemutlo -n

or

$GRID_HOME/bin/olsnodes -c




-- stop and start CRS
-- stop crs ( run from root)

$GRID_HOME/bin/crsctl stop crs

-- start crs( run from root)

$GRID_HOME/bin/crsctl start crs



--location of OCR and Voting Disk

Find voting disk location

$GRID_HOME/bin/crsctl query css votedisk

Find OCR location.

$GRID_HOME/bin/ocrcheck




-- check cluster coponent status
$GRID_HOME/bin/crsctl stat res -t

$GRID_HOME/bin/crsctl check crs

$GRID_HOME/bin/crsctl check cssd

$GRID_HOME/bin/crsctl check crsd

$GRID_HOME/bin/crsctl check evmd



-- Get cluster interconnect status
$GRID_HOME/bin/oifcfg getif

app-ipmp0 172.21.39.128 global public
loypredbib0 172.16.3.192 global cluster_interconnect
loypredbib1 172.16.4.0 global cluster_interconnect

 

select NAME,IP_ADDRESS from v$cluster_interconnects;

NAME IP_ADDRESS
--------------- ----------------
loypredbib0 172.16.3.193
loypredbib1 172.16.4.1




-- ocr manual backups
List down the backups of OCR

$GRID_HOME/bin/ocrconfig -showbackup


Take manual OCR backup

$GRID_HOME/bin/ocrconfig -manualbackup




-- Move voting disk to new diskgroup
$GRID_HOME/bin/crsctl replace votedisk +NEW_DG

Check the status using below command

$GRID_HOME/bin/crsctl query css votedisk







--- OLS commands

-- List of nodes in the cluster
olsnodes

-- Nodes with node number
olsnodes -n

-- Node with vip
olsnodes -i
olsnodes -s -t

-- Leaf or Hub
olsnodes -a

-- Getting private ip details of the local node
olsnodes -l -p

-- Get cluster name
olsnodes -c







-- get clster full info
$ crsctl get cluster configuration
Name          : dbaclass-cluster
Configuration : Cluster
Class         : Standalone Cluster
Type          : flex
The cluster is not extended.
--------------------------------------------------------------------------------
MEMBER CLUSTER INFORMATION

Name             Version             GUID            Deployed           Deconfigured
================================================================================
================================================================================

 

$ crsctl get node role status -all
Node 'hostnode1' active role is 'hub'
Node 'hostnode2' active role is 'hub'







-- get OLR info
-- OLR(ORACLE LOCAL REGISTRY)

Get current OLR location:(run from root only)

$GRID_HOME/bin/ocrcheck -local

List the OLR backups:

$GRID_HOME/bin/ocrconfig -local -showbackup

Take manual OLR backup:

$GRID_HOME/bin/ocrconfig -local -manualbackup
```
</details>

### Status_of_RAC_DB.sql

Source: [`Status_of_RAC_DB.sql`](DB_Scripts/Status_of_RAC_DB.sql)

Status of RAC DB: It contains Oracle administration commands or queries for this database task.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
COLUMN instance_name          FORMAT a13         HEAD 'Instance|Name / Number'
COLUMN thread#                FORMAT 99999999    HEAD 'Thread #'
COLUMN host_name              FORMAT a28         HEAD 'Host|Name'
COLUMN status                 FORMAT a6          HEAD 'Status'
COLUMN startup_time           FORMAT a20         HEAD 'Startup|Time'
COLUMN database_status        FORMAT a8          HEAD 'Database|Status'
COLUMN archiver               FORMAT a8          HEAD 'Archiver'
COLUMN logins                 FORMAT a10         HEAD 'Logins?'
COLUMN shutdown_pending       FORMAT a8          HEAD 'Shutdown|Pending?'
COLUMN active_state           FORMAT a6          HEAD 'Active|State'
COLUMN version                                   HEAD 'Version'

SELECT
    instance_name || ' (' || instance_number || ')' instance_name
  , thread#
  , host_name
  , status
  , TO_CHAR(startup_time, 'DD-MON-YYYY HH:MI:SS') startup_time
  , database_status
  , archiver
  , logins
  , shutdown_pending
  , active_state
  , version
FROM
    gv$instance
ORDER BY
    instance_number;
```
</details>

## Sessions, Locks, and Blocking

```mermaid
flowchart LR
    A[Sessions run SQL] --> B[Script finds waits and locks]
    B --> C[Identify blocker and waiting session]
    C --> D{Blocking session is legitimate?}
    D -->|Yes| E[Wait or optimize]
    D -->|No| F[Terminate or fix transaction]
```

| Script | Simple purpose |
|---|---|
| [`Active session from lastest ASH.sql`](#active-session-from-lastest-ashsql) | Shows recent database activity by reading ASH-style session history. |
| [`active.sql`](#activesql) | Active: It reads Oracle session information to show who is connected and what a session is doing. |
| [`Active_Sessions_Details.sql`](#activesessionsdetailssql) | Lists active sessions with SQL and wait information so you can see what work is running. |
| [`as.sql`](#assql) | As: It reads Oracle session information to show who is connected and what a session is doing. |
| [`CPU Usage.sql`](#cpu-usagesql) | Shows CPU use by database or session activity. |
| [`DATABASE cpu uses for specific session.txt`](#database-cpu-uses-for-specific-sessiontxt) | DATABASE cpu uses for specific session: It reads Oracle session information to show who is connected and what a session is doing. |
| [`directpathreadtemp.sql`](#directpathreadtempsql) | Directpathreadtemp: It reads Oracle session information to show who is connected and what a session is doing. |
| [`Find active sessions in oracle database.txt`](#find-active-sessions-in-oracle-databasetxt) | Find active sessions in oracle database: It reads Oracle session information to show who is connected and what a session is doing. |
| [`find current running sql.txt`](#find-current-running-sqltxt) | Find current running sql: It reads Oracle session information to show who is connected and what a session is doing. |
| [`Find waitevents in database.txt`](#find-waitevents-in-databasetxt) | Find waitevents in database: It reads Oracle session information to show who is connected and what a session is doing. |
| [`Library Cache Locks.sql`](#library-cache-lockssql) | Library Cache Locks: It reads Oracle session information to show who is connected and what a session is doing. |
| [`lock1.sql`](#lock1sql) | Lock1: It reads Oracle session information to show who is connected and what a session is doing. |
| [`lock_resource1.sql`](#lockresource1sql) | Lock resource1: It reads Oracle session information to show who is connected and what a session is doing. |
| [`ospid.sql`](#ospidsql) | Ospid: It reads Oracle session information to show who is connected and what a session is doing. |
| [`rac_diag.sql`](#racdiagsql) | Rac diag: It reads Oracle session information to show who is connected and what a session is doing. |
| [`RAC_LRTs.sql`](#raclrtssql) | RAC LRTs: It reads Oracle session information to show who is connected and what a session is doing. |
| [`rman_monitoring.sql`](#rmanmonitoringsql) | Rman monitoring: It reads Oracle session information to show who is connected and what a session is doing. |
| [`rowlock.sql`](#rowlocksql) | Rowlock: It reads Oracle session information to show who is connected and what a session is doing. |
| [`Sessions_library_cache_lock.sql`](#sessionslibrarycachelocksql) | Sessions library cache lock: It reads Oracle session information to show who is connected and what a session is doing. |
| [`Sessions_Utilization.sql`](#sessionsutilizationsql) | Sessions Utilization: It reads Oracle session information to show who is connected and what a session is doing. |
| [`showlock.sql`](#showlocksql) | Showlock: It reads Oracle session information to show who is connected and what a session is doing. |
| [`sid_from_ospid.sql`](#sidfromospidsql) | Sid from ospid: It reads Oracle session information to show who is connected and what a session is doing. |
| [`Top_10_Active_Sessions.sql`](#top10activesessionssql) | Top 10 Active Sessions: It reads Oracle session information to show who is connected and what a session is doing. |

### Active session from lastest ASH.sql

Source: [`Active session from lastest ASH.sql`](DB_Scripts/Active%20session%20from%20lastest%20ASH.sql)

Shows recent database activity by reading ASH-style session history.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
--
-- Show active sessions from latest ASH sample
--
@plusenv
set linesi 290
col hostcpu	format 999.9	head 'Host|Cpu%'
col module	format a15 	head 'Module'		trunc
col sidser	format a15  	head 'Sid,Serial<Blk'
col state	format a07
col objid	format 9999999
col event	format a23	head 'Event'		trunc
col pct		format 999.9	head 'Sid|Cpu%'
col cpu		format 99.999	head 'CPU|ms'
col lreads	format 9999999	head 'Logical|Reads'
col preads	format 999999	head 'Phys|Reads'
col lread_pct	format 99	head 'LR|%'
col pread_pct	format 99	head 'PR|%'
col hparse	format 99	head 'Hard|Parse'
col sparse	format 999	head 'Soft|Parse'
col pgak	format 999,999	head 'PGAk'
col sqlstart	format a05	head 'SQL|Start'
col temp_mb	format 99999	head 'Temp|MB'
col secs_ago	format 999	head 'Sec|Ago'
col opid	format 999	head 'Op|Id'
col oper	format a20	head 'Operation'	trunc
col oname	format a28	head 'Object'		trunc
col sqlidc	format a17	head 'SqlId:Child'
col p1p2p3	format a15	head '   P1:P2:P3'
col sqlop	format a03	head 'Cmd'		trunc
col is_current	format a01	head 'C'

break on hostcpu

with	 ash as
(
select 	 session_id	
	,is_sqlid_current
	,session_serial#
	,session_type
	,event
	,session_state
	,sql_id
	,sql_child_number
	,sql_opname
	,sql_plan_line_id
	,sql_plan_operation
	,sql_plan_options
	,current_obj#	
	,module 
	,machine
	,sql_exec_start
	,temp_space_allocated
	,p1
	,p2
	,p3
from 	 v$active_session_history 
where	 sample_id	= (select max(sample_id) from v$active_session_history)
)
select * from
(
select 	 /*+ ordered */
	 ccpu.hostcpu 								hostcpu
	,lpad(ses.sid,4,' ')||','||lpad(ses.serial#,5,' ')||decode(substr(ses.blocking_session_status,1,1),'V','<',' ')||lpad(ses.blocking_session,4,' ')	sidser
	,round(sm.cpu * 100 / sm.intsize_csec, 2) 				pct
	--,sm.logical_reads							lreads
	,sm.logical_read_pct							lread_pct
	--,sm.physical_reads							preads
	,sm.physical_read_pct							pread_pct
	,sm.pga_memory/1024							pgaK
	,least(999,(sysdate-ash.sql_exec_start)*24*60*60)			secs_ago
	,nvl(ash.module,'['||substr(ash.machine,1,instr(ash.machine,'amazon')-2)||']')	module
	,ash.sql_id||decode(ash.sql_id,null,'',':')||decode(ash.sql_child_number,-1,'',ash.sql_child_number) 	sqlidc
	--,ash.is_sqlid_current							is_current
	--,ash.sqlstart
	--,ses.prev_sql_id
	,ash.sql_opname								sqlop
	,decode(ses.state,'WAITING',o.owner||decode(o.object_name,null,null,'.')||o.object_name,null)		oname
	,decode(ash.event,null,'['||ash.session_state||']',ash.event)		event
	,decode(ash.event,null,'',lpad(least(ash.p1,9999),3,' ')||':'||lpad(least(ash.p2,9999999),7,' ')||':'||lpad(least(ash.p3,999),3,' '))	p1p2p3
	,ash.sql_plan_line_id							opid
	,ash.sql_plan_operation||' '||ash.sql_plan_options 			oper
	--,sm.cpu/1000		cpu
	--,sm.hard_parses		hparse
	--,sm.soft_parses		sparse
	--,ash.temp_mb		temp_mb
from 	 ash
	,v$session	ses
	,v$sessmetric   sm
	,dba_objects	o
	,(select avg(value) hostcpu from v$sysmetric where METRIC_NAME='Host CPU Utilization (%)') ccpu
where	 ash.session_id		= ses.sid
and	 ash.session_serial# 	= ses.serial#
and      ses.sid        	= sm.session_id
and      ses.serial#    	= sm.session_serial_num
and	 ash.session_id 	= sm.session_id
and	 ash.session_serial# 	= sm.session_serial_num
and	 ash.current_obj#(+)	= o.object_id
)
order by module
	,sqlidc
	,oname
	,event
;
```
</details>

### active.sql

Source: [`active.sql`](DB_Scripts/active.sql)

Active: It reads Oracle session information to show who is connected and what a session is doing.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
set pagesize 40
set linesize 190
column osuser format a10 trunc
column size_mb format 999999 heading "TmpUsgMB"
column username format a14
column machine format a25 trunc
col module      format a20              head 'Module'           trunc
column sid format 999999
column command format a7
col event       format a15              head 'Wait Event'       trunc
column sql_id format a13
column ospid format a5
column blocking_session format a7 heading 'BLOCKER'
column sql_child_number format 999 heading 'CNO'
col size_mb for a10
select 
 a.sid, a.username,a.module, a.machine,c.spid ospid,decode (a.command
               , 0, '-    '
               , 1, 'CR TB'
               , 2, 'ISRT'
               , 3, 'SEL'
               , 4, 'CR CL'
               , 5, 'AL CL'
               , 6, 'UPDT'
               , 7, 'DEL'
               , 8, 'DR'
               , 9, 'CR IX'
               ,10, 'DR IX'
               ,11, 'AL IX'
               ,12, 'DR TB'
               ,15, 'AL TB'
               ,17, 'GRANT'
               ,18, 'REVOK'
               ,19, 'CRSYN'
               ,20, 'DRSYN'
               ,21, 'CR VW'
               ,22, 'DR VW'
               ,26, 'LK TB'
               ,27, 'NO OP'
               ,28, 'RENM'
               ,29, 'CMNT'
               ,30, 'AUDIT'
               ,31, 'NOAUD'
               ,32, 'CR DBL'
               ,33, 'DR DBL'
               ,34, 'CR DB'
               ,35, 'AL DB'
               ,36, 'CR RBS'
               ,37, 'AL RBS'
               ,38, 'DR RBS'
               ,39, 'CR TS'
               ,40, 'AL TS'
               ,41, 'DR TS'
               ,42, 'AL SES'
               ,43, 'AL USR'
               ,44, 'COMMIT'
               ,45, 'ROLLBK'
               ,46, 'SAVEPT'
               ,47, 'PL/SQL'
               ,62, 'AN TB'
               ,63, 'AN IX'
               ,64, 'AN CL'
               ,85, 'TR TB'
   ,    to_char(a.command)
               )                command
,nvl(a.sql_id,'-') sql_id,a.sql_child_number, w.event,nvl(to_char(a.blocking_session,999999),'     -') blocking_session,round(a.last_call_et/60,0) "last_etM",nvl(to_char(round(((b.blocks*p.value)/1024/1024),2),999999),'      -') size_mb,round(c.PGA_USED_MEM/1024/1024) pga
from v$session a, (select session_addr,sum(blocks) blocks from v$sort_usage group by session_addr) b, v$process c, v$parameter p, v$session_wait w
where p.name='db_block_size' and a.saddr = b.session_addr(+) and a.sid=w.sid(+)
and a.paddr=c.addr  and a.status='ACTIVE' and a.username is not null
order by a.sid,a.sql_id,a.username,a.sql_id,a.sql_child_number;
set pause off;
```
</details>

### Active_Sessions_Details.sql

Source: [`Active_Sessions_Details.sql`](DB_Scripts/Active_Sessions_Details.sql)

Lists active sessions with SQL and wait information so you can see what work is running.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
set linesize 200 trimspool on
set pagesize 50
col username for a30

col event format a30

SELECT
   NVL(s.username,s.program) username
 , s.sid                     sid
 , s.serial#                 serial
 , s.sql_hash_value          sql_hash_value
 , SUBSTR(DECODE(w.wait_time
               , 0, w.event
               , 'ON CPU'),1,15) event
 , w.p1                          p1
 , w.p2                          p2
 , w.p3 p3
 from v$session s
 , v$session_wait  w
 where w.sid=s.sid
 and s.status='ACTIVE'
   AND s.type='USER';
```
</details>

### as.sql

Source: [`as.sql`](DB_Scripts/as.sql)

As: It reads Oracle session information to show who is connected and what a session is doing.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
set pagesize 999
set lines 150
col username format a13
col prog format a10 trunc
col sql_text format a41 trunc
col sid format 999
col child for 99999
col avg_etime for 999,999.99
select sid, substr(program,1,19) prog, address, hash_value, b.sql_id, child_number child, plan_hash_value, executions execs, 
(elapsed_time/decode(nvl(executions,0),0,1,executions))/1000000 avg_etime, 
sql_text
from v$session a, v$sql b
where status = 'ACTIVE'
and username is not null
and a.sql_id = b.sql_id
and a.sql_child_number = b.child_number
and sql_text not like 'select sid, substr(program,1,19) prog, address, hash_value, b.sql_id, child_number child,%' -- don't show this query
order by sql_id, sql_child_number
/
```
</details>

### CPU Usage.sql

Source: [`CPU Usage.sql`](DB_Scripts/CPU%20Usage.sql)

Shows CPU use by database or session activity.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
set lines 1000
col OSPID for a06
col SID for 99999
col SERIAL# for 999999
col SQL_ID for a14
col USERNAME for a15
col PROGRAM for a20
col MODULE for a18
col OSUSER for a10
col MACHINE for a25
select * from (
select ss.inst_id,p.spid "ospid",
(se.SID),ss.serial#,ss.SQL_ID,ss.username,ss.program,ss.module,ss.osuser,ss.MACHINE,ss.status,
se.VALUE/100 cpu_usage_seconds
from
gv$session ss,
gv$sesstat se,
gv$statname sn,
gv$process p
where
se.STATISTIC# = sn.STATISTIC#
and
NAME like '%CPU used by this session%'
and
se.SID = ss.SID
and ss.username !='SYS' and
ss.status='ACTIVE'
and ss.username is not null
and ss.paddr=p.addr and value > 0
order by se.VALUE desc)
where rownum <16;
```
</details>

### DATABASE cpu uses for specific session.txt

Source: [`DATABASE cpu uses for specific session.txt`](DB_Scripts/DATABASE%20cpu%20uses%20for%20specific%20session.txt)

DATABASE cpu uses for specific session: It reads Oracle session information to show who is connected and what a session is doing.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
SET PAUSE ON
SET PAUSE 'Press Return to Continue'
SET PAGESIZE 60
SET LINESIZE 300
 
COLUMN username FORMAT A30
COLUMN sid FORMAT 999,999,999
COLUMN serial# FORMAT 999,999,999
COLUMN "cpu usage (seconds)"  FORMAT 999,999,999.0000
 
SELECT
   s.username,
   t.sid,
   s.serial#,
   SUM(VALUE/100) as "cpu usage (seconds)"
FROM
   v$session s,
   v$sesstat t,
   v$statname n
WHERE
   t.STATISTIC# = n.STATISTIC#
AND
   NAME like '%CPU used by this session%'
AND
   t.SID = s.SID
AND
   s.status='ACTIVE'
AND
   s.username is not null
GROUP BY username,t.sid,s.serial#
/
```
</details>

### directpathreadtemp.sql

Source: [`directpathreadtemp.sql`](DB_Scripts/directpathreadtemp.sql)

Directpathreadtemp: It reads Oracle session information to show who is connected and what a session is doing.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
SELECT p1 "file#", p2 "block#", p3 "class#" FROM v$session_wait WHERE event = 'direct path read temp'
/
```
</details>

### Find active sessions in oracle database.txt

Source: [`Find active sessions in oracle database.txt`](DB_Scripts/Find%20active%20sessions%20in%20oracle%20database.txt)

Find active sessions in oracle database: It reads Oracle session information to show who is connected and what a session is doing.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
Script to find active sessions in databaseClose
set echo off 
set linesize 95 
set head on 
set feedback on 
col sid head "Sid" form 9999 trunc 
col serial# form 99999 trunc head "Ser#" 
col username form a8 trunc 
col osuser form a7 trunc 
col machine form a20 trunc head "Client|Machine" 
col program form a15 trunc head "Client|Program" 
col login form a11 
col "last call" form 9999999 trunc head "Last Call|In Secs" 
col status form a6 trunc 
select sid,serial#,substr(username,1,10) username,substr(osuser,1,10) osuser, 
substr(program||module,1,15) program,substr(machine,1,22) machine, 
to_char(logon_time,'ddMon hh24:mi') login, 
last_call_et "last call",status 
from gv$session where status='ACTIVE' 
order by 1 
/
```
</details>

### find current running sql.txt

Source: [`find current running sql.txt`](DB_Scripts/find%20current%20running%20sql.txt)

Find current running sql: It reads Oracle session information to show who is connected and what a session is doing.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
select sesion.sid, 
sesion.username, 
optimizer_mode, 
hash_value, 
address, 
cpu_time, 
elapsed_time, 
sql_text 
from v$sqlarea sqlarea, v$session sesion 
where sesion.sql_hash_value = sqlarea.hash_value 
and sesion.sql_address = sqlarea.address 
and sesion.username is not null;
```
</details>

### Find waitevents in database.txt

Source: [`Find waitevents in database.txt`](DB_Scripts/Find%20waitevents%20in%20database.txt)

Find waitevents in database: It reads Oracle session information to show who is connected and what a session is doing.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
Find waitevents in database 

select a.sid,substr(b.username,1,10) username,substr(b.osuser,1,10) osuser, 
substr(b.program||b.module,1,15) program,substr(b.machine,1,22) machine, 
a.event,a.p1,b.sql_hash_value 
from v$session_wait a,V$session b 
where b.sid=a.sid 
and a.event not in('SQL*Net message from client','SQL*Net message to client', 
'smon timer','pmon timer') 
and username is not null 
order by 6 
/
```
</details>

### Library Cache Locks.sql

Source: [`Library Cache Locks.sql`](DB_Scripts/Library%20Cache%20Locks.sql)

Library Cache Locks: It reads Oracle session information to show who is connected and what a session is doing.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
-- librarycache_locks.sql
-- MetaLink article 169139.1
--
-- session a: exec dbms_lock.sleep(600)
-- session b: grant execute on dbms_lock to scott
-- 
-- session b will hang, providing data for this query

@clears

variable v_address varchar2(20)

col to_name format a30 head 'LOCKED OBJECT'
col to_owner format a30 head 'OBJECT OWNER'
col address new_value v_address 

select /*+ ordered */ 
/*
KGLLKUSE session address
KGLLKHDL Pin/Lock handle
KGLLKMOD/KGLLKREQ Holding/requested mode
  0 no lock/pin held
  1 null mode
  2 share mode
  3 exclusive mode
KGLLKTYPE Pin/Lock 
*/
	w1.sid waiting_session
	, h1.sid holding_session
	, w.kgllktype lock_or_pin
	, w.kgllkhdl address
	, decode(h.kgllkmod, 0, 'None', 1, 'Null', 2, 'Share', 3, 'Exclusive', 'Unknown') mode_held
	, decode(w.kgllkreq, 0, 'None', 1, 'Null', 2, 'Share', 3, 'Exclusive', 'Unknown') mode_requested
from 
	dba_kgllock w
	, dba_kgllock h
	, v$session w1
	, v$session h1
where 
(
	(
		(h.kgllkmod != 0) 
		and (h.kgllkmod != 1)
		and ((h.kgllkreq = 0) or (h.kgllkreq = 1))
	)
	and
	(
		(
			(w.kgllkmod = 0) 
			or (w.kgllkmod= 1)
	)
	and (
		(
			w.kgllkreq != 0) 
			and (w.kgllkreq != 1)
		)
	)
)
and w.kgllktype = h.kgllktype
and w.kgllkhdl = h.kgllkhdl
and w.kgllkuse = w1.saddr
and h.kgllkuse = h1.saddr
/ 

-- locate the locked objects
prompt The following SQL will locate locked objects:
prompt
prompt select to_owner,to_name from v$object_dependency where to_address = '&&v_address'
prompt
prompt ! See MetaLink article 169139.1 for more information !
prompt
```
</details>

### lock1.sql

Source: [`lock1.sql`](DB_Scripts/lock1.sql)

Lock1: It reads Oracle session information to show who is connected and what a session is doing.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
select /*+ ordered */
a.sid "Blocker_SID",a.username "UserName",a.serial#,a.logon_time,
b.type,b.lmode "Mode_Held",b.ctime "Time_Held",c.sid "Waiter_SID",c.request,c.ctime "Time_Waited"
from v$lock b,v$enqueue_lock c, v$session a
where a.sid=b.sid
and b.id1=c.id1(+)
and b.id2=c.id2(+)
and c.type(+)='TX'
and b.type='TX'
and b.block=1
order by b.ctime,c.ctime;
```
</details>

### lock_resource1.sql

Source: [`lock_resource1.sql`](DB_Scripts/lock_resource1.sql)

Lock resource1: It reads Oracle session information to show who is connected and what a session is doing.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
select c.sid "Waiter_SID",a.object_name,a.object_type
from dba_objects a, v$session b, v$session_wait c
where (a.object_id=b.row_wait_obj# OR a.data_object_id=b.row_wait_obj#)
and b.sid=c.sid
and chr(bitand(c.p1,-16777216)/16777215)||chr(bitand(c.p1,16711680)/65535) = 'TX'
and c.event='enquue';
```
</details>

### ospid.sql

Source: [`ospid.sql`](DB_Scripts/ospid.sql)

Ospid: It reads Oracle session information to show who is connected and what a session is doing.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
set lines 132
SELECT s.username, s.user#, s.sid, s.serial#, s.prev_hash_value, p.spid os_pid
 FROM V$SESSION S, v$process p
 WHERE sid = nvl('&sid',sid)
and p.spid = nvl('&os_pid',p.spid)
and p.addr = s.paddr
 and s.username is not null
/
```
</details>

### rac_diag.sql

Source: [`rac_diag.sql`](DB_Scripts/rac_diag.sql)

Rac diag: It reads Oracle session information to show who is connected and what a session is doing.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
-- NAME: RACDIAG.SQL
-- SYS OR INTERNAL USER, CATPARR.SQL ALREADY RUN, PARALLEL QUERY OPTION ON
-- ------------------------------------------------------------------------
-- AUTHOR:
-- Michael Polaski - Oracle Support Services
-- Copyright 2002, Oracle Corporation
-- ------------------------------------------------------------------------
-- PURPOSE:
-- This script is intended to provide a user friendly guide to troubleshoot
-- RAC hung sessions or slow performance scenerios. The script includes
-- information to gather a variety of important debug information to determine
-- the cause of a RAC session level hang. The script will create a file
-- called racdiag_.out in your local directory while dumping hang analyze
-- dumps in the user_dump_dest(s) and background_dump_dest(s) on all nodes.
--
-- ------------------------------------------------------------------------
-- DISCLAIMER:
-- This script is provided for educational purposes only. It is NOT
-- supported by Oracle World Wide Technical Support.
-- The script has been tested and appears to work as intended.
-- You should always run new scripts on a test instance initially.
-- ------------------------------------------------------------------------
-- Script output is as follows:

set echo off
set feedback off
column timecol new_value timestamp
column spool_extension new_value suffix
select to_char(sysdate,'Mondd_hhmi') timecol,
'.out' spool_extension from sys.dual;
column output new_value dbname
select value || '_' output
from v$parameter where name = 'db_name';
spool racdiag_&&dbname&&timestamp&&suffix
set lines 200
set pagesize 35
set trim on
set trims on
alter session set nls_date_format = 'MON-DD-YYYY HH24:MI:SS';
alter session set timed_statistics = true;
set feedback on
select to_char(sysdate) time from dual;

set numwidth 5
column host_name format a20 tru
select inst_id, instance_name, host_name, version, status, startup_time
from gv$instance
order by inst_id;

set echo on

-- WAIT CHAINS
-- 11.x+ Only (This will not work in < v11
-- See Note 1428210.1 for instructions on interpreting.
set pages 1000
set lines 120
set heading off
column w_proc format a50 tru
column instance format a20 tru
column inst format a28 tru
column wait_event format a50 tru
column p1 format a16 tru
column p2 format a16 tru
column p3 format a15 tru
column Seconds format a50 tru
column sincelw format a50 tru
column blocker_proc format a50 tru
column waiters format a50 tru
column chain_signature format a100 wra
column blocker_chain format a100 wra
SELECT *
FROM (SELECT 'Current Process: '||osid W_PROC, 'SID '||i.instance_name INSTANCE,
'INST #: '||instance INST,'Blocking Process: '||decode(blocker_osid,null,'<none>',blocker_osid)||
' from Instance '||blocker_instance BLOCKER_PROC,'Number of waiters: '||num_waiters waiters,
'Wait Event: ' ||wait_event_text wait_event, 'P1: '||p1 p1, 'P2: '||p2 p2, 'P3: '||p3 p3,
'Seconds in Wait: '||in_wait_secs Seconds, 'Seconds Since Last Wait: '||time_since_last_wait_secs sincelw,
'Wait Chain: '||chain_id ||': '||chain_signature chain_signature,'Blocking Wait Chain: '||decode(blocker_chain_id,null,
'<none>',blocker_chain_id) blocker_chain
FROM v$wait_chains wc,
v$instance i
WHERE wc.instance = i.instance_number (+)
AND ( num_waiters > 0
OR ( blocker_osid IS NOT NULL
AND in_wait_secs > 10 ) )
ORDER BY chain_id,
num_waiters DESC)
WHERE ROWNUM < 101;

-- Taking Hang Analyze dumps
-- This may take a little while...
oradebug setmypid
oradebug unlimit
oradebug -g all hanganalyze 3
-- This part may take the longest, you can monitor bdump or udump to see if
-- the file is being generated.
oradebug -g all dump systemstate 258

-- WAITING SESSIONS:
-- The entries that are shown at the top are the sessions that have
-- waited the longest amount of time that are waiting for non-idle wait
-- events (event column). You can research and find out what the wait
-- event indicates (along with its parameters) by checking the Oracle
-- Server Reference Manual or look for any known issues or documentation
-- by searching Metalink for the event name in the search bar. Example
-- (include single quotes): [ 'buffer busy due to global cache' ].
-- Metalink and/or the Server Reference Manual should return some useful
-- information on each type of wait event. The inst_id column shows the
-- instance where the session resides and the SID is the unique identifier
-- for the session (gv$session). The p1, p2, and p3 columns will show
-- event specific information that may be important to debug the problem.
-- To find out what the p1, p2, and p3 indicates see the next section.
-- Items with wait_time of anything other than 0 indicate we do not know
-- how long these sessions have been waiting.
--
set numwidth 15
set heading on
column state format a7 tru
column event format a25 tru
column last_sql format a40 tru
select sw.inst_id, sw.sid, sw.state, sw.event, sw.seconds_in_wait seconds,
sw.p1, sw.p2, sw.p3, sa.sql_text last_sql
from gv$session_wait sw, gv$session s, gv$sqlarea sa
where sw.event not in
('rdbms ipc message','smon timer','pmon timer',
'SQL*Net message from client','lock manager wait for remote message',
'ges remote message', 'gcs remote message', 'gcs for action', 'client message',
'pipe get', 'null event', 'PX Idle Wait', 'single-task message',
'PX Deq: Execution Msg', 'KXFQ: kxfqdeq - normal deqeue',
'listen endpoint status','slave wait','wakeup time manager')
and sw.seconds_in_wait > 0
and (sw.inst_id = s.inst_id and sw.sid = s.sid)
and (s.inst_id = sa.inst_id and s.sql_address = sa.address)
order by seconds desc;

-- EVENT PARAMETER LOOKUP:
-- This section will give a description of the parameter names of the
-- events seen in the last section. p1test is the parameter value for
-- p1 in the WAITING SESSIONS section while p2text is the parameter
-- value for p3 and p3 text is the parameter value for p3. The
-- parameter values in the first section can be helpful for debugging
-- the wait event.
--
column event format a30 tru
column p1text format a25 tru
column p2text format a25 tru
column p3text format a25 tru
select distinct event, p1text, p2text, p3text
from gv$session_wait sw
where sw.event not in ('rdbms ipc message','smon timer','pmon timer',
'SQL*Net message from client','lock manager wait for remote message',
'ges remote message', 'gcs remote message', 'gcs for action', 'client message',
'pipe get', 'null event', 'PX Idle Wait', 'single-task message',
'PX Deq: Execution Msg', 'KXFQ: kxfqdeq - normal deqeue',
'listen endpoint status','slave wait','wakeup time manager')
and seconds_in_wait > 0
order by event;

-- GES LOCK BLOCKERS:
-- This section will show us any sessions that are holding locks that
-- are blocking other users. The inst_id will show us the instance that
-- the session resides on while the sid will be a unique identifier for
-- the session. The grant_level will show us how the GES lock is granted to
-- the user. The request_level will show us what status we are trying to
-- obtain.  The lockstate column will show us what status the lock is in.
-- The last column shows how long this session has been waiting.
--
set numwidth 5
column state format a16 tru;
column event format a30 tru;
select dl.inst_id, s.sid, p.spid, dl.resource_name1,
decode(substr(dl.grant_level,1,8),'KJUSERNL','Null','KJUSERCR','Row-S (SS)',
'KJUSERCW','Row-X (SX)','KJUSERPR','Share','KJUSERPW','S/Row-X (SSX)',
'KJUSEREX','Exclusive',request_level) as grant_level,
decode(substr(dl.request_level,1,8),'KJUSERNL','Null','KJUSERCR','Row-S (SS)',
'KJUSERCW','Row-X (SX)','KJUSERPR','Share','KJUSERPW','S/Row-X (SSX)',
'KJUSEREX','Exclusive',request_level) as request_level,
decode(substr(dl.state,1,8),'KJUSERGR','Granted','KJUSEROP','Opening',
'KJUSERCA','Canceling','KJUSERCV','Converting') as state,
s.sid, sw.event, sw.seconds_in_wait sec
from gv$ges_enqueue dl, gv$process p, gv$session s, gv$session_wait sw
where blocker = 1
and (dl.inst_id = p.inst_id and dl.pid = p.spid)
and (p.inst_id = s.inst_id and p.addr = s.paddr)
and (s.inst_id = sw.inst_id and s.sid = sw.sid)
order by sw.seconds_in_wait desc;

-- GES LOCK WAITERS:
-- This section will show us any sessions that are waiting for locks that
-- are blocked by other users. The inst_id will show us the instance that
-- the session resides on while the sid will be a unique identifier for
-- the session. The grant_level will show us how the GES lock is granted to
-- the user. The request_level will show us what status we are trying to
-- obtain.  The lockstate column will show us what status the lock is in.
-- The last column shows how long this session has been waiting.
--
set numwidth 5
column state format a16 tru;
column event format a30 tru;
select dl.inst_id, s.sid, p.spid, dl.resource_name1,
decode(substr(dl.grant_level,1,8),'KJUSERNL','Null','KJUSERCR','Row-S (SS)',
'KJUSERCW','Row-X (SX)','KJUSERPR','Share','KJUSERPW','S/Row-X (SSX)',
'KJUSEREX','Exclusive',request_level) as grant_level,
decode(substr(dl.request_level,1,8),'KJUSERNL','Null','KJUSERCR','Row-S (SS)',
'KJUSERCW','Row-X (SX)','KJUSERPR','Share','KJUSERPW','S/Row-X (SSX)',
'KJUSEREX','Exclusive',request_level) as request_level,
decode(substr(dl.state,1,8),'KJUSERGR','Granted','KJUSEROP','Opening',
'KJUSERCA','Cancelling','KJUSERCV','Converting') as state,
s.sid, sw.event, sw.seconds_in_wait sec
from gv$ges_enqueue dl, gv$process p, gv$session s, gv$session_wait sw
where blocked = 1
and (dl.inst_id = p.inst_id and dl.pid = p.spid)
and (p.inst_id = s.inst_id and p.addr = s.paddr)
and (s.inst_id = sw.inst_id and s.sid = sw.sid)
order by sw.seconds_in_wait desc;

-- LOCAL ENQUEUES:
-- This section will show us if there are any local enqueues. The inst_id will
-- show us the instance that the session resides on while the sid will be a
-- unique identifier for. The addr column will show the lock address. The type
-- will show the lock type. The id1 and id2 columns will show specific
-- parameters for the lock type.
--
set numwidth 12
column event format a12 tru
select l.inst_id, l.sid, l.addr, l.type, l.id1, l.id2,
decode(l.block,0,'blocked',1,'blocking',2,'global') block,
sw.event, sw.seconds_in_wait sec
from gv$lock l, gv$session_wait sw
where (l.sid = sw.sid and l.inst_id = sw.inst_id)
and l.block in (0,1)
order by l.type, l.inst_id, l.sid;

-- LATCH HOLDERS:
-- If there is latch contention or 'latch free' wait events in the WAITING
-- SESSIONS section we will need to find out which proceseses are holding
-- latches. The inst_id will show us the instance that the session resides
-- on while the sid will be a unique identifier for. The username column
-- will show the session's username. The os_user column will show the os
-- user that the user logged in as. The name column will show us the type
-- of latch being waited on. You can search Metalink for the latch name in
-- the search bar. Example (include single quotes):
-- [ 'library cache' latch ]. Metalink should return some useful information
-- on the type of latch.
--
set numwidth 5
select distinct lh.inst_id, s.sid, s.username, p.username os_user, lh.name
from gv$latchholder lh, gv$session s, gv$process p
where (lh.sid = s.sid and lh.inst_id = s.inst_id)
and (s.inst_id = p.inst_id and s.paddr = p.addr)
order by lh.inst_id, s.sid;

-- LATCH STATS:
-- This view will show us latches with less than optimal hit ratios
-- The inst_id will show us the instance for the particular latch. The
-- latch_name column will show us the type of latch. You can search Metalink
-- for the latch name in the search bar. Example (include single quotes):
-- [ 'library cache' latch ]. Metalink should return some useful information
-- on the type of latch. The hit_ratio shows the percentage of time we
-- successfully acquired the latch.
--
column latch_name format a30 tru
select inst_id, name latch_name,
round((gets-misses)/decode(gets,0,1,gets),3) hit_ratio,
round(sleeps/decode(misses,0,1,misses),3) "SLEEPS/MISS"
from gv$latch
where round((gets-misses)/decode(gets,0,1,gets),3) < .99
and gets != 0
order by round((gets-misses)/decode(gets,0,1,gets),3);

-- No Wait Latches:
--
select inst_id, name latch_name,
round((immediate_gets/(immediate_gets+immediate_misses)), 3) hit_ratio,
round(sleeps/decode(immediate_misses,0,1,immediate_misses),3) "SLEEPS/MISS"
from gv$latch
where round((immediate_gets/(immediate_gets+immediate_misses)), 3) < .99
and immediate_gets + immediate_misses > 0
order by round((immediate_gets/(immediate_gets+immediate_misses)), 3);

-- GLOBAL CACHE CR PERFORMANCE
-- This shows the average latency of a consistent block request.
-- AVG CR BLOCK RECEIVE TIME should typically be about 15 milliseconds
-- depending on your system configuration and volume, is the average
-- latency of a consistent-read request round-trip from the requesting
-- instance to the holding instance and back to the requesting instance. If
-- your CPU has limited idle time and your system typically processes
-- long-running queries, then the latency may be higher. However, it is
-- possible to have an average latency of less than one millisecond with
-- User-mode IPC. Latency can be influenced by a high value for the
-- DB_MULTI_BLOCK_READ_COUNT parameter. This is because a requesting process
-- can issue more than one request for a block depending on the setting of
-- this parameter. Correspondingly, the requesting process may wait longer.
-- Also check interconnect badwidth, OS tcp settings, and OS udp settings if
-- AVG CR BLOCK RECEIVE TIME is high.
--
set numwidth 20
column "AVG CR BLOCK RECEIVE TIME (ms)" format 9999999.9
select b1.inst_id, b2.value "GCS CR BLOCKS RECEIVED",
b1.value "GCS CR BLOCK RECEIVE TIME",
((b1.value / b2.value) * 10) "AVG CR BLOCK RECEIVE TIME (ms)"
from gv$sysstat b1, gv$sysstat b2
where b1.name = 'global cache cr block receive time' and
b2.name = 'global cache cr blocks received' and b1.inst_id = b2.inst_id
or b1.name = 'gc cr block receive time' and
b2.name = 'gc cr blocks received' and b1.inst_id = b2.inst_id ;

-- GLOBAL CACHE LOCK PERFORMANCE
-- This shows the average global enqueue get time.
-- Typically AVG GLOBAL LOCK GET TIME should be 20-30 milliseconds. the
-- elapsed time for a get includes the allocation and initialization of a
-- new global enqueue. If the average global enqueue get (global cache
-- get time) or average global enqueue conversion times are excessive,
-- then your system may be experiencing timeouts. See the 'WAITING SESSIONS',
-- 'GES LOCK BLOCKERS', GES LOCK WAITERS', and 'TOP 10 WAIT EVENTS ON SYSTEM'
-- sections if the AVG GLOBAL LOCK GET TIME is high.
--
set numwidth 20
column "AVG GLOBAL LOCK GET TIME (ms)" format 9999999.9
select b1.inst_id, (b1.value + b2.value) "GLOBAL LOCK GETS",
b3.value "GLOBAL LOCK GET TIME",
(b3.value / (b1.value + b2.value) * 10) "AVG GLOBAL LOCK GET TIME (ms)"
from gv$sysstat b1, gv$sysstat b2, gv$sysstat b3
where b1.name = 'global lock sync gets' and
b2.name = 'global lock async gets' and b3.name = 'global lock get time'
and b1.inst_id = b2.inst_id and b2.inst_id = b3.inst_id
or b1.name = 'global enqueue gets sync' and
b2.name = 'global enqueue gets async' and b3.name = 'global enqueue get time'
and b1.inst_id = b2.inst_id and b2.inst_id = b3.inst_id;

-- RESOURCE USAGE
-- This section will show how much of our resources we have used.
--
set numwidth 8
select inst_id, resource_name, current_utilization, max_utilization,
initial_allocation
from gv$resource_limit
where max_utilization > 0
order by inst_id, resource_name;

-- DLM TRAFFIC INFORMATION
-- This section shows how many tickets are available in the DLM. If the
-- TCKT_WAIT columns says "YES" then we have run out of DLM tickets which
-- could cause a DLM hang. Make sure that you also have enough TCKT_AVAIL.
--
set numwidth 10
select * from gv$dlm_traffic_controller
order by TCKT_AVAIL;

-- DLM MISC
--
set numwidth 10
select * from gv$dlm_misc;

-- LOCK CONVERSION DETAIL:
-- This view shows the types of lock conversion being done on each instance.
--
select * from gv$lock_activity;

-- INITIALIZATION PARAMETERS:
-- Non-default init parameters for each node.
--
set numwidth 5
column name format a30 tru
column value format a50 wra
column description format a60 tru
select inst_id, name, value, description
from gv$parameter
where isdefault = 'FALSE'
order by inst_id, name;

-- TOP 10 WAIT EVENTS ON SYSTEM
-- This view will provide a summary of the top wait events in the db.
--
set numwidth 10
column event format a25 tru
select inst_id, event, time_waited, total_waits, total_timeouts
from (select inst_id, event, time_waited, total_waits, total_timeouts
from gv$system_event where event not in ('rdbms ipc message','smon timer',
'pmon timer', 'SQL*Net message from client','lock manager wait for remote message',
'ges remote message', 'gcs remote message', 'gcs for action', 'client message',
'pipe get', 'null event', 'PX Idle Wait', 'single-task message',
'PX Deq: Execution Msg', 'KXFQ: kxfqdeq - normal deqeue',
'listen endpoint status','slave wait','wakeup time manager')
order by time_waited desc)
where rownum < 11
order by time_waited desc;

-- SESSION/PROCESS REFERENCE:
-- This section is very important for most of the above sections to find out
-- which user/os_user/process is identified to which session/process.
--
set numwidth 7
column event format a30 tru
column program format a25 tru
column username format a15 tru
select p.inst_id, s.sid, s.serial#, p.pid, p.spid, p.program, s.username,
p.username os_user, sw.event, sw.seconds_in_wait sec
from gv$process p, gv$session s, gv$session_wait sw
where (p.inst_id = s.inst_id and p.addr = s.paddr)
and (s.inst_id = sw.inst_id and s.sid = sw.sid)
order by p.inst_id, s.sid;

-- SYSTEM STATISTICS:
-- All System Stats with values of > 0. These can be referenced in the
-- Server Reference Manual
--
set numwidth 5
column name format a60 tru
column value format 9999999999999999999999999
select inst_id, name, value
from gv$sysstat
where value > 0
order by inst_id, name;

-- CURRENT SQL FOR WAITING SESSIONS:
-- Current SQL for any session in the WAITING SESSIONS list
--
set numwidth 5
column sql format a80 wra
select sw.inst_id, sw.sid, sw.seconds_in_wait sec, sa.sql_text sql
from gv$session_wait sw, gv$session s, gv$sqlarea sa
where sw.sid = s.sid (+)
and sw.inst_id = s.inst_id (+)
and s.sql_address = sa.address
and sw.event not in ('rdbms ipc message','smon timer','pmon timer',
'SQL*Net message from client','lock manager wait for remote message',
'ges remote message', 'gcs remote message', 'gcs for action', 'client message',
'pipe get', 'null event', 'PX Idle Wait', 'single-task message',
'PX Deq: Execution Msg', 'KXFQ: kxfqdeq - normal deqeue',
'listen endpoint status','slave wait','wakeup time manager')
and sw.seconds_in_wait > 0
order by sw.seconds_in_wait desc;

-- WAIT CHAINS
-- 11.x+ Only (This will not work in < v11
-- See Note 1428210.1 for instructions on interpreting.
set pages 1000
set lines 120
set heading off
column w_proc format a50 tru
column instance format a20 tru
column inst format a28 tru
column wait_event format a50 tru
column p1 format a16 tru
column p2 format a16 tru
column p3 format a15 tru
column seconds format a50 tru
column sincelw format a50 tru
column blocker_proc format a50 tru
column waiters format a50 tru
column chain_signature format a100 wra
column blocker_chain format a100 wra
SELECT *
FROM (SELECT 'Current Process: '||osid W_PROC, 'SID '||i.instance_name INSTANCE,
'INST #: '||instance INST,'Blocking Process: '||decode(blocker_osid,null,'<none>',blocker_osid)||
' from Instance '||blocker_instance BLOCKER_PROC,'Number of waiters: '||num_waiters waiters,
'Wait Event: ' ||wait_event_text wait_event, 'P1: '||p1 p1, 'P2: '||p2 p2, 'P3: '||p3 p3,
'Seconds in Wait: '||in_wait_secs Seconds, 'Seconds Since Last Wait: '||time_since_last_wait_secs sincelw,
'Wait Chain: '||chain_id ||': '||chain_signature chain_signature,'Blocking Wait Chain: '||decode(blocker_chain_id,null,
'<none>',blocker_chain_id) blocker_chain
FROM v$wait_chains wc,
v$instance i
WHERE wc.instance = i.instance_number (+)
AND ( num_waiters > 0
OR ( blocker_osid IS NOT NULL
AND in_wait_secs > 10 ) )
ORDER BY chain_id,
num_waiters DESC)
WHERE ROWNUM < 101;

-- Taking Hang Analyze dumps
-- This may take a little while...
oradebug setmypid
oradebug unlimit
oradebug -g all hanganalyze 3
-- This part may take the longest, you can monitor bdump or udump to see
-- if the file is being generated.
oradebug -g all dump systemstate 258

set echo off

select to_char(sysdate) time from dual;

spool off

-- ---------------------------------------------------------------------------
Prompt;
Prompt racdiag output files have been written to:;
Prompt;
host pwd
Prompt alert log and trace files are located in:;
column host_name format a12 tru
column name format a20 tru
column value format a60 tru
select distinct i.host_name, p.name, p.value
from gv$instance i, gv$parameter p
where p.inst_id = i.inst_id (+)
and p.name like '%_dump_dest'
and p.name != 'core_dump_dest';
```
</details>

### RAC_LRTs.sql

Source: [`RAC_LRTs.sql`](DB_Scripts/RAC_LRTs.sql)

RAC LRTs: It reads Oracle session information to show who is connected and what a session is doing.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
SET LINESIZE 200
COLUMN sid FORMAT 9999
COLUMN serial# FORMAT 9999999
COLUMN machine FORMAT A30
COLUMN progress_pct FORMAT 99999999.00
COLUMN elapsed FORMAT A10
COLUMN remaining FORMAT A10

SELECT s.inst_id,
       s.sid,
       s.serial#,
       s.username,
       s.module,
       ROUND(sl.elapsed_seconds/60) || ':' || MOD(sl.elapsed_seconds,60) elapsed,
       ROUND(sl.time_remaining/60) || ':' || MOD(sl.time_remaining,60) remaining,
       ROUND(sl.sofar/sl.totalwork*100, 2) progress_pct
FROM   gv$session s,
       gv$session_longops sl
WHERE  s.sid     = sl.sid
AND    s.inst_id = sl.inst_id
AND    s.serial# = sl.serial#;
```
</details>

### rman_monitoring.sql

Source: [`rman_monitoring.sql`](DB_Scripts/rman_monitoring.sql)

Rman monitoring: It reads Oracle session information to show who is connected and what a session is doing.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
SELECT SID, SERIAL#, CONTEXT, SOFAR, TOTALWORK,
ROUND(SOFAR/TOTALWORK*100,2) "%_COMPLETE"
FROM V$SESSION_LONGOPS
WHERE OPNAME LIKE 'RMAN%'
AND OPNAME NOT LIKE '%aggregate%'
AND TOTALWORK != 0
AND SOFAR <> TOTALWORK;
```
</details>

### rowlock.sql

Source: [`rowlock.sql`](DB_Scripts/rowlock.sql)

Rowlock: It reads Oracle session information to show who is connected and what a session is doing.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
col username for a35
set lines 250
select inst_id,blocking_instance, blocking_session,status,sid as waiting_session, seconds_in_wait,username,sql_id from gv$session where event = 'enq: TX - row lock contention';
```
</details>

### Sessions_library_cache_lock.sql

Source: [`Sessions_library_cache_lock.sql`](DB_Scripts/Sessions_library_cache_lock.sql)

Sessions library cache lock: It reads Oracle session information to show who is connected and what a session is doing.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
For standalone db:

select sid Waiter, p1raw,
substr(rawtohex(p1),1,30) Handle,
substr(rawtohex(p2),1,30) Pin_addr
from v$session_wait where wait_time=0 and event like '%library cache%';

For RAC DB:

select a.sid Waiter,b.SERIAL#,a.event,a.p1raw,
substr(rawtohex(a.p1),1,30) Handle,
substr(rawtohex(a.p2),1,30) Pin_addr
from v$session_wait a,v$session b where a.sid=b.sid
and a.wait_time=0 and a.event like 'library cache%';

or

set lines 152
col sid for a9999999999999
col name for a40
select a.sid,b.name,a.value,b.class
from gv$sesstat a , gv$statname b
where a.statistic#=b.statistic#
and name like '%library cache%';
```
</details>

### Sessions_Utilization.sql

Source: [`Sessions_Utilization.sql`](DB_Scripts/Sessions_Utilization.sql)

Sessions Utilization: It reads Oracle session information to show who is connected and what a session is doing.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
set linesize 400 pagesize 400
select resource_name, current_utilization, max_utilization, limit_value
    from v$resource_limit
    where resource_name in ('sessions', 'processes');


select count(s.status) INACTIVE_SESSIONS
from gv$session s, v$process p
where
p.addr=s.paddr and
s.status='INACTIVE';


select count(s.status) "INACTIVE SESSIONS > 1HOUR "
from gv$session s, v$process p
where
p.addr=s.paddr and
s.last_call_et > 3600 and
s.status='INACTIVE';



select count(s.status) ACTIVE_SESSIONS
from gv$session s, v$process p
where
p.addr=s.paddr and
s.status='ACTIVE';


col program for a60
select s.program,count(s.program) Total_Sessions
from gv$session s, v$process p
where  p.addr=s.paddr 
group by s.program;


select s.program,count(s.program) Inactive_Sessions_from_1Hour
from gv$session s,v$process p
where     p.addr=s.paddr  AND
s.status='INACTIVE'
and s.last_call_et > (3600)
group by s.program
order by 2 desc;


set linesize 400 pagesize 400
col INST_ID for 99
col spid for a10
set linesize 150
col PROGRAM for a10
col action format a10
col logon_time format a16
col module format a13
col cli_process format a7
col cli_mach for a15
col status format a10
col username format a10
col last_call_et_Hrs for 9999.99
col sql_hash_value for 9999999999999
col username for a10
set linesize 152
set pagesize 80
col "Last SQL" for a60
col elapsed_time for 999999999999

select p.spid, s.sid,s.serial#,s.last_call_et/3600 last_call_et_3Hrs ,s.status,s.action,s.module,s.program,t.disk_reads,lpad(t.sql_text,30) "Last SQL"
from gv$session s, gv$sqlarea t,gv$process p
where s.sql_address =t.address and
s.sql_hash_value =t.hash_value and
p.addr=s.paddr and
s.status='INACTIVE'
and s.last_call_et > (10800)
and s.program like '%Developer%'
order by last_call_et;



SELECT COUNT(*),
       username,
       sql_id,
       type,
       server,
       status,
       state
  FROM gv$session
  where status='INACTIVE'
 GROUP BY 
       username,
       sql_id,
       type,
       server,
       status,
       state
 ORDER BY
       1 DESC, 2, 3, 4, 5, 6, 7;


set pagesize 40
col INST_ID for 99
col spid for a10
set linesize 150
col PROGRAM for a10
col action format a10
col logon_time format a16
col module format a13
col cli_process format a7
col cli_mach for a15
col status format a10
col username format a10
col last_call_et for 9999.99
col sql_hash_value for 9999999999999col username for a10
set linesize 152
set pagesize 80
col "Last SQL" for a60
col elapsed_time for 999999999999
select p.spid, s.sid,s.last_call_et/3600 last_call_et ,s.status,s.action,
s.module,s.program,t.disk_reads,lpad(t.sql_text,30) "Last SQL"
from gv$session s, gv$sqlarea t,gv$process p
where s.sql_address =t.address and
s.sql_hash_value =t.hash_value and
p.addr=s.paddr and
s.status='INACTIVE'
and s.program='JDBC Thin Client'
and s.last_call_et > 100
order by last_call_et;


set echo off   linesize 200  pages 1000  head on  feedback on
col sid head "Sid" form 9999 trunc
col serial# form 99999 trunc head "Ser#"
col username form a8 trunc
col osuser form a7 trunc
col machine form a20 trunc head "Client|Machine"
col program form a15 trunc head "Client|Program"
col login form a11
col "last call" form 9999999 trunc head "Last Call|In Secs"
col status form a6 trunc
select sid,serial#,substr(username,1,10) username,substr(osuser,1,10) osuser,
substr(program||module,1,15) program,substr(machine,1,22) machine,
to_char(logon_time,'ddMon hh24:mi') login,
last_call_et "last call",status,sql_id
from gv$session
order by 9;
```
</details>

### showlock.sql

Source: [`showlock.sql`](DB_Scripts/showlock.sql)

Showlock: It reads Oracle session information to show who is connected and what a session is doing.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
set linesize 155
set pagesize 60
column osuser heading 'OS|Username' format a7 truncate
column process heading 'OS|Process' format a7 truncate
column machine heading 'OS|Machine' format a10 truncate
column program heading 'OS|Program' format a25 truncate
column object heading 'Database|Object' format a25 truncate
column lock_type heading 'Lock|Type' format a4 truncate
column mode_held heading 'Mode|Held' format a15 truncate
column mode_requested heading 'Mode|Requested' format a10 truncate
column sid heading 'SID' format 999
column username heading 'Oracle|Username' format a7 truncate
column image heading 'Active Image' format a20 truncate
column sid format 99999
col waiting_session head 'WAITER' format 9999
col holding_session head 'BLOCKER' format 9999

select /*+ ordered */
	--b.kaddr,
	c.sid, c.inst_id,
	lock_waiter.waiting_session,
	lock_blocker.holding_session,
	c.program,
	c.osuser,
	c.machine,
	c.process,
	decode(u.name,
		null,'',
		u.name||'.'||o.name
	) object,
	c.username,
	decode
	(
		b.type,
		'BL', 'Buffer hash table instance lock',
		'CF', 'Control file schema global enqueue lock',
		'CI', 'Cross-instance function invocation instance lock',
		'CU', 'Cursor bind lock',
		'DF', 'Data file instance lock',
		'DL', 'direct loader parallel index create lock',
		'DM', 'Mount/startup db primary/secondary instance lock',
		'DR', 'Distributed recovery process lock',
		'DX', 'Distributed transaction entry lock',
		'FS', 'File set lock',
		'IN', 'Instance number lock',
		'IR', 'Instance recovery serialization global enqueue lock',
		'IS', 'Instance state lock',
		'IV', 'Library cache invalidation instance lock',
		'JQ', 'Job queue lock',
		'KK', 'Thread kick lock',
		'LA','Library cache lock instance lock (A..P=namespace);',
		'LB','Library cache lock instance lock (A..P=namespace);',
		'LC','Library cache lock instance lock (A..P=namespace);',
		'LD','Library cache lock instance lock (A..P=namespace);',
		'LE','Library cache lock instance lock (A..P=namespace);',
		'LF','Library cache lock instance lock (A..P=namespace);',
		'LG','Library cache lock instance lock (A..P=namespace);',
		'LH','Library cache lock instance lock (A..P=namespace);',
		'LI','Library cache lock instance lock (A..P=namespace);',
		'LJ','Library cache lock instance lock (A..P=namespace);',
		'LK','Library cache lock instance lock (A..P=namespace);',
		'LL','Library cache lock instance lock (A..P=namespace);',
		'LM','Library cache lock instance lock (A..P=namespace);',
		'LN','Library cache lock instance lock (A..P=namespace);',
		'LO','Library cache lock instance lock (A..P=namespace);',
		'LP','Library cache lock instance lock (A..P=namespace);',
		'MM', 'Mount definition global enqueue lock',
		'MR', 'Media recovery lock',
		'NA', 'Library cache pin instance lock (A..Z=namespace)',
		'NB', 'Library cache pin instance lock (A..Z=namespace)',
		'NC', 'Library cache pin instance lock (A..Z=namespace)',
		'ND', 'Library cache pin instance lock (A..Z=namespace)',
		'NE', 'Library cache pin instance lock (A..Z=namespace)',
		'NF', 'Library cache pin instance lock (A..Z=namespace)',
		'NG', 'Library cache pin instance lock (A..Z=namespace)',
		'NH', 'Library cache pin instance lock (A..Z=namespace)',
		'NI', 'Library cache pin instance lock (A..Z=namespace)',
		'NJ', 'Library cache pin instance lock (A..Z=namespace)',
		'NK', 'Library cache pin instance lock (A..Z=namespace)',
		'NL', 'Library cache pin instance lock (A..Z=namespace)',
		'NM', 'Library cache pin instance lock (A..Z=namespace)',
		'NN', 'Library cache pin instance lock (A..Z=namespace)',
		'NO', 'Library cache pin instance lock (A..Z=namespace)',
		'NP', 'Library cache pin instance lock (A..Z=namespace)',
		'NQ', 'Library cache pin instance lock (A..Z=namespace)',
		'NR', 'Library cache pin instance lock (A..Z=namespace)',
		'NS', 'Library cache pin instance lock (A..Z=namespace)',
		'NT', 'Library cache pin instance lock (A..Z=namespace)',
		'NU', 'Library cache pin instance lock (A..Z=namespace)',
		'NV', 'Library cache pin instance lock (A..Z=namespace)',
		'NW', 'Library cache pin instance lock (A..Z=namespace)',
		'NX', 'Library cache pin instance lock (A..Z=namespace)',
		'NY', 'Library cache pin instance lock (A..Z=namespace)',
		'NZ', 'Library cache pin instance lock (A..Z=namespace)',
		'PF', 'Password File lock',
		'PI', 'Parallel operation locks',
		'PS', 'Parallel operation locks',
		'PR', 'Process startup lock',
		'QA','Row cache instance lock (A..Z=cache)',
		'QB','Row cache instance lock (A..Z=cache)',
		'QC','Row cache instance lock (A..Z=cache)',
		'QD','Row cache instance lock (A..Z=cache)',
		'QE','Row cache instance lock (A..Z=cache)',
		'QF','Row cache instance lock (A..Z=cache)',
		'QG','Row cache instance lock (A..Z=cache)',
		'QH','Row cache instance lock (A..Z=cache)',
		'QI','Row cache instance lock (A..Z=cache)',
		'QJ','Row cache instance lock (A..Z=cache)',
		'QK','Row cache instance lock (A..Z=cache)',
		'QL','Row cache instance lock (A..Z=cache)',
		'QM','Row cache instance lock (A..Z=cache)',
		'QN','Row cache instance lock (A..Z=cache)',
		'QP','Row cache instance lock (A..Z=cache)',
		'QQ','Row cache instance lock (A..Z=cache)',
		'QR','Row cache instance lock (A..Z=cache)',
		'QS','Row cache instance lock (A..Z=cache)',
		'QT','Row cache instance lock (A..Z=cache)',
		'QU','Row cache instance lock (A..Z=cache)',
		'QV','Row cache instance lock (A..Z=cache)',
		'QW','Row cache instance lock (A..Z=cache)',
		'QX','Row cache instance lock (A..Z=cache)',
		'QY','Row cache instance lock (A..Z=cache)',
		'QZ','Row cache instance lock (A..Z=cache)',
		'RT', 'Redo thread global enqueue lock',
		'SC', 'System commit number instance lock',
		'SM', 'SMON lock',
		'SN', 'Sequence number instance lock',
		'SQ', 'Sequence number enqueue lock',
		'SS', 'Sort segment locks',
		'ST', 'Space transaction enqueue lock',
		'SV', 'Sequence number value lock',
		'TA', 'Generic enqueue lock',
		'TS', 'Temporary segment enqueue lock (ID2=0)',
		'TS', 'New block allocation enqueue lock (ID2=1)',
		'TT', 'Temporary table enqueue lock',
		'UN', 'User name lock',
		'US', 'Undo segment DDL lock',
		'WL', 'Being-written redo log instance lock',
		b.type
	) lock_type,
	decode
	(
		b.lmode,
		0, 'None',           /* Mon Lock equivalent */
		1, 'Null',           /* N */
		2, 'Row-S (SS)',     /* L */
		3, 'Row-X (SX)',     /* R */
		4, 'Share',          /* S */
		5, 'S/Row-X (SRX)',  /* C */
		6, 'Exclusive',      /* X */
		to_char(b.lmode)
	) mode_held,
	decode
	(
		b.request,
		0, 'None',           /* Mon Lock equivalent */
		1, 'Null',           /* N */
		2, 'Row-S (SS)',     /* L */
		3, 'Row-X (SX)',     /* R */
		4, 'Share',          /* S */
		5, 'S/Row-X (SSX)',  /* C */
		6, 'Exclusive',      /* X */
		to_char(b.request)
	) mode_requested
from
	GV$lock b
	,GV$session c
	,sys.user$ u
	,sys.obj$ o
	,( select * from sys.dba_waiters) lock_blocker
	,( select * from sys.dba_waiters) lock_waiter
where
b.sid = c.sid
and u.user# = c.user#
and o.obj#(+) = b.id1
and lock_blocker.waiting_session(+) = c.sid
and lock_waiter.holding_session(+) = c.sid
and c.username != 'SYS'
order by kaddr, lockwait
/
```
</details>

### sid_from_ospid.sql

Source: [`sid_from_ospid.sql`](DB_Scripts/sid_from_ospid.sql)

Sid from ospid: It reads Oracle session information to show who is connected and what a session is doing.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
col sid format 999999
col username format a20
col osuser format a15
select b.spid,a.sid, a.serial#,a.username, a.osuser
from v$session a, v$process b
where a.paddr= b.addr
and b.spid='&spid'
order by b.spid;
```
</details>

### Top_10_Active_Sessions.sql

Source: [`Top_10_Active_Sessions.sql`](DB_Scripts/Top_10_Active_Sessions.sql)

Top 10 Active Sessions: It reads Oracle session information to show who is connected and what a session is doing.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
col osuser format a10 trunc
col LastCallET format 99,999
col sid format 9999
col spid formar 999999
col username format a10 trunc
col uprogram format a25 trunc
col machine format a10 trunc
set linesize 132
set verify off
select * from (
select to_char(s.logon_time, ‘mm/dd hh:mi:ssAM’) loggedon,
s.sid, s.status,
floor(last_call_et/60) “LastCallET”,
s.username, s.osuser,
p.spid, s.module || ‘ – ‘ || s.program uprogram,
s.machine, s.sql_hash_value
from v$session s, v$process p
where p.addr = s.paddr
and s.type = ‘USER’
and module is not null
and s.status = ‘ACTIVE’
order by 4 desc)
where rownum < 11;
```
</details>

## Objects, Tables, and Statistics

```mermaid
flowchart LR
    A[Database objects] --> B[Script checks size / indexes / stats]
    B --> C[Find unused or inefficient objects]
    C --> D[Rebuild, gather, or repartition]
    D --> E[Retest performance]
```

| Script | Simple purpose |
|---|---|
| [`Column Usage.sql`](#column-usagesql) | Column Usage: It runs Oracle queries and presents the requested database information in a result table. |
| [`DDL OBJECTS.sql`](#ddl-objectssql) | Finds DDL information for database objects. |
| [`DDL SCHEMAS.sql`](#ddl-schemassql) | Collects object information for database schemas. |
| [`Gather Statistics.sql`](#gather-statisticssql) | Shows or generates commands to collect optimizer statistics. |
| [`ind.sql`](#indsql) | Ind: It runs Oracle queries and presents the requested database information in a result table. |
| [`Index.sql`](#indexsql) | Index: It reads Oracle storage metadata to show space usage or object size. |
| [`inittranstable.sql`](#inittranstablesql) | Inittranstable: It reads object metadata to show table or index details. |
| [`objects.sql`](#objectssql) | Objects: It runs Oracle queries and presents the requested database information in a result table. |
| [`partitions_expimp_stats.sql`](#partitionsexpimpstatssql) | Partitions expimp stats: It contains Oracle administration commands or queries for this database task. |
| [`schema_details.sql`](#schemadetailssql) | Schema details: It runs Oracle queries and presents the requested database information in a result table. |
| [`Stale Stats.sql`](#stale-statssql) | Stale Stats: It contains Oracle administration commands or queries for this database task. |
| [`stale_stats.sql`](#stalestatssql) | Stale stats: It reads object metadata to show table or index details. |
| [`Statistics.sql`](#statisticssql) | Statistics: It runs Oracle queries and presents the requested database information in a result table. |
| [`Statistics.sql.bak`](#statisticssqlbak) | Statistics.sql: It runs Oracle queries and presents the requested database information in a result table. |
| [`tablestats.sql`](#tablestatssql) | Tablestats: It runs Oracle queries and presents the requested database information in a result table. |
| [`tabsize.sql`](#tabsizesql) | Tabsize: It reads Oracle storage metadata to show space usage or object size. |
| [`Track_DB_USAGE.sql`](#trackdbusagesql) | Track DB USAGE: It runs Oracle queries and presents the requested database information in a result table. |

### Column Usage.sql

Source: [`Column Usage.sql`](DB_Scripts/Column%20Usage.sql)

Column Usage: It runs Oracle queries and presents the requested database information in a result table.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
col table_name for a20
col column_name for a20
select a.tablE_name,a.column_name, b.EQUALITY_PREDS,b.EQUIJOIN_PREds,b.RANGE_PREDS,b.LIKE_PREDS,b.NULL_PREDS from dba_tab_columns a, sys.col_usage$ b,dba_objects c where a.COLUMN_ID=b.intcol# and c.object_id=b.obj# and c.object_name=a.table_name and c.owner = a.owner and c.object_name='&table_name' and c.owner='&owner';



set linesi 190
set verify off
col histogram format a15
col low_value format a20
col high_value format a20
col column_name format a30
set pagesi 0
set echo off
select COLUMN_NAME,NUM_DISTINCT,LOW_VALUE,HIGH_VALUE,DENSITY,NUM_NULLS,histogram from DBA_TAB_COL_STATISTICS where table_name=upper('&table_name') and owner=nvl(upper('&owner'),'BOOKER');
```
</details>

### DDL OBJECTS.sql

Source: [`DDL OBJECTS.sql`](DB_Scripts/DDL%20OBJECTS.sql)

Finds DDL information for database objects.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql

SELECT 'SELECT dbms_metadata.get_ddl(''DB_LINK'',''' || db_link || ''',''' || owner || ''') FROM dual;' 
FROM dba_db_links WHERE db_link  IN ('DB_LINK1', 'DB_LINK2','DB_LINK3');

select dbms_metadata.get_ddl('TABLE','&Table_Name','&Schema') from dual;
select dbms_metadata.get_ddl('INDEX','&Index_Name','&Schema') from dual;

SELECT DBMS_METADATA.get_ddl('CONSTRAINT', '&constraint_name', '&owner') from dual;


SELECT dbms_metadata.get_ddl('ENABLGLB', '&job_name', '&owner') FROM DUAL;
SELECT dbms_metadata.get_ddl('ENABLGLB', '&program_name', '&owner') FROM DUAL;
SELECT dbms_metadata.get_ddl('TABLE', '&table_name', '&owner') FROM DUAL;
SELECT dbms_metadata.get_ddl('VIEW', '&view_name', '&owner') FROM DUAL;
SELECT dbms_metadata.get_ddl('MATERIALIZED_VIEW', '&MVIEW_NAME', '&OWNER_NAME')  FROM DUAL;

SELECT dbms_metadata.get_ddl('PACKAGE', '&pkg_name', '&owner') FROM DUAL; 
SELECT dbms_metadata.get_ddl('PROCEDURE', '&proc_name', '&owner') FROM DUAL; 

SELECT dbms_metadata.get_ddl('TYPE', 'type_name', '&owner') FROM DUAL;
```
</details>

### DDL SCHEMAS.sql

Source: [`DDL SCHEMAS.sql`](DB_Scripts/DDL%20SCHEMAS.sql)

Collects object information for database schemas.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql

Vi Schema.sql (create sqlfile and execute)

set long 20000 longchunksize 20000 pagesize 0 linesize 1000 feedback off verify off trimspool on
column ddl format a1000

begin
dbms_metadata.set_transform_param (dbms_metadata.session_transform, ‘SQL’, true);
dbms_metadata.set_transform_param (dbms_metadata.session_transform, ‘XYZ’, true);
end;
/

variable v_username VARCHAR2(30);

exec:v_username := upper(‘&1’);

select dbms_metadata.get_ddl(‘USER’, u.username) AS ddl
from dba_users u
where u.username = :v_username
union all
select dbms_metadata.get_granted_ddl(‘TABLESPACE_QUOTA’, tq.username) AS ddl
from dba_ts_quotas tq
where tq.username = :v_username
and rownum = 1
union all
select dbms_metadata.get_granted_ddl(‘ROLE_GRANT’, rp.grantee) AS ddl
from dba_role_privs rp
where rp.grantee = :v_username
and rownum = 1
union all
select dbms_metadata.get_granted_ddl(‘SYSTEM_GRANT’, sp.grantee) AS ddl
from dba_sys_privs sp
where sp.grantee = :v_username
and rownum = 1
union all
select dbms_metadata.get_granted_ddl(‘OBJECT_GRANT’, tp.grantee) AS ddl
from dba_tab_privs tp
where tp.grantee = :v_username
and rownum = 1
union all
select dbms_metadata.get_granted_ddl(‘DEFAULT_ROLE’, rp.grantee) AS ddl
from dba_role_privs rp
where rp.grantee = :v_username
and rp.default_role = ‘YES’
and rownum = 1
union all
select to_clob(‘/* Start profile creation script in case they are missing’) AS ddl
from dba_users u
where u.username = :v_username
and u.profile <> ‘DEFAULT’
and rownum = 1
union all
select dbms_metadata.get_ddl(‘PROFILE’, u.profile) AS ddl
from dba_users u
where u.username = :v_username
and u.profile <> ‘DEFAULT’
union all
select to_clob(‘End profile creation script */’) AS ddl
from dba_users u
where u.username = :v_username
and u.profile <> ‘DEFAULT’
and rownum = 1
/

set linesize 80 pagesize 14 feedback on trimspool on verify on
```
</details>

### Gather Statistics.sql

Source: [`Gather Statistics.sql`](DB_Scripts/Gather%20Statistics.sql)

Shows or generates commands to collect optimizer statistics.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
BEGIN
DBMS_STATS.GATHER_TABLE_STATS (
ownname => 'SCOTT',
tabname => 'TEST',
cascade => true, ---- For collecting stats for respective indexes
method_opt=>'for all indexed columns size 1',
granularity => 'ALL',
estimate_percent =>dbms_stats.auto_sample_size,
degree => 8);
END;
/

-- For a single table partition

BEGIN
DBMS_STATS.GATHER_TABLE_STATS (
ownname => 'SCOTT',
tabname => 'TEST', --- TABLE NAME
partname => 'TEST_JAN2016' --- PARTITOIN NAME
method_opt=>'for all indexed columns size 1',
GRANULARITY => 'APPROX_GLOBAL AND PARTITION',
degree => 8);
END;
/




-- for schema
Begin
dbms_stats.gather_schema_stats(
ownname => 'SCOTT', --- schema name
options => 'GATHER AUTO',
estimate_percent => dbms_stats.auto_sample_size,
method_opt => 'for all columns size repeat',
degree => 24
);
END;
/
```
</details>

### ind.sql

Source: [`ind.sql`](DB_Scripts/ind.sql)

Ind: It runs Oracle queries and presents the requested database information in a result table.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql


col index_owner for a20
col table_name for a20
col index_name for a40
col column_name for a20
Select index_owner, table_name, index_name, column_name
FROM dba_ind_columns
where index_owner in ('ARADMIN','SYS')
AND table_name='&table';
```
</details>

### Index.sql

Source: [`Index.sql`](DB_Scripts/Index.sql)

Index: It reads Oracle storage metadata to show space usage or object size.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
set lin 190
col owner for a8
set pagesi 0
col segment_name for a30 head "INDEX_NAME"
col TABLESPACE_NAME for a20
col index_type for a10
col siz for 9999999
col column_name for a28
set verify off
column col_pos for 9999999
undef owner_name
undef tab_name
break on owner on segment_name on uniqueness on partitioned on index_type on status on tablespace_name on tot_size_mb 
set head on
select a.OWNER ,SEGMENT_NAME,b.uniqueness,b.partitioned,b.index_type,b.status,TABLESPACE_NAME,sum(BYTES/1024/1024) tot_size_mb,c.column_name ,c.column_position col_pos,b.last_analyzed,decode(VISIBILITY,'VISIBLE','V','INVISIBLE','I') v
  from dba_segments a, (select owner,index_name,index_type,status,last_analyzed,uniqueness,partitioned,VISIBILITY from dba_indexes where table_name=upper('&&tab_name') and table_owner=upper('&OWNER')) b,dba_ind_columns c 
   where segment_name = b.index_name and a.owner=b.owner and b.index_name=c.index_name and b.owner=c.index_owner group by a.OWNER ,SEGMENT_NAME,b.uniqueness,b.partitioned,b.index_type,b.status,TABLESPACE_NAME,c.column_name ,c.column_position,b.last_analyzed,VISIBILITY order by b.partitioned,a.segment_name,col_pos asc;

undef owner_name
undef tab_name
```
</details>

### inittranstable.sql

Source: [`inittranstable.sql`](DB_Scripts/inittranstable.sql)

Inittranstable: It reads object metadata to show table or index details.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
select INI_TRANS,owner from dba_tables where table_name='&table';
```
</details>

### objects.sql

Source: [`objects.sql`](DB_Scripts/objects.sql)

Objects: It runs Oracle queries and presents the requested database information in a result table.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
set linesi 190
col object_name format a32
col object_type format a32
col status format a30
col owner format a10
select owner,object_id,object_name,status from dba_objects where owner=nvl(upper('&owner'),owner) and object_id='&object_id';
```
</details>

### partitions_expimp_stats.sql

Source: [`partitions_expimp_stats.sql`](DB_Scripts/partitions_expimp_stats.sql)

Partitions expimp stats: It contains Oracle administration commands or queries for this database task.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
--- Create staging table to store the statistics data

exec dbms_stats.create_stat_table(ownname => 'SCOTT', stattab => 'STAT_BACKUP',tblspace=>'USERS');

-- Export stats

exec dbms_stats.export_table_stats(ownname=>'SCOTT', tabname=>'EMP', stattab=>'STAT_BACKUP', cascade=>true);

-- Import stats

exec dbms_stats.import_table_stats(ownname=>'SCOTT', tabname=>'EMP', stattab=>'STAT_BACKUP', cascade=>true);
```
</details>

### schema_details.sql

Source: [`schema_details.sql`](DB_Scripts/schema_details.sql)

Schema details: It runs Oracle queries and presents the requested database information in a result table.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
select SCHEMAID,name from aradmin.arschema where SCHEMAID='&tablename';
```
</details>

### Stale Stats.sql

Source: [`Stale Stats.sql`](DB_Scripts/Stale%20Stats.sql)

Stale Stats: It contains Oracle administration commands or queries for this database task.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
SET SERVEROUTPUT ON

DECLARE
	ObjList dbms_stats.ObjectTab;
BEGIN
	dbms_stats.gather_database_stats(objlist => ObjList , options => 'LIST STALE');
	FOR i in ObjList.FIRST..ObjList.LAST
	LOOP
		dbms_output.put_line(rpad(ObjList(i).ownname||'.'||ObjList(i).ObjName,40,' ')||' '||ObjList(i).ObjType||' '||rpad(ObjList(i).partname,30,' ')||Objlist(i).subpartname);
	END LOOP;
END;
/
```
</details>

### stale_stats.sql

Source: [`stale_stats.sql`](DB_Scripts/stale_stats.sql)

Stale stats: It reads object metadata to show table or index details.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
col	 lana		format a14	head 'Last Analyzed'
col	 l		format a01	head 'L'
col	 n		format a01	head 'N'
col	 s		format a01	head 'S'
col	 tname		format a40	head 'Table Name'

with	 lstats as
(
select	 distinct
	 decode(STATTYPE_LOCKED,null,'','x')  	lstat
	,decode(stale_stats,'YES','x')		sstat
	,owner||'.'||table_name			tname
	,to_char(last_analyzed,'YYYYMMDD HH24:MI') lana
from 	 dba_tab_statistics  	
where 	 owner 			not in ('SYS','SYSTEM')
and	 object_type		= 'TABLE'
and	(STATTYPE_LOCKED 	is not null
      or stale_stats		= 'YES')
)
	,nstats as
(
select   decode(last_analyzed,null,'x')		nstat
	,owner||'.'||table_name                 tname
from 	 dba_tables
where    owner                  not in ('SYS','SYSTEM')
)
select 	 nstats.nstat	n
	,lstats.lstat	l
	,lstats.sstat	s
	,lstats.lana	lana
	,lstats.tname	tname
from 	 lstats, nstats
where	 lstats.tname	= nstats.tname (+)
order by 4
;
```
</details>

### Statistics.sql

Source: [`Statistics.sql`](DB_Scripts/Statistics.sql)

Statistics: It runs Oracle queries and presents the requested database information in a result table.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
--- Lock  statistics

EXEC DBMS_STATS.lock_schema_stats('HR');
EXEC DBMS_STATS.lock_table_stats('HR', 'TEST');
EXEC DBMS_STATS.lock_partition_stats('HR', 'TEST', 'TEST_FEB2021');

-- Unlock statistics

EXEC DBMS_STATS.unlock_schema_stats('HR');
EXEC DBMS_STATS.unlock_table_stats('HR', 'TEST');
EXEC DBMS_STATS.unlock_partition_stats('HR', 'TEST', 'TEST_FEB2021');

--- check stats status:

SELECT stattype_locked FROM dba_tab_statistics WHERE table_name = 'TEST' and owner = 'HR';


-- Delete statistics of the complete database


EXEC DBMS_STATS.delete_database_stats;

-- Delete statistics of a single schema

EXEC DBMS_STATS.delete_schema_stats('ENBLGLB');

-- Delete statistics of single tabale
EXEC DBMS_STATS.delete_table_stats('ENBLGLB', 'XYZ');

-- Delete statistics of a column
EXEC DBMS_STATS.delete_column_stats('ENBLGLB', 'XYZ', 'CLASS');

--Delete statistics of an index

EXEC DBMS_STATS.delete_index_stats('ENBLGLB', 'CLASS_IDX');

--Delete dictionary a in db

EXEC DBMS_STATS.delete_dictionary_stats;
```
</details>

### Statistics.sql.bak

Source: [`Statistics.sql.bak`](DB_Scripts/Statistics.sql.bak)

Statistics.sql: It runs Oracle queries and presents the requested database information in a result table.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
--- Lock  statistics

EXEC DBMS_STATS.lock_schema_stats('HR');
EXEC DBMS_STATS.lock_table_stats('HR', 'TEST');
EXEC DBMS_STATS.lock_partition_stats('HR', 'TEST', 'TEST_FEB2021');

-- Unlock statistics

EXEC DBMS_STATS.unlock_schema_stats('HR');
EXEC DBMS_STATS.unlock_table_stats('HR', 'TEST');
EXEC DBMS_STATS.unlock_partition_stats('HR', 'TEST', 'TEST_FEB2021');

--- check stats status:

SELECT stattype_locked FROM dba_tab_statistics WHERE table_name = 'TEST' and owner = 'HR';
```
</details>

### tablestats.sql

Source: [`tablestats.sql`](DB_Scripts/tablestats.sql)

Tablestats: It runs Oracle queries and presents the requested database information in a result table.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
col table_name for a24
col owner for a24
select OWNER,TABLE_NAME,OBJECT_TYPE,NUM_ROWS,LAST_ANALYZED,STALE_STATS from dba_tab_statistics where OWNER='&OWNER' and TABLE_NAME='&Table';
```
</details>

### tabsize.sql

Source: [`tabsize.sql`](DB_Scripts/tabsize.sql)

Tabsize: It reads Oracle storage metadata to show space usage or object size.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql


column owner format a20;
column table_name format a30;
column "SIZE (GB)" format 99999.99;
select * from (select owner, segment_name table_name, bytes/1024/1024/1024 "SIZE (GB)" from dba_segments where segment_type = 'TABLE' and segment_name='&object_name');
```
</details>

### Track_DB_USAGE.sql

Source: [`Track_DB_USAGE.sql`](DB_Scripts/Track_DB_USAGE.sql)

Track DB USAGE: It runs Oracle queries and presents the requested database information in a result table.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
COLUMN name  FORMAT A60
COLUMN detected_usages FORMAT 999999999999

SELECT u1.name,
       u1.detected_usages,
       u1.currently_used,
       u1.version
FROM   dba_feature_usage_statistics u1
WHERE  u1.version = (SELECT MAX(u2.version)
                     FROM   dba_feature_usage_statistics u2
                     WHERE  u2.name = u1.name)
AND    u1.detected_usages > 0
AND    u1.dbid = (SELECT dbid FROM v$database)
ORDER BY name;




DBMS_FEATURE_USAGE_INTERNAL
By default the feature usage view is updated about once per week. You can force the view to be updated by using the DBMS_FEATURE_USAGE_INTERNAL package.

SQL> EXEC DBMS_FEATURE_USAGE_INTERNAL.exec_db_usage_sampling(SYSDATE);

PL/SQL procedure successfully completed.

SQL>
```
</details>

## Links and Administration

```mermaid
flowchart LR
    A[Administrative task] --> B[Collect object, job, or link details]
    B --> C[Choose required action]
    C --> D[Run approved command]
    D --> E[Verify the result]
```

| Script | Simple purpose |
|---|---|
| [`Copy of Privileges.sql`](#copy-of-privilegessql) | Copy of Privileges: It runs Oracle queries and presents the requested database information in a result table. |
| [`DB Link Details.sql`](#db-link-detailssql) | Lists database links and their connection targets. |
| [`Scheduler Job Details.sql`](#scheduler-job-detailssql) | Scheduler Job Details: It reads database scheduler or job metadata to show job status and configuration. |

### Copy of Privileges.sql

Source: [`Copy of Privileges.sql`](DB_Scripts/Copy%20of%20Privileges.sql)

Copy of Privileges: It runs Oracle queries and presents the requested database information in a result table.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
set linesi 190
set verify off
set feedback off
set pagesi 0
accept new prompt "Enter New Username : ";
accept old prompt "Enter Old Username : ";
prompt --;
prompt --System privileges:;
select 'grant '||privilege||' to &new ;' from dba_sys_privs where grantee=upper('&old');
prompt --;
prompt --Object privileges:;
select 'grant '||privilege||' on '||owner||'.'||table_name||' to &new ;'  from dba_tab_privs where grantee=upper('&old') order by table_name;
prompt --;
prompt --Roles granted:;
select 'grant '||granted_role||' to &new ;' from dba_role_privs where grantee=upper('&old');
prompt --;
undef new
undef old
set feedback on
```
</details>

### DB Link Details.sql

Source: [`DB Link Details.sql`](DB_Scripts/DB%20Link%20Details.sql)

Lists database links and their connection targets.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
/*
--	For a scheduler job one can define the owner. The job will run below that schema
--	A scheduler job can run in the current session. This enables us to capture the dbms_output
*/

BEGIN
   FOR f IN (SELECT     *
                 FROM   dba_db_links
                WHERE   owner not in ('PUBLIC') 
           )                                    
   LOOP                                        
      DBMS_SCHEDULER.create_job (              
         job_name     => f.owner || '.DBLINK', 
         job_type     => 'PLSQL_BLOCK',        
         job_action   =>    'DECLARE '
                         || '  X CHAR; '
                         || 'BEGIN '
                         || '  SELECT dummy into x from dual@'
                         || f.db_link
                         || '  ;'
                         || '  DBMS_OUTPUT.put_line('''
                         || f.owner
                         || ' '
                         || f.db_link
                         || ' VALID'');'
                         || 'END ; '
      );

      BEGIN
         DBMS_SCHEDULER.run_job (f.owner || '.DBLINK ', TRUE);
      EXCEPTION
         WHEN OTHERS THEN
            DBMS_OUTPUT.put_line (f.owner || ' ' || f.db_link || ' INVALID (ORA' || SQLCODE || ')');
      END;
      DBMS_SCHEDULER.drop_job (f.owner || ' . DBLINK ');
      
   END LOOP;
END;
/
```
</details>

### Scheduler Job Details.sql

Source: [`Scheduler Job Details.sql`](DB_Scripts/Scheduler%20Job%20Details.sql)

Scheduler Job Details: It reads database scheduler or job metadata to show job status and configuration.

**Simple flow:**

```mermaid
flowchart LR
    A[Start SQL script] --> B[Oracle reads database metadata]
    B --> C[Output result rows or commands]
    C --> D[Review and decide next step]
```

<details>
<summary>View script</summary>

```sql
set line 200

col start_date format a20

col owner format a10
col job_name format a20
col program_name format a20
col enabled format a3 head 'ENA|BLE' 
col start_date format a21 head 'START DATE'
col next_run_date format a21 head 'NEXT RUN DATE'
col last_start_date format a21 head 'LAST START DATE'
col repeat_interval format a15 head 'REPEAT INTERVAL' word_wrapped
col last_run_duration format a14 head 'LAST RUN|DURATION|DD:HH:MM:SS' 
col run_count format 99,999 head 'RUN|COUNT'
col retry_count format 9999 head 'RETRY|COUNT'
col max_runs format 999,999 head 'MAX|RUNS'
col job_action format a15 head 'CODE' word_wrapped

select 
	owner
	, job_name
	--, program_name
	, to_char(cast(start_date as date),'mm/dd/yy-hh24:mi:ss') 
		|| ' ' || extract (timezone_abbr from start_date ) 
		start_date
	--, state
	, case enabled
		when 'TRUE' then 'YES'
		when 'FALSE' then 'NO'
		end enabled
	-- last_run_duration is an interval
	, lpad(nvl(extract (day from last_run_duration ),'00'),2,'0')
		|| ':' || lpad(nvl(extract (hour from last_run_duration ),'00'),2,'0')
		|| ':' || lpad(nvl(extract (minute from last_run_duration ),'00'),2,'0')
		|| ':' || ltrim(to_char(nvl(extract (second from last_run_duration ),0),'09.90'))
		last_run_duration
	, to_char(cast(next_run_date as date),'mm/dd/yy-hh24:mi:ss') 
		|| ' ' || extract (timezone_abbr from next_run_date ) 
		next_run_date
	, to_char(cast(last_start_date as date),'mm/dd/yy-hh24:mi:ss') 
		|| ' ' || extract (timezone_abbr from last_start_date ) 
		last_start_date
	, run_count
	--, max_runs
	, retry_count
	, job_action
	, repeat_interval
	, state
from DBA_SCHEDULER_JOBS

order by owner
/
/
```
</details>

## Backup copy scripts (.bak)

These files are backup copies of scripts already present in the repository. The copies are included here so no file is omitted.

| Backup copy | Related original |
|---|---|
| [`DataGuard Configuration Check Script.sql.bak`](#dataguard-configuration-check-scriptsqlbak) | [`DataGuard Configuration Check Script.sql`](DB_Scripts/DataGuard%20Configuration%20Check%20Script.sql) |
| [`Hugepages Details.sql.bak`](#hugepages-detailssqlbak) | [`Hugepages Details.sql`](DB_Scripts/Hugepages%20Details.sql) |
| [`rman_tablespace_backup.sql.bak`](#rmantablespacebackupsqlbak) | [`rman_tablespace_backup.sql`](DB_Scripts/rman_tablespace_backup.sql) |
| [`Standby Core Collection Script.sql.bak`](#standby-core-collection-scriptsqlbak) | [`Standby Core Collection Script.sql`](DB_Scripts/Standby%20Core%20Collection%20Script.sql) |
| [`StandBy_Important.sql.bak`](#standbyimportantsqlbak) | [`StandBy_Important.sql`](DB_Scripts/StandBy_Important.sql) |
| [`Statistics.sql.bak`](#statisticssqlbak) | [`Statistics.sql`](DB_Scripts/Statistics.sql) |

### DataGuard Configuration Check Script.sql.bak

Source: [`DataGuard Configuration Check Script.sql.bak`](DB_Scripts/DataGuard%20Configuration%20Check%20Script.sql.bak)

A backup copy of an existing DBA script. Compare it with the original before using it because values or commands may differ.

<details>
<summary>View backup copy</summary>

```sql
-- Not my script 
-- Written by Ludovico Caldara
-- Purpose   : Checks the health of a Data Guard configuration on ONE database
-- Run as    : SYSDBA , to execute on each DB in the config 
--             it does not check ALL the DBs in the configuration but only the current one
--             You can use a wrapper to check all the DBs in the configuration 
--             or all the standby instances on a server
-- Limitations: Does not work on RAC environments yet
--              Does not work on 11g databases (tested on 19c)
set serveroutput on
set lines 200
DECLARE
	v_dgconfig BINARY_INTEGER;
	v_num_errors BINARY_INTEGER;
	v_num_warnings BINARY_INTEGER;
	v_apply_lag INTERVAL DAY TO SECOND;
	v_transport_lag INTERVAL DAY TO SECOND;
	v_apply_th INTERVAL DAY TO SECOND;
	v_transport_th INTERVAL DAY TO SECOND;
	v_delay INTERVAL DAY TO SECOND;
	v_delaymins BINARY_INTEGER;
	v_flashback v$database.flashback_on%type;

	CURSOR c_dgconfig IS SELECT piv.*, obj.status FROM (
		SELECT object_id, attribute, value FROM x$drc
			WHERE object_id IN ( SELECT object_id FROM x$drc WHERE attribute = 'DATABASE')
	) drc PIVOT ( MAX ( value ) FOR attribute
		IN (
		'DATABASE' DATABASE ,
		'intended_state' intended_state ,
		'connect_string' connect_string ,
		'enabled' enabled ,
		'role' role ,
		'receive_from' receive_from ,
		'ship_to' ship_to ,
		'FSFOTargetValidity' FSFOTargetValidity
		)
	) piv JOIN x$drc obj ON ( obj.object_id = piv.object_id AND obj.attribute = 'DATABASE' )
	WHERE upper(piv.database)=sys_context('USERENV','DB_UNIQUE_NAME');

	CURSOR c_priconfig IS SELECT piv.*, obj.status FROM (
		SELECT object_id, attribute, value FROM x$drc
			WHERE object_id IN ( SELECT object_id FROM x$drc WHERE attribute = 'DATABASE')
	) drc PIVOT ( MAX ( value ) FOR attribute
		IN (
		'DATABASE' DATABASE ,
		'intended_state' intended_state ,
		'connect_string' connect_string ,
		'enabled' enabled ,
		'role' role ,
		'receive_from' receive_from ,
		'ship_to' ship_to ,
		'FSFOTargetValidity' FSFOTargetValidity
		)
	) piv JOIN x$drc obj ON ( obj.object_id = piv.object_id AND obj.attribute = 'DATABASE' )
	WHERE piv.role='PRIMARY';

	r_dgconfig c_dgconfig%ROWTYPE;
	r_priconfig c_priconfig%ROWTYPE;

	v_open_mode v$database.open_mode%TYPE;

	-- variables for the dbms_drs.do_control
	v_indoc VARCHAR2 ( 4000 );
	v_outdoc VARCHAR2 ( 4000 );
	v_rid NUMBER;
	v_context VARCHAR2(100);
	v_pieceno NUMBER ;
	/* xmltype does not work on mounted databases 
	v_y CLOB;
	v_z XMLTYPE;
	v_xml XMLTYPE;
	*/
	v_status VARCHAR2(100);
	v_error VARCHAR2(100);
	v_p_connect BINARY_INTEGER;
	v_s_connect BINARY_INTEGER;
	v_offline_datafiles BINARY_INTEGER;
	
BEGIN

	v_num_errors := 0;
	v_num_warnings := 0;
	v_p_connect := 0;
	v_s_connect := 0;

	dbms_output.put_line('Checking Data Guard Configuration for '||sys_context('USERENV','DB_UNIQUE_NAME'));
	dbms_output.put_line('--------------------------------------');
	-- get open_mode
	SELECT open_mode INTO v_open_mode FROM v$database;

	-- check if the configuration exists
	SELECT count(*) INTO v_dgconfig FROM x$drc;
	IF v_dgconfig = 0 THEN
		dbms_output.put_line('ERROR: Current database does not have a Data Guard config.');
		v_num_errors := v_num_errors + 1;
		GOTO stop_checks;
	else
		dbms_output.put_line('___OK: Current database has a Data Guard config.');
	END IF;

	-- fetch the current DB config in record
	OPEN c_dgconfig;
	BEGIN
		FETCH c_dgconfig INTO r_dgconfig;
	EXCEPTION
		WHEN NO_DATA_FOUND THEN 
			dbms_output.put_line('ERROR: Current database does not have a Data Guard config.');
			v_num_errors := v_num_errors + 1;
			GOTO stop_checks;
	END;

	-- fetch the primary DB config in record
	OPEN c_priconfig;
	BEGIN
		FETCH c_priconfig INTO r_priconfig;
	EXCEPTION
		WHEN NO_DATA_FOUND THEN 
			dbms_output.put_line('ERROR: There is no primary database in the config?');
			v_num_errors := v_num_errors + 1;
			GOTO stop_checks;
	END;

	-- enabled?
	IF r_dgconfig.enabled = 'YES' THEN
		dbms_output.put_line('___OK: Current database is enabled in Data Guard.');
	ELSE
		dbms_output.put_line('ERROR: Current database is not enabled in Data Guard.');
		v_num_errors := v_num_errors + 1;
	END IF;

	-- status SUCCESS?
	IF r_dgconfig.status = 'SUCCESS' THEN
		dbms_output.put_line('___OK: Data Guard status for the database is: '||r_dgconfig.status);
	ELSE
		dbms_output.put_line('ERROR: Data Guard status for the database is: '||r_dgconfig.status);
		v_num_errors := v_num_errors + 1;
	END IF;

	-- reachability of the primary
	BEGIN
		dbms_drs.CHECK_CONNECT (r_priconfig.database ,r_priconfig.database);
		dbms_output.put_line('___OK: Primary ('||r_priconfig.database||') is reachable.');
		v_p_connect := 1;
	EXCEPTION
		WHEN OTHERS THEN
		dbms_output.put_line('ERROR: Primary ('||r_priconfig.database||') unreachable. Error code ' || SQLCODE || ': ' || SQLERRM);
		v_num_errors := v_num_errors + 1;
	END;

	-- if we are not on the primary, check the current database connectivity as well through the broker
	IF r_priconfig.object_id <> r_dgconfig.object_id THEN
		BEGIN
			dbms_drs.CHECK_CONNECT (r_dgconfig.database ,r_dgconfig.database);
			dbms_output.put_line('___OK: current DB ('||r_dgconfig.database||') is reachable.');
			v_s_connect := 1;
		EXCEPTION
			WHEN OTHERS THEN
			dbms_output.put_line('ERROR: current DB ('||r_dgconfig.database||') unreachable. Error code ' || SQLCODE || ': ' || SQLERRM);
			v_num_errors := v_num_errors + 1;
		END;
	END IF;


	-- we check primary transport only if reachable
	IF v_p_connect = 1 THEN
		-- primary logxpt?
		v_indoc := '<DO_MONITOR version="19.1"><PROPERTY name="LogXptStatus" object_id="'||r_priconfig.object_id||'"/></DO_MONITOR>';
		v_pieceno  := 1;
		dbms_drs.do_control(v_indoc, v_outdoc, v_rid, v_pieceno, v_context);
	
		select regexp_substr(v_outdoc, '(<TD >)([[:alnum:]].*?)(</TD>)',1,3,'i',2) into v_status from dual;

		/* does not work on MOUNTED databases 
		v_y := TO_CLOB ( v_outdoc );
		v_z := XMLType ( v_y );

		select xt.status , xt.error into v_status, v_error from xmltable  ('/TABLE/TR' passing v_z columns 
			status varchar2(100) PATH 'TD[3]',
			error varchar2(100) PATH 'TD[4]'
		) xt ;
		*/

		IF v_status = 'VALID' THEN
			dbms_output.put_line('___OK: LogXptStatus of primary is VALID.');
		ELSE
			dbms_output.put_line('ERROR: LogXptStatus of primary is '||nvl(v_status,'NULL'));
			v_num_errors := v_num_errors + 1;
		END IF;
	END IF;

	-- flashback?
	SELECT flashback_on into v_flashback
	FROM v$database;
	IF v_flashback = 'YES' THEN
		dbms_output.put_line('___OK: Flashback Logging is enabled.');
	ELSE
		dbms_output.put_line('_WARN: Flashback Logging is disabled.');
		v_num_warnings := v_num_warnings + 1;
	END IF;

	-- role?
	IF r_dgconfig.ROLE = 'PRIMARY' THEN
		dbms_output.put_line('___OK: The database is PRIMARY, skipping standby checks.');
		GOTO stop_checks;
	ELSE
		dbms_output.put_line('___OK: The database is STANDBY, executing standby checks.');
	END IF;

	-- intended state?
	IF r_dgconfig.intended_state = 'PHYSICAL-APPLY-ON' THEN
		dbms_output.put_line('___OK: The database intended state is APPLY-ON.');
	ELSIF r_dgconfig.intended_state = 'PHYSICAL-APPLY-READY' THEN
		dbms_output.put_line('_WARN: The database intended state is APPLY-OFF.');
		v_num_warnings := v_num_warnings + 1;
	ELSE
		dbms_output.put_line('ERROR: The database intended state is '||r_dgconfig.intended_state);
		v_num_errors := v_num_errors + 1;
	END IF;

	-- real time apply?
	IF v_open_mode = 'READ ONLY WITH APPLY' THEN
		dbms_output.put_line('_WARN: Real Time Apply is used.');
		v_num_warnings := v_num_warnings + 1;
	ELSIF v_open_mode = 'MOUNTED' THEN
		dbms_output.put_line('___OK: The standby database is mounted.');
	ELSE
		dbms_output.put_line('ERROR: The database open_mode is '||v_open_mode);
		v_num_errors := v_num_errors + 1;
	END IF;
	

	-- offline datafiles?
	BEGIN
		select count(distinct con_id) into v_offline_datafiles from v$recover_file where online_status='OFFLINE' group by con_id;
		dbms_output.put_line('ERROR: There are '||v_offline_datafiles||' OFFLINE datafiles');
		v_num_errors := v_num_errors + 1;
	EXCEPTION WHEN NO_DATA_FOUND THEN
		dbms_output.put_line('___OK: There are no PDBs with OFFLINE datafiles');
	END;

	-- we get the delay as well, so that we can compute the apply threshold in a more intelligent way than the broker...
	v_delaymins := dbms_drs.get_property_obj(r_dgconfig.object_id,'DelayMins');
	v_delay := numtodsinterval(v_delaymins,'minute');

	IF v_delaymins > 0 THEN
		dbms_output.put_line('_WARN: Standby delayed by '||v_delaymins||' minutes.');
		v_num_warnings := v_num_warnings + 1;
	END IF;

	-- apply lag?
	v_apply_th := numtodsinterval(dbms_drs.get_property_obj(r_dgconfig.object_id,'ApplyLagThreshold'),'second');
	BEGIN
		SELECT TO_DSINTERVAL(value) into v_apply_lag FROM v$dataguard_stats WHERE name='apply lag';
		IF v_apply_lag > ( v_apply_th + v_delay ) THEN
			dbms_output.put_line('ERROR: apply lag is '||v_apply_lag);
			v_num_errors := v_num_errors + 1;
		ELSE
			dbms_output.put_line('___OK: apply lag is '||v_apply_lag);
		END IF;
	EXCEPTION WHEN OTHERS THEN
		dbms_output.put_line('ERROR: cannot determine apply lag.');
		v_num_errors := v_num_errors + 1;
	END;


	-- transport lag?
	v_transport_lag := numtodsinterval(dbms_drs.get_property_obj(r_dgconfig.object_id,'TransportLagThreshold'),'second');
	BEGIN
		SELECT TO_DSINTERVAL(value) into v_transport_lag FROM v$dataguard_stats WHERE name='transport lag';
		IF v_transport_lag > v_transport_th THEN
			dbms_output.put_line('ERROR: transport lag is '||v_transport_lag);
			v_num_errors := v_num_errors + 1;
		ELSE
			dbms_output.put_line('___OK: transport lag is '||v_transport_lag);
		END IF;
	EXCEPTION WHEN OTHERS THEN
		dbms_output.put_line('_WARN: cannot determine transport lag.');
		v_num_warnings := v_num_warnings + 1;
	END;
	

	<<stop_checks>>
	
	dbms_output.put_line('--------------------------------------');
	IF v_num_errors > 0 THEN
		dbms_output.put_line('RESULT: ERROR: '||to_char(v_num_errors)||' errors - '||to_char(v_num_warnings)||' warnings');
	ELSIF v_num_warnings > 0 THEN
		dbms_output.put_line('RESULT: _WARN: '||to_char(v_num_errors)||' errors - '||to_char(v_num_warnings)||' warnings');
	ELSE
		dbms_output.put_line('RESULT: ___OK: '||to_char(v_num_errors)||' errors - '||to_char(v_num_warnings)||' warnings');
	END IF;
END;
/
```
</details>

### Hugepages Details.sql.bak

Source: [`Hugepages Details.sql.bak`](DB_Scripts/Hugepages%20Details.sql.bak)

A backup copy of an existing DBA script. Compare it with the original before using it because values or commands may differ.

<details>
<summary>View backup copy</summary>

```sql
#!/bin/bash

KERN=`uname -r | awk -F. '{ printf("%d.%d\n",$1,$2); }'`
HPG_SZ=`grep Hugepagesize /proc/meminfo | awk {'print $2'}`
NUM_PG=1
for SEG_BYTES in `ipcs -m | awk {'print $5'} | grep "[0-9][0-9]*"`
do
   MIN_PG=`echo "$SEG_BYTES/($HPG_SZ*1024)" | bc -q`
   if [ $MIN_PG -gt 0 ]; then
      NUM_PG=`echo "$NUM_PG+$MIN_PG+1" | bc -q`
   fi
done
echo $NUM_PG
case $KERN in
   '2.4') HUGETLB_POOL=`echo "$NUM_PG*$HPG_SZ/1024" | bc -q`;
          echo "Recommended setting: vm.hugetlb_pool = $HUGETLB_POOL" ;;
   '2.6' | '3.8' | '3.10' | '4.1' | '4.14' ) echo "Recommended setting: vm.nr_hugepages = $NUM_PG" ;;
    *) echo "Unrecognized kernel version $KERN. Exiting." ;;
esac
# End
```
</details>

### rman_tablespace_backup.sql.bak

Source: [`rman_tablespace_backup.sql.bak`](DB_Scripts/rman_tablespace_backup.sql.bak)

A backup copy of an existing DBA script. Compare it with the original before using it because values or commands may differ.

<details>
<summary>View backup copy</summary>

```sql
configure controlfile autobackup on;
configure controlfile autobackup format for device type disk to '/archiva/backup/%F';
configure maxsetsize to unlimited;
configure device type disk parallelism 4;
run
{
allocate channel c1 type disk format '/archiva/backup/%I-%Y%M%D-%U' maxpiecesize 3G;
allocate channel c2 type disk format '/archiva/backup/%I-%Y%M%D-%U' maxpiecesize 3G;
backup tablespace USERS,TOOLS;
release channel c1 ;
release channel c2 ;
}
```
</details>

### Standby Core Collection Script.sql.bak

Source: [`Standby Core Collection Script.sql.bak`](DB_Scripts/Standby%20Core%20Collection%20Script.sql.bak)

A backup copy of an existing DBA script. Compare it with the original before using it because values or commands may differ.

<details>
<summary>View backup copy</summary>

```sql
-- NAME: new_dg_psby_diag.sql
--
-- Copyright 2002, Oracle Corporation
--       
-- LAST UPDATED: 02-Sep-2015
--
-- Usage: @new_dg_psby_diag
-- 
-- Not my script
-- Oracle provided script to collect information on standby
-- (Run from sqlplus on PHYSICAL STANDBY, ACTIVE STANDBY as SYS)
--  Doc ID 1577406.1
-- PURPOSE:
--  
--  This script is to be used to assist in the collection of information to help
--  troubleshoot Data Guard issues involving a Physical or Active Standby.
--  
-- DISCLAIMER:
--  
--  This script is provided for educational purposes only. It is NOT   
--  supported by Oracle World Wide Technical Support.  
--  The script has been tested and appears to work as intended.  
--  You should always run new scripts on a test instance initially.  
--
--
-- Script output is as follows:
 
set echo off
set feedback off
column timecol new_value timestamp
column spool_extension new_value suffix
SELECT TO_CHAR(sysdate,'yyyymmdd_hh24mi') timecol, '.html' spool_extension FROM dual;
column output new_value dbname
SELECT value || '_' output FROM v$parameter WHERE name = 'db_unique_name';
spool new_dg_psby_diag_&&dbname&&timestamp&&suffix
set linesize 2000
set pagesize 50000
set numformat 999999999999999
set trim on
set trims on
set markup html on
set markup html entmap off
set feedback on

ALTER SESSION SET nls_date_format = 'DD-MON-YYYY HH24:MI:SS';
SELECT TO_CHAR(sysdate) time FROM dual;

set echo on


-- The following select will give us the generic information about how this standby is setup.
-- The DATABASE_ROLE should be STANDBY as that is what this script is intended to be run on.
-- PLATFORM_ID should match the PLATFORM_ID of the primary or conform to the supported options in
-- Note: 413484.1 Data Guard Support for Heterogeneous Primary and Physical Standbys in Same Data Guard Configuration.
-- FLASHBACK can be YES (recommended) or NO.
-- If PROTECTION_LEVEL is different from PROTECTION_MODE then for some reason the mode listed in PROTECTION_MODE experienced a need to downgrade.
-- Once the error condition has been corrected the PROTECTION_LEVEL should match the PROTECTION_MODE after the next log switch.

SELECT database_role role, name,dbid, db_unique_name, platform_id, open_mode, log_mode, flashback_on, protection_mode, protection_level FROM v$database;

-- FORCE_LOGGING is not mandatory but is recommended.
-- REMOTE_ARCHIVE should be ENABLE.
-- SUPPLEMENTAL_LOG_DATA_PK and SUPPLEMENTAL_LOG_DATA_UI must be enabled if this standby is associated with a primary that has a logical standby.
-- During normal operations it is acceptable for SWITCHOVER_STATUS to be NOT ALLOWED.
-- DATAGUARD_BROKER can be ENABLED (recommended) or DISABLED.
 
column force_logging format a13 tru
column supplemental_log_data_pk format a24 tru
column supplemental_log_data_ui format a24 tru

SELECT force_logging, remote_archive, supplemental_log_data_pk, supplemental_log_data_ui, switchover_status, dataguard_broker  FROM v$database;  

-- Check how many threads are enabled and started for this database. If the number of instances below does not match then not all instances are up.

SELECT thread#, instance, status FROM v$thread;

-- The number of instances returned below is the number currently running.  If it does not match the number returned in Threads above then not all instances are up.
-- VERSION should match the version from the primary database.
-- ARCHIVER can be (STOPPED | STARTED | FAILED). FAILED means that the archiver failed to archive a log last time, but will try again within 5 minutes.
-- LOG_SWITCH_WAIT the ARCHIVE LOG/CLEAR LOG/CHECKPOINT event log switching is waiting for.
-- Note that if ALTER SYSTEM SWITCH LOGFILE is hung, but there is room in the current online redo log, then the value is NULL.

column host_name format a32 wrap

SELECT thread#, instance_name, host_name, version, archiver, log_switch_wait FROM gv$instance ORDER BY thread#;
 
-- Check the number and size of online redo logs on each thread.

SELECT thread#, group#, sequence#, bytes, archived ,status FROM v$log ORDER BY thread#, group#;

-- The following query is run to see if standby redo logs have been created.
-- The standby redo logs should be the same size as the online redo logs.
-- There should be (( # of online logs per thread + 1) * # of threads) standby redo logs.
-- A value of 0 for the thread# means the log has never been allocated.

SELECT thread#, group#, sequence#, bytes, archived, status FROM v$standby_log order by thread#, group#;

-- This query produces a list of defined archive destinations.
-- It shows if they are enabled, what process is servicing that destination, if the destination is local or remote, and if remote what the current mount ID is.
-- For a physical standby we should have at least one remote destination that points the primary set.
 
column destination format a35 wrap
column process format a7
column ID format 99
column mid format 99
 
SELECT thread#, dest_id, destination, gvad.status, target, schedule, process, mountid mid FROM gv$archive_dest gvad, gv$instance gvi WHERE gvad.inst_id = gvi.inst_id AND destination is NOT NULL ORDER BY thread#, dest_id;
 
-- If the protection mode of the standby is set to anything higher than max performance then we need to make sure the remote destination that points to the primary is set with the correct options else we will have issues during switchover.
 
set numwidth 8
column archiver format a8
column ID format 99
column error format a55 wrap

SELECT thread#, dest_id, gvad.archiver, transmit_mode, affirm, async_blocks, net_timeout, delay_mins, reopen_secs reopen, register, binding FROM gv$archive_dest gvad, gv$instance gvi WHERE gvad.inst_id = gvi.inst_id AND destination is NOT NULL ORDER BY thread#, dest_id;
 
-- The following select will show any errors that occured the last time an attempt to archive to the destination was attempted.
-- If ERROR is blank and status is VALID then the archive completed correctly.

SELECT thread#, dest_id, gvad.status, error FROM gv$archive_dest gvad, gv$instance gvi WHERE gvad.inst_id = gvi.inst_id AND destination is NOT NULL ORDER BY thread#, dest_id;
 
-- The query below will determine if any error conditions have been reached by querying the v$dataguard_status view (view only available in 9.2.0 and above).
 
column message format a80

SELECT timestamp, gvi.thread#, message FROM gv$dataguard_status gvds, gv$instance gvi WHERE gvds.inst_id = gvi.inst_id AND severity in ('Error','Fatal') ORDER BY timestamp, thread#;
 
-- Query gv$managed_standby to see the status of processes involved in the shipping redo on this system.
-- Does not include processes needed to apply redo.
 
SELECT thread#, process, pid, status, client_process, client_pid, sequence#, block#, active_agents, known_agents FROM gv$managed_standby ORDER BY thread#, process;

-- Verify the last sequence# received and the last sequence# applied to standby database.

SELECT al.thrd "Thread", almax "Last Seq Received", lhmax "Last Seq Applied" FROM (select thread# thrd, MAX(sequence#) almax FROM v$archived_log WHERE resetlogs_change#=(SELECT resetlogs_change# FROM v$database) GROUP BY thread#) al, (SELECT thread# thrd, MAX(sequence#) lhmax FROM v$log_history WHERE resetlogs_change#=(SELECT resetlogs_change# FROM v$database) GROUP BY thread#) lh WHERE al.thrd = lh.thrd;

-- Check the transport lag and apply lag from the V$DATAGUARD_STATS view.  This is only relevant when LGWR log transport and real time apply are in use.

SELECT * FROM v$dataguard_stats WHERE name LIKE '%lag%';

-- Check how often and how far the apply lags.

SELECT name, time, unit, count, TO_DATE(last_time_updated, 'MM/DD/YYYY HH24:MI:SS') FROM v$standby_event_histogram ORDER BY unit DESC, time;

-- The V$ARCHIVE_GAP fixed view on a physical standby database only returns the next gap that is currently blocking redo apply from continuing.
-- After resolving the identified gap and starting redo apply, query the V$ARCHIVE_GAP fixed view again on the physical standby database to determine the next gap sequence, if there is one.

SELECT * FROM v$archive_gap;

-- Non-default init parameters.
-- For a RAC DB Thread# = * means the value is the same for all threads (SID=*)
-- Threads with different values are shown with their individual thread# and values.

column num noprint

SELECT num, '*' "THREAD#", name, value FROM v$PARAMETER WHERE NUM IN (SELECT num FROM v$parameter WHERE (isdefault = 'FALSE' OR ismodified <> 'FALSE') AND name NOT LIKE 'nls%'
MINUS
SELECT num FROM gv$parameter gvp, gv$instance gvi WHERE num IN (SELECT DISTINCT gvpa.num FROM gv$parameter gvpa, gv$parameter gvpb WHERE gvpa.num = gvpb.num AND  gvpa.value <> gvpb.value AND (gvpa.isdefault = 'FALSE' OR gvpa.ismodified <> 'FALSE') AND gvpa.name NOT LIKE 'nls%') AND gvi.inst_id = gvp.inst_id  AND (gvp.isdefault = 'FALSE' OR gvp.ismodified <> 'FALSE') AND gvp.name NOT LIKE 'nls%')
UNION
SELECT num, TO_CHAR(thread#) "THREAD#", name, value FROM gv$parameter gvp, gv$instance gvi WHERE num IN (SELECT DISTINCT gvpa.num FROM gv$parameter gvpa, gv$parameter gvpb WHERE gvpa.num = gvpb.num AND gvpa.value <> gvpb.value AND (gvpa.isdefault = 'FALSE' OR gvpa.ismodified <> 'FALSE') AND gvp.name NOT LIKE 'nls%') AND gvi.inst_id = gvp.inst_id  AND (gvp.isdefault = 'FALSE' OR gvp.ismodified <> 'FALSE') AND gvp.name NOT LIKE 'nls%' ORDER BY 1, 2;

spool off
set markup html off entmap on
set echo on
```
</details>

### StandBy_Important.sql.bak

Source: [`StandBy_Important.sql.bak`](DB_Scripts/StandBy_Important.sql.bak)

A backup copy of an existing DBA script. Compare it with the original before using it because values or commands may differ.

<details>
<summary>View backup copy</summary>

```sql
-- Find which logs were applied in the last day
 SELECT SEQUENCE#, to_char(FIRST_TIME,'hh24:mi:ss dd/mm/yyyy'), to_char(NEXT_TIME,'hh24:mi:ss dd/mm/yyyy'),APPLIED FROM V$ARCHIVED_LOG where next_time>sysdate-1 ORDER BY SEQUENCE# ;


-- Find last applied log
  select to_char(max(FIRST_TIME),'hh24:mi:ss dd/mm/yyyy') FROM V$ARCHIVED_LOG where applied='YES';
 
-- What are the managed standby processes doing?
  SELECT PROCESS, STATUS, THREAD#, SEQUENCE#, BLOCK#, BLOCKS FROM V$MANAGED_STANDBY;
 
-- Are we on production or standby?
 SELECT DATABASE_ROLE, DB_UNIQUE_NAME INSTANCE, OPEN_MODE, PROTECTION_MODE, PROTECTION_LEVEL, SWITCHOVER_STATUS FROM V$DATABASE;
 
-- Check for errors
 SELECT MESSAGE FROM V$DATAGUARD_STATUS;
 
-- Check that the DB was openned correctly 
 SELECT RECOVERY_MODE FROM V$ARCHIVE_DEST_STATUS;

-- important lag statistics
 select * from v$dataguard_stats;


 -- configure log shipping on primary
alter system set log_archive_dest_3='SERVICE=DEVPCOMB LGWR ASYNC VALID_FOR=(ONLINE_LOGFILES, PRIMARY_ROLE) DB_UNIQUE_NAME=DEVPCOMB';
alter system set log_archive_dest_state_3='enable';


-- stopping and starting managed recovery on standby
alter database recover managed standby database cancel;
alter database recover managed standby database disconnect;
ALTER DATABASE RECOVER MANAGED STANDBY DATABASE USING CURRENT LOGFILE disconnect;


-- Manually register an archive log on standby
alter database register physical logfile '<fullpath/filename>';

-- Check if standby logs are configured right
set lines 100 pages 999
col member format a70
select	st.group#
,	st.sequence#
,	ceil(st.bytes / 1048576) mb
,	lf.member
from	v$standby_log	st
,	v$logfile	lf
where	st.group# = lf.group#
/



-- Gap Check

set linesize 400 pagesize 400
select inst_id,process, status, thread#, sequence#, block#, blocks from gv$managed_standby where process='MRP0';
select a.thread#, (select max (sequence#) from v$archived_log where archived='YES' and thread#=a.thread#) archived,max(a.sequence#) applied, (select max(sequence#) from v$archived_log where archived='YES' and thread#=a.thread#)-max(a.sequence#)gap
from v$archived_log a where a.applied='YES' group by a.thread# order by thread#;
```
</details>

### Statistics.sql.bak

Source: [`Statistics.sql.bak`](DB_Scripts/Statistics.sql.bak)

A backup copy of an existing DBA script. Compare it with the original before using it because values or commands may differ.

<details>
<summary>View backup copy</summary>

```sql
--- Lock  statistics

EXEC DBMS_STATS.lock_schema_stats('HR');
EXEC DBMS_STATS.lock_table_stats('HR', 'TEST');
EXEC DBMS_STATS.lock_partition_stats('HR', 'TEST', 'TEST_FEB2021');

-- Unlock statistics

EXEC DBMS_STATS.unlock_schema_stats('HR');
EXEC DBMS_STATS.unlock_table_stats('HR', 'TEST');
EXEC DBMS_STATS.unlock_partition_stats('HR', 'TEST', 'TEST_FEB2021');

--- check stats status:

SELECT stattype_locked FROM dba_tab_statistics WHERE table_name = 'TEST' and owner = 'HR';
```
</details>

## Complete file index

| File | Format | Size |
|---|---:|---:|
| [`abc.sql`](DB_Scripts/abc.sql) | SQL | 4 bytes |
| [`Active session from lastest ASH.sql`](DB_Scripts/Active%20session%20from%20lastest%20ASH.sql) | SQL | 3,295 bytes |
| [`active.sql`](DB_Scripts/active.sql) | SQL | 2,613 bytes |
| [`Active_Sessions_Details.sql`](DB_Scripts/Active_Sessions_Details.sql) | SQL | 534 bytes |
| [`Archive Generation per hour.sql`](DB_Scripts/Archive%20Generation%20per%20hour.sql) | SQL | 4,283 bytes |
| [`Archive log count of the day.txt`](DB_Scripts/Archive%20log%20count%20of%20the%20day.txt) | TXT | 82 bytes |
| [`Archive log generation details Day-wise.txt`](DB_Scripts/Archive%20log%20generation%20details%20Day-wise.txt) | TXT | 173 bytes |
| [`as.sql`](DB_Scripts/as.sql) | SQL | 706 bytes |
| [`ASM Usage.sql`](DB_Scripts/ASM%20Usage.sql) | SQL | 1,388 bytes |
| [`asmspace.sql`](DB_Scripts/asmspace.sql) | SQL | 133 bytes |
| [`AWR Retention.sql`](DB_Scripts/AWR%20Retention.sql) | SQL | 372 bytes |
| [`awr_plan.sql`](DB_Scripts/awr_plan.sql) | SQL | 72 bytes |
| [`BACKUP COMMANDS.txt`](DB_Scripts/BACKUP%20COMMANDS.txt) | TXT | 1,394 bytes |
| [`bestplan.sql`](DB_Scripts/bestplan.sql) | SQL | 1,652 bytes |
| [`Change Max availabilty to max performance.txt`](DB_Scripts/Change%20Max%20availabilty%20to%20max%20performance.txt) | TXT | 459 bytes |
| [`Check_SGA_Usage.sql`](DB_Scripts/Check_SGA_Usage.sql) | SQL | 305 bytes |
| [`Check_Standby_Gap.sql`](DB_Scripts/Check_Standby_Gap.sql) | SQL | 1,665 bytes |
| [`coe_xfr_sql_profile.sql`](DB_Scripts/coe_xfr_sql_profile.sql) | SQL | 18,557 bytes |
| [`Column Usage.sql`](DB_Scripts/Column%20Usage.sql) | SQL | 718 bytes |
| [`Copy of Privileges.sql`](DB_Scripts/Copy%20of%20Privileges.sql) | SQL | 632 bytes |
| [`CPU Usage.sql`](DB_Scripts/CPU%20Usage.sql) | SQL | 682 bytes |
| [`CREATE CONTROL FILE SCRIPT.txt`](DB_Scripts/CREATE%20CONTROL%20FILE%20SCRIPT.txt) | TXT | 1,266 bytes |
| [`Cursor Flush.sql`](DB_Scripts/Cursor%20Flush.sql) | SQL | 368 bytes |
| [`DATABASE cpu uses for specific session.txt`](DB_Scripts/DATABASE%20cpu%20uses%20for%20specific%20session.txt) | TXT | 598 bytes |
| [`DATABASE SIZE , USED, FREE.txt`](DB_Scripts/DATABASE%20SIZE%20,%20USED,%20FREE.txt) | TXT | 527 bytes |
| [`DataGuard Configuration Check Script.sql`](DB_Scripts/DataGuard%20Configuration%20Check%20Script.sql) | SQL | 10,301 bytes |
| [`DataGuard Configuration Check Script.sql.bak`](DB_Scripts/DataGuard%20Configuration%20Check%20Script.sql.bak) | BAK | 10,319 bytes |
| [`Datapump Monitoring.sql`](DB_Scripts/Datapump%20Monitoring.sql) | SQL | 1,048 bytes |
| [`Datapump Script.sql`](DB_Scripts/Datapump%20Script.sql) | SQL | 633 bytes |
| [`DB Diagnostic.sql`](DB_Scripts/DB%20Diagnostic.sql) | SQL | 26,672 bytes |
| [`DB Growth Monthly.sql`](DB_Scripts/DB%20Growth%20Monthly.sql) | SQL | 256 bytes |
| [`DB Link Details.sql`](DB_Scripts/DB%20Link%20Details.sql) | SQL | 1,358 bytes |
| [`DB Server Details.sql`](DB_Scripts/DB%20Server%20Details.sql) | SQL | 3,869 bytes |
| [`DB Time.sql`](DB_Scripts/DB%20Time.sql) | SQL | 1,444 bytes |
| [`dba_hist_snapshot.sql`](DB_Scripts/dba_hist_snapshot.sql) | SQL | 1,381 bytes |
| [`DDL OBJECTS.sql`](DB_Scripts/DDL%20OBJECTS.sql) | SQL | 1,030 bytes |
| [`DDL SCHEMAS.sql`](DB_Scripts/DDL%20SCHEMAS.sql) | SQL | 1,912 bytes |
| [`directpathreadtemp.sql`](DB_Scripts/directpathreadtemp.sql) | SQL | 104 bytes |
| [`dplan.sql`](DB_Scripts/dplan.sql) | SQL | 98 bytes |
| [`dplanawr.sql`](DB_Scripts/dplanawr.sql) | SQL | 137 bytes |
| [`event.sql`](DB_Scripts/event.sql) | SQL | 201 bytes |
| [`Find active sessions in oracle database.txt`](DB_Scripts/Find%20active%20sessions%20in%20oracle%20database.txt) | TXT | 744 bytes |
| [`find current running sql.txt`](DB_Scripts/find%20current%20running%20sql.txt) | TXT | 291 bytes |
| [`Find SQL.sql`](DB_Scripts/Find%20SQL.sql) | SQL | 464 bytes |
| [`Find waitevents in database.txt`](DB_Scripts/Find%20waitevents%20in%20database.txt) | TXT | 423 bytes |
| [`frag.sql`](DB_Scripts/frag.sql) | SQL | 425 bytes |
| [`fragment.sql`](DB_Scripts/fragment.sql) | SQL | 422 bytes |
| [`fragment1.sql`](DB_Scripts/fragment1.sql) | SQL | 167 bytes |
| [`Gather Statistics.sql`](DB_Scripts/Gather%20Statistics.sql) | SQL | 800 bytes |
| [`getbinds-sqlid.sql`](DB_Scripts/getbinds-sqlid.sql) | SQL | 1,866 bytes |
| [`GG STOP START SCRIPT EVERY 6 HRS FOR CRON.txt`](DB_Scripts/GG%20STOP%20START%20SCRIPT%20EVERY%206%20HRS%20FOR%20CRON.txt) | TXT | 588 bytes |
| [`How to check FRA location utilization in.txt`](DB_Scripts/How%20to%20check%20FRA%20location%20utilization%20in.txt) | TXT | 372 bytes |
| [`How to find memory used by Oracle.txt`](DB_Scripts/How%20to%20find%20memory%20used%20by%20Oracle.txt) | TXT | 298 bytes |
| [`Hugepages Details.sql`](DB_Scripts/Hugepages%20Details.sql) | SQL | 687 bytes |
| [`Hugepages Details.sql.bak`](DB_Scripts/Hugepages%20Details.sql.bak) | BAK | 686 bytes |
| [`ind.sql`](DB_Scripts/ind.sql) | SQL | 237 bytes |
| [`Index Fragmentation.sql`](DB_Scripts/Index%20Fragmentation.sql) | SQL | 3,393 bytes |
| [`Index.sql`](DB_Scripts/Index.sql) | SQL | 1,194 bytes |
| [`inittranstable.sql`](DB_Scripts/inittranstable.sql) | SQL | 66 bytes |
| [`lastanal.sql`](DB_Scripts/lastanal.sql) | SQL | 186 bytes |
| [`Latch Details.sql`](DB_Scripts/Latch%20Details.sql) | SQL | 451 bytes |
| [`Library Cache Locks.sql`](DB_Scripts/Library%20Cache%20Locks.sql) | SQL | 1,536 bytes |
| [`lock1.sql`](DB_Scripts/lock1.sql) | SQL | 361 bytes |
| [`lock_resource1.sql`](DB_Scripts/lock_resource1.sql) | SQL | 296 bytes |
| [`log_mining_steps.txt`](DB_Scripts/log_mining_steps.txt) | TXT | 1,586 bytes |
| [`objects.sql`](DB_Scripts/objects.sql) | SQL | 238 bytes |
| [`Oracle License Details.sql`](DB_Scripts/Oracle%20License%20Details.sql) | SQL | 666 bytes |
| [`ospid.sql`](DB_Scripts/ospid.sql) | SQL | 240 bytes |
| [`partitions_expimp_stats.sql`](DB_Scripts/partitions_expimp_stats.sql) | SQL | 407 bytes |
| [`pchange.sql`](DB_Scripts/pchange.sql) | SQL | 703 bytes |
| [`PGA Intensive SQLs.sql`](DB_Scripts/PGA%20Intensive%20SQLs.sql) | SQL | 512 bytes |
| [`plancursor.sql`](DB_Scripts/plancursor.sql) | SQL | 91 bytes |
| [`RAC COMMANDS.txt`](DB_Scripts/RAC%20COMMANDS.txt) | TXT | 8,733 bytes |
| [`rac_diag.sql`](DB_Scripts/rac_diag.sql) | SQL | 20,992 bytes |
| [`RAC_Important.sql`](DB_Scripts/RAC_Important.sql) | SQL | 2,767 bytes |
| [`RAC_LRTs.sql`](DB_Scripts/RAC_LRTs.sql) | SQL | 632 bytes |
| [`RMAN_Backup_Details.sql`](DB_Scripts/RMAN_Backup_Details.sql) | SQL | 2,421 bytes |
| [`rman_incremental_backup.sql`](DB_Scripts/rman_incremental_backup.sql) | SQL | 521 bytes |
| [`rman_monitoring.sql`](DB_Scripts/rman_monitoring.sql) | SQL | 216 bytes |
| [`rman_tablespace_backup.sql`](DB_Scripts/rman_tablespace_backup.sql) | SQL | 420 bytes |
| [`rman_tablespace_backup.sql.bak`](DB_Scripts/rman_tablespace_backup.sql.bak) | BAK | 450 bytes |
| [`rowlock.sql`](DB_Scripts/rowlock.sql) | SQL | 214 bytes |
| [`Scheduler Job Details.sql`](DB_Scripts/Scheduler%20Job%20Details.sql) | SQL | 1,646 bytes |
| [`schema_details.sql`](DB_Scripts/schema_details.sql) | SQL | 72 bytes |
| [`Sessions_library_cache_lock.sql`](DB_Scripts/Sessions_library_cache_lock.sql) | SQL | 623 bytes |
| [`Sessions_Utilization.sql`](DB_Scripts/Sessions_Utilization.sql) | SQL | 3,514 bytes |
| [`sga.sql`](DB_Scripts/sga.sql) | SQL | 288 bytes |
| [`showlock.sql`](DB_Scripts/showlock.sql) | SQL | 7,170 bytes |
| [`sid_from_ospid.sql`](DB_Scripts/sid_from_ospid.sql) | SQL | 207 bytes |
| [`sql_changed_elapsedtime.sql`](DB_Scripts/sql_changed_elapsedtime.sql) | SQL | 3,169 bytes |
| [`sqlhist.sql`](DB_Scripts/sqlhist.sql) | SQL | 702 bytes |
| [`sqlhistory.sql`](DB_Scripts/sqlhistory.sql) | SQL | 521 bytes |
| [`sqlid.sql`](DB_Scripts/sqlid.sql) | SQL | 4,674 bytes |
| [`sqlid_info.sql`](DB_Scripts/sqlid_info.sql) | SQL | 5,423 bytes |
| [`sqlid_phv.sql`](DB_Scripts/sqlid_phv.sql) | SQL | 3,557 bytes |
| [`sqlidwaits.sql`](DB_Scripts/sqlidwaits.sql) | SQL | 122 bytes |
| [`Sqls_doing_full_table_scan.sql`](DB_Scripts/Sqls_doing_full_table_scan.sql) | SQL | 155 bytes |
| [`sqlstats_history_sqlid.sql`](DB_Scripts/sqlstats_history_sqlid.sql) | SQL | 3,221 bytes |
| [`sqlwaitobj.sql`](DB_Scripts/sqlwaitobj.sql) | SQL | 130 bytes |
| [`srdc_DGlogicalStby_diag.sql`](DB_Scripts/srdc_DGlogicalStby_diag.sql) | SQL | 15,661 bytes |
| [`srdc_DGPhyStby_diag.sql`](DB_Scripts/srdc_DGPhyStby_diag.sql) | SQL | 14,074 bytes |
| [`srdc_DGPrimary_diag.sql`](DB_Scripts/srdc_DGPrimary_diag.sql) | SQL | 21,177 bytes |
| [`Stale Stats.sql`](DB_Scripts/Stale%20Stats.sql) | SQL | 378 bytes |
| [`stale_stats.sql`](DB_Scripts/stale_stats.sql) | SQL | 893 bytes |
| [`Standby Core Collection Script.sql`](DB_Scripts/Standby%20Core%20Collection%20Script.sql) | SQL | 9,399 bytes |
| [`Standby Core Collection Script.sql.bak`](DB_Scripts/Standby%20Core%20Collection%20Script.sql.bak) | BAK | 9,416 bytes |
| [`StandBy_Important.sql`](DB_Scripts/StandBy_Important.sql) | SQL | 2,618 bytes |
| [`StandBy_Important.sql.bak`](DB_Scripts/StandBy_Important.sql.bak) | BAK | 2,194 bytes |
| [`standby_monitor_lag_rac.sql`](DB_Scripts/standby_monitor_lag_rac.sql) | SQL | 1,614 bytes |
| [`Statistics.sql`](DB_Scripts/Statistics.sql) | SQL | 1,016 bytes |
| [`Statistics.sql.bak`](DB_Scripts/Statistics.sql.bak) | BAK | 481 bytes |
| [`Status_of_RAC_DB.sql`](DB_Scripts/Status_of_RAC_DB.sql) | SQL | 1,068 bytes |
| [`Tablespace_Utilization.sql`](DB_Scripts/Tablespace_Utilization.sql) | SQL | 729 bytes |
| [`tablestats.sql`](DB_Scripts/tablestats.sql) | SQL | 184 bytes |
| [`tabsize.sql`](DB_Scripts/tabsize.sql) | SQL | 261 bytes |
| [`Temp_TBS_Intensive_Sql.sql`](DB_Scripts/Temp_TBS_Intensive_Sql.sql) | SQL | 534 bytes |
| [`top25frag.sql`](DB_Scripts/top25frag.sql) | SQL | 526 bytes |
| [`Top_10_Active_Sessions.sql`](DB_Scripts/Top_10_Active_Sessions.sql) | SQL | 626 bytes |
| [`top_seg_pio.sql`](DB_Scripts/top_seg_pio.sql) | SQL | 1,829 bytes |
| [`top_sqls.sql`](DB_Scripts/top_sqls.sql) | SQL | 2,020 bytes |
| [`Trace_All_Sessions_of_User.sql`](DB_Scripts/Trace_All_Sessions_of_User.sql) | SQL | 321 bytes |
| [`Track_DB_USAGE.sql`](DB_Scripts/Track_DB_USAGE.sql) | SQL | 741 bytes |
| [`Useful SQL to query AWR data.sql`](DB_Scripts/Useful%20SQL%20to%20query%20AWR%20data.sql) | SQL | 2,389 bytes |
| [`viewdef.sql`](DB_Scripts/viewdef.sql) | SQL | 85 bytes |
| [`waitevents_contributors.sql`](DB_Scripts/waitevents_contributors.sql) | SQL | 1,234 bytes |
| [`whats_changed.sql`](DB_Scripts/whats_changed.sql) | SQL | 4,978 bytes |

---

*Generated from the scripts in this repository. Descriptions are summaries, not replacements for Oracle documentation or change-control procedures.*
