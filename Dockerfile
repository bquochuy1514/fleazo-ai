FROM python:3.13-slim
WORKDIR /app

# cryptography/cffi in requirements.txt need a C toolchain to build from
# source on slim images that lack prebuilt wheels for the target arch.
RUN apt-get update && apt-get install -y --no-install-recommends gcc \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
