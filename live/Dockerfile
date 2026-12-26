FROM node:22-alpine
WORKDIR /srv
RUN npm install --no-audit --no-fund socket.io@4 redis@5
COPY server.mjs .
USER node
CMD ["node","server.mjs"]
