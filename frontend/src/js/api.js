import { API_BASE } from "./config.js";

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, options);
  const payload = await response.json().catch(() => ({}));
  if (!response.ok) {
    const detail = payload.detail;
    const message = typeof detail === "string" ? detail : detail?.message || `HTTP ${response.status}`;
    const error = new Error(message);
    error.status = response.status;
    error.payload = payload;
    throw error;
  }
  return payload;
}

export const api = {
  health: () => request("/health"),
  recognitionStatus: () => request("/recognition/status"),
  products: () => request("/products"),
  createProduct: (product) => request("/products", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(product),
  }),
  predictFrame: (blob) => {
    const form = new FormData();
    form.append("frame", blob, "live-frame.jpg");
    return request("/recognition/predict", { method: "POST", body: form });
  },
};
