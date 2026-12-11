#!/usr/bin/env bash
for h in hadoop-master hadoop-slave1 hadoop-slave2; do
  echo "==============================="
  echo "NODE: $h"
  ssh "$h" "hostname -I; jps"
done
