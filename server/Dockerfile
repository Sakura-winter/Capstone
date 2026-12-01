FROM node:20-alpine AS runtime
LABEL org.opencontainers.image.title="Hiredge MongoDB Service" \
      org.opencontainers.image.description="Express + MongoDB Atlas Integration Service" \
      org.opencontainers.image.authors="Harshit-Mehta-Dev <harshitmehta1012@gmail.com>"

RUN addgroup -S hiredge && adduser -S hiredge -G hiredge
WORKDIR /app

COPY package*.json ./
RUN npm ci --omit=dev

COPY . .
RUN chown -R hiredge:hiredge /app

USER hiredge
EXPOSE 5000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD wget -qO- http://localhost:5000/health || exit 1

CMD ["node", "server.js"]
