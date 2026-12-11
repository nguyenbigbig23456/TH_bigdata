#!/usr/bin/env bash
echo "=== hadoop-master ==="
jps
echo "=== hadoop-slave1 ==="
ssh hadoop-slave1 jps
echo "=== hadoop-slave2 ==="
ssh hadoop-slave2 jps
