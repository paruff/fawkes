package com.fawkes.app;

import org.junit.jupiter.api.Test;

class ApplicationTest {

    // Runs the real entry point so its lines count as covered; no web server is started.
    @Test
    void mainStartsTheApplication() {
        Application.main(new String[] {"--spring.main.web-application-type=none"});
    }
}
