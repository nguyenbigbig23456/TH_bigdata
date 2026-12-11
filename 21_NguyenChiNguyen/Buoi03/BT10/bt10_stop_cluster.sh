#!/usr/bin/env bash
ssh hadoop-slave1 "$SPARK_HOME/sbin/stop-worker.sh"
ssh hadoop-slave2 "$SPARK_HOME/sbin/stop-worker.sh"
$SPARK_HOME/sbin/stop-master.sh
stop-yarn.sh
stop-dfs.sh

echo "=== Kiem tra jps tren 3 may sau khi dung ==="
echo "Master:" && jps
echo "Slave1:" && ssh hadoop-slave1 jps
echo "Slave2:" && ssh hadoop-slave2 jps
