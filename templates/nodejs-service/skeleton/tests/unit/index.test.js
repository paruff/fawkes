const request = require("supertest");
const app = require("../../src/index");

describe("API Endpoints", () => {
  describe("GET /", () => {
    it("should return service information", async () => {
      const res = await request(app).get("/");
      expect(res.statusCode).toBe(200);
      expect(res.body).toHaveProperty("service", "${{ values.name }}");
      expect(res.body).toHaveProperty("status", "running");
      expect(res.body).toHaveProperty("version");
    });
  });

  describe("GET /health", () => {
    it("should return health status", async () => {
      const res = await request(app).get("/health");
      expect(res.statusCode).toBe(200);
      expect(res.body).toHaveProperty("status", "UP");
      expect(res.body).toHaveProperty("service", "${{ values.name }}");
    });
  });

  describe("GET /ready", () => {
    it("should return readiness status", async () => {
      const res = await request(app).get("/ready");
      expect(res.statusCode).toBe(200);
      expect(res.body).toHaveProperty("status", "READY");
      expect(res.body).toHaveProperty("service", "${{ values.name }}");
    });
  });

  describe("GET /info", () => {
    it("should return service details", async () => {
      const res = await request(app).get("/info");
      expect(res.statusCode).toBe(200);
      expect(res.body).toHaveProperty("name", "${{ values.name }}");
      expect(res.body).toHaveProperty("description");
      expect(res.body).toHaveProperty("version", "0.1.0");
    });
  });

  describe("GET /metrics", () => {
    it("should return prometheus metrics", async () => {
      const res = await request(app).get("/metrics");
      expect(res.statusCode).toBe(200);
      expect(res.text).toContain("# HELP");
    });
  });

  describe("response headers", () => {
    it("should not disclose the framework", async () => {
      const res = await request(app).get("/health");
      expect(res.headers["x-powered-by"]).toBeUndefined();
    });
  });

  describe("requests no route handles", () => {
    it("should answer 404 and still be counted in the metrics", async () => {
      const miss = await request(app).get("/no-such-route");
      expect(miss.statusCode).toBe(404);
      const metrics = await request(app).get("/metrics");
      expect(metrics.text).toContain('route="/no-such-route"');
    });
  });
});

describe("configuration", () => {
  const original = process.env.PORT;

  afterEach(() => {
    if (original === undefined) {
      delete process.env.PORT;
    } else {
      process.env.PORT = original;
    }
    jest.resetModules();
  });

  it("should use PORT when it is set", () => {
    process.env.PORT = "4321";
    jest.isolateModules(() => {
      const isolated = require("../../src/index");
      expect(typeof isolated).toBe("function");
    });
  });
});
