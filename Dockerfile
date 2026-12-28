FROM python:3.12-slim

# The graph view renders through the Graphviz "dot" binary.
RUN apt-get update \
    && apt-get install -y --no-install-recommends graphviz \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install the dependencies first, so that code changes do not invalidate
# this layer.
COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt gunicorn

COPY . /app

ENV ZETTELKASTEN=/app/zettelkasten/mycelium
ENV ZETTELKASTEN_INPUT=/app/zettelkasten/input
ENV ZETTELKASTEN_IMAGES=/app/zettelkasten/mycelium/images

# Allows the container to start without a mounted Zettelkasten.
RUN mkdir -p "$ZETTELKASTEN_INPUT" "$ZETTELKASTEN_IMAGES"

EXPOSE 5001

# The "start" command binds to 127.0.0.1 inside the container and runs the
# Flask debugger, so the web UI is served by gunicorn instead. One worker is
# enough and shares the random secret key between all requests.
CMD ["gunicorn", "--bind", "0.0.0.0:5001", "--workers", "1", "--threads", "4", "tools4zettelkasten.flask_views:app"]
