#!/usr/bin/env bash
for h in hadoop-master hadoop-slave1 hadoop-slave2; do
  echo "=== $h ==="
  ssh "$h" "hostname; ip -4 addr show eth0 | grep inet"
done
echo "=== Ping tu master -> slave1, slave2 ==="
ping -c 3 hadoop-slave1
ping -c 3 hadoop-slave2
echo "=== Ping tu slave1 -> master, slave2 ==="
ssh hadoop-slave1 "ping -c 3 hadoop-master && ping -c 3 hadoop-slave2"
