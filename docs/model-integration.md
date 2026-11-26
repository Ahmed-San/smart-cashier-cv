# Model integration contract (pending)

The API currently exposes `RecognitionService` as the boundary between web requests and the future model runtime. Do not return hard-coded product predictions.

Before enabling inference, document:

1. Model file format and runtime dependency.
2. Input colour order, dimensions, resize/crop rule, and normalization.
3. Output vector/logit shape and post-processing.
4. How product reference embeddings are created, versioned, stored, and updated.
5. Similarity metric and threshold-selection procedure.
6. Unknown-product rejection behaviour.
7. Expected output shape for the API, e.g. `status`, ordered `candidates`, `similarity`, and model version.
8. Temporal stability rule to turn repeated frame predictions into one recognition event.

The current `/api/v1/recognition/predict` route returns HTTP 503 with `model_not_ready` until this contract is implemented.
