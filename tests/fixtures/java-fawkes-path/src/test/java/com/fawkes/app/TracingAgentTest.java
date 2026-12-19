package com.fawkes.app;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatCode;

import java.nio.file.Files;
import java.nio.file.Path;
import org.junit.jupiter.api.Test;

/**
 * The image is built with Cloud Native Buildpacks (paruff/fawkes#3220), so there is no Dockerfile to add the
 * OpenTelemetry Java agent. The app attaches the agent itself at start-up with OpenTelemetry's runtime-attach library.
 */
class TracingAgentTest {

    @Test
    void theRuntimeAttachLibraryIsOnTheClasspath() {
        assertThatCode(() -> Class.forName("io.opentelemetry.contrib.attach.RuntimeAttach"))
                .doesNotThrowAnyException();
    }

    @Test
    void mainAttachesTheAgentBeforeStartingSpring() throws Exception {
        String source = Files.readString(Path.of("src/main/java/com/fawkes/app/Application.java"));
        int attach = source.indexOf("RuntimeAttach.attachJavaagentToCurrentJvm();");
        int run = source.indexOf("SpringApplication.run(");
        assertThat(attach).as("main attaches the agent").isPositive();
        assertThat(attach).as("before Spring starts").isLessThan(run);
    }
}
