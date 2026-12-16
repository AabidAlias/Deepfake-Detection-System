# Technical Audit — Deepfake Detection System

Audit date: 2026-12-16  
Scope: current repository state before the research-oriented upgrade.

## Executive summary

The application has a functioning FastAPI upload/inference path, a React user
interface, and a loadable Xception-style checkpoint.  It is **not currently a
reliable real-world deepfake detector**.  The primary reason is the extremely
small, unproven training dataset and the absence of an independent test set,
not an HTTP or frontend failure.

The current checkpoint correctly returns probabilities, but the repository
cannot substantiate that these probabilities generalise beyond its local
images.  Its result text and several explanation rules claim visual artefacts
that the model has not actually measured.

## Evidence collected

### Data and checkpoint

| Item | Finding |
| --- | --- |
| Training images | 51: 26 `real`, 25 `fake` |
| Validation images | 13: 6 `real`, 7 `fake` |
| Test split | Not present |
| Exact train/validation duplicate | `fake_31.jpeg` occurs in both splits |
| Checkpoint | `backend/models/model.pth`, 83,542,298 bytes |
| Checkpoint metadata | Plain state dictionary; no epoch, dataset provenance, class map, metrics, threshold, or model version |
| Training state visible in checkpoint | BatchNorm counter is 49 batches |

The small numerical class imbalance is not the principal issue.  Sample count,
unknown provenance, likely correlated images, and the train/validation duplicate
make the reported local performance unsuitable as an estimate of field
performance.

On the repository validation folder, the frozen checkpoint produced 12/13
correct decisions at a 0.5 threshold (accuracy 0.923, fake-class precision
1.000, recall 0.857, F1 0.923).  On the training folder it produced 50/51
correct decisions (accuracy/F1 0.980).  These are **diagnostic measurements on
the tiny local splits only**, not benchmark results and not a claim of model
quality.  The validation result is further weakened by the exact duplicate.

## Current implementation review

### Architecture and training

- `backend/app/models/xception.py` defines a custom Xception-like binary CNN,
  with logits ordered as `[real, fake]`.
- `backend/scripts/train.py` maps torchvision's alphabetical source folders
  (`fake=0`, `real=1`) to the model order (`real=0`, `fake=1`). This part is
  correct.
- Training uses ImageNet normalization and augmentations.  It uses AdamW, but
  lacks pretrained initialization, class weighting/sampling, a learning-rate
  scheduler, early stopping, reproducible worker seeding, checkpoint metadata,
  calibration, test evaluation, and report generation.
- The checkpoint loader is deliberately strict and does not silently replace
  missing weights with random weights. This is good.

### Preprocessing and image inference

- Training validation preprocessing and inference preprocessing both resize to
  299×299 and use the same ImageNet normalization. Inference converts OpenCV
  BGR to RGB before creating the PIL image, so there is no observed BGR/RGB
  mismatch.
- Training augmentation (`RandomResizedCrop`) differs from inference resizing,
  which is normal, but should be configurable and recorded with the model.
- Upload validation checks size, empty files, and detected MIME types. It
  rejects malformed inputs before inference. A supported MIME type can still
  fail OpenCV decoding, correctly returning HTTP 400.
- Image inference analyses the whole image only. There is no face detector,
  face crop, multi-face handling, or comparison of face-region versus full
  image predictions.

### Video inference

- The implementation uniformly samples at most 16 frames and averages their
  fake probabilities. It has no face tracking, temporal model, motion analysis,
  frame timestamps in the response, or explicit suspicious-frame reporting.
- Every temporary video is written with an `.mp4` suffix regardless of the
  original validated type. This can reduce decoder compatibility for MOV, AVI,
  and WEBM uploads.
- Metadata helper code exists but is not used by the API response.
- Temporary-file deletion is protected with `finally`, which is good.

### Grad-CAM and explanations

- Grad-CAM hooks the last convolutional layer and overlays the resulting map on
  the analysed image/frame; it is generated from the actual model activations.
- It is always generated for class index `1` (FAKE), including when the
  predicted class is REAL. Thus a displayed heatmap need not correspond to the
  displayed verdict.
- The rule-based explanations assert facial-boundary, eye-blink, skin-texture,
  and temporal artefacts without measuring those properties. They must be
  replaced with wording tied only to model evidence and measured statistics.
- The video heatmap uses the highest fake-probability frame, even when the
  aggregate video verdict is REAL.

### API, UI, and security

- `POST /api/v1/detect` uses a correctly named multipart `file` field and the
  Vite proxy targets the backend correctly. A valid generated PNG returned a
  complete HTTP 200 response during audit.
- The API response lacks model version, decision threshold, calibration state,
  video metadata, face-analysis status, frame timestamps, and an uncertainty
  indicator.
- The UI renders upload previews, results, frame confidences, and heatmaps.
  It has no prediction history and accurately warns that results are not
  definitive.
- WhatsApp code is still registered in `main.py`, contrary to the web-only
  requirement. The route contains a hard-coded third-party credential. It must
  be revoked at its provider and removed from source control; the credential is
  intentionally not reproduced here.
- `model.pth` and all local dataset images are tracked by Git despite ignore
  rules intended for them. Large weights/datasets should be removed from Git in
  a controlled follow-up change, not discarded.

## Causes of poor or misleading predictions

1. The model has seen too little and too narrow a dataset to learn general
   manipulation artefacts.
2. There is no independent test set or cross-dataset evaluation.
3. Exact train/validation leakage exists; near-duplicate and identity leakage
   have not been checked.
4. No pretrained transfer-learning baseline or architecture comparison has
   been measured.
5. Raw softmax values are displayed as confidence without calibration.
6. Whole-image classification can focus on backgrounds, compression, or source
   artefacts rather than manipulated faces.
7. Video aggregation is frame-based only; it makes no evaluated temporal claim.
8. Current explanatory text overstates what the model and pipeline establish.

## Upgrade plan and acceptance criteria

1. Remove WhatsApp routes/configuration and revoke the exposed provider token.
2. Add a manifest-based dataset tool supporting externally supplied,
   documented datasets. It will detect exact/perceptual duplicates and enforce
   train/validation/test and identity separation when metadata exists.
3. Introduce a modular pretrained-model registry and configurable training
   experiments. Architectures will be compared on the same locked test set;
   no architecture will be declared best before those results exist.
4. Add deterministic training, weighted loss/sampling when needed, learning-rate
   scheduling, early stopping, complete checkpoints, and evaluation artefacts
   (metrics, ROC curve, confusion matrix, and learning curves).
5. Add optional face detection/cropping with explicit no-face and multi-face
   results; retain whole-image analysis as a separately reported baseline.
6. Expand video reports with metadata, sampled-frame timestamps, suspicious
   frames, and measured dispersion. Do not label it temporal detection until a
   temporal method has been evaluated.
7. Make explanations verdict-aligned and evidence-limited. Grad-CAM will use
   the predicted class and identify which analysed region/frame it represents.
8. Update API schemas, frontend result display, requirements, and README.

No public dataset has been downloaded and no model architecture has been
selected as superior during this audit. Those decisions require reproducible
experiments on legitimately obtained data.
