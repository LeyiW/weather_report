FROM maven:3.8.2-jdk-8 AS build-env
ADD src /app/src
ADD pom.xml /app/
WORKDIR /app
RUN mvn clean && mvn package
FROM gcr.io/distroless/java:8
COPY --from=build-env /app/target/spring-deployment-0.0.1-SNAPSHOT.jar /app/
WORKDIR /app
EXPOSE 8081
CMD ["spring-deployment-0.0.1-SNAPSHOT.jar"]