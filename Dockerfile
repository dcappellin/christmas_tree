# Build the Christmas-tree CLI as a Docker image:
#   docker build -t christmas-tree .
#   docker run --rm christmas-tree --height 10
FROM python:3.12-slim

WORKDIR /app

LABEL org.opencontainers.image.description="Print a centered ASCII Christmas tree."
LABEL org.opencontainers.image.source="https://github.com/dcappellin/print_christmas_tree"

COPY christmas_tree.py .

ENTRYPOINT ["python", "christmas_tree.py"]