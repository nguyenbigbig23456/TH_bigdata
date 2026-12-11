#!/usr/bin/env bash
# Bài tập 24: Script quản lý cụm Spark Standalone (start | stop | status)
# Hỗ trợ cả cụm Ubuntu 3 máy (start-all.sh / ssh jps) và cụm Docker trên Windows

SPARK_HOME=${SPARK_HOME:-/opt/spark}
COMPOSE_FILE="C:/TH_bigdata/buoi02/docker-compose.yml"

# Tự động nhận diện môi trường (Ubuntu Standalone hay Docker)
if [ -x "$SPARK_HOME/sbin/start-all.sh" ]; then
  MODE="ubuntu"
else
  MODE="docker"
fi

case "$1" in
  start)
    echo "--> Đang khởi động cụm Spark ($MODE)..."
    if [ "$MODE" = "ubuntu" ]; then
      "$SPARK_HOME/sbin/start-all.sh"
    else
      docker compose -f "$COMPOSE_FILE" up -d
    fi
    ;;

  stop)
    echo "--> Đang dừng cụm Spark ($MODE)..."
    if [ "$MODE" = "ubuntu" ]; then
      "$SPARK_HOME/sbin/stop-all.sh"
    else
      docker compose -f "$COMPOSE_FILE" stop
    fi
    ;;

  status)
    echo "=============================================="
    echo "   TRẠNG THÁI CỤM SPARK STANDALONE ($MODE)"
    echo "=============================================="
    printf "%-18s | %-15s | %-10s\n" "Thanh phan" "Tien trinh" "Trang thai"
    echo "----------------------------------------------"

    if [ "$MODE" = "ubuntu" ]; then
      if jps | grep -q "Master"; then
        printf "%-18s | %-15s | %-10s\n" "spark-master" "Master" "OK"
      else
        printf "%-18s | %-15s | %-10s\n" "spark-master" "Master" "LOI"
      fi

      for w in spark-worker1 spark-worker2; do
        if ssh -o BatchMode=yes -o ConnectTimeout=3 "$w" "jps" 2>/dev/null | grep -q "Worker"; then
          printf "%-18s | %-15s | %-10s\n" "$w" "Worker" "OK"
        else
          printf "%-18s | %-15s | %-10s\n" "$w" "Worker" "LOI"
        fi
      done
    else
      if docker exec spark-master jps 2>/dev/null | grep -q "Master"; then
        printf "%-18s | %-15s | %-10s\n" "spark-master" "Master" "OK"
      else
        printf "%-18s | %-15s | %-10s\n" "spark-master" "Master" "LOI"
      fi

      for w in spark-worker-1 spark-worker-2; do
        if docker exec "$w" jps 2>/dev/null | grep -q "Worker"; then
          printf "%-18s | %-15s | %-10s\n" "$w" "Worker" "OK"
        else
          printf "%-18s | %-15s | %-10s\n" "$w" "Worker" "LOI"
        fi
      done
    fi

    HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" "http://localhost:8080")
    if [ "$HTTP_CODE" = "200" ]; then
      printf "%-18s | %-15s | %-10s\n" "Web UI (:8080)" "HTTP $HTTP_CODE" "OK"
    else
      printf "%-18s | %-15s | %-10s\n" "Web UI (:8080)" "HTTP $HTTP_CODE" "LOI"
    fi
    echo "=============================================="
    ;;

  *)
    echo "Cách dùng: $0 {start|stop|status}"
    exit 1
    ;;
esac
