FROM node:22-alpine AS frontend
WORKDIR /app/frontend
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM eclipse-temurin:25-jdk AS backend
WORKDIR /app
COPY gradlew settings.gradle build.gradle ./
COPY gradle gradle
RUN ./gradlew --no-daemon dependencies > /dev/null
COPY src src
COPY --from=frontend /app/src/main/resources/static src/main/resources/static
RUN ./gradlew --no-daemon bootJar -x test && cp build/libs/*[!n].jar app.jar

FROM eclipse-temurin:25-jre
RUN useradd --system --no-create-home app
USER app
WORKDIR /app
COPY --from=backend /app/app.jar app.jar
EXPOSE 8080
ENTRYPOINT ["java", "-jar", "app.jar"]
