# Industrial Safety Sentinel — AI-Powered CCTV Compliance Monitor

> Built to detect missing safety gear (helmets, masks) on industrial sites in real-time using edge AI and computer vision.

![Python](https://img.shields.io/badge/Python-3.13-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688)
![OpenCV](https://img.shields.io/badge/OpenCV-Live_Video-red)
![YOLO](https://img.shields.io/badge/YOLO-Ultralytics-yellow)
![SQLite](https://img.shields.io/badge/SQLite-Local_DB-lightgrey)

---

## What it does

Industrial Safety Sentinel transforms standard webcams and CCTV feeds into smart compliance monitors. It processes live video frames to detect whether workers are wearing mandatory safety equipment (like helmets and masks). 

If a worker removes their gear, the system instantly overlays a visual warning on the live feed and logs the violation into a local database. Plant managers can view a beautifully styled, real-time web dashboard to review compliance incidents and overall site safety metrics.

---

## Tech Stack

| Layer | Technology | Why |
|---|---|---|
| **Computer Vision** | OpenCV (`cv2`) | Industry standard for capturing real-time hardware video streams and drawing On-Screen Displays (OSD). |
| **AI / ML Engine** | YOLO (Ultralytics) | Lightweight, single-pass object detection that can run inference on standard CPUs at high frame rates. |
| **Backend API** | FastAPI + Uvicorn | Blazing fast, asynchronous Python web framework. Automatically generates API documentation (Swagger UI). |
| **Database** | SQLite + SQLAlchemy | Zero-configuration relational database, perfect for edge-device logging without heavy infrastructure. |
| **Frontend** | HTML + CSS (Served via FastAPI) | Keeps the stack lean. Delivers a responsive, modern dashboard directly from the Python backend without needing React or Node.js. |

---

## Key Engineering Decisions

### Why Edge AI (Local Inference) over Cloud APIs?
Sending live 30fps video to a cloud API for inference introduces high latency, consumes massive bandwidth, and poses data privacy risks for factory floors. By running YOLO locally via OpenCV, the system achieves near-instantaneous feedback (essential for physical safety) while operating completely offline.

### The "Cooldown" Logging Logic
A camera processing 30 frames per second would log 30 identical database entries every single second a worker isn't wearing a mask. To prevent database bloat, the system uses a modulus-based cooldown tracker (`alert_cooldown_counter % 60 == 1`). This ensures a continuous violation is only logged as a discrete event once every few seconds, capturing the incident without crashing the database.

### Transitioning from Webhooks to OSD & Dashboards
Initially architected with a Telegram API webhook for notifications, the system was pivoted to an On-Screen Display (OSD) and local Web Dashboard. Third-party messaging APIs are prone to token caching issues, rate limits, and `401/400` latency errors. The local dashboard provides a robust, zero-latency feedback loop that doesn't rely on external servers.

---

## Project Structure

```text
Industry_security/
├── requirements.txt      # Python dependencies
├── yolov8n.pt            # Pre-trained AI weights (auto-downloads if missing)
├── src/
│   ├── camera_stream.py  # Core OpenCV video loop and visual overlay logic
│   ├── detector.py       # YOLO inference, bounding boxes, and compliance rules
│   ├── database.py       # SQLite connection and SQLAlchemy ORM models
│   └── api.py            # FastAPI web server and HTML dashboard UI
