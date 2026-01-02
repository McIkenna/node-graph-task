FROM node:20-slim

RUN apt-get update && apt-get install -y curl \
    && rm -rf /var/lib/apt/lists/*
    
WORKDIR /app

COPY package*.json ./

RUN npm ci

COPY src/ /app/src/

# CMD ["node", "server.js"]