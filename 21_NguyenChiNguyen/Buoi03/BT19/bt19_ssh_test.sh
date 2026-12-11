#!/usr/bin/env bash
echo "=== 1. Sao luu va xoa tam khoa SSH tren hadoop-slave2 ==="
ssh hadoop-slave2 "cp ~/.ssh/authorized_keys ~/.ssh/authorized_keys.bak && : > ~/.ssh/authorized_keys"

echo "=== 2. Thu SSH khong mat khau sang slave2 (se bao loi) ==="
ssh -o BatchMode=yes hadoop-slave2 hostname || echo "--> DA GHI NHAN LOI: Permission denied (khong the SSH khong mat khau!)"

echo "=== 3. Khoi phuc lai khoa SSH bang lenh tren PowerShell ==="
echo "docker exec -u hadoopuser hadoop-slave2 bash -c 'mv ~/.ssh/authorized_keys.bak ~/.ssh/authorized_keys'"
