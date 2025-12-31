FROM node:20-slim

WORKDIR /app

COPY package*.json ./

RUN npm ci

COPY src/ /app/src/

# CMD ["node", "server.js"]