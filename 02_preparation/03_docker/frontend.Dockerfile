FROM node:20-alpine AS builder
WORKDIR /app
COPY taski/frontend/package*.json .
RUN npm ci --no-audit --no-fund --legacy-peer-deps
COPY taski/frontend/ .
RUN npm run build
FROM nginx:alpine
COPY --from=builder /app/build/ /usr/share/nginx/html/
COPY nginx.conf /etc/nginx/conf.d/default.conf
