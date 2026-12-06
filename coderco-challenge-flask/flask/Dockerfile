#Stage 1: Build Stage 
FROM python:3.8-slim AS build

WORKDIR /app

COPY . .

RUN pip install flask redis

#Stage 2: Production stage 
FROM python:3.8-slim

WORKDIR /app

COPY --from=build /app /app 

COPY --from=build /usr/local/lib/python3.8/site-packages/ /usr/local/lib/python3.8/site-packages/

EXPOSE 5001

CMD ["python", "app.py"]