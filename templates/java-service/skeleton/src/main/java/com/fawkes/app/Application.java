package com.fawkes.app;

import io.opentelemetry.contrib.attach.RuntimeAttach;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

@SpringBootApplication
public class Application {

    public static void main(String[] args) {
        // Traces go to Tempo through the OpenTelemetry Java agent. It attaches only from the main thread of a JDK,
        // so tests that call main() from their own thread start without it.
        RuntimeAttach.attachJavaagentToCurrentJvm();
        SpringApplication.run(Application.class, args);
    }
}
