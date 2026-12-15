# ============================================================
# EISHERT BOT — Frontend Dockerfile (nginx static hosting)
# Build context: ./eishert-bot
# Serves the static frontend and reverse-proxies /api to the backend.
# ============================================================
FROM nginx:1.25-alpine

# Remove the default site config; ours is mounted at runtime
RUN rm /etc/nginx/conf.d/default.conf

# Copy the static frontend into the nginx document root
COPY index.html /usr/share/nginx/html/index.html
COPY css/ /usr/share/nginx/html/css/
COPY js/ /usr/share/nginx/html/js/
COPY assets/ /usr/share/nginx/html/assets/

EXPOSE 80
# For HTTPS in production, also expose 443 and mount certs + TLS config.

CMD ["nginx", "-g", "daemon off;"]
