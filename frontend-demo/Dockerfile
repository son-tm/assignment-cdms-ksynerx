
FROM node:22.16.0-alpine AS builder

WORKDIR /app


COPY package.json yarn.lock .yarnrc.yml* ./
RUN npm install

COPY . .
RUN npm run build


FROM nginx:alpine


RUN rm -f /etc/nginx/conf.d/default.conf && \
    printf 'server {\n\
    listen 5173;\n\
    server_name localhost;\n\
    root /usr/share/nginx/html;\n\
    index index.html;\n\
    location / {\n\
        try_files $uri $uri/ /index.html;\n\
    }\n\
}\n' > /etc/nginx/conf.d/default.conf

COPY --from=builder /app/dist /usr/share/nginx/html

EXPOSE 5173

CMD ["nginx", "-g", "daemon off;"]