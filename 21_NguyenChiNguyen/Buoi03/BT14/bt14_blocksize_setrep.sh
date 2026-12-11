#!/usr/bin/env bash
echo "=== Tao tep thu 300 MB ==="
dd if=/dev/zero bs=1M count=300 2>/dev/null | tr '\0' 'B' > /tmp/file300m.txt

echo "=== Tai len HDFS voi block size 32 MB va mac dinh 128 MB ==="
hdfs dfs -D dfs.blocksize=33554432 -put -f /tmp/file300m.txt /user/hadoopuser/file300m_32mb.txt
hdfs dfs -put -f /tmp/file300m.txt /user/hadoopuser/file300m_default.txt

echo "=== Kiem tra fsck tep 32 MB ==="
hdfs fsck /user/hadoopuser/file300m_32mb.txt -files -blocks

echo "=== Kiem tra fsck tep mac dinh (128 MB) ==="
hdfs fsck /user/hadoopuser/file300m_default.txt -files -blocks

echo "=== Giam he so sao luu xuong 1 bang setrep -w 1 ==="
hdfs dfs -setrep -w 1 /user/hadoopuser/file300m_32mb.txt
hdfs fsck /user/hadoopuser/file300m_32mb.txt -files -blocks
rm -f /tmp/file300m.txt
