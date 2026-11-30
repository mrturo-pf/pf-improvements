FROM gcr.io/google.com/cloudsdktool/google-cloud-cli:slim

RUN apt-get update \
  && apt-get install --no-install-recommends --yes python3 \
  && rm -rf /var/lib/apt/lists/*

COPY scripts/audit-imp021-cloud-run-lifecycle.sh /opt/imp021/audit.sh
RUN chmod 0755 /opt/imp021/audit.sh

ENTRYPOINT ["/opt/imp021/audit.sh"]
