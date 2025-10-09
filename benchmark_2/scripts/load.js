import http from "k6/http";
import { sleep } from "k6";

export const options = {
  vus: parseInt(__ENV.VUS || "20", 10),
  duration: __ENV.DURATION || "30s",
};

export default function () {
  const url = __ENV.TARGET_URL || "http://localhost:8080/ingest";
  const payload = JSON.stringify({ n: 10, payload: "bench" });
  const params = { headers: { "Content-Type": "application/json" } };
  http.post(url, payload, params);
  sleep(0.1);
}
