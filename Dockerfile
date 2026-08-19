FROM python:3.12-slim
WORKDIR /work/vegacore
COPY . .
RUN pip install --no-cache-dir -e '.[dev]'
CMD ["make", "test"]
