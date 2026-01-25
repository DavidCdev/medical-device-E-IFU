# Medical Device E-IFU Delivery System (Prototype)

## Overview
This prototype is a Python FastAPI backend for delivering electronic Instructions for Use (e-IFU) for medical devices. It simulates a real-world workflow where users scan a DataMatrix code on a device, and the system delivers the correct IFU PDF or landing page, with support for audit logging, device/batch notices, and multilingual content.

## Workflow
1. **Scan**: User scans a DataMatrix code, which encodes a URL like `/ifu/01/(GTIN)/21/(SERIAL)`.
2. **Request**: The backend extracts GTIN and SERIAL from the URL.
3. **Lookup**: The system checks a mock database (`mock_db.json`) for a matching IFU and any device/batch-specific notices.
4. **Language**: The IFU is served in the requested language (via `?lang=` or browser header), if available.
5. **Delivery**: The user receives a landing page with a download link for the IFU PDF and any relevant notices.
6. **Audit Logging**: All requests and responses are logged in `audit.log` for traceability.
7. **Error Handling**: Invalid/expired codes show a friendly error page with support contact info.

## Features
- **Audit Logging**: Every scan request and its outcome is logged with timestamp, GTIN, SERIAL, language, IP, and result.
- **Device/Batch Notices**: Notices are shown if present for the device or batch (from mock DB).
- **Multilingual Support**: IFUs are served in the requested language (English, Spanish, German, French simulated).
- **Error Handling**: Expired/invalid codes or missing files show a user-friendly error page with support contact.
- **CMS Simulation**: IFU and notice data are loaded from static JSON and file structure, simulating a decoupled CMS.
- **Minimal Frontend**: Simple HTML landing page for IFU delivery; main focus is API.

## File Structure
- `main.py` — FastAPI backend
- `mock_db.json` — Mock database for IFUs and notices
- `ifus/{lang}/` — Folders for IFU PDFs by language (add your own PDFs)
- `audit.log` — Audit log (auto-generated)

## Running the App
1. Install dependencies:
   ```bash
   pip install fastapi uvicorn
   ```
2. Start the server:
   ```bash
   uvicorn app.main:app --reload
   ```
3. Access via browser:
   - Example: [http://localhost:8000/ifu/01/01234567890123/21/ABC123?lang=en](http://localhost:8000/ifu/01/01234567890123/21/ABC123?lang=en)

## Customization
- Add IFU PDFs to the appropriate `ifus/{lang}/` folder.
- Edit `mock_db.json` to add devices, serials, languages, and notices.

## Special Notes
- This is a prototype. Replace mock data and static files with real CMS or database integration for production.
- Audit log is plain text for demo purposes.
- No authentication or privacy controls are implemented.

## Support
For issues or questions, contact: support@medical-ifu.com



