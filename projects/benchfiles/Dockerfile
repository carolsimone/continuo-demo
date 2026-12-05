FROM python:3.12-slim

# The same dbt pins as every other continuo-demo project, so the benchmark's
# tasks run the dbt the dev install's real projects run.
RUN pip install --no-cache-dir "dbt-core==1.12.0b1" "dbt-postgres==1.10.0" "dbt-adapters==1.24.5" "dbt-common==1.39.0"

WORKDIR /project

COPY dbt_project.yml profiles.yml ./
COPY macros/ ./macros/
COPY models/ ./models/

# The column docs that make dbt's parse cache about 48 MB, written at build time
# so the repository does not carry the generated YAML (gen_docs.py).
COPY gen_docs.py ./
RUN python gen_docs.py && rm gen_docs.py

COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

# continuo runs every Job under Kubernetes' Restricted settings, which start
# only an image whose user is named by number and is not root. The project
# files stay root-owned: dbt only reads them, and in a Job pod it writes its
# target and logs into the scratch folders the pod gives it.
USER 1000:1000

ENTRYPOINT ["/entrypoint.sh"]
