# Development roadmap

## Phase 0 — Repository foundation
- [x] Repository structure, README, ignore rules.
- [x] FastAPI health/product endpoints and SQLite catalog.
- [x] Browser camera preview and frame-sampling interface.
- [x] Colab dataset exploration starter notebook.

## Phase 1 — Understand the dataset
- [ ] Inventory all development images.
- [ ] Assign stable product IDs and verify the labels visually.
- [ ] Identify bursts/near-duplicates and capture groups.
- [ ] Produce a dataset report and fixed train/validation protocol.

## Phase 2 — Recognition experiments
- [ ] Establish a simple classification baseline.
- [ ] Test pretrained image embeddings and nearest-neighbour matching.
- [ ] Compare on held-out validation sessions.
- [ ] Add unknown-product rejection and confidence calibration.
- [ ] Analyze confusing product pairs and failure cases.

## Phase 3 — Live integration
- [ ] Define and document model input/output contract.
- [ ] Export and load the selected model in the backend runtime.
- [ ] Measure inference latency and memory.
- [ ] Add temporal smoothing / stable recognition event logic.
- [ ] Confirm the same product is not added once per video frame.

## Phase 4 — Cashier workflow
- [ ] Visual product references registration workflow.
- [ ] Confirmed add-to-cart, quantity editing, and removal.
- [ ] Sale completion and transaction persistence.
- [ ] Inventory movements and receipt/report workflow.

## Phase 5 — Deployment and validation
- [ ] HTTPS and deployment configuration.
- [ ] Test the real target phone/camera and network conditions.
- [ ] Evaluate using the owner's untouched private test set.
- [ ] Add monitoring and model/catalog versioning.
