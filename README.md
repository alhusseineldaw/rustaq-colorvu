# Rustaq ColorVu — Full-Color Night CCTV

Hikvision ColorVu CCTV installation in Rustaq, Oman: full-color video 24/7, even in near-total darkness, so people, vehicles and clothing colors are identifiable at night — not just black-and-white IR images.

## Overview
ColorVu cameras use large-aperture lenses, high-sensitivity sensors and warm supplemental lighting to keep the image in color after dark. This project covers site survey, camera placement, NVR configuration and remote viewing setup.

## Features
- Full-color night imaging (ColorVu) with smart supplemental light
- 4MP/8MP resolution options, wide dynamic range (WDR)
- Human/vehicle classification to reduce false motion alerts
- Two-way audio options at entrances
- Remote live view and playback via Hik-Connect mobile app
- Motion and line-crossing alerts with snapshots

## System Design
- ColorVu IP cameras at gates, perimeter and parking
- PoE NVR with surveillance HDD and H.265+ compression
- Cat6 outdoor cabling in conduit, sealed junction boxes
- UPS backup for NVR and network

## Tech Stack
- Hikvision ColorVu IP cameras, PoE, ONVIF
- Python planner (`colorvu.py`): camera list, night-mode settings,
  storage estimate and alert rules

## Project Structure
```
colorvu.py   # Camera registry, night settings, storage planner
README.md
```

## Getting Started
```bash
git clone https://github.com/alhusseineldaw/rustaq-colorvu.git
cd rustaq-colorvu
python3 colorvu.py
```

## Installation Notes
- Supplemental light tuned per camera to avoid glare on walls/plates
- Night walk-test recorded and reviewed with the client
- Passwords and Hik-Connect account handed over securely

## Author
Alhussein Eldaw — Rawabi Systems, Muscat, Oman
GitHub: https://github.com/alhusseineldaw
