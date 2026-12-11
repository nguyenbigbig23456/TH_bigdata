#!/usr/bin/env bash
echo "============================================================"
echo "        KIEM TRA TINH TRANG CUM HADOOP - YARN - SPARK"
echo "============================================================"
printf "%-36s | %-10s\n" "Hang muc kiem tra" "Trang thai"
echo "------------------------------------------------------------"

for host in hadoop-master hadoop-slave1 hadoop-slave2; do
  if ping -c 1 -W 2 "$host" >/dev/null 2>&1; then
    printf "%-36s | %-10s\n" "Ping $host" "OK"
  else
    printf "%-36s | %-10s\n" "Ping $host" "LOI"
  fi
done

check_proc() {
  local host=$1
  local proc=$2
  if ssh -o BatchMode=yes -o ConnectTimeout=3 "$host" "/usr/lib/jvm/java-8-openjdk-amd64/bin/jps" 2>/dev/null | grep -qw "$proc"; then
    printf "%-36s | %-10s\n" "$host: $proc" "OK"
  else
    printf "%-36s | %-10s\n" "$host: $proc" "LOI"
  fi
}

check_proc hadoop-master NameNode
check_proc hadoop-master SecondaryNameNode
check_proc hadoop-master ResourceManager
check_proc hadoop-master Master

for slave in hadoop-slave1 hadoop-slave2; do
  check_proc "$slave" DataNode
  check_proc "$slave" NodeManager
  check_proc "$slave" Worker
done

check_port() {
  local name=$1
  local port=$2
  local code
  code=$(curl -sL -o /dev/null -w "%{http_code}" "http://hadoop-master:$port")
  if [ "$code" = "200" ]; then
    printf "%-36s | %-10s\n" "Web UI $name (:$port - HTTP $code)" "OK"
  else
    printf "%-36s | %-10s\n" "Web UI $name (:$port - HTTP $code)" "LOI"
  fi
}

check_port "NameNode" 9870
check_port "ResourceManager" 8088
check_port "Spark Master" 8080
echo "============================================================"
