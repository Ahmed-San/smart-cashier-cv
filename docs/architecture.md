# Architecture decisions

## Current prototype

The first release is a browser-based cashier. Model development and training happen separately in Google Colab. The browser acquires a live camera stream with `getUserMedia`, samples temporary frames on a timer, and submits them to the FastAPI backend. The backend is the current inference boundary so that model experiments can be changed without rewriting the UI.

```text
Browser
  ├── Product form / catalog / temporary cart
  ├── Camera stream (getUserMedia)
  └── Frame sampler (temporary JPEG blobs; no local photo library)
            │ HTTP
            ▼
FastAPI
  ├── Product API ─── SQLite
  ├── Health API
  └── Recognition API ─── RecognitionService (model integration pending)
                              │
                              ▼
                     Exported CV model + product references
```

## Decisions

- **Live stream, not manual photo upload:** the user presents a product to the camera. The browser samples frames internally for inference; it does not ask the user to take or save a photograph.
- **No barcode dependency:** no barcode scanning SDK/service is included in this project foundation.
- **Single product in front of the camera:** the first recognition experiment targets one presented product at a time. Multi-object detection is outside the first MVP.
- **Recognition and product catalog are separate:** product name and price are application data, not model weights. Adding a product should eventually add its visual references/embeddings without retraining the general feature extractor in every case.
- **Human confirmation:** a prediction must not be inserted into the sale more than once per series of adjacent video frames. The future recognition integration must add temporal stability / event gating and an explicit confirmation policy.
- **Unknown product rejection:** low-confidence or unknown products must not be silently mapped to the nearest known SKU.
- **Privacy by default:** live frames are sent for inference and are not persisted by the current API. Training data and model files remain excluded from Git.

## Why backend inference first?

It provides a straightforward place to connect a Colab-trained model and iterate on preprocessing/runtime. It does mean the browser needs network access to the backend during recognition. Running inference entirely in the browser or offline on the phone can be evaluated later after the model and latency requirements are known.

## Not decided yet

- Classification vs image-embedding retrieval vs a hybrid.
- Final model architecture and runtime (PyTorch during experiments; ONNX or another export format after measurement).
- Camera sampling rate and image resolution after latency tests.
- Currency, tax, stock accounting, receipt printing, and real payment integration.
- Product visual-reference capture UX and data storage format.
