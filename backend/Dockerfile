# Stage 1: Build Spring Boot JAR with Maven + Java 21
FROM maven:3.9.9-eclipse-temurin-21-alpine AS builder
WORKDIR /app

COPY pom.xml .
RUN mvn dependency:go-offline -B

COPY src ./src
RUN mvn clean package -DskipTests -B

# Stage 2: Minimal non-root JRE runtime
FROM eclipse-temurin:21-jre-alpine AS runtime
LABEL org.opencontainers.image.title="Hiredge Spring Boot Backend" \
      org.opencontainers.image.description="Java 21 + Spring Boot 3.3.4 Bias-Free Matching Engine" \
      org.opencontainers.image.authors="Harshit-Mehta-Dev <harshitmehta1012@gmail.com>"

RUN addgroup -S hiredge && adduser -S hiredge -G hiredge
WORKDIR /app

COPY --from=builder /app/target/*.jar app.jar
RUN chown -R hiredge:hiredge /app

USER hiredge
EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
  CMD wget -qO- http://localhost:8080/api/v1/health || exit 1

ENTRYPOINT ["java", "-XX:+UseContainerSupport", "-XX:MaxRAMPercentage=75.0", "-jar", "app.jar"]
