FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive

# 1. Dùng mirror Ubuntu tại Việt Nam + chỉ cài gói tối thiểu (đã có trong cache!)
RUN sed -i 's|http://archive.ubuntu.com/ubuntu/|http://vn.archive.ubuntu.com/ubuntu/|g' /etc/apt/sources.list && \
    apt-get update && apt-get install -y --no-install-recommends \
    openjdk-8-jdk-headless \
    openssh-server \
    curl wget nano ca-certificates \
    iputils-ping net-tools iproute2 \
    python3 sudo \
    && apt-get clean && rm -rf /var/lib/apt/lists/*

# 2. Tạo người dùng hadoopuser (mật khẩu: hadoop) và cấp quyền sudo không mật khẩu
RUN useradd -m -s /bin/bash hadoopuser && \
    echo "hadoopuser:hadoop" | chpasswd && \
    adduser hadoopuser sudo && \
    echo "hadoopuser ALL=(ALL) NOPASSWD:ALL" >> /etc/sudoers

# 3. Cấu hình SSH không mật khẩu cho hadoopuser giữa tất cả các node
RUN mkdir -p /var/run/sshd
USER hadoopuser
RUN ssh-keygen -t rsa -P "" -f /home/hadoopuser/.ssh/id_rsa && \
    cat /home/hadoopuser/.ssh/id_rsa.pub >> /home/hadoopuser/.ssh/authorized_keys && \
    chmod 600 /home/hadoopuser/.ssh/authorized_keys && \
    printf "Host *\n    StrictHostKeyChecking no\n    UserKnownHostsFile /dev/null\n    LogLevel ERROR\n" > /home/hadoopuser/.ssh/config && \
    chmod 600 /home/hadoopuser/.ssh/config

# 4. Lấy thẳng Hadoop 3.3.6 từ Docker Hub CDN (nhanh gấp 20 lần archive.apache.org!)
USER root
COPY --from=apache/hadoop:3.3.6 /opt/hadoop /usr/local/hadoop
RUN mkdir -p /usr/local/hadoop/data/nameNode /usr/local/hadoop/data/dataNode /usr/local/hadoop/logs && \
    chown -R hadoopuser:hadoopuser /usr/local/hadoop

# 5. Lấy thẳng Spark từ ảnh apache/spark:3.5.1 ĐÃ CÓ SẴN trên máy bạn (0 giây tải!)
COPY --from=apache/spark:3.5.1 /opt/spark /home/hadoopuser/spark-3.5.3
RUN chown -R hadoopuser:hadoopuser /home/hadoopuser/spark-3.5.3

# 6. Thiết lập biến môi trường hệ thống
ENV JAVA_HOME=/usr/lib/jvm/java-8-openjdk-amd64
ENV HADOOP_HOME=/usr/local/hadoop
ENV HADOOP_COMMON_HOME=/usr/local/hadoop
ENV HADOOP_CONF_DIR=/usr/local/hadoop/etc/hadoop
ENV HADOOP_HDFS_HOME=/usr/local/hadoop
ENV HADOOP_MAPRED_HOME=/usr/local/hadoop
ENV HADOOP_YARN_HOME=/usr/local/hadoop
ENV SPARK_HOME=/home/hadoopuser/spark-3.5.3
ENV PYSPARK_PYTHON=python3
ENV PATH=$PATH:/usr/lib/jvm/java-8-openjdk-amd64/bin:/usr/local/hadoop/bin:/usr/local/hadoop/sbin:/home/hadoopuser/spark-3.5.3/bin:/home/hadoopuser/spark-3.5.3/sbin

RUN echo 'export JAVA_HOME=/usr/lib/jvm/java-8-openjdk-amd64' >> /usr/local/hadoop/etc/hadoop/hadoop-env.sh && \
    cat <<'EOF' >> /home/hadoopuser/.bashrc
export JAVA_HOME=/usr/lib/jvm/java-8-openjdk-amd64
export HADOOP_HOME=/usr/local/hadoop
export HADOOP_COMMON_HOME=$HADOOP_HOME
export HADOOP_CONF_DIR=$HADOOP_HOME/etc/hadoop
export HADOOP_HDFS_HOME=$HADOOP_HOME
export HADOOP_MAPRED_HOME=$HADOOP_HOME
export HADOOP_YARN_HOME=$HADOOP_HOME
export SPARK_HOME=/home/hadoopuser/spark-3.5.3
export PYSPARK_PYTHON=python3
export PATH=$PATH:$JAVA_HOME/bin:$HADOOP_HOME/bin:$HADOOP_HOME/sbin:$SPARK_HOME/bin:$SPARK_HOME/sbin
EOF

RUN ln -sf /usr/lib/jvm/java-8-openjdk-amd64/bin/jps /usr/local/bin/jps

# 7. Sao chép các tệp cấu hình Hadoop & chương trình Demo WordCount
COPY config/core-site.xml /usr/local/hadoop/etc/hadoop/core-site.xml
COPY config/hdfs-site.xml /usr/local/hadoop/etc/hadoop/hdfs-site.xml
COPY config/yarn-site.xml /usr/local/hadoop/etc/hadoop/yarn-site.xml
COPY config/mapred-site.xml /usr/local/hadoop/etc/hadoop/mapred-site.xml
COPY config/workers /usr/local/hadoop/etc/hadoop/workers
COPY demo/input.txt /home/hadoopuser/spark-3.5.3/input.txt
COPY demo/wordCount.py /home/hadoopuser/wordCount.py

RUN chown -R hadoopuser:hadoopuser /usr/local/hadoop/etc/hadoop /home/hadoopuser/wordCount.py /home/hadoopuser/spark-3.5.3/input.txt

EXPOSE 22 9870 9000 8088 8080 8081 7077 4040 18080 19888

CMD ["/usr/sbin/sshd", "-D"]
