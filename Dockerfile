FROM python:3.11-slim

WORKDIR /app

RUN useradd --create-home appuser
USER appuser

COPY --chown=appuser:appuser requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

COPY --chown=appuser:appuser . .

ENV PATH="/home/appuser/.local/bin:$PATH"
EXPOSE 8080

CMD ["python", "app.py"]
